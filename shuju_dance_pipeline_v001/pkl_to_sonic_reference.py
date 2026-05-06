#!/usr/bin/env python3
"""
Convert GMR-output .pkl (G1 retargeted motion) to SONIC Motion Reference folder format.

Output matches teammate's reference structure:
  - joint_pos.csv     (29 joints, IsaacLab order, radians)
  - joint_vel.csv     (29 joints, finite difference, rad/s)
  - body_pos.csv      (1 body = pelvis, world coords, meters)
  - body_quat.csv     (1 body = pelvis, wxyz quaternion)
  - metadata.txt      (Body part indexes: [0])
  - info.txt          (provenance)

Usage:
  python pkl_to_sonic_reference.py \\
      --pkl <gmr_output.pkl> \\
      --joint-map joint_map_mujoco_to_isaaclab_29dof.json \\
      --motion-name ref_my_dance_v001 \\
      --output-dir ./output/

The joint-map JSON must be a list of 29 integers: for each IsaacLab slot i,
joint_map[i] = the index in the MuJoCo dof_pos array that fills it.
e.g. joint_map[0] = 6 means IsaacLab joint 0 takes value from MuJoCo joint 6.

Get joint_map_mujoco_to_isaaclab_29dof.json from your teammate (the one she used
in her validated flow).
"""

import argparse
import json
import pickle
from pathlib import Path
import numpy as np


def load_gmr_pkl(pkl_path):
    with open(pkl_path, "rb") as f:
        data = pickle.load(f)

    fps      = int(data["fps"])
    root_pos = np.asarray(data["root_pos"])           # (N, 3)
    root_rot = np.asarray(data["root_rot"])           # (N, 4) xyzw
    dof_pos  = np.asarray(data["dof_pos"])            # (N, 29) MuJoCo order

    if root_rot.shape[1] != 4:
        raise ValueError(f"root_rot must be (N,4), got {root_rot.shape}")
    if dof_pos.shape[1] != 29:
        raise ValueError(f"Expected 29 DOF, got {dof_pos.shape[1]}")

    return fps, root_pos, root_rot, dof_pos


def reorder_joints(dof_mjc, joint_map):
    """Apply MuJoCo->IsaacLab reordering. joint_map[isaaclab_idx] = mjc_idx."""
    if len(joint_map) != 29:
        raise ValueError(f"joint_map must have 29 entries, got {len(joint_map)}")
    return dof_mjc[:, joint_map]


def quat_xyzw_to_wxyz(q_xyzw):
    """Convert (N,4) xyzw -> wxyz."""
    return q_xyzw[:, [3, 0, 1, 2]]


def finite_difference(arr, dt):
    """Central differences, with one-sided endpoints. Shape (N,K) -> (N,K)."""
    vel = np.zeros_like(arr)
    vel[1:-1] = (arr[2:] - arr[:-2]) / (2.0 * dt)
    vel[0]    = (arr[1]  - arr[0])   / dt
    vel[-1]   = (arr[-1] - arr[-2])  / dt
    return vel


def write_csv(path, header, data):
    with open(path, "w") as f:
        f.write(",".join(header) + "\n")
        for row in data:
            f.write(",".join(f"{v:.6f}" for v in row) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkl", required=True, help="GMR output .pkl")
    ap.add_argument("--joint-map", required=True,
                    help="JSON file with 29-int list (MuJoCo->IsaacLab mapping)")
    ap.add_argument("--motion-name", required=True,
                    help="Motion name; also used as output folder name if --output-dir omits it")
    ap.add_argument("--output-dir", default=".",
                    help="Parent directory; the motion folder will be created inside")
    ap.add_argument("--zero-root-xy", action="store_true",
                    help="Translate root_xy so first frame starts at origin "
                         "(recommended to avoid sim-start position jump)")
    args = ap.parse_args()

    pkl_path = Path(args.pkl).expanduser().resolve()
    map_path = Path(args.joint_map).expanduser().resolve()
    out_root = Path(args.output_dir).expanduser().resolve()
    out_dir  = out_root / args.motion_name
    out_dir.mkdir(parents=True, exist_ok=True)

    fps, root_pos, root_rot_xyzw, dof_mjc = load_gmr_pkl(pkl_path)
    with open(map_path, "r") as f:
        joint_map = json.load(f)
    if isinstance(joint_map, dict):
        # accept {"0": 6, "1": 7, ...} form too
        joint_map = [joint_map[str(i)] for i in range(29)]

    n_frames = root_pos.shape[0]
    dt       = 1.0 / fps

    # 1) joint_pos: reorder MuJoCo->IsaacLab
    joint_pos = reorder_joints(dof_mjc, joint_map)
    # 2) joint_vel: finite difference on the reordered array
    joint_vel = finite_difference(joint_pos, dt)
    # 3) body_pos: just root, in world coords
    body_pos  = root_pos.copy()
    if args.zero_root_xy:
        body_pos[:, 0] -= body_pos[0, 0]
        body_pos[:, 1] -= body_pos[0, 1]
    # 4) body_quat: convert xyzw -> wxyz
    body_quat = quat_xyzw_to_wxyz(root_rot_xyzw)

    # ---- Write files ----
    write_csv(out_dir / "joint_pos.csv",
              [f"joint_{i}" for i in range(29)], joint_pos)
    write_csv(out_dir / "joint_vel.csv",
              [f"joint_vel_{i}" for i in range(29)], joint_vel)
    write_csv(out_dir / "body_pos.csv",
              ["body_0_x", "body_0_y", "body_0_z"], body_pos)
    write_csv(out_dir / "body_quat.csv",
              ["body_0_w", "body_0_x", "body_0_y", "body_0_z"], body_quat)

    with open(out_dir / "metadata.txt", "w") as f:
        f.write(f"Metadata for: {args.motion_name}\n")
        f.write("=" * 30 + "\n\n")
        f.write("Body part indexes:\n")
        f.write("[0]\n\n")
        f.write(f"Total timesteps: {n_frames}\n")

    with open(out_dir / "info.txt", "w") as f:
        f.write(f"motion_name: {args.motion_name}\n")
        f.write(f"fps: {fps}\n")
        f.write(f"frames: {n_frames}\n")
        f.write(f"joint_count: 29\n")
        f.write(f"body_count: 1\n")
        f.write(f"source_file: {pkl_path}\n")
        f.write(f"use_zero_root_pos: {args.zero_root_xy}\n")
        f.write(f"joint_map_json: {map_path}\n")

    print(f"[OK] Wrote SONIC Motion Reference to: {out_dir}")
    print(f"     fps={fps}  frames={n_frames}  duration={n_frames/fps:.2f}s")
    print(f"     root_xy zeroed: {args.zero_root_xy}")
    print(f"     joint reorder: applied (29 mjc -> 29 isaaclab)")


if __name__ == "__main__":
    main()

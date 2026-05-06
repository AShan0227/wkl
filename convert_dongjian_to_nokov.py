#!/usr/bin/env python3
"""
Convert 动见万物 SMPL-H style BVH to LAFAN1-format BVH for GMR consumption.

- Drops all finger joints (5 fingers x 3 segments per hand)
- Renames joints from snake_case (SMPL-H) to LAFAN1 CamelCase
- Preserves Y-up + zyx Euler convention (compatible with GMR's lafan_vendor parser)
- Adds End Site under wrists (since fingers are removed)
"""

import re
import sys
from pathlib import Path

# SMPL-H (input) -> LAFAN1 (output)
JOINT_RENAME = {
    "pelvis":         "Hips",
    "left_hip":       "LeftUpLeg",
    "left_knee":      "LeftLeg",
    "left_ankle":     "LeftFoot",
    "left_foot":      "LeftToeBase",
    "right_hip":      "RightUpLeg",
    "right_knee":     "RightLeg",
    "right_ankle":    "RightFoot",
    "right_foot":     "RightToeBase",
    "spine1":         "Spine",
    "spine2":         "Spine1",
    "spine3":         "Spine2",
    "neck":           "Neck",
    "head":           "Head",
    "left_collar":    "LeftShoulder",
    "left_shoulder":  "LeftArm",
    "left_elbow":     "LeftForeArm",
    "left_wrist":     "LeftHand",
    "right_collar":   "RightShoulder",
    "right_shoulder": "RightArm",
    "right_elbow":    "RightForeArm",
    "right_wrist":    "RightHand",
}

# Joint name prefixes to drop entirely (fingers)
DROP_PREFIXES = (
    "left_index", "left_middle", "left_pinky", "left_ring", "left_thumb",
    "right_index", "right_middle", "right_pinky", "right_ring", "right_thumb",
)


def parse_hierarchy(lines):
    """Walk the HIERARCHY section, build a flat ordered list of joints with parent + channels."""
    joints = []
    stack = []
    in_end_site = False
    motion_idx = 0

    for line in lines:
        s = line.strip()
        if s.startswith("ROOT") or s.startswith("JOINT"):
            name = s.split()[1]
            parent = stack[-1] if stack else None
            joints.append({
                "name": name,
                "parent": parent,
                "offset": None,
                "channels": [],
                "motion_start": None,
                "is_root": s.startswith("ROOT"),
                "drop": any(name.startswith(p) for p in DROP_PREFIXES),
            })
            stack.append(name)
        elif s.startswith("End Site"):
            in_end_site = True
        elif s.startswith("OFFSET") and not in_end_site:
            joints[-1]["offset"] = [float(x) for x in s.split()[1:4]]
        elif s.startswith("CHANNELS") and not in_end_site:
            parts = s.split()
            n = int(parts[1])
            chans = parts[2:2 + n]
            joints[-1]["channels"] = chans
            joints[-1]["motion_start"] = motion_idx
            motion_idx += n
        elif s == "}":
            if in_end_site:
                in_end_site = False
            else:
                stack.pop()
        elif s.startswith("MOTION"):
            break

    return joints, motion_idx


def get_keep_motion_indices(joints):
    """Return list of motion column indices to keep (drop finger joint columns)."""
    keep = []
    for j in joints:
        if j["drop"]:
            continue
        n = len(j["channels"])
        keep.extend(range(j["motion_start"], j["motion_start"] + n))
    return keep


def build_children_map(joints):
    """Map joint name -> list of child joint names (excluding dropped joints)."""
    children = {j["name"]: [] for j in joints}
    for j in joints:
        if j["parent"] and not j["drop"]:
            if j["parent"] in children:
                children[j["parent"]].append(j["name"])
    return children


def joint_offset_str(off):
    return f"{off[0]:.6f} {off[1]:.6f} {off[2]:.6f}"


def emit_hierarchy(name, joints_by_name, children, indent=0):
    """Recursively emit BVH HIERARCHY block in LAFAN1 naming."""
    j = joints_by_name[name]
    out_name = JOINT_RENAME[name]
    pad = "\t" * indent
    lines = []

    if j["is_root"]:
        lines.append(f"ROOT {out_name}")
    else:
        lines.append(f"{pad}JOINT {out_name}")
    lines.append(f"{pad}{{")

    inner_pad = "\t" * (indent + 1)
    lines.append(f"{inner_pad}OFFSET {joint_offset_str(j['offset'])}")
    lines.append(f"{inner_pad}CHANNELS {len(j['channels'])} {' '.join(j['channels'])}")

    kept_children = [c for c in children[name] if not joints_by_name[c]["drop"]]
    if kept_children:
        for c in kept_children:
            lines.extend(emit_hierarchy(c, joints_by_name, children, indent + 1))
    else:
        # Leaf -> add End Site (zero offset is fine; GMR's parser ignores it)
        lines.append(f"{inner_pad}End Site")
        lines.append(f"{inner_pad}{{")
        lines.append(f"{inner_pad}\tOFFSET 0.000000 0.000000 0.000000")
        lines.append(f"{inner_pad}}}")

    lines.append(f"{pad}}}")
    return lines


def main(input_path, output_path):
    with open(input_path, "r") as f:
        all_lines = f.readlines()

    motion_idx = next(i for i, l in enumerate(all_lines) if l.strip().startswith("MOTION"))
    hier_lines = all_lines[:motion_idx]
    motion_header_lines = all_lines[motion_idx:motion_idx + 3]
    motion_data_lines = all_lines[motion_idx + 3:]

    joints, total_channels = parse_hierarchy(hier_lines)
    joints_by_name = {j["name"]: j for j in joints}

    # Sanity: every kept joint must have a rename target
    for j in joints:
        if not j["drop"] and j["name"] not in JOINT_RENAME:
            raise RuntimeError(f"Joint {j['name']} has no rename mapping. Add it to JOINT_RENAME.")

    children = build_children_map(joints)
    root_joint = next(j for j in joints if j["is_root"])

    new_hier = emit_hierarchy(root_joint["name"], joints_by_name, children, indent=0)

    keep_idx = get_keep_motion_indices(joints)

    # Process motion frames
    new_motion_data = []
    for line in motion_data_lines:
        parts = line.strip().split()
        if not parts:
            continue
        if len(parts) != total_channels:
            raise RuntimeError(
                f"Frame has {len(parts)} values, expected {total_channels}")
        kept = [parts[i] for i in keep_idx]
        new_motion_data.append(" ".join(kept))

    # Write output
    with open(output_path, "w") as f:
        f.write("HIERARCHY\n")
        f.write("\n".join(new_hier))
        f.write("\n")
        f.writelines(motion_header_lines)
        f.write("\n".join(new_motion_data))
        f.write("\n")

    print(f"[OK] Input joints: {len(joints)}")
    print(f"[OK] Kept joints:  {sum(1 for j in joints if not j['drop'])}")
    print(f"[OK] Dropped:      {sum(1 for j in joints if j['drop'])} (all fingers)")
    print(f"[OK] Original channels per frame: {total_channels}")
    print(f"[OK] New channels per frame:      {len(keep_idx)}")
    print(f"[OK] Frames: {len(new_motion_data)}")
    print(f"[OK] Output: {output_path}")


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "shuju-20260425192926.bvh"
    out = sys.argv[2] if len(sys.argv) > 2 else "shuju_lafan1_format.bvh"
    main(inp, out)

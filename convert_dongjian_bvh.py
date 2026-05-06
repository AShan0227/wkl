#!/usr/bin/env python3
"""
动见万物 BVH -> LAFAN1 / NOKOV 格式 BVH (供 GMR 消费)

一键支持两种输出格式：
  --format lafan1   脚趾关节命名为 LeftToe / RightToe
  --format nokov    脚趾关节命名为 LeftToeBase / RightToeBase  <- 实测动见万物走这条

转换内容：
  1. 丢弃所有手指关节 (5 指 × 3 节 × 双手 = 30 个关节)
  2. 关节命名: SMPL-H snake_case -> LAFAN1/NOKOV CamelCase
  3. 同步删除 MOTION 段对应列
不改 channel order / OFFSET / 帧率 / 坐标系。

用法:
  python3 convert_dongjian_bvh.py 输入.bvh 输出.bvh --format nokov
"""

import argparse
import sys

# 公共映射 (lafan1 与 nokov 唯一区别在脚趾名)
COMMON_RENAME = {
    "pelvis":         "Hips",
    "left_hip":       "LeftUpLeg",
    "left_knee":      "LeftLeg",
    "left_ankle":     "LeftFoot",
    "right_hip":      "RightUpLeg",
    "right_knee":     "RightLeg",
    "right_ankle":    "RightFoot",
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

TOE_RENAME = {
    "lafan1": {"left_foot": "LeftToe",     "right_foot": "RightToe"},
    "nokov":  {"left_foot": "LeftToeBase", "right_foot": "RightToeBase"},
}

DROP_PREFIXES = (
    "left_index", "left_middle", "left_pinky", "left_ring", "left_thumb",
    "right_index", "right_middle", "right_pinky", "right_ring", "right_thumb",
)


def build_rename(fmt):
    m = dict(COMMON_RENAME)
    m.update(TOE_RENAME[fmt])
    return m


def parse_hierarchy(lines):
    joints, stack = [], []
    in_end_site = False
    motion_idx = 0
    for line in lines:
        s = line.strip()
        if s.startswith("ROOT") or s.startswith("JOINT"):
            name = s.split()[1]
            joints.append({
                "name": name,
                "parent": stack[-1] if stack else None,
                "offset": None, "channels": [], "motion_start": None,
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
            joints[-1]["channels"] = parts[2:2 + n]
            joints[-1]["motion_start"] = motion_idx
            motion_idx += n
        elif s == "}":
            if in_end_site: in_end_site = False
            else: stack.pop()
        elif s.startswith("MOTION"):
            break
    return joints, motion_idx


def emit_hierarchy(name, by_name, children, rename, indent=0):
    j = by_name[name]
    out_name = rename[name]
    pad = "\t" * indent
    inner = "\t" * (indent + 1)
    lines = []
    lines.append(f"ROOT {out_name}" if j["is_root"] else f"{pad}JOINT {out_name}")
    lines.append(f"{pad}{{")
    o = j["offset"]
    lines.append(f"{inner}OFFSET {o[0]:.6f} {o[1]:.6f} {o[2]:.6f}")
    lines.append(f"{inner}CHANNELS {len(j['channels'])} {' '.join(j['channels'])}")
    kept = [c for c in children[name] if not by_name[c]["drop"]]
    if kept:
        for c in kept:
            lines.extend(emit_hierarchy(c, by_name, children, rename, indent + 1))
    else:
        lines.append(f"{inner}End Site")
        lines.append(f"{inner}{{")
        lines.append(f"{inner}\tOFFSET 0.000000 0.000000 0.000000")
        lines.append(f"{inner}}}")
    lines.append(f"{pad}}}")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="动见万物原始 BVH 文件路径")
    ap.add_argument("output", help="转换后输出 BVH 路径")
    ap.add_argument("--format", choices=["lafan1", "nokov"], default="nokov",
                    help="输出格式 (默认 nokov，实测动见万物兼容)")
    args = ap.parse_args()

    rename = build_rename(args.format)

    with open(args.input, "r") as f:
        lines = f.readlines()

    motion_idx = next(i for i, l in enumerate(lines) if l.strip().startswith("MOTION"))
    hier_lines = lines[:motion_idx]
    hdr = lines[motion_idx:motion_idx + 3]
    motion_data = lines[motion_idx + 3:]

    joints, total = parse_hierarchy(hier_lines)
    by_name = {j["name"]: j for j in joints}

    for j in joints:
        if not j["drop"] and j["name"] not in rename:
            sys.exit(f"[ERR] Joint '{j['name']}' has no rename mapping. "
                     f"Add it to COMMON_RENAME or TOE_RENAME.")

    children = {j["name"]: [] for j in joints}
    for j in joints:
        if j["parent"] and not j["drop"] and j["parent"] in children:
            children[j["parent"]].append(j["name"])

    root = next(j for j in joints if j["is_root"])
    new_hier = emit_hierarchy(root["name"], by_name, children, rename)

    keep_idx = []
    for j in joints:
        if j["drop"]: continue
        n = len(j["channels"])
        keep_idx.extend(range(j["motion_start"], j["motion_start"] + n))

    new_motion = []
    for line in motion_data:
        parts = line.strip().split()
        if not parts: continue
        if len(parts) != total:
            sys.exit(f"[ERR] Frame has {len(parts)} cols, expected {total}")
        new_motion.append(" ".join(parts[i] for i in keep_idx))

    with open(args.output, "w") as f:
        f.write("HIERARCHY\n")
        f.write("\n".join(new_hier))
        f.write("\n")
        f.writelines(hdr)
        f.write("\n".join(new_motion))
        f.write("\n")

    print(f"[OK] format:        {args.format}")
    print(f"[OK] kept joints:   {sum(1 for j in joints if not j['drop'])}")
    print(f"[OK] dropped:       {sum(1 for j in joints if j['drop'])}")
    print(f"[OK] channels: {total} -> {len(keep_idx)}")
    print(f"[OK] frames:        {len(new_motion)}")
    print(f"[OK] output:        {args.output}")


if __name__ == "__main__":
    main()

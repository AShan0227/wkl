# 动见万物 BVH → SONIC Motion Reference 完整流水线

## 包内文件

| 文件 | 用途 |
|------|------|
| `shuju_original.bvh` | 原始 BVH（动见万物导出） |
| `shuju_lafan1_format.bvh` | **已转换为 LAFAN1 格式**，可直接喂 GMR |
| `convert_dongjian_to_lafan1.py` | BVH 格式转换器（未来再有同源 BVH 复用） |
| `pkl_to_sonic_reference.py` | GMR pkl → SONIC Reference 文件夹转换器 |

## 完整流程（4 步）

### 步骤 1: BVH 格式已经准备好（无需操作）
`shuju_lafan1_format.bvh` 已经是 LAFAN1 兼容格式：
- 22 关节（已剔除 30 个手指关节）
- 69 通道/帧（6 root + 21 × 3 rotation）
- 243 帧 @ 50 fps
- LAFAN1 命名（Hips, LeftUpLeg, Spine, LeftArm 等）

如果未来有新的动见万物 BVH 要转换，直接：
```bash
python3 convert_dongjian_to_lafan1.py 新文件.bvh 新文件_lafan1.bvh
```

### 步骤 2: 跑 GMR 重定向（在 Ubuntu 22.04）

```bash
# 切到 GMR 环境
conda activate gmr
cd ~/GMR

# 重定向：LAFAN1 BVH → G1 .pkl
python scripts/bvh_to_robot.py \
    --bvh_file /path/to/shuju_lafan1_format.bvh \
    --format lafan1 \
    --robot unitree_g1 \
    --save_path ./outputs/shuju_g1.pkl \
    --motion_fps 50
```

⚠ **关键**: `--motion_fps 50` 必须设置（GMR 默认 30，会和你的 BVH 50fps 不一致）

会弹 MuJoCo 窗口实时显示重定向效果。看完关闭即可生成 pkl。

### 步骤 3: 从队友那拿映射 JSON

让她把这个文件发给你（她已经有了）：
```
~/g1_dance_lab/06_sonic/custom_reference/joint_map_mujoco_to_isaaclab_29dof.json
```

JSON 格式应该是 29 个整数的列表，比如 `[6, 7, 8, ..., 28]`。

### 步骤 4: 转 SONIC Reference 格式

```bash
python3 pkl_to_sonic_reference.py \
    --pkl ./outputs/shuju_g1.pkl \
    --joint-map ./joint_map_mujoco_to_isaaclab_29dof.json \
    --motion-name ref_shuju_20260425_v001 \
    --output-dir ./sonic_refs/ \
    --zero-root-xy
```

`--zero-root-xy` 把 root 起始位置平移到原点 xy=(0,0)，避免 sim2sim 启动时跳变（之前讨论过的坑）。

输出会在 `./sonic_refs/ref_shuju_20260425_v001/` 里，含 6 个文件，结构和你队友的输出一致。

### 步骤 5: 部署到 SONIC 跑 sim2sim

```bash
cp -r ./sonic_refs/ref_shuju_20260425_v001 \
       ~/GR00T-WholeBodyControl/gear_sonic_deploy/reference/custom/

cd ~/GR00T-WholeBodyControl/gear_sonic_deploy
bash deploy.sh --input-type keyboard --motion-data reference/custom/ sim
```

按 `]` → `N`（直到选中你的 motion）→ `T` 播放。

## 故障排查

| 现象 | 排查 |
|------|------|
| GMR 报 "joint X not found" | 检查 `shuju_lafan1_format.bvh` 命名是否正确（应有 Hips, LeftUpLeg 等 LAFAN1 名字） |
| GMR 输出动作明显抽动 / 速度不对 | 确认加了 `--motion_fps 50` |
| pkl_to_sonic 报 "expected 29 DOF" | 检查 GMR 用的 `--robot unitree_g1`（29 DOF 版） |
| pkl_to_sonic 报 joint_map 长度不对 | 找队友确认 JSON 是 29 个整数 |
| SONIC 启动机器人飞起 | 加 `--zero-root-xy` 重新生成（已默认推荐） |
| SONIC 跑几秒就摔 | 查 BVH 原始动作有没有 G1 做不到的姿势（如劈叉、后空翻） |

## 包外工具

- **GMR 安装**:
  ```bash
  git clone https://github.com/YanjieZe/GMR
  cd GMR && conda create -n gmr python=3.10 -y && conda activate gmr && pip install -e .
  # 装完 SMPL-X 后改 ext='npz' -> 'pkl'：
  sed -i "s/ext='npz'/ext='pkl'/g" $(python -c "import smplx, os; print(os.path.join(os.path.dirname(smplx.__file__), 'body_models.py'))")
  ```

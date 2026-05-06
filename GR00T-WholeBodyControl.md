# GR00T-WholeBodyControl 完整资料整理

> 来源: https://nvlabs.github.io/GR00T-WholeBodyControl/
> 整理日期: 2026-04-25

---

## 一、项目概览

**项目名称:** GR00T-WholeBodyControl Documentation
**作者团队:** NVIDIA GEAR Team
**版权:** © Copyright 2026, NVIDIA
**GitHub:** https://github.com/NVlabs/GR00T-WholeBodyControl

GR00T-WholeBodyControl 是 NVIDIA 推出的统一人形机器人控制器平台，作为基础架构支撑：
- **Decoupled WBC 模型** —— 用于 NVIDIA Isaac-GR00T、GR00T N1.5、N1.6
- **GEAR-SONIC 系列控制器** —— 来自 GEAR 团队的最新 SOTA 成果

---

## 二、GEAR-SONIC（核心重点）

### 2.1 项目定位
SONIC 是一个人形机器人行为基础模型（humanoid behavior foundation model），通过大规模人类动作数据学习获得机器人核心运动技能。

### 2.2 论文信息
**论文标题:** SONIC: Supersizing Motion Tracking for Natural Humanoid Whole-Body Control

**arXiv:** 2511.07820
**项目主页:** https://nvlabs.github.io/GEAR-SONIC/
**在线 Demo:** https://nvlabs.github.io/GEAR-SONIC/demo.html （集成 Kimodo 文本生成动作）

**作者列表:**
- 共同一作: Zhengyi Luo, Ye Yuan, Tingwu Wang
- 主要贡献者: Chenran Li, Fernando Castañeda, Sirui Chen 及 NVIDIA Labs 研究人员

**BibTeX:**
```bibtex
@article{luo2025sonic,
    title={SONIC: Supersizing Motion Tracking for Natural Humanoid Whole-Body Control},
    author={Luo, Zhengyi and Yuan, Ye and Wang, Tingwu and Li, Chenran and 
    Castañeda, Fernando and others},
    journal={arXiv preprint arXiv:2511.07820},
    year={2025}
}
```

### 2.3 核心理念
研究证明：通过扩展模型容量、训练数据和算力规模，可以训练出能完成复杂全身运动的通用人形控制器。研究将「动作追踪 motion tracking」定位为可扩展的基础任务，依靠大规模动捕数据，而非手工设计奖励函数。

### 2.4 技术规模
| 维度 | 规模 |
|------|------|
| 模型参数量 | 从 1.2M 扩展到 42M |
| 训练数据 | 700+ 小时动捕数据（1 亿+ 帧） |
| 算力消耗 | 21,000 GPU 小时 |

### 2.5 关键能力

**控制方式（Control Modalities）:**
- VR 遥操作（基于关键点 / 全身追踪）
- 视频遥操作（带姿态估计）
- 手柄控制 + 交互式动力学规划
- 文本与音乐驱动的指令解析
- VLA（视觉-语言-动作）模型集成

**支持的运动类型:**
- 风格化行走（stylized locomotion）
- 蹲下（squatting）
- 跪姿（kneeling）
- 爬行（crawling）
- 拳击等竞技动作
- 抗外部扰动鲁棒性强

### 2.6 技术架构
GEAR-SONIC 采用通用控制策略（universal control policy），通过专用编码器将多种动作指令处理为共享潜在表示（shared latent representation），实现：
- 机器人动作、人类动作、混合控制之间无缝切换

### 2.7 应用演示
- **Loco-manipulation**: 手脚协调放置的复合操作
- **交互导航**: 不同运动特征切换
- **狭窄空间动作**
- **复杂全身操作任务**

### 2.8 关键发现
> "性能随计算量和数据多样性稳步提升，学习到的策略能泛化到未见过的动作。"

确立了「大规模动作追踪」作为人形机器人控制的实用基础。

---

## 三、训练数据：BONES-SEED 数据集

**性质:** 已开源
**规模:** 142K+ 人类动作（约 288 小时）
**包含内容:** G1 MuJoCo 轨迹
**HuggingFace:** https://huggingface.co/datasets/bones-studio/seed
**衍生版本:** SMPL Motion Data (Bones-SEED Filtered)

---

## 四、技术规格

| 项目 | 详情 |
|------|------|
| 仿真框架 | IsaacLab 2.3.0 |
| 源码协议 | Apache License 2.0 |
| 模型协议 | NVIDIA Open Model License（允许商用，需署名） |

---

## 五、版本时间线

| 日期 | 事件 |
|------|------|
| 2026-04-14 | 在线 Web Demo 发布 |
| 2026-04-10 | SONIC 训练代码 + checkpoint 发布到 HuggingFace |
| 2026-03-24 | C++ 推理栈更新，ZMQ 协议升级到 v4 |
| 2026-03-16 | BONES-SEED 数据集开源 |
| 2026-02-19 | GEAR-SONIC 发布（含 checkpoint + 文档） |
| 2025-11-12 | 初始版本发布（含 Decoupled WBC） |

---

## 六、文档结构

### 6.1 入门指南（Getting Started）
- 安装（部署 + 训练环境）
- 模型 checkpoint 下载
- 快速开始（Sim2Sim、IsaacLab Eval）
- PICO VR 头显遥操作配置

### 6.2 教程（Tutorials）
- 键盘 / 手柄控制接口
- ZMQ 流式动作追踪
- Interface Manager（一站式方案）
- PICO VR 全身遥操作
- VLA 模型数据采集

### 6.3 训练资源（Training）
- 安装与配置
- 训练指南与监控
- 训练数据规范
- 新机器人本体支持

### 6.4 最佳实践（Best Practices）
- 全身遥操作指南
- 12 项常见问题排查
- 服装与标定建议

### 6.5 参考文档（Reference）
- 配置说明
- 坐标系与旋转约定
- 训练 / 部署代码结构
- ONNX 模型规范
- JetPack 6 烧录指南
- Decoupled WBC 详细参考

---

## 七、核心技术组件

1. **动作参考系统:** 基于文件夹的结构化存储 + 验证机制
2. **运动学规划器:** 基于 ONNX 模型实时生成动作
3. **观测配置:** 支持 encoder、SMPL、VR 追踪、机器人状态等多种输入
4. **ZMQ 协议:** v4 版本，1280 字节包头（2026-03-24 起）
5. **VR 集成:** PICO 头显支持，含紧急停止流程

---

## 八、部署方式

| 方式 | 用途 |
|------|------|
| MuJoCo Sim2Sim | 仿真环境测试 |
| C++ 推理栈 | 真机生产部署 |
| 在线渲染 | 可视化能力 |

---

## 九、GitHub 仓库要点

### 9.1 项目特色
**GEAR-SONIC 控制器:**
- 基于 142K+ 动作（约 288 小时）训练的人形行为基础模型
- 统一策略支持行走、爬行、跳跃、操作、遥操作
- 实时运动学规划器，可调节运动风格

**VR 遥操作栈:**
- 基于 PICO VR 的实时全身动作迁移
- 支持行走、跑步、跪姿、物品交接、双手操作

**训练框架:**
- 完整 PPO 训练实现 + 数据处理流水线
- 支持基于 HuggingFace checkpoint 微调
- 兼容 Bones-SEED 开源动捕数据集

**部署:**
- C++ 推理栈（真机部署）
- ZMQ 通信协议
- 键盘 / 手柄控制接口

### 9.2 系统需求
- **训练:** Isaac Lab + 额外依赖
- **仿真:** MuJoCo 环境
- **VR 遥操作:** PICO VR 设备
- **Git LFS:** 用于二进制资产（mesh、ONNX 模型）

### 9.3 双重许可
- **源代码:** Apache License 2.0
- **模型权重:** NVIDIA Open Model License（允许商用，需署名）

---

## 十、Demo 交互说明

**展示内容:** G1 人形机器人全身动作追踪（Whole-Body Motion Tracking）

**功能:**
- 通过 Kimodo 生成动作序列（参考自 GitHub repo）
- 调整物理参数
- 轨道相机控制
- 推 / 拽机器人测试鲁棒性

**快捷键:**
| 按键 | 功能 |
|------|------|
| P | Physics ON/OFF |
| O | Policy ON/OFF |
| F | 相机跟随 ON/OFF |
| R | 重启 |

**技术:** MuJoCo WASM 物理仿真（浏览器内运行）

---

## 十一、相关链接汇总

| 资源 | 链接 |
|------|------|
| 项目文档主页 | https://nvlabs.github.io/GR00T-WholeBodyControl/ |
| GEAR-SONIC 论文页 | https://nvlabs.github.io/GEAR-SONIC/ |
| 在线 Demo | https://nvlabs.github.io/GEAR-SONIC/demo.html |
| GitHub 代码仓库 | https://github.com/NVlabs/GR00T-WholeBodyControl |
| arXiv 论文 | https://arxiv.org/abs/2511.07820 |
| BONES-SEED 数据集 | https://huggingface.co/datasets/bones-studio/seed |

---

## 十二、动作数据格式详解

SONIC 模型使用的动作数据分为**两个层面**：训练阶段（BONES-SEED 原始数据）和推理阶段（Motion Reference 运行时格式）。

### 12.1 训练数据格式（BONES-SEED）

每个动作以**三种格式**同时提供：

| 格式 | 文件类型 | 路径 | 说明 |
|------|---------|------|------|
| **SOMA Proportional** | `.bvh` | `soma_proportional/bvh/{date}/{motion_name}.bvh` | 保留演员个体身材比例的骨架动捕 |
| **SOMA Uniform** | `.bvh` | `soma_uniform/bvh/{date}/{motion_name}.bvh` | 统一标准骨架（用于批量训练） |
| **Unitree G1 MuJoCo** | `.csv` | `g1/csv/{date}/{motion_name}.csv` | 已重定向到 G1 机器人的关节角度轨迹 |

**附加文件:**
- `soma_shapes/soma_base_fit_mhr_params.npz` —— Uniform 共享 SMPL 形状参数
- `soma_shapes/soma_proportion_fit_mhr_params/{actor_id}.npz` —— Proportional per-actor 形状参数
- `soma_shapes/soma_base_rig/soma_base_skel_minimal.bvh / .usd` —— 骨架定义文件
- `metadata/seed_metadata_v003.parquet` —— 51 列元数据（动作标签、生物信息、自然语言描述等，142,220 行）
- `metadata/seed_metadata_v003.csv` —— CSV 等价版本
- `metadata/seed_metadata_v002_temporal_labels.jsonl` —— 时间分段标注

**关键参数:**
- 采样率: **120 fps**
- 总规模: **142,220 条动作 / 288 小时 / 114 GB**
- 镜像: 71,132 原始 + 71,088 镜像

**目录结构:**
```
bones-seed/
├── metadata/
│   ├── seed_metadata_v003.parquet
│   ├── seed_metadata_v003.csv
│   └── seed_metadata_v002_temporal_labels.jsonl
├── soma_uniform/bvh/{date}/{motion_name}.bvh
├── soma_proportional/bvh/{date}/{motion_name}.bvh
├── g1/csv/{date}/{motion_name}.csv
├── soma_shapes/
│   ├── soma_base_fit_mhr_params.npz
│   ├── soma_proportion_fit_mhr_params/{actor_id}.npz
│   └── soma_base_rig/
│       ├── soma_base_skel_minimal.bvh
│       └── soma_base_skel_minimal.usd
└── LICENSE.md
```

### 12.2 元数据 Schema（51 列）

**动作标识:**
- `move_name`, `filename`, `move_duration_frames`, `package`, `category`, `is_neutral`, `is_mirror`

**文件路径:**
- `move_soma_uniform_path`, `move_soma_uniform_shape_path`
- `move_soma_proportional_path`, `move_soma_proportional_shape_path`
- `move_g1_mujoco_path`

**采集会话:**
- `take_name`, `take_actor`, `take_org_name`, `take_date` (YYMMDD), `take_day_part`

**内容标注:**
- 4 条自然语言描述: `content_natural_desc_1` ~ `content_natural_desc_4`
- 技术描述: `content_technical_description`
- 短描述: `content_short_description`, `content_short_description_2`
- 风格: `content_uniform_style` (neutral, injured_leg, hurry, old, ...)
- 运动类型: `content_type_of_movement` (walking, jogging, gesture, dancing)
- 身体姿势: `content_body_position` (standing, sitting, crouching, crawling)
- 标志位: `content_horizontal_move`, `content_vertical_move`, `content_props`, `content_complex_action`, `content_repeated_action`

**演员生物特征（19 列）:**
- `actor_uid`, `actor_height_cm` (145–199), `actor_weight_kg` (38–145), `actor_age_yr` (17–71)
- `actor_gender` (F/M), `actor_height` (S/M/T)
- 解剖学测量: `actor_foot_cm`, `actor_collarbone_height_cm`, `actor_collarbone_span_cm`, `actor_elbow_span_cm`, `actor_wrist_span_cm`, `actor_shoulder_span_cm`, `actor_hips_height_cm`, `actor_hips_bones_span_cm`, `actor_knee_height_cm`, `actor_ankle_height_cm`
- `actor_profession` (actor, dancer, stuntman, general, professional)

### 12.3 时间分段标注（JSONL）

每个动作可以被切分为多个语义事件：

```json
{
  "filename": "inside_door_knob_left_side_open_R_002__A512",
  "num_events": 3,
  "events": [
    {
      "start_time": 0.0,
      "end_time": 1.88,
      "description": "A person rotates the door knob with their right hand."
    },
    {
      "start_time": 1.88,
      "end_time": 3.53,
      "description": "A person opens the door outward from the inside, holding the knob and then lowers their hand."
    },
    {
      "start_time": 3.53,
      "end_time": 4.83,
      "description": "A person is standing idle and slightly moving their right hand."
    }
  ]
}
```

### 12.4 运行时 Motion Reference 格式（C++ 推理用）

按**文件夹结构**组织：每个动作一个子文件夹，C++ reader 扫描并校验帧数一致性。

| 文件 | 内容 | 维度 | 单位 |
|------|------|------|------|
| `joint_pos.csv` | 关节位置 | 29 列（IsaacLab 关节顺序） | 弧度 (rad) |
| `joint_vel.csv` | 关节速度 | 29 列 | rad/s |
| `body_pos.csv` | 刚体位置（世界坐标） | 每个 body 3 列 (x, y, z) | 米 (m) |
| `body_quat.csv` | 刚体四元数 | 每个 body 4 列 (w, x, y, z) | — |
| `body_lin_vel.csv` | 刚体线速度 | 每个 body 3 列 | m/s |
| `body_ang_vel.csv` | 刚体角速度 | 每个 body 3 列 | rad/s |
| `metadata.txt` | body 索引映射 | 例：`[0 4 10 18 5 11 19]` | — |
| `smpl_joint.csv`（可选） | SMPL 关节 | 24 关节 × 3 | — |
| `smpl_pose.csv`（可选） | SMPL 姿态 | 21 pose × 3 | — |
| `info.txt`（可选） | 文档说明 | — | — |

**关键参数:**
- 采样率: **50 Hz**
- 表头: 必需（解析时跳过第一行）
- Root/pelvis: 始终位于 column group 0
- 坐标系: 世界坐标系（World Frame）

**校验规则:**
- 同一动作文件夹内所有 CSV 帧数必须一致
- 关节位置/速度文件的列数必须匹配
- 至少包含一个有效数据源（joint / body / SMPL）
- `metadata.txt` 必须可正确解析以对齐 body 索引

**最小可运行集:**
`joint_pos.csv + joint_vel.csv + body_pos.csv + body_quat.csv + metadata.txt`（仅追踪 root 时 metadata 写 `[0]`）

### 12.5 数据动作类别（20 类细分）

| 类别 | 数量 |
|------|------|
| Basic Locomotion Neutral | 33,430 |
| Baseline | 22,878 |
| Gestures | 17,590 |
| Object Manipulation | 11,620 |
| Dancing | 11,006 |
| Object Interaction | 10,817 |
| Basic Locomotion Styles | 10,746 |
| Advanced Locomotion | 6,036 |
| Sports | 3,973 |
| Communication | 3,723 |
| Unusual Locomotion | 3,242 |
| Other | 2,081 |
| Consuming | 1,388 |
| Household | 1,318 |
| Stunts | 858 |
| Environments | 614 |
| Complex Actions | 540 |
| Looking and Pointing | 180 |
| Magic | 160 |
| Martial Arts | 20 |

### 12.6 转换流水线

```
BVH (SOMA Uniform/Proportional) ──┐
                                   ├──→ retarget ──→ G1 CSV (关节角)
SMPL shape (.npz) ─────────────────┘                       │
                                                            ├──→ motion_lib (训练用 PPO)
                                                            └──→ Motion Reference 文件夹 (C++ 部署用)
```

**核心转换脚本:** `convert_soma_csv_to_motion_lib.py`（仓库内）

### 12.7 数据加载示例

**加载元数据:**
```python
import pandas as pd
df = pd.read_parquet(
    "hf://datasets/bones-studio/seed/metadata/seed_metadata_v003.parquet"
)
print(f"Total motions: {len(df)}")
print(f"Columns: {df.columns.tolist()}")
```

**加载时间分段标注:**
```python
import json
temporal_labels = {}
with open("metadata/seed_metadata_v002_temporal_labels.jsonl") as f:
    for line in f:
        entry = json.loads(line)
        temporal_labels[entry["filename"]] = entry["events"]
```

**下载完整数据集:**
```bash
# 方式 1: Git LFS
git lfs install
git clone https://huggingface.co/datasets/bones-studio/seed

# 方式 2: HuggingFace CLI
huggingface-cli download bones-studio/seed --repo-type dataset --local-dir ./bones-seed

# 方式 3: Python
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id="bones-studio/seed",
    repo_type="dataset",
    local_dir="./bones-seed"
)
```

**解压压缩包:**
```bash
tar -xzf soma_uniform.tar.gz
tar -xzf soma_proportional.tar.gz
tar -xzf g1.tar.gz
```

---

**整理完成日期:** 2026-04-25
**最后更新:** 2026-04-25（追加第十二章 动作数据格式详解）

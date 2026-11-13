## 已验证的运行入口

以下命令在项目根目录执行。登录节点只做查看、数据核对、下载与校验。训练、渲染与模型推理用 GPU 队列。

```bash
# Read-only source and Python env from the existing baseline.
phase1=/hpc/home/aiaa3201_001/aiaa3201_phase1
phase2=/hpc/home/aiaa3201_001/aiaa3201_phase2
mkdir -p runs/deps/geometry-extra
PIP_CACHE_DIR="$PWD/runs/deps/pip" "$phase1/envs/geometry_mm/bin/python" -m pip install \
  --target "$PWD/runs/deps/geometry-extra" --no-deps lpips==0.1.4 scipy==1.15.3
envs/i3dgs/bin/python scripts/prepare_lpips_vgg.py \
  "$phase2/cache/torch/hub/checkpoints/vgg16-397923af.pth" runs/deps/vgg16_features.pt
cp -a "$phase1/3dgs_trial/gaussian-splatting" src/gaussian-splatting
```

`part1_re10k_split.py` 用课程数据的原固定保留名单，两个室外场景用 `part1_outdoor_job.sh` 从已有课程压缩包生成切分。目录名必须新建。以下提交命令中的路径可替换为其他已冻结的场景。

```bash
split="$PWD/runs/part1_re10k64_v2"
colmap="$PWD/runs/part1_re10k64_colmap_repro"
jsub -q normal -n 4 -W 30 -cwd "$PWD" -o "$PWD/logs/sfm_%J.out" -e "$PWD/logs/sfm_%J.err" \
  bash "$PWD/scripts/part1_colmap_job.sh" "$split" "$colmap"
# COLMAP 完成后提交。该命令执行固定 2000 步和保留集评估。
jsub -q gpu -n 4 -gpgpu 1 -W 25 -cwd "$PWD" -o "$PWD/logs/gs_%J.out" -e "$PWD/logs/gs_%J.err" \
  bash "$PWD/scripts/part1_3dgs_job.sh" "$colmap" "$split" "$PWD/runs/part1_re10k64_colmap_repro_3dgs"
```

VGGT 与 VGGT-Ω 放各自官方源代码于 `src/vggt`、`src/vggt-omega`。使用 pipeline.md 记录的提交和权重，权重本地验证后才提交推理及训练。

```bash
bash scripts/verify_public_vggt.sh "$PWD/runs/deps/vggt-1b.pt"
jsub -q gpu -n 4 -gpgpu 1 -W 45 -cwd "$PWD" -o "$PWD/logs/vggt_%J.out" -e "$PWD/logs/vggt_%J.err" \
  bash "$PWD/scripts/part1_feedforward_job.sh" vggt "$PWD/runs/deps/vggt-1b.pt" \
  "$split" "$PWD/runs/part1_re10k64_vggt_repro" "$PWD/runs/part1_re10k64_vggt_repro_3dgs" 420
```

有官方复现权重后，把命令中的方法改为 `vggt-omega`，权重改为官方 `vggt_omega_1b_416_reproduce.pt`，推理最长边改为 416，并使用两个新的输出目录。训练预算和测试集由共同脚本固定。当前推理转换通过独立格式预检，模型整条链路仍以实际作业结果为准。场景内各方法以相同数据划分和步数比较，训练损失会保留为曲线，不代替固定保留图指标。

### VGGT-Ω 416 复现权重

`bash scripts/download_omega416.sh` 从 ModelScope 公开镜像的固定文件版本续传并核对字节数和 SHA256。来源与许可见 `provenance/omega416_modelscope.json`。镜像的发布者身份及与 Hugging Face 受限文件的逐字节一致性未独立确认。运行时采用上游固定提交和官方 `balanced` 416 预处理，以 `weights_only=True` 严格加载 state dict。以实际尺寸为准，方形图为 416×416，Waymo 为 512×336。

```bash
jsub -q gpu -n 4 -gpgpu 1 -W 25 -cwd "$PWD" -o "$PWD/logs/omega416_%J.out" -e "$PWD/logs/omega416_%J.err" \
  bash "$PWD/scripts/run_omega416.sh" Re10k-1 v1
```

首组完整验证后可用同一命令分别运行 Waymo-405841 和 Dl3dv-2。每次使用新 tag。三组完成后，`bash scripts/report_omega416.sh <新结果目录> <室内tag> <Waymotag> <Dl3dvtag>` 生成四方法总表、逐图差值和曲线。保留视角仅用于评价，训练、随机种子及预算沿用既有对照。

# Part 3 补充实验复现

这里收录第二轮报告补充实验使用的入口、复核脚本与冻结视角清单。原始训练与保留视角记录见 [Part 3 结果](../../output/paper-review/evidence/peer)。现有 [几何核心脚本](../../output/paper-review/evidence/truck/protocol/scripts) 与集群几何作业使用同一版本，SHA-256 见 [Truck 协议清单](../../output/paper-review/evidence/truck/protocol/sources.sha256)。

| 目录 | 原 HPC 工作目录（相对账号主目录） | 用途 |
| --- | --- | --- |
| `supervision/` | `aiaa3201_phase3_explore_20261117/scripts` | 真实图重放、GeoQuery 加权回灌和仅外观监督的两轮对照，以及评估补跑与汇总。 |
| `geometry/` | `aiaa3201_phase3_geometry_20261117/scripts` | Plain、Depth、Seeded、Generated 的受控训练与评估入口，使用仓库现有的几何核心。 |
| `recheck/` | `aiaa3201_phase3_geometry_recheck_20261118/scripts` | Dl3dv-2 的四组配对种子复核。保留原 39 张测试图，同时评价冻结的 24 张同场景开发图。 |
| `video-preview/` | `aiaa3201_phase3_video_preview_20261129` | 从第二轮检查点重渲染参考相机轨迹，或从已有评分图和实拍导出早期预览。 |

## 运行条件

- 这些入口保留实验时的路径与运行配置。复现时使用原 HPC 环境和相应的新运行目录，或在独立副本中调整 `project`、`orig`、`root` 等路径。训练和 CUDA 渲染通过 `jsub` 在 GPU 节点执行。
- `geometry/` 使用上面链接的几何核心脚本。监督对照将同一版本的 `anchor_reference.py` 作为 `part3_anchor.py` 使用，并复用 `eval_audited.py`。两套实验依赖现有 Part 2 划分、Part 3 稀疏起点、i3dgs 运行环境及 GeoQuery/LPIPS 资产。正式入口读取各原实验的 `sources.sha256` 和 pilot 通过记录。
- `recheck/` 的 `stage_and_submit.sh` 会记录输入哈希并提交作业。它依赖原 2,000 步稀疏基线、冻结的几何深度先验，以及两轮已完成的 2001/2002 检查点。旧测试与新开发图的选择规则见 [复核计划](recheck/PLAN.md)，结果见 [配对汇总](../../output/paper-review/evidence/peer/recheck/aggregate.csv)。冻结视角清单只记录图名及哈希。
- `video-preview/launch.sh` 使用 CUDA、已有模型和完整参考相机序列。渲染前会在首、中、末三个评分视角复验与原渲染的像素一致性。`scored_only.py` 和 `observed_only.py` 用现有图像在 CPU 上导出预览，FFmpeg 路径由生成脚本中的环境配置决定。论文仓库原有的四栏测试图视频由 [独立制作脚本](../../output/paper-review/demo/build_full_demo.py) 生成。

如需独立重建冻结清单，运行 `python scripts/part3-peer/recheck/audit_archive.py <Project4.zip> <原结果目录> <新输出JSON>`。原结果目录包含 `depth2_heldout.json` 和 `prior.json`。

# AIAA3201 Project 4 — Xingjian

李行健的第四题个人探索工作区。与队友原工程分开保存代码、实验与进度；当前与第二题并行探索，尚未确定最终选题。

- [要求与进度](docs/requirements-progress.md)
- [短执行计划](pipeline.md)
- [服务器协作与复现](docs/server-workflow.md)
- `baseline/teammate/`：2026-11-13取得的队友试跑辅助代码，按原样留档，来源见provenance。
- `scripts/`：个人实验入口。运行中使用自己的源码副本和输出目录。
- `provenance/`：上游版本、已有补丁和基线数字。

Git保存代码、文字记录和审核报告。数据、权重、编译环境、三维模型、原始输出与凭据不进仓库。当前仓库为私人开发仓库；课程最终要求公开代码，定稿时另行整理发布。

服务器个人目录：`/hpc/home/aiaa3201_001/xingjian/project4`。
队友原工程：`/hpc/home/aiaa3201_001/aiaa3201_phase2`，个人运行不覆盖它。

- [受控对照的运行入口](docs/part1-runtime.md)涵盖标准 3DGS；DA3-BASE 可将 `part1_feedforward_job.sh` 的模型参数设为 `da3-base`，权重参数指向本地官方模型目录，最长边 420。
- Part 2 新全量／稀疏实验使用独立的 `scripts/part2_job.sh`。先用 `part2_re10k_split.py` 或 `part1_outdoor_job.sh --part2` 构建各场景的冻结清单，再用 `jsub` 提交 `part2_job.sh <split> <full|sparse> <new-run>`。逐图和几何输出由 `part2_report.py` 汇总。旧 6→13 关键帧实验作为单独探索保留。
# 中文审核报告

[四分钟英文配音视频](output/video/project4-XingjianLIXiangnanGAO.mp4) · [英文讲稿](output/video/narration-English.txt) · [视频制作与验收说明](output/video/README.md)。1080p、英文合成旁白与嵌入字幕，本地已制作，待本人审核，未提交Canvas。

[实验与展示主线报告（PDF）](output/pdf/题四实验与展示主线报告.pdf) · [可编辑正文](docs/阶段报告.md)。2026-11-13已完成COLMAP/VGGT/VGGT-Ω三种原题方法与DA3-BASE拓展，三场景十二组；i3dgs完整／稀疏六组已完成。Ω416权重下载与校验通过。报告用于审核与准备四分钟视频；尚未提交Canvas。


# Part 3 同步轨迹渲染演示

- [合成视频](merged.mp4)包含三组左右同步对照，1920×1080、24 fps、28.63 秒。
- [英文视频报告](video-report.pdf)记录渲染流程、试过的修复方法、对照设置、指标和三组截图。
- [中文制作说明](production-notes-zh.docx)保留预览与剪辑过程，原文件所称 `videos/` 对应这里的 [`clips/`](clips/)。
- [队友的四场景精选版](../demo/novel-views-selected.mp4)按留出视角展示实拍、稀疏起点、仅真实图续训和加权 GeoQuery，并标注逐视角 LPIPS。[完整版](../demo/novel-views.mp4)包含 131 个留出视角。

## 三组镜头

| 起点 | 场景 | 左侧 | 右侧 | 用途 |
| --- | --- | --- | --- | --- |
| 0.00 s | Re10k-1 | [01 真实图重放](clips/01_Re10k-1_Seeded.mp4) | [02 GeoQuery 修复图](clips/02_Re10k-1_Generated.mp4) | 两个模型都启用深度约束和几何增点，主要真实图监督及训练预算匹配，对比辅助监督来源。 |
| 6.83 s | Dl3dv-2 | [03 原 11 视角重建](clips/03_Dl3dv-2_Original.mp4) | [04 地面纹理修复](clips/04_Dl3dv-2_Pavement.mp4) | 两边使用同一平滑轨迹。右侧使用 44 张额外实拍和参考位姿做地面重投影，属于额外观测下的展示。 |
| 19.58 s | Waymo-405841 | [05 原始观测视频](clips/05_Waymo-405841_Observed.mp4) | [06 生成分支渲染](clips/06_Waymo-405841_Generated.mp4) | 对齐同一参考相机，保留末端一秒停留，展示未能恢复的道路场景。 |

室内镜头比较的是增点实验中的 `Seeded / Generated`。队友四场景版的两列等预算结果来自较早的 `Real only / Weighted GeoQuery` 对照。HPC 预览与复核入口见 [Part 3 补充实验复现](../../../scripts/part3-peer/README.md)。

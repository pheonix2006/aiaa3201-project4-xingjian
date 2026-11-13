# 四分钟进度视频

主文件：`project4-XingjianLIXiangnanGAO.mp4`

- 240.000秒，1920×1080，30帧/秒，H.264视频＋AAC立体声音频。
- 英文合成旁白：Microsoft Edge TTS，`en-US-AriaNeural`。使用通用声音，无声音克隆。
- 英文字幕已嵌入画面；另附`project4-English.srt`和`narration-English.txt`。
- 九段内容：研究问题、方法流程、实验协议、室内Ω结果、跨场景结果、资源成本、完整／稀疏比较、失败分析、下一步。
- 画面来自已经验证的实验产物与自制图表；第一部分首／中／末测试视角按固定顺序展示。概念图仅用于解释方法。
- 第三部分清楚标为下一步，未把生成—重建循环说成已完成。

## 与教师要求的对应

来源：AIAA3201课程3832，视频作业30721；`project_AIAA3201_reminder.pdf`第4–5页，公告36046。

- 四分钟视频：240.000秒。
- 基本方法：20–48秒解释相机、几何和三维高斯及初始化方法。
- 实验：48–219秒介绍三个场景、十二组初始化对照、六组完整／稀疏对照、图像与资源结果。
- 下一步：219–240秒介绍至少两轮生成—重建及固定测试评价。
- 命名：按`project[number]-[student1][student2].mp4`组织，两位组员姓名为Xingjian LI和Xiangnan GAO。
- 这是本地完成、待本人审核的版本，尚未提交Canvas。公告截止11月17日12:00，按较早时间准备。

## 可编辑来源与复现

- 分镜与配音正文：`docs/video_storyboard.json`。
- 制作脚本：`scripts/build_progress_video.py`。
- 数字来源：`results/part1_four_methods_64_all/part1_table.csv`和`results/part2_full_sparse_clean_v1/part2_table.csv`。
- 声音片段、逐词时间、画面与编码中间产物：本机`tmp/video/`，不进入Git。
- 依赖：Python、Pillow、FFmpeg、edge-tts 7.3.1。TTS依赖位于本机`tmp/video-deps/`，不修改项目共享实验环境。

在个人项目根目录运行：

```powershell
python scripts/build_progress_video.py --voice
python scripts/build_progress_video.py --build
```

如果修改了某一段配音，先移走该段对应的`tmp/video/voice-XX.json`缓存，再运行`--voice`重新生成。`--build --remux`只适用于画面与声音剪辑不变、仅调整字幕时的重新封装。

## AI使用记录

用户制作请求原文：

> 然后这边你基于这个报告去做一个满足老师要求的一个视频吧 然后你自己找一个配音 剪辑一个视频 你理解一下

制作中使用的主要任务提示：

1. 依据已核验的阶段报告，将内容组织为四分钟英文课程展示，讲清方法、实验、下一步，使用真实实验图表。
2. 只读核对英文讲稿与实验表，检查事实错误、逻辑断层与低背景受众的理解负担。
3. 检查字幕时间、画面排版、视频时长、编码和音量；在独立转写中检查旁白内容。

Codex用于讲稿、程序化画面、剪辑、字幕和质量检查；影片结尾已标注AI协作与合成旁白。参考文献在结尾展示，完整说明见中文阶段报告。

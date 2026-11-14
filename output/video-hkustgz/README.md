# 港科大（广州）浅色版进度视频

主文件：`project4-XingjianLIXiangnanGAO.mp4`。本地审核版本，尚未提交Canvas。

## 本次调整

- 采用公开分享的HKUST(GZ)白底演示模板，保留校徽、校园封面和蓝金横线。模板来源及图表来源见 `assets/video-hkustgz/README.md`。
- 配音更换为Qwen3-TTS 0.6B CustomVoice的Aiden英文预设声线。本机RTX4070 Laptop生成；逐段使用独立语音识别核对数字与内容。
- 按真实语音长度分配场景时长，剩余时间用于停顿和观察结果图；字幕以识别时间对齐原讲稿，统一专业名称。
- 第一部分三种指定初始化加DA3拓展、第二部分完整／稀疏对比和第三部分下一步计划保持与报告一致。

## 文件

- MP4：四分钟、1080p、30帧/秒、H.264/AAC。
- `project4-English.srt`：可独立使用的英文字幕。
- `narration-English.txt`：最终英文讲稿。
- `画面预览.jpg`：九页预览。
- `配音试听-Aiden.wav`：首段试听。
- `video_qa.json`、`subtitle_qa.json`：媒体与字幕检查记录。

## 复现

在个人项目根目录运行：

```powershell
python scripts/render_hkust_video.py
python -S scripts/qwen_video_voice.py --all
python scripts/check_qwen_narration.py
python scripts/assemble_hkust_video.py
```

Qwen依赖与模型保存在本机忽略的tmp目录；生成脚本不修改服务器实验环境。最终采用单个PCM主音轨编码AAC。此前深色版保留在 `output/video/`。

教师要求来源：课程3832、作业30721、公告36046及project_AIAA3201_reminder.pdf第4–5页。内容包括基本方法、实验与下一步，按11月17日12:00较早截止准备。第三部分尚未实施。

## AI辅助记录

用户要求：参考HKUSTGZ模板替换深色视觉，并调查近期GitHub配音方案。Codex协助模板排版、图表生成、旁白合成、字幕对齐与视频组装。语音模型为https://github.com/QwenLM/Qwen3-TTS ，使用预设声线；配音调研见 `docs/配音方案调研.md`。实验数据来自已核验CSV，原始结果未因视频制作改变。

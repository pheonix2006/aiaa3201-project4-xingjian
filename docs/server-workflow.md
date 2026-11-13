# 服务器协作

SSH别名hpc001-mr-codex使用独立CODEX_HOME=/hpc/home/aiaa3201_001/.codex-mr。相同Linux账号下目录隔离不等于权限隔离。

个人代码：/hpc/home/aiaa3201_001/xingjian/project4。队友代码留在aiaa3201_phase2。
数据、权重和环境可通过链接复用；源码使用独立副本，结果落个人runs/。不改队友baseline、不覆盖其结果。

编辑/查看代码与日志使用登录节点；训练、渲染和GPU评价经jsub申请。PEND表示等待，RUN表示已获得资源开始计算，DONE表示完成，EXIT需检查日志。提交任务后SSH断开，已提交的批处理作业通常继续由调度系统管理。

首个个人评价作业28355在旧独立目录codex_project4_exploration_20261113，属于本次探索结果，后续在本目录记录索引。
运行基线评价：bash scripts/evaluate_existing.sh /绝对路径/原模型目录 /绝对路径/project4/runs/新目录
在 GPU 作业内执行；需要本地 `runs/deps/vgg16_features.pt`，由经 SHA256 校验的 torchvision VGG16 提取 LPIPS 的特征层。脚本复制模型到个人输出目录后评价。

GitHub推送在本机进行；服务器不保存GitHub令牌。通过git bundle同步仓库，避免课程账号持有私人仓库凭据。

## 2026-11-13连接验证

远端Codex 0.167.2已安装于独立.local/mr-codex/bin，登录状态为ChatGPT。SSH App Server initialize握手成功，返回codexHome=/hpc/home/aiaa3201_001/.codex-mr。认证文件留远端专用目录，权限600，不进仓库。

本机Codex App配置已添加hpc001-mr-codex与个人目录，保留原配置备份；当前运行实例尚未重新加载，侧栏注册尚未验证。可在合适时机重新打开App后检查，不自动中断其他会话。

私人仓库：https://github.com/pheonix2006/aiaa3201-project4-xingjian 。服务器源码为独立副本；data/models/envs/cache为共享链接。

11/13 个人 SSH 代理使用服务器 127.0.0.1:17898 转发至本机 127.0.0.1:7897。本机恢复脚本位于 C:/Users/MR/.ssh/Start-HpcCodexProxy.ps1。代理中断后先保留断点文件，再从新端口续传。

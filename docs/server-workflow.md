# 服务器协作

SSH别名hpc001-mr-codex使用独立CODEX_HOME=/hpc/home/aiaa3201_001/.codex-mr。相同Linux账号下目录隔离不等于权限隔离。

个人代码：/hpc/home/aiaa3201_001/xingjian/project4。队友代码留在aiaa3201_phase2。
数据、权重和环境可通过链接复用；源码使用独立副本，结果落个人runs/。不改队友baseline、不覆盖其结果。

编辑/查看代码与日志使用登录节点；训练、渲染和GPU评价经jsub申请。PEND表示等待，RUN表示已获得资源开始计算，DONE表示完成，EXIT需检查日志。提交任务后SSH断开，已提交的批处理作业通常继续由调度系统管理。

首个个人评价作业28355在旧独立目录codex_project4_exploration_20261113，属于本次探索结果，后续在本目录记录索引。
运行基线评价：bash scripts/evaluate_existing.sh /绝对路径/原模型目录
应在GPU作业内执行；脚本复制模型到个人输出目录后评价，不写回原模型。

GitHub推送在本机进行；服务器不保存GitHub令牌。通过git bundle同步仓库，避免课程账号持有私人仓库凭据。

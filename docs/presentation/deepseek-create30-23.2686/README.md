# DeepSeek 23.2686 分：Create 30 本地实验

30 题 reward 的算术平均为 23.2685787/100；30 题均有数值评分，14 题为零。25 题来自原批次，5 题原试次发生网络故障后按预定策略补跑；网络故障本身不代表模型不合格。补跑采用更长网络重试策略，本结果不是官方认证排名。

`scores.csv` 为逐题评分、用量和文件索引；`models/<题号>/answer.FCStd` 是该计分试次的模型，`answer.py` 是脚本。共 28 个模型、30 个脚本；freecad-37e718eb2a 和 freecad-72ede22ab3 对应计分试次未找到模型。`original-summary.md` 为原汇总；`sha256.json` 记录整理时文件哈希，不包含本 README。

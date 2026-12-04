# GeoTree E06.2｜CAD Bench V3 Create-30

> 本页保留 2026-11-30 原始运行快照。本文分数、时间、Token、工件和重放统计均属于原始批次。后续 GPT-6.2 Sol/high 重跑快照为 [56.416339/100](https://github.com/Gypsophilazd/GeoTree/blob/6fce089290703db513875552db0d7bd617d85ac2/docs/presentation/geotree_create30_scores.csv)，用于 [E06.4 同模型对照](E06_4_Native_Codex_Baseline.md)。2026-12-05 的 [58.674551/100 更新汇总](presentation/geotree_create30_summary.md) 纳入协作者复跑后逐题取较高值，不是新的单次 30 题成绩。

**COMPLETE 30/30**（快照时间 2026-11-30T21:28:47+08:00，UTC+8）。完整 Create-30 均分：**44.885018442012694**；与官方 Create 分差：**{'Claude Fable 5.1': -10.594981557987303, 'GPT-6 Astra': -7.374981557987304, 'Claude Opus 5.5': -5.984981557987304}**。未结束或未运行不填为 0，不将旧 E06 的 0.814775 合并，也不把样本均分与官方完整 30 题并列排名。

## 试次与资源

- 任务清单：锁定官方 Harbor 数据集 `gnucleus-ai/cad-bench@sha256:8a786725d3648a76282fc5868df06da3d5e00d603f283573a53430803465d78a`。从 100 个任务的公开 `task.toml` 按 `metadata.gnucleus_source_date = v3-bench-create` 取全部 30 个结果并按 task ID 排序。原清单、任务 digest、公开 instruction SHA、Dockerfile SHA 和镜像基底记录于 `work/e06-create30/manifest.json`；已实际启动的原生镜像 ID 逐题记录。
- Agent 基础 commit：`5e7494aec570652196977dd7655d406cb303af94`。仅运行 Passive Evidence-Gated Enhanced / GPT-6.2 Sol / high，通过 Windows 已登录的 ChatGPT Codex CLI 0.171.0-alpha.13.2。冻结 `work/e06-create30/freeze.sha256`；零模型 Mock 校验了模型动作格式、Windows→SSH mailbox、真实 Harbor ABI、FreeCAD 构建及独立 synthetic verifier。合成检查不是正式成绩。
- Harbor 0.23.0、FreeCAD 1.1.0、官方独立 verifier（validator 0.6.0/v2），CPU2 / RAM4GiB / GPU0，agent no-network，串行，一题一次、retry=0。最多 4 次决策 / 2 次 CAD，600s/60s 单次，总 wall 2600s，200,000 Token 软上限。官方规则为 9000s 及最高支持 effort，本批次不是认证榜单提交。
- 初始 Windows 轮询超时前未启动模型，沿用同一首题 Harbor 试次恢复；没有重采样。队列修复兼容了官方唯一一个 11 位任务 ID，另加只用于重放的原生镜像标签留存。其变更 SHA 见 `work/e06-create30/transport-recovery.sha256`。首件使用已验证的 FreeCAD 1.1 兼容镜像重放（原生镜像被 Harbor 清理）；BRep 指纹相同、差体积 [0,0]。重放环境在结果表单列。
- 第 18 题在实际模型请求后收到订阅额度限制，保留失败和原始 reward=null，汇总计 0。服务提示的恢复时间到达后，从第 19 题继续，未重做第 18 题。第 7 题曾有一次 Harbor 注册表下载断开，Windows 无模型请求标记且服务器没有 mailbox；归档后按同一协议恢复，只消耗一次正式模型试次。
- 原始日志、真实模型 usage、产物、Verifier result、trace、逐试次 SHA 保留于私有 `work/e06-create30/` 下。未上传 Harbor Job 或公开排行榜，未调用独立付费 API 或运行其他 Agent。

## 可审计结果
| 任务 | 状态 | 独立 reward | 汇总 reward | Token | wall (s) | 重放 |
|---|---|---:|---:|---:|---:|---|
| freecad-03561c2ec4 | SCORED | 0.9999952918517208 | 0.9999952918517208 | 83150 | 428.441614 | PASS |
| freecad-06a5c206229 | SCORED | 0.2395058086123706 | 0.2395058086123706 | 77454 | 259.115777 | PASS |
| freecad-0a7d0da980 | SCORED | 0.8147754903509913 | 0.8147754903509913 | 86644 | 539.039329 | PASS |
| freecad-0fe4ba14a9 | FAILED | — | 0 | 41196 | 228.615654 | PASS |
| freecad-171bcc8811 | FAILED | — | 0 | 37889 | 169.502978 | PASS |
| freecad-2002df3ce7 | SCORED | 0.5050618654606555 | 0.5050618654606555 | 83345 | 441.86485 | PASS |
| freecad-20ed84daa5 | SCORED | 0.8983921658671147 | 0.8983921658671147 | 81125 | 328.521846 | PASS |
| freecad-37e718eb2a | SCORED | 0.2079668890214404 | 0.2079668890214404 | 84691 | 361.288485 | PASS |
| freecad-4f5de1d9fc | SCORED | 0.014470067817798072 | 0.014470067817798072 | 76021 | 239.685801 | PASS |
| freecad-58d768db95 | SCORED | 0.8721769011567988 | 0.8721769011567988 | 83177 | 423.773278 | PASS |
| freecad-5eb4588cc2 | SCORED | 0.921832884097054 | 0.921832884097054 | 77285 | 255.862848 | PASS |
| freecad-624f125cf7 | SCORED | 0.9988081692032506 | 0.9988081692032506 | 74080 | 237.212026 | PASS |
| freecad-6529918c99 | SCORED | 0.9473684210526316 | 0.9473684210526316 | 114764 | 323.114046 | PASS |
| freecad-72ede22ab3 | SCORED | 0.09251865864066569 | 0.09251865864066569 | 77011 | 264.511783 | PASS |
| freecad-81ef58aebd | SCORED | 0.5174667495361192 | 0.5174667495361192 | 77778 | 280.740942 | PASS |
| freecad-86bef26ecb | SCORED | 0.9997193136162179 | 0.9997193136162179 | 79119 | 309.900148 | PASS |
| freecad-8a33b3d369 | SCORED | 0.8696996433779912 | 0.8696996433779912 | 77053 | 246.115997 | PASS |
| freecad-9c693cf020 | FAILED | — | 0 | 41766 | 275.513337 | PASS |
| freecad-a3e3d21a30 | SCORED | 0.25657024007260304 | 0.25657024007260304 | 74038 | 231.224233 | PASS |
| freecad-a9d339604f | SCORED | 0.08739863704375402 | 0.08739863704375402 | 82864 | 340.116915 | PASS |
| freecad-aee2c7e191 | SCORED | 0.16743498220104486 | 0.16743498220104486 | 88239 | 464.101823 | PASS |
| freecad-c85f6c45b8 | SCORED | 0.0 | 0.0 | 142882 | 759.369685 | NOT_RUN |
| freecad-d35fc31114 | SCORED | 0.0 | 0.0 | 74313 | 196.432117 | PASS |
| freecad-d3e6e6c29f | SCORED | 0.666666681224423 | 0.666666681224423 | 78684 | 255.676028 | PASS |
| freecad-e5f71d8ec5 | SCORED | 0.3954355247495121 | 0.3954355247495121 | 71388 | 146.660897 | PASS |
| freecad-e6ffa6880d | SCORED | 0.06392521914251496 | 0.06392521914251496 | 77711 | 253.244714 | PASS |
| freecad-e9862c9ab6 | SCORED | 0.9992761061238667 | 0.9992761061238667 | 69200 | 114.883626 | PASS |
| freecad-ed2e296d89 | SCORED | 0.5318207596390382 | 0.5318207596390382 | 86811 | 375.603026 | PASS |
| freecad-fa0a1abef3 | SCORED | 0.3972190627442312 | 0.3972190627442312 | 80477 | 282.98487 | PASS |
| freecad-fa435b60b2 | FAILED | — | 0 | 0 | 124.78761 | NOT_RUN |

状态分布：{'SCORED': 26, 'FAILED': 4}。已终态样本中零分 6、非零 24、满分 0；终态样本中位数 0.39632729374687165。可信有效 CAD 28（93.33%）；独立重放通过 28（93.33%）。失败原因：{'Windows relay SSH poll timeout': 2, 'ChatGPT subscription usage limit (post-request)': 1, 'zero reward from verifier': 2, 'Windows relay SCP action transfer timeout': 1}。已记录 Token 2280155（有遥测的试次 30），已记录 Harbor wall 9157.91 s。非终态任务在 CSV 单列为 PENDING/RUNNING，原始 reward 和统计用 reward 分离。仅在 30 个最终可审计结果齐备时发布完整均分及百分点差。

## 官方外部参照

2026-11-30 复核 [CAD Bench V3 Create 官方页面](https://cadbench.ai/leaderboard) 与 [运行协议](https://cadbench.ai/benchmark)：

| 官方系统 | Create / 100 | Effort |
|---|---:|---|
| Claude Fable 5.1 / Claude Code 2.1.270 | 55.48 | max |
| GPT-6 Astra / Codex 0.154.0 | 52.26 | max |
| Claude Opus 5.5 / Claude Code 2.1.280 | 50.87 | max |

相同类别，不同模型、Agent、effort 和时间预算；是外部系统参照，不是因果消融或官方认证排名。未将公开系统的逐题结果提供给 Agent。

## 交付

- [公开基线图](presentation/geotree_create30_comparison.svg) · [逐题图](presentation/geotree_create30_tasks.svg) · [效率图](presentation/geotree_create30_efficiency.svg)，同时提供对应高分辨率 PNG。只使用已有真实终态。
- [CSV](presentation/geotree_create30_scores.csv) · [JSON](presentation/geotree_create30_results.json) · [精简摘要](presentation/geotree_create30_summary.md)。
- [Studio 截图](presentation/geotree_create30_studio.jpg)（内部服务器的完成快照；公开版不包含截图中的 CAD 原件和追踪文件下载）。[真实工件预览](presentation/benchmark-artifact-previews.png)。公开版本地 Studio 从随仓库发布的汇总数据加载 Create-30，旧 E06 单独展示。

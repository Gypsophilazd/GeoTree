# GeoTree CAD Bench V3 · Text-to-CAD Create 30 · DeepSeek 复跑汇总

生成时间：2026-12-04T19:06:12+08:00
运行目录：`.geotree/deepseek-create30`
Agent：`studio.benchmark.e06_agent:RecoveryAgent`（模型提供方 DeepSeek `deepseek-flash`），每题独立 Docker 任务环境与独立评分环境（`verifier_environment_mode=separate`）。

## 总览

- 总题数：30
- 已评分：30
- 失败：0
- 未评分/未运行：0
- **DeepSeek 平均分（仅已评分题）：0.1765**（30 题；未评分题不计入）
- 参考：若把未评分题按 0 计，平均分为 0.1765
- 原 Codex 成绩平均分（30 题全部已评分）：0.5642
- 逐题对比：DeepSeek 优于 Codex **3** 题，低于 **24** 题，持平 **3** 题
- 平均分差：DeepSeek − Codex = **-0.3877**

## 运行说明

- 模型：DeepSeek `deepseek-flash`（thinking effort 默认 high）；`max_output_tokens=131072`，流式中断/网络错误最多重试 3 次。
- 执行：4 路并行，每题独立 trial 目录、独立 Docker 任务镜像与独立评分镜像；镜像层复用 Docker 构建缓存。
- 环境启动失败（Docker compose 瞬时错误）的题目在收尾阶段用同一密钥重跑，因此下表中所有题目最终都由独立评分器给出数值 reward。

## 逐题结果

| 题号 | DeepSeek 状态 | DeepSeek reward | 耗时(s) | Codex reward | 证据目录 | 备注 |
|---|---|---:|---:|---:|---|---|
| freecad-03561c2ec4 | SCORED | 0.0000 | 1190 | 1.0000 | .geotree/deepseek-create30/freecad-03561c2ec4/l-80a8fe10104686b2-l1 | face count differs by 64% (candidate=30, reference=83; threshold 50%) — candidate likely represents a structurally di... |
| freecad-06a5c206229 | SCORED | 0.0533 | 1376 | 0.2395 | .geotree/deepseek-create30/freecad-06a5c206229/l-88904b3ee27f254f-l1 | reference.FCStd vs answer.FCStd: overall=0.028 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-0a7d0da980 | SCORED | 0.0000 | 1468 | 0.8148 | .geotree/deepseek-create30/freecad-0a7d0da980/l-98bdb060341d2064-l1 | face count differs by 53% (candidate=126, reference=266; threshold 50%) — candidate likely represents a structurally ... |
| freecad-0fe4ba14a9 | SCORED | 0.0000 | 1388 | 1.0000 | .geotree/deepseek-create30/freecad-0fe4ba14a9/l-583005de351985bf-l1 | reference.FCStd vs answer.FCStd: overall=0.000 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-171bcc8811 | SCORED | 0.0000 | 1305 | 0.6674 | .geotree/deepseek-create30/freecad-171bcc8811/l-2ddd64a2b7f21d1c-l1 | PartDesign::Body 'Body' tip Shape has 5 solids — spec requires the Body to produce exactly one solid in candidate mod... |
| freecad-2002df3ce7 | SCORED | 0.0000 | 1305 | 0.5051 | .geotree/deepseek-create30/freecad-2002df3ce7/l-956c96269a2c3c55-l1 | face count differs by 83% (candidate=34, reference=203; threshold 50%) — candidate likely represents a structurally d... |
| freecad-20ed84daa5 | SCORED | 0.0000 | 1389 | 0.8984 | .geotree/deepseek-create30/freecad-20ed84daa5/l-21c28f26e74a1a58-l1 | vertex count differs by 63% (candidate=28, reference=76; threshold 50%) — gated geometry to 0.0 |
| freecad-37e718eb2a | SCORED | 0.0000 | 1029 | 0.2080 | .geotree/deepseek-create30/freecad-37e718eb2a/l-2b01e6c0f75a6402-l1 | face count differs by 78% (candidate=22, reference=100; threshold 50%) — candidate likely represents a structurally d... |
| freecad-4f5de1d9fc | SCORED | 0.0000 | 1210 | 0.0145 | .geotree/deepseek-create30/freecad-4f5de1d9fc/l-551d47abb4ca0c75-l1 | face count differs by 62% (candidate=9, reference=24; threshold 50%) — candidate likely represents a structurally dif... |
| freecad-58d768db95 | SCORED | 0.0000 | 1375 | 0.8722 | .geotree/deepseek-create30/freecad-58d768db95/l-385a8f851ff54bc1-l1 | face count differs by 52% (candidate=76, reference=160; threshold 50%) — candidate likely represents a structurally d... |
| freecad-5eb4588cc2 | SCORED | 0.6603 | 1370 | 0.9218 | .geotree/deepseek-create30/freecad-5eb4588cc2/l-39d87027792045be-l1 | reference.FCStd vs answer.FCStd: overall=0.521 [solid_count=1 (matched)] (surface_types=0.000, volume=0.074, surface_... |
| freecad-624f125cf7 | SCORED | 0.9988 | 1151 | 0.9988 | .geotree/deepseek-create30/freecad-624f125cf7/l-9ec80707322a43f3-l1 | reference.FCStd vs answer.FCStd: overall=0.998 [solid_count=1 (matched)] (surface_types=1.000, volume=1.000, surface_... |
| freecad-6529918c99 | SCORED | 0.9474 | 1269 | 0.9474 | .geotree/deepseek-create30/freecad-6529918c99/l-2dfb6bdfee493865-l1 | reference.FCStd vs answer.FCStd: overall=1.000 [solid_count=1 (matched)] (surface_types=1.000, volume=1.000, surface_... |
| freecad-72ede22ab3 | SCORED | 0.0000 | 1028 | 0.0925 | .geotree/deepseek-create30/freecad-72ede22ab3/l-a3b8c61516985c8a-l1 | face count differs by 57% (candidate=74, reference=32; threshold 50%) — candidate likely represents a structurally di... |
| freecad-81ef58aebd | SCORED | 0.0000 | 1580 | 0.5175 | .geotree/deepseek-create30/freecad-81ef58aebd/l-7bbc58a0c148826c-l1 | PartDesign::Body 'Body' tip Shape has 3 solids — spec requires the Body to produce exactly one solid in candidate mod... |
| freecad-86bef26ecb | SCORED | 0.0000 | 1357 | 0.9997 | .geotree/deepseek-create30/freecad-86bef26ecb/l-2bc5e254bf01c50e-l1 |  |
| freecad-8a33b3d369 | SCORED | 0.2490 | 1103 | 0.8697 | .geotree/deepseek-create30/freecad-8a33b3d369/l-4d570ca708b4f73b-l1 | reference.FCStd vs answer.FCStd: overall=0.181 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-9c693cf020 | SCORED | 0.3084 | 803 | 0.3084 | .geotree/deepseek-create30/freecad-9c693cf020/l-5737a821fe2310c0-l1 | reference.FCStd vs answer.FCStd: overall=0.191 [solid_count=1 (matched)] (surface_types=0.039, volume=0.000, surface_... |
| freecad-a3e3d21a30 | SCORED | 0.1188 | 1054 | 0.2566 | .geotree/deepseek-create30/freecad-a3e3d21a30/l-0a26ad7f0d46d63d-l1 | reference.FCStd vs answer.FCStd: overall=0.066 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-a9d339604f | SCORED | 0.0000 | 1290 | 0.0874 | .geotree/deepseek-create30/freecad-a9d339604f/l-272e170d375f75d7-l1 |  |
| freecad-aee2c7e191 | SCORED | 0.0000 | 1060 | 0.1674 | .geotree/deepseek-create30/freecad-aee2c7e191/l-54f03cdc26cac23e-l1 | reference.FCStd vs answer.FCStd: overall=0.024 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-c85f6c45b8 | SCORED | 0.0000 | 1059 | 0.5423 | .geotree/deepseek-create30/freecad-c85f6c45b8/l-95105b5ef8d4ce6d-l1 | vertex count differs by 55% (candidate=134, reference=301; threshold 50%) — gated geometry to 0.0 |
| freecad-d35fc31114 | SCORED | 0.2570 | 1336 | 0.0000 | .geotree/deepseek-create30/freecad-d35fc31114/l-88a0a6fa9ae6f3b1-l1 | reference.FCStd vs answer.FCStd: overall=0.153 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-d3e6e6c29f | SCORED | 0.0349 | 1376 | 0.6667 | .geotree/deepseek-create30/freecad-d3e6e6c29f/l-df16f0f265b5ee57-l1 | reference.FCStd vs answer.FCStd: overall=0.018 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-e5f71d8ec5 | SCORED | 0.0000 | 962 | 0.3954 | .geotree/deepseek-create30/freecad-e5f71d8ec5/l-da5a833cd51d12e9-l1 | all PartDesign::Body objects (BushingBody) are empty (null shape or zero volume) — incomplete model in candidate mode... |
| freecad-e6ffa6880d | SCORED | 0.1217 | 1337 | 0.0639 | .geotree/deepseek-create30/freecad-e6ffa6880d/l-94becaf668294a6d-l1 | reference.FCStd vs answer.FCStd: overall=0.066 [solid_count=1 (matched)] (surface_types=0.000, volume=0.000, surface_... |
| freecad-e9862c9ab6 | SCORED | 0.4121 | 959 | 0.9993 | .geotree/deepseek-create30/freecad-e9862c9ab6/l-694f27160d594465-l1 | reference.FCStd vs answer.FCStd: overall=0.259 [solid_count=1 (matched)] (surface_types=1.000, volume=0.000, surface_... |
| freecad-ed2e296d89 | SCORED | 0.0000 | 1417 | 0.5318 | .geotree/deepseek-create30/freecad-ed2e296d89/l-8d8646bd6268847c-l1 |  |
| freecad-fa0a1abef3 | SCORED | 0.1319 | 934 | 0.3972 | .geotree/deepseek-create30/freecad-fa0a1abef3/l-9731f6a99ec3241e-l1 | reference.FCStd vs answer.FCStd: overall=0.194 [solid_count=1 (matched)] (surface_types=0.096, volume=0.000, surface_... |
| freecad-fa435b60b2 | SCORED | 1.0000 |  | 0.9412 | .geotree/deepseek-create30/freecad-fa435b60b2/studio-verified |  |

## 说明

- reward 来自题目自带的独立评分环境（separate 模式），未使用模拟或估算分数；失败与未评分题目的 reward 保持空值。
- 每题证据（`answer.py`、`answer.FCStd`、`trace.jsonl`、`verifier/reward_details.json`、`trial.log`、`timing.json`）保存在上表证据目录内；汇总索引见 `.geotree/deepseek-create30/audit.json`。
- 原 Codex 成绩保留自 `docs/presentation/geotree_create30_scores.csv`，未改动。

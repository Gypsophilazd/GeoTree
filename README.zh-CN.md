# GeoTree Studio

[English](README.md)

GeoTree 用 FreeCAD 和 Harbor 将文本转成参数化 CAD，并提供任务约束检查和有限局部修复。Studio 支持模型预览、几何检查和建模回放。合成件示例的修复限定在允许的参数上，不代表通用自动 CAD 修复。

## 快速启动

在 Ubuntu 或已启用 Docker Desktop 集成的 WSL2 Ubuntu 中准备 Python 3.12、uv 和 Docker，从仓库根目录执行：

```bash
bash scripts/setup-linux.sh
docker build -f docker/smoke.Dockerfile -t geotree/freecad:1.1.0 .
bash scripts/studio-smoke.sh
bash scripts/studio-start.sh
```

打开 <http://127.0.0.1:18961/>。无模型 smoke 验证 Mock 链路，以及真实 FreeCAD 合成件检查、修复和重放。可选模型接入与远程端口转发见 [English README](README.md)。Windows 新装见 [部署说明](docs/windows-setup.md)；根目录双击启动器含原工作环境路径，不是通用安装入口。

## CAD Bench V3 Create-30

下列分数为 30 道 Create 题的平均连续奖励（满分 100），不是成功率或完整 100 题榜单成绩。

| 结果 | 均分 | 口径 |
| --- | ---: | --- |
| GeoTree 更新汇总 | **58.674551** | 已纳入协作者的真实复跑结果；每题取已发布成绩与复跑成绩中的较高值，不是独立单次成绩。[更新说明](docs/presentation/geotree_update_2026-12-05.md) · [逐题成绩](docs/presentation/geotree_create30_scores.csv) |
| GeoTree GPT-6.2 Sol/high 重跑快照 | **56.416339** | 此前发布的冻结重跑结果，用于[同模型对照](docs/E06_4_Native_Codex_Baseline.md)。 |
| Native Codex GPT-6.2 Sol/high | **49.176200** | 同任务、不同 Harness 与 Token 预算；29 题独立评分，1 题额度拒绝，仅汇总计 0。[逐题配对](docs/presentation/same_backbone_paired_scores.csv) |
| GeoTree 原版 E06.2 | **44.885018** | [原始报告与资源统计](docs/E06_2_GeoTree_Create30_Benchmark.md) · [28 个原版 FCStd](docs/presentation/create30-original-fcstd/) |
| GeoTree + DeepSeek | **17.645391** | 不同模型和运行协议的单独结果，不并入 GPT-6.2 Sol 成绩。[DeepSeek 汇总](docs/presentation/geotree_create30_deepseek_summary.md) |

原始批次的工件、耗时和 Token 不属于后续重跑。逐题择优汇总不能当作单次对照实验。

[核心 Harness](src/geotree/) · [Studio](studio/) · [Windows 桥接](bridge/windows/) · [合成件示例](examples/demo/)

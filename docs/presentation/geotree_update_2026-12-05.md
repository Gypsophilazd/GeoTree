# GeoTree 更新说明（2026-12-05）

## 30 题成绩

CAD Bench V3 Text-to-CAD Create 的 30 道原题，按题号将原有正式 reward 与已核实的本机复跑 reward 逐题比较，取较高值。按 30 题等权计算，平均 reward 为 **0.5867455130（58.67/100）**；30 题均有数值，29 题非零，1 题为零（`freecad-d35fc31114`，枢轴安装架）。

逐题数据见 [评分表](geotree_create30_scores.csv)，汇总见 [汇总说明](geotree_create30_summary.md) 和 [结果数据](geotree_create30_results.json)。这些分数来自不同轮次的逐题最优汇总，并非单次完整运行成绩；历史运行时间、token 等字段保留原运行记录口径，不应视为最优分对应运行的耗时或用量。基准评测与交互页面的特征重放检查是不同流程，不能互相替代。

DeepSeek 的独立 30 题结果单列于 [DeepSeek 评分表](geotree_create30_deepseek_scores.csv) 和 [DeepSeek 汇总](geotree_create30_deepseek_summary.md)，不混入上述 58.67 分。汇总注明评分环境与未评分口径。

## 工作台和接口

- 构线工作台使用凝脂与天水碧配色，提供动态工程线稿、中文建模输入、提供方选择、会话历史、三维模型、特征回放和结果下载。
- 题库显示 Create 30 题并提供对应模型预览；几何检查与限定修复展示保留独立示例与结果。
- 接入 DeepSeek 提供方和本机密钥入口；密钥保存在服务运行用户的配置目录，不随仓库提交。ChatGPT 通过 Windows 中继执行。
- 执行监视器读取实际的 FreeCAD 脚本事件；时间线显示真实状态，特征回放发生在构建完成后，并非实时网格。
- Windows 本机可双击仓库根目录的 `启动 GeoTree.cmd`，由脚本检查 WSL、Docker、FreeCAD 镜像并启动网页和中继。当前脚本针对本机 `H:\codex\GeoTree` 的 WSL 路径，其他电脑需先调整 `scripts/start_geotree.py` 中的路径并准备相同依赖。

运行历史、日志、缓存、模型提供方凭据和密钥均为本机数据，不包含在本次代码提交中。模型预览不能替代正式 reward，历史零分也不应被理解为未评分。

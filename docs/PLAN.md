# 计划

扩展想法在 `docs/IDEAS.md`。认领一个想法时，把它的 `I-NNN` 写进本文件，并在 `docs/WORKLOG.md` 开一条记录。

## 原则

先从最简单的闭环开始。M0 用现有缓存跑通，不抓网。每一步都有可验证的产出，做完再进下一步。一次只推进一个里程碑，不跨阶段并行。

## M0 最小闭环：从缓存到概念时间线

用 `../kg_search/cache` 的论文缓存，产出论文表、概念时间线和上升概念榜。不依赖网络和第三方库。

验收：

- 脚本离线运行，10 秒内完成。
- `papers.jsonl`、`concept_series.csv`、`top_rising.csv` 都存在。
- worklog 记录论文数、概念数、top rising 前五。
- `python -m unittest discover -s tests -v` 通过。

任务：

- [x] 写 schema 和 Acemap 解析
- [x] 写逐年计数和 share 归一化
- [x] 写 rising 表
- [x] 跑通并记录
- [ ] 提交 commit

M0 结果：1054 篇论文，2471 个概念，7 个测试通过。上升榜仍有跨领域和歧义概念噪声，留到 M1 处理。

## M1 全量语料：抓取与概念时间线

目标：用 Acemap API 抓 4 万到 6 万篇论文，建全量概念时间线。

验收：

- 原始响应落盘，断点可续。
- 年份直方图输出，每年论文数可见。
- 概念时间线覆盖至少 1 万个 level 2 以上的概念。
- 记录抓取耗时、失败率、去重率。

任务：

- [x] `scripts/crawl.py`
- [x] 年份分布检查，`scripts/data_report.py`
- [x] 概念归一化，id 为键，name 为标签
- [x] 领域过滤与概念停用词
- [x] 全量抓取完成并重跑 M0
- [x] 记录全量数字，更新 README

M1 结果：67,896 条原始记录，去重和 CS 过滤后 42,460 篇论文、10,957 个概念。CS 覆盖 99.5%。2024 和 2025 不完整，生命周期分析主区间设为 1995-2023，见 `D-010`。

## M2 生命周期事件：出生、爆发、峰值、衰退、复活、死亡

目标：给每个概念打上生命周期事件，输出 `events.jsonl`。

验收：

- 至少 3 个案例（如 transformer、diffusion model、graph neural network）的事件年份符合常识。
- 事件规则写在 `docs/DECISIONS.md`。
- 事件表可被 demo 直接读取。

任务：

- [x] 事件规则
- [x] 事件检测
- [x] 建 9 个黄金案例（SVM、RNN、CNN、Deep learning、GAN、Transformer、Federated learning、Knowledge graph、Blockchain），人工标注大致事件年份，作为回归测试和海报素材
- [x] 案例检查，30/30 通过
- [ ] 事件可视化，留到 M4

M2 结果：1,793 个概念有事件，共 3,003 个事件。出生 1,793，爆发 508，峰值 367，衰退 234，休眠 49，复活 49，死亡 3。死亡很少，因为 42k 语料里概念很少完全消失，见 `D-012`。

## M3 替代检测与趋势预测

目标：检测候选替代对，预测下一阶段的上升概念。

验收：

- 替代检测给出 top-10 候选对，附相关性和相似度证据。
- 趋势预测按时间切分，报告 precision@k 和 NDCG@k，附基线。
- 失败案例写进 worklog。

任务：

- [x] 替代检测，输出候选对和人工复核表
- [x] 趋势特征
- [x] 时间切分评估，每个窗口只用 T 年以前的图
- [x] 基线对比，frequency、growth、random

M3 结果：替代检测给出 30 个候选对，Machine translation→Transformer 和 Distributed learning→Federated learning 合理，但共现相似度偏向互补概念，需要人工复核。趋势预测在三窗口回测中模型 precision@10 0.200，growth 基线 0.100，random 0.033；绝对精度不高，概念标签噪声是主要误差源。

## M4 演示与展示

目标：Streamlit demo、A1 海报、两分钟讲稿。

验收：

- demo 离线可跑，年份滑块、概念卡片、上升榜、替代箭头都能用。
- 海报六块内容齐全。
- 两分钟讲稿练过三遍。
- AI 使用说明整理完成。

任务：

- [x] demo，七个页面，uv 环境，AppTest 冒烟 0 异常
- [ ] 海报
- [ ] 讲稿
- [ ] AI 使用说明
- [ ] 提交材料

M4 demo 结果：`uv sync` 创建 `.venv`，`uv run streamlit run src/concept_life/app.py` 启动。七个页面是总览、概念时间线、生命周期类型、上升与替代、替代复核、趋势回测、数据与方法。`uv run python scripts/smoke_demo.py` 全部 0 异常。海报和两分钟讲稿还没做。

## M5 生命周期聚类（扩展）

目标：按曲线形状聚类，输出类型表和 demo 页面。

验收：

- K-means 的 k 由 silhouette 选择。
- 类型名有规则，不靠 cluster index。
- demo 的生命周期类型页可用。
- 测试覆盖 K-means、silhouette、flash 特征。

任务：

- [x] 特征：span、peak position、decline speed、recent/peak、volatility、事件 flag
- [x] K-means + silhouette，k=3 到 6
- [x] 标签规则
- [x] demo 页面
- [x] 测试

M5 结果：k=5，silhouette 0.285（k=3 0.248，k=4 0.260，k=6 0.235），1,791 个概念。昙花一现 781，新兴型 465，衰退型 331，爆发后衰退 177，复活型 37。M5 完成时 26 个测试、demo 六页；M6 加了替代复核页，现在是七页、27 个测试。

## M6 替代复核页（扩展）

目标：在 demo 里逐对标注候选替代，保存到 CSV，并计算 precision@10 和 precision@20。

验收：

- 页面显示旧概念和新概念的两条时间线，以及 Jaccard、相关系数、峰值年。
- 可以选“是 / 否 / 不确定”并写备注。
- 保存后 CSV 更新，指标刷新。
- 单独的评估脚本能从 CSV 算 precision@k。

任务：

- [x] 页面和保存
- [x] `load_review` 和 `review_precision`
- [x] `scripts/evaluate_replacements.py`
- [x] 测试

M6 结果：demo 七页 0 异常，27 个测试通过。20 对全部标完，采用“焦点转移”标准，9 对有效：Cryptocurrency→Blockchain、Machine translation→Language model、Machine translation→Transformer、Cryptocurrency→Smart contract、Distributed learning→Federated learning、Query language→SQL、Utility computing→Edge computing、Residual neural network→Pruning、Static analysis→Malware。precision@10 = 0.600，precision@20 = 0.450。11 对由人初判，9 对由 AI 补判，5 对在讨论后改判，最终人工确认全部 20 对，见 `D-022`。

## M7 生命周期早期预测（扩展）

目标：只用出生后前三年的特征，预测 M5 的五类生命周期。

验收：

- 特征只用到 birth 到 birth+2，不碰未来。
- 同分布 5 折和时间切分两种评估都报告。
- 混淆矩阵和按类指标可见。
- 测试覆盖特征不读未来、softmax 能学、macro-F1。

任务：

- [x] 早期特征
- [x] 5 折 + 出生年份切分
- [x] softmax + class weight
- [x] demo 页
- [x] 测试

M7 结果：1,333 个概念。同分布 5 折 accuracy 0.656 ± 0.022，macro-F1 0.482 ± 0.026，多数类 0.476。按出生年份切分，训练出生 ≤2012 共 365 个，测试 2013-2018 共 968 个，accuracy 0.666，macro-F1 0.455，多数类只有 0.073。昙花一现 F1 0.78，新兴型召回 0.35，复活型测试只有 4 个，按类指标不稳定。见 `D-023`、`D-024`。

## M8 研究地图（扩展）

目标：共现图 + Louvain 社区发现 + 桥接概念 + 可交互的研究地图。

验收：

- 社区数、modularity、社区 top 概念可见。
- 地图只画 top 300 节点，边裁剪到每个节点最强 6 条。
- 桥接概念按 betweenness 排序。
- 测试覆盖 Louvain 两个块和桥接节点。

任务：

- [x] 共现图
- [x] Louvain 社区
- [x] betweenness 桥接
- [x] 地图布局和 demo 页
- [x] 测试
- [x] 交互地图原型：`experiments/map_interactive.html`
- [x] 将确认的交互地图接入 Streamlit，使用本地 M8 数据，并通过九页冒烟测试
- [x] 单文件版：`experiments/map_standalone.html`，D3 内联，可直接分发

M8 结果：500 个节点、17,661 条边、8 个社区，modularity 0.328；地图 300 个节点、1,537 条边。桥接榜前面是 Set (abstract data type)、Process (computing)、Artificial neural network、Scalability 等，很多是泛概念，见 `P-052`、`D-025`。

## M9 链路预测（扩展）

目标：用 T 年以前的共现图预测 T+1 到 T+2 年新出现的概念连接。

验收：

- 严格时间切分，未来边不进入训练图。
- 正样本是未来支持度 ≥3 的新边，负样本按 1:10 采样。
- 比较 CN、AA、RA、PA、Jaccard、随机基线。
- 同时报告全部 500 概念和核心 66 个 CS 概念两套结果。

任务：

- [x] 时间切分和图构建
- [x] 负采样
- [x] 预测器和指标
- [x] demo 页
- [x] 测试

M9 结果：全部 500 概念上，Resource Allocation 平均 AUC 0.850、AP 0.415、precision@20 0.933；核心 66 个 CS 概念上，RA AUC 0.790、AP 0.322、precision@20 0.467；随机基线 AUC 0.507。全局 top 边常被泛概念标签占据，核心子集更可读但指标更低。见 `D-026`、`P-057`、`P-058`。

## M10 社区演化（扩展）

目标：在 2010、2015、2020 三个累计快照上跑 Louvain，按 Jaccard 匹配社区，输出出生、延续、合并、分裂、死亡。

验收：

- 快照节点和边规模、社区数、modularity 可见。
- 相邻快照的社区用成员 Jaccard 匹配，阈值 0.15。
- 事件表带匹配社区、Jaccard、规模和 top 概念。
- demo 页可切换过渡和事件类型。

任务：

- [x] 三个累计快照
- [x] Louvain 社区
- [x] Jaccard 匹配和事件
- [x] demo 页
- [x] 测试

M10 结果：2010 年 248 节点、447 边、33 社区，modularity 0.792；2015 年 399/1,522/16，0.643；2020 年 499/9,853/9，0.386。2010→2015：延续 30、分裂 1、死亡 13、合并 5；2015→2020：延续 14、分裂 2、死亡 5、合并 4。主信号是社区合并。节点宇宙固定 top 500，出生被低估。见 `D-027`、`P-060`、`P-061`、`P-062`。

## M11 时间感知检索（扩展）

目标：同一个查询，在 2010、2015、2020 的 10 年窗口里用共现图做查询扩展，看扩展词怎么随年代变化。

验收：

- 只接受 level ≥2 的具体概念，精确匹配。
- 每个年代用 10 年窗口建图，边支持度 ≥3。
- 扩展词按 PMI 排序，同时给支持度。
- 空列表表示当年没有达到阈值的邻居。

任务：

- [x] 年代窗口图
- [x] 精确概念匹配
- [x] PMI 扩展
- [x] 16 个 demo 查询
- [x] demo 页和测试

M11 结果：16 个具体 CS 概念在 2010/2015/2020 的扩展词已生成。RNN 从 ANN 扩到 LSTM，SVM 从 kernel method 扩到 structured SVM，cryptography 从公钥扩到后量子，machine translation 从评估扩到 BLEU，random forest 从 ensemble 扩到 gradient boosting。Knowledge graph、CNN、GAN、federated learning、object detection 在 2010 没有邻居，是年代信息。见 `D-028`、`P-063`、`P-064`。

Streamlit 研究地图页和单文件分享版共用同一个模板。默认显示全部地图节点，悬停查看主要连线，点击可缩放到邻域，并可切换精简图。浏览器通过交互验证；加上 M12 后，十三个 Streamlit 页面冒烟通过。

## M12 时间滑块地图（扩展，分支 `feature/map-time-slider`）

目标：在 M8 的研究地图上加年份滑块，用 2010 到 2020 的逐年累计快照展示社区成员怎样逐步合并进来。

验收：

- 11 个逐年快照共用 M8 的 2020 固定布局，节点位置不随年份跳动。
- 颜色按 2020 社区固定，滑块只改变节点、边和当年社区数。
- 滑块、播放、点击聚焦、空白退出、拖动、缩放都能用。
- 每年节点数、边数、当年社区数、modularity 可见。
- 单独入口，不破坏已有的「研究地图」页。

任务：

- [x] `configs/m12.json`
- [x] 快照生成 `scripts/m12_time_map.py`
- [x] 时间地图模板和渲染器
- [x] Streamlit「时间地图」页
- [x] 浏览器交互验证
- [x] 测试和冒烟
- [x] 文档

M12 结果：在 M8 的 top 300 地图节点上生成 2010-2020 逐年共 11 个累计快照。2010 年 158 节点、283 条边、19 个当年社区，modularity 0.721；2013 年 221/547/20，0.676；2017 年 290/2,371/9，0.474；2019 年 299/5,221/7，0.375；2020 年 300/7,294/8，0.346。和 M10 的 top 500 快照不是同一套节点宇宙，社区数不能直接对比。颜色是固定的 2020 社区标签，不是当年社区编号；每年独立跑 Louvain，2019 的 7 到 2020 的 8 不是社区分裂事件。见 `D-029`、`P-066`、`P-067`、`P-068`。

## M13 语料扩展（分支 `feature/scale-corpus`）

目标：把 Acemap 语料扩到 20 万篇以上，补历史覆盖和 CS 子领域广度；2025-2026 留给 OpenAlex。

验收：

- 独立缓存和独立 `processed` 目录，不覆盖 42k 主数据。
- 扩量语料包含全部主语料，新增论文数和年份分布可审计。
- 质量报告、M2 事件和黄金案例在扩量语料上各跑一次。
- 明确扩量结果是否替换主结果，没有验证前不替换。

任务：

- [x] 分支和查询集
- [x] 50 查询 × 2 页试点
- [x] 356 查询 × 20 页扩量
- [x] ingest、质量报告、M2 和黄金案例
- [x] M0–M12 全流程在扩量语料上重跑
- [x] 记录 P-069、P-070、P-071
- [ ] 决定是否重标 M2/黄金案例并提升为主数据

M13 结果：702,275 条原始记录，338,432 篇论文，22,452 个概念；2014–2024 共 300,237 篇，2024 年 21,417 篇，2025 年 9,656 篇，2026 年 0 篇。旧 42k 黄金案例在 338k 上只通过 15/30；新增 `configs/m2_scale.json`（birth_min_count=3）和 `configs/golden_cases_scale.json` 后，338k 专用检查 26/26。社区数、链路预测、社区演化仍发生结构性变化，说明扩量不能直接替换主结果。完整 M0–M12 重跑见 `docs/SCALE_RUN_20261130.md`。见 `P-069`、`P-070`、`P-071`。

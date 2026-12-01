# 工作日志

每条记录一个编号，格式 `W-YYYYMMDD-NN`。结果必须贴命令的真实输出，不能写“应该可以”。commit 后在记录末尾补 hash。

## 模板

```markdown
## W-YYYYMMDD-NN · 日期 · 会话 NN

**目标**：
**做了什么**：
**命令**：
**结果**：
**踩坑**：
**下一步**：
**AI 交互**：
- 工具/模型：
- 关键提示：
- 输出采纳/拒绝：
```

## 索引

| 编号 | 日期 | 主题 | 状态 |
| --- | --- | --- | --- |
| W-20261126-01 | 2026-11-26 | 仓库脚手架与 M0 | 完成，61a0282 |
| W-20261126-02 | 2026-11-26 | 想法池与严格 README | 完成，61a0282 |
| W-20261126-03 | 2026-11-26 | M1 抓取器、领域过滤、质量报告 | 完成，6d89786 |
| W-20261126-04 | 2026-11-26 | M2 生命周期事件与黄金案例 | 完成，976f2cd |
| W-20261126-05 | 2026-11-26 | M3 替代候选与趋势预测 | 完成，a568409 |
| W-20261126-06 | 2026-11-26 | M4 Streamlit demo 与 uv 环境 | 完成，33e9755 |
| W-20261126-07 | 2026-11-26 | M5 生命周期聚类与 demo 页面 | 完成，9a12cbb |
| W-20261126-08 | 2026-11-26 | M6 替代复核页与 precision 评估 | 完成，1942441 |
| W-20261126-09 | 2026-11-26 | 替代候选 20 对标注与 precision 结果 | 完成，fa7ce82 |
| W-20261126-10 | 2026-11-26 | 焦点转移标准合并与重算 | 完成，589e5a1 |
| W-20261126-11 | 2026-11-26 | M7 生命周期早期预测 | 完成，0870a86 |
| W-20261126-12 | 2026-11-26 | M8 社区发现与研究地图 | 完成，54855e6 |
| W-20261127-01 | 2026-11-27 | 研究地图交互原型 | 完成，0c59186 |
| W-20261127-02 | 2026-11-27 | 聚焦视野、单文件版与上传 | 完成，f61b036 |
| W-20261129-01 | 2026-11-29 | M9 链路预测 | 完成，eb40a36 |
| W-20261129-02 | 2026-11-29 | M10 社区演化 | 完成，dd8c194 |
| W-20261129-03 | 2026-11-29 | M11 时间感知检索 | 完成，7fcf7c1 |

## W-20261126-01 · 2026-11-26 · 会话 01

**目标**：建立 AI 协作规范，搭好最小框架，跑通从缓存到概念时间线的 M0。

**做了什么**：

- 建立 `concept_life` 目录，写入 `AGENTS.md`、`README.md`、计划、坑、决策、AI 使用说明。
- 实现 `schema.py`、`ingest.py`、`series.py`、`rising.py`。
- 实现 `scripts/m0_from_cache.py`，读取 `../kg_search/cache`，输出论文表、概念时间线、上升概念榜。
- 写 `tests/test_schema.py` 和 `tests/test_temporal.py`。

**命令**：

```bash
python scripts/m0_from_cache.py
python -m unittest discover -s tests -v
```

**结果**：

```text
papers: 1054
concepts: 2471
years: {'min': 1990, 'max': 2024}
papers_by_window: prev 2015-2017 = 175, curr 2018-2020 = 339
tests: 7 passed
```

top rising 前五：

```text
1. Artificial neural network      delta_share=+0.065470  growth=1.60  count=59
2. Health care                    delta_share=+0.035398  growth=new   count=12
3. Task (project management)      delta_share=+0.027847  growth=1.70  count=23
4. The Internet                   delta_share=+0.026549  growth=new   count=9
5. Process (computing)            delta_share=+0.024155  growth=2.41  count=14
```

产物：`papers.jsonl` 780KB，`concept_series.csv` 257KB，`top_rising.csv` 2.5KB。

**踩坑**：

- 先导缓存去重后 1187 篇，按 level>=2 过滤后剩 1054 篇。被丢掉的 133 篇只有泛概念，不能用来做生命周期分析。缓存只覆盖 96 个查询，年份集中在 2019 到 2021，不是全量语料。
- 上升榜被跨领域和歧义概念污染：`Health care`、`The Internet`、`Key (lock)`、`Focus (optics)`、`Domain (mathematical analysis)` 都进了前十。原因是 Acemap 把不同领域的同名词映射成同一个概念，且先导查询集会把医学、物理的论文带进来。M1 要加领域过滤、歧义概念停用词表和更高的最小计数。
- `growth` 在历史计数为 0 时会炸成 3e10 这种数字。已修：新增 `is_new`，历史为 0 时 `growth=None`，CSV 写 `new`。
- 配置里 `[2015, 2017]` 原本被当成“2015 和 2017 两年”，不是区间。已修：配置改成显式年份列表 `[2015, 2016, 2017]`。
- Acemap 的 `abstract` 有约 32% 缺失，但生命周期分析不需要摘要。
- Acemap 返回 `referenced_works_count`，没有 `referenced_works`，citation 脉络需要另找数据源。

**下一步**：

- 把上面三个新坑写进 `docs/PITFALLS.md`。
- M1：验证 Acemap 的 `size=100` 和深翻页，抓 4 万到 6 万篇；加领域过滤和歧义概念停用词表。
- 用全量语料重跑 M0，确认上升榜变得可解释。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户要求“AI 每次想法、做了什么、结果都记录在文档中，让后面的新 AI 知道做了什么、哪些是坑，和 commit 相辅相成”；要求“先从最简单的做起”，先做概念生命周期和未来焦点预测，做成可扩展框架。
- 输出采纳/拒绝：采纳“文档驱动 + 最小闭环 + 模块化产物”的方案；暂不做 RAG、不做个性化推荐、不引入 citation 数据源。

**Commit**：61a0282

## W-20261126-02 · 2026-11-26 · 会话 01（续）

**目标**：把扩展路线图沉淀成想法池，把 README 改成严格的结构与复现文档。

**做了什么**：

- 新建 `docs/IDEAS.md`，记录 15 个扩展想法（I-001 到 I-015）、两个备选方向（A 图质量重建、C 图谱对齐）和不建议做的方向。
- 重写 `README.md`，补当前状态、环境、完整目录树、文件职责、数据流、M0 复现步骤、产物格式、配置字段、测试、扩展方法、已知限制、文档索引、提交规范。
- 在 `AGENTS.md`、`CLAUDE.md`、`docs/PLAN.md` 加入 IDEAS 的读入和认领规则。

**命令**：

```bash
python -m unittest discover -s tests -v
python scripts/m0_from_cache.py
```

**结果**：

- 7 个测试通过。
- M0 复现数字不变：1054 篇论文，2471 个概念，年份 1990 到 2024。
- README 中的预期输出与实际输出一致。

**踩坑**：

- 无新增代码坑。README 初稿把 `data/` 和 `runs/` 写成“git 里是空的”，实际是被 `.gitignore` 完全忽略，已改成“运行产物，目录按需创建”。

**下一步**：

- 提交 commit：`docs: add idea backlog and strict reproduction README [W-20261126-02]`。
- M1：验证 Acemap `size=100` 和深翻页，抓 4 万到 6 万篇，加领域过滤。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户要求把扩展路线图记录到 TODO 或 IDEA 中，方便后来人做；README 要严格记录仓库结构以及如何复现。
- 输出采纳/拒绝：采纳“IDEAS 与 PLAN 分离、README 作为唯一结构说明”的方案；没有新增功能代码，只做文档。

**Commit**：61a0282

## W-20261126-03 · 2026-11-26 · 会话 01（续）

**目标**：推进 M1：验证 Acemap 接口，写抓取器、领域过滤、概念停用词、数据质量报告。

**做了什么**：

- 验证 `size=100`、page 2/10/50、窄查询 `total_pages` 都正常。
- 新增 `configs/queries.json`：170 个查询，分 `seeds`、`classic`、`recent` 三类。
- 新增 `scripts/crawl.py`：原始响应缓存、断点续抓、JSONL manifest、重试、离线模式、`--max-queries` 冒烟。
- 新增 `scripts/data_report.py`：年份直方图、字段分布、概念层级分布、缺失统计。
- `schema.py` 增加 `fields`，从 `topics` 提取 domain/field/subfield。
- `ingest.py` 增加 `matches_domain` 和 `stoplist`。
- 新增 `configs/m1.json`：缓存目录、CS 领域过滤、停用词、`min_curr_count=10`。
- 新增 `tests/test_ingest.py`，测试从 9 个增加到 11 个。

**命令**：

```bash
python scripts/crawl.py --max-queries 5 --pages 1 --out data/raw/acemap_smoke --manifest data/raw/acemap_smoke_manifest.jsonl --summary data/raw/acemap_smoke_summary.json
python scripts/m0_from_cache.py --config configs/m1.json --cache data/raw/acemap_smoke --out data/processed_smoke --runs runs/m1_smoke
python scripts/data_report.py --papers data/processed_smoke/papers.jsonl --config configs/m1.json --out runs/m1_smoke/report
python -m unittest discover -s tests -v
```

**结果**：

冒烟阶段：

- 5 个查询乘 1 页，500 条原始记录，12 秒，0 失败。
- 冒烟 M0：308 篇论文，731 个概念，年份 1992 到 2025。CS 字段覆盖 303/308，5 篇没有 topics，按 `keep_unknown_domain=true` 保留。

全量阶段：

- 抓取：679 次请求，67,896 条原始记录，0 失败，679 个文件，601MB，耗时 1,400 秒（约 23 分钟）。
- 去重和 CS 过滤后：42,460 篇论文，10,957 个概念，283,434 个概念实例，平均每篇 6.68 个概念。
- 去重率：42,460 / 67,896 = 62.5%。
- CS 覆盖：42,249 / 42,460 = 99.5%。206 篇没有 topics，按未知保留。
- 缺失 DOI：1,097 篇，占 2.6%。
- 年份范围：1990 到 2025。峰值 2021 年 7,106 篇，2022 年 7,024 篇，2023 年 5,091 篇，2024 年 1,481 篇，2025 年 265 篇。
- 窗口论文数：前窗口 2015-2017 共 4,236 篇，后窗口 2018-2020 共 12,851 篇。
- 11 个测试通过。

top rising 前十：

```text
1. Artificial neural network      delta_share=+0.0388  growth=1.49  count=1512
2. Pattern recognition (psychology) delta_share=+0.0382 growth=1.41 count=1701
3. Graph                          delta_share=+0.0340  growth=1.86  count=943
4. Deep learning                  delta_share=+0.0235  growth=1.36  count=1149
5. Image (mathematics)            delta_share=+0.0190  growth=1.47  count=760
6. Adversarial system             delta_share=+0.0165  growth=2.67  count=340
7. Transfer of learning           delta_share=+0.0141  growth=2.99  count=272
8. Feature (linguistics)          delta_share=+0.0127  growth=1.38  count=591
9. Embedding                      delta_share=+0.0126  growth=1.67  count=405
10. Transformer                   delta_share=+0.0125  growth=9.83  count=179
```

**踩坑**：

- 领域过滤只能过滤论文，不能过滤概念。`Pattern recognition (psychology)`、`Image (mathematics)`、`Feature (linguistics)`、`Voltage`、`Benchmark (surveying)`、`Leverage (statistics)`、`Robustness (evolution)`、`Adversarial system` 仍然会出现。停用词只能清掉最明显的几个，真正的解法是别名合并或概念级领域分类，见 `I-010` 和 `I-014`。
- Acemap 的 `meta.count` 上限是 10000，不能把它当作语料真实总量。抓取按 `total_pages` 和 `results` 长度停。
- 2024 和 2025 明显不完整，2024 只有 1,481 篇，2025 只有 265 篇。不能把这两年的缺失当作概念死亡或下降，生命周期分析主区间设为 1995-2023，见 `D-010`。
- 原始响应 601MB，全部在 `data/raw/`，已 gitignore，不进仓库。

**下一步**：

- 更新 README 的 M1 数字和已知限制。
- 提交 M1 commit。
- 进入 M2：先建黄金案例集，再做出生、爆发、峰值、衰退、复活、死亡的事件规则；分析区间按 `D-010` 用 1995-2023。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户要求“现在是否有 milestone？如果有的话请先推进第一部分”；上一轮已确认 M0 完成、M1 是下一个里程碑。
- 输出采纳/拒绝：采纳“先验证 API、再冒烟、再全量后台抓取”的顺序；没有直接上全量，避免接口问题浪费 30 分钟。

**Commit**：6d89786

## W-20261126-04 · 2026-11-26 · 会话 01（续）

**目标**：推进 M2：给 42,460 篇语料里的概念打生命周期事件，用黄金案例检查规则是否和常识一致。

**做了什么**：

- 新增 `src/concept_life/mine.py`：基于 share 的六类事件，出生、爆发、峰值、衰退、休眠、复活、死亡。
- 新增 `scripts/m2_events.py`：读 `concept_series.csv`，输出 `events.jsonl`、`concept_events.csv`、`runs/m2/summary.json`。
- 新增 `configs/m2.json`：分析区间 1995-2023，阈值和停用规则。
- 新增 `configs/golden_cases.json` 和 `scripts/check_golden_cases.py`：9 个概念、30 条年份检查。
- 新增 `tests/test_mine.py`：完整生命周期、休眠复活、短序列跳过，测试从 11 个增加到 15 个。
- `schema.py` 增加 `Paper.source` 和 `Concept.wikidata`，为以后接 OpenAlex 做跨源对齐。
- 新增 `docs/DATA_SOURCES.md`：接 Acemap 以外数据源的五个步骤、OpenAlex 字段映射、跨源合并规则和常见坑。

**命令**：

```bash
python scripts/m2_events.py --config configs/m2.json
python scripts/check_golden_cases.py
python -m unittest discover -s tests -v
```

**结果**：

- 10,957 个概念里 1,793 个有事件，共 3,003 个事件。
- 事件分布：出生 1,793，爆发 508，峰值 367，衰退 234，休眠 49，复活 49，死亡 3。
- 黄金案例 30/30 通过，覆盖 SVM、RNN、CNN、Deep learning、GAN、Transformer、Federated learning、Knowledge graph、Blockchain。
- 15 个测试通过。
- 3 个死亡案例：Ledger（2020）、Distributed ledger（2022）、Service-level agreement（2022）。

**踩坑**：

- 42k 语料里“真正消失”的概念极少，只有 3 个。大多数概念是衰退或休眠，不是死亡。海报上要写“在语料中消失”，不要写“概念死了”。
- 1990 到 1999 年每年只有 37 到 79 篇论文，小概念的 share 会被放大。加了 `min_year_total=100`，峰值和爆发只在当年语料至少 100 篇时才计算。
- 平缓序列上的 z-score 会把微小变化判成爆发。加了 `burst_min_delta=0.002` 和 `burst_min_rel=0.2`，要求绝对占比和相对增幅都够大。
- 泛概念仍然会产生事件，比如 `Implementation`、`Citation`、`Path (computing)`。这是概念级噪声，停用词和别名合并只能缓解，见 `P-029`。

**下一步**：

- 更新 README 的 M2 复现步骤、目录树和已知限制。
- 提交 M2 commit。
- M3：候选替代检测和趋势预测。替代检测用负相关加语义相似度，趋势预测用时间切分和 precision@k。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户同意继续推进 M2，并问“如果后面想提取 Acemap 以外的内容应该怎么做”。
- 输出采纳/拒绝：采纳“先写黄金案例再调规则”的顺序；采纳 `min_year_total`、`burst_min_delta`、`burst_min_rel` 三个数据质量修正；没有引入 citation 数据源，citation 脉络留到 `I-005`。

**Commit**：976f2cd

## W-20261126-05 · 2026-11-26 · 会话 01（续）

**目标**：推进 M3：候选替代检测和趋势预测。

**做了什么**：

- 新增 `src/concept_life/replace.py`：共现支持度、Jaccard、Pearson、候选替代检测。
- 新增 `src/concept_life/predict.py`：趋势特征、相对/绝对标签、逻辑回归、precision@k、NDCG、三窗口回测。
- 新增 `scripts/m3_replacements.py`、`scripts/m3_trend.py`、`configs/m3.json`。
- 新增 `tests/test_replace.py`、`tests/test_predict.py`，测试从 15 个增加到 20 个。
- 修复趋势预测的时间泄漏：每个窗口只用 T 年以前的共现图建 degree 和邻居。
- `requirements.txt` 增加 numpy。

**命令**：

```bash
python scripts/m3_replacements.py
python scripts/m3_trend.py
python -m unittest discover -s tests -v
```

**结果**：

替代检测：

- 234 个衰退概念，523 个上升概念，52,349 个共现对，30 个候选对。
- 前十：Cryptocurrency→Blockchain、Pascal (unit)→Segmentation、Java→Source code、Machine translation→Language model、Machine translation→Transformer、Workload→Load balancing、Cryptocurrency→Smart contract、Mobile edge computing→Enhanced Data Rates for GSM Evolution、Distributed learning→Federated learning、Query language→SQL。
- 人工 spot check：Machine translation→Transformer 和 Distributed learning→Federated learning 合理；Pascal、Workload、Java 是标签噪声。已知的 RNN→Transformer 没有被检出，因为两者直接共现太少。
- `runs/m3/replacement_review.csv` 留了 `valid_1_0` 空列，等人填。

趋势预测：

- 窗口 2016、2018、2020，每窗 441 到 502 个候选，20 个正例。
- 平均指标：模型 precision@10 0.200、precision@20 0.150、nDCG@20 0.208；growth 基线 0.100、0.133、0.107；random 0.033、0.067、0.085；frequency 0.000、0.017、0.011。
- 2020 窗口的模型 top 20 里有 Code generation、Joint (building)、Closed captioning 等命中，也有大量概念标签噪声。
- 模型在 precision 上高于 growth 和 random，但绝对值不高，逐窗口方差大。

**踩坑**：

- 趋势特征一度用全语料共现图算 degree 和邻居，泄漏了未来信息，precision@10 虚高到 0.467。改成每个窗口只用 T 年以前的图后，降到 0.200。这是 `D-016`。
- 替代检测的共现相似度偏向互补概念，不是替代概念。RNN→Transformer 因为直接共现少被漏掉。真正做替代需要 citation 或文本信号，见 `I-005`。
- 标签定义决定结论：绝对增长下 frequency 基线很强；相对增长加最小未来份额后，模型才有 lift。这是 `D-014`。
- 概念级标签噪声仍是主要错误源，`P-025` 没有根治。

**下一步**：

- 更新 README、PLAN、PITFALLS、DECISIONS。
- 提交 M3 commit。
- M4：Streamlit demo、A1 海报、两分钟讲稿。
- 如果时间富余，用 citation 或文本信号改进替代检测。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户要求先推 M1 和 M2，再推进 M3。
- 输出采纳/拒绝：采纳“替代候选加人工复核”和“相对增长标签加时间感知图”的方案；没有引入新数据源；承认替代检测的负结果，不把它包装成自动替代。

**Commit**：a568409

## W-20261126-06 · 2026-11-26 · 会话 01（续）

**目标**：推进 M4：用 uv 管理环境，做 Streamlit demo 骨架，跑通五个页面。

**做了什么**：

- 新增 `pyproject.toml` 和 `uv.lock`，用 `uv sync` 创建 `.venv`，安装 streamlit、pandas、altair、numpy、requests。
- 新增 `src/concept_life/dashboard.py`：只读数据加载和 DataFrame 变换。
- 新增 `src/concept_life/app.py`：五个页面，总览、概念时间线、上升与替代、趋势回测、数据与方法。
- 新增 `scripts/smoke_demo.py`：用 `streamlit.testing.v1.AppTest` 执行五个页面。
- 新增 `tests/test_dashboard.py`：时间线补年、概念排序、事件统计，测试从 20 个增加到 23 个。
- `requirements.txt` 改为 pip 兼容清单，uv 成为主环境。
- `use_container_width` 全部换成 `width="stretch"`，消除 Streamlit 1.67 的弃用警告。

**命令**：

```bash
uv sync
uv run streamlit run src/concept_life/app.py
uv run python scripts/smoke_demo.py
uv run python -m unittest discover -s tests -v
```

**结果**：

- uv 0.8.14，Python 3.13.15，streamlit 1.67.0，pandas 3.1.1，numpy 2.4.6。
- 五个页面全部 0 异常。
- 23 个测试通过；直接用系统 Python 跑时，3 个 dashboard 测试 skip，因为 pandas 只在 uv 环境里。
- demo 只读预计算产物，不调用 API，断网可用。

**踩坑**：

- Streamlit 1.67 提示 `use_container_width` 将在 2025-12-31 后移除，改用 `width="stretch"`。
- 只检查 `http://localhost:8501/_stcore/health` 不能证明页面能跑，必须用 `AppTest` 真正执行页面代码。
- pandas 读带 BOM 的 CSV 时，`encoding="utf-8-sig"` 才不会把第一列读成 `﻿...`。

**下一步**：

- 做 A1 海报和两分钟讲稿。
- 把 demo 的截图或 GIF 放进 Canvas 讨论帖。
- 提交 M4 commit。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户同意推进 M4，并问能不能用 uv 管理本地虚拟环境。
- 输出采纳/拒绝：采纳 uv + `pyproject.toml` + `uv.lock` 作为主环境；demo 先做五页骨架，不做实时 API 和图数据库。

**Commit**：33e9755

## W-20261126-07 · 2026-11-26 · 会话 01（续）

**目标**：实现 I-003 生命周期聚类，并接到 demo 的“生命周期类型”页。

**做了什么**：

- 新增 `configs/m5.json`：分析区间、active 阈值、k 搜索范围、seed。
- 新增 `src/concept_life/cluster.py`：形状特征、numpy K-means、silhouette、k 选择、规则标签。
- 新增 `scripts/m5_clusters.py`：读序列、总量、事件，写 `lifecycle_clusters.csv` 和 `runs/m5/clusters_summary.json`。
- 新增 `tests/test_cluster.py`：K-means 两个簇、silhouette、flash 特征。
- `dashboard.py` 和 `app.py` 增加“生命周期类型”页：五类柱状图、peak position × decline speed 散点、按类型看 top 30。
- `AGENTS.md` 增加规则：实现 IDEA 后必须把 `docs/IDEAS.md` 状态改成 done 并写产出路径。
- `docs/IDEAS.md` 把 I-003 标成 done。

**命令**：

```bash
uv run python scripts/m5_clusters.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- k=5，silhouette 0.285；k=3 是 0.248，k=4 是 0.260，k=6 是 0.235。
- 1,791 个概念入聚类。
- 五类：昙花一现 781，新兴型 465，衰退型 331，爆发后衰退 177，复活型 37。
- 26 个测试通过，demo 六页 0 异常。
- 典型例子：昙花一现有 Construct (python library)、Visualization；新兴型有 Gene、Embedding、Transformer；衰退型有 Concurrency、Cache；爆发后衰退有 ANN、Deep learning；复活型有 Random forest、Differential privacy。

**踩坑**：

- 第一版 total 把 1995 年以前的论文也算进去，聚类集合 1,837 比事件集合 1,793 多。改成只在分析区间内计数后对齐到 1,791。
- 没有出现“常青型”。在增长语料里，长期概念的 share 也会自然下降，所以“衰退型”是语料内份额下降，不是领域死亡。
- 复活型只有 37 个，且复活事件本身有噪声，标签只能当描述。
- K-means 的 cluster index 是任意的，必须用 centroid 规则命名，不能直接按编号叫“类型 0”。

**下一步**：

- 提交 M5 commit 并推送。
- 可选：替代候选人工标注页，给 `valid_1_0` 一个可视化入口。
- 最后统一做海报和两分钟讲稿。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户要求“某个 IDEA 如果在项目中实现了记得标注”，并指定先做生命周期聚类。
- 输出采纳/拒绝：采纳“形状特征、K-means、silhouette 选 k、规则命名”的方案；没有把 total_count 或绝对年份放进聚类特征，避免按大小或年代分簇。

**Commit**：9a12cbb

## W-20261126-08 · 2026-11-26 · 会话 01（续）

**目标**：做替代候选人工复核页，让队友在 demo 里标 1/0/不确定，并算 precision@10/20。

**做了什么**：

- `dashboard.py` 增加 `load_review` 和 `review_precision`：按 rank 合并 `replacements.csv` 和人工标签，只对已标注行算精确率。
- `app.py` 增加“替代复核”页：候选选择、上一对/下一对、两条时间线、Jaccard 和相关系数、是/否/不确定、备注、保存。
- 人工标签存到 `data/labels/replacement_review.csv`，进 git；`runs/m3/replacement_review.csv` 只作为初始模板。
- 新增 `scripts/evaluate_replacements.py`：从标签文件算 precision@10 和 precision@20，写 `runs/m3/replacement_metrics.json`。
- `tests/test_dashboard.py` 增加未标注行不计入分母的测试，测试从 26 个增加到 27 个。
- `scripts/smoke_demo.py` 覆盖七个页面。

**命令**：

```bash
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
uv run python scripts/evaluate_replacements.py
```

**结果**：

- 27 个测试通过。
- demo 七页 0 异常。
- 当前标签 0/20，等队友逐对标；`evaluate_replacements.py` 能正常输出“no labels”。

**踩坑**：

- 页面的 precision 只在已标注行上算。如果 top-10 只标了 3 个，precision 是 3 个里的比例，不是 top-10 的精确率。页面上写了“已标注 X/10”。
- 页面保存时会把完整的候选字段写回标签文件，schema 比模板宽。`load_review` 只取 rank、valid、notes，所以不影响。
- 标签是人工判断，不是模型输出；海报上要写清楚标注人数和口径。
- 标签一开始写在 `runs/` 里，但 `runs/` 被 git 忽略，队友标完留不下来。已迁到 `data/labels/replacement_review.csv`，空表也提交，模板留在 `runs/m3/`。

**下一步**：

- 让队友花十分钟把 20 对标完，跑 `evaluate_replacements.py`。
- 最后统一做海报和两分钟讲稿。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户问“替代候选人工标注页是什么意思”，解释后说“不错挺好的，继续推进”。
- 输出采纳/拒绝：采纳“demo 内标注 + CSV 保存 + 单独评估脚本”的方案；没有引入新的标注平台或数据库。

**Commit**：1942441

**后续修复**：d96e47e 把人工标签从 `runs/m3/replacement_review.csv` 迁到 `data/labels/replacement_review.csv`，让标签进 git。

## W-20261126-09 · 2026-11-26 · 会话 01（续）

**目标**：完成替代候选的人工标注，算出 precision@10 和 precision@20。

**做了什么**：

- 用户先标了 11 对，写了备注，包括 3 个“可能是 / 应该是”的 1。
- AI 看了剩下的 9 对的时间线和备注，按“宽泛接替”标准补标：
  - 1 表示新概念在同一研究生态位里接替旧概念的关注度，包括具体化、平台化或焦点转移。
  - 0 表示互补、父子组件、或概念标签噪声。
- 20 对全部标完，标签存 `data/labels/replacement_review.csv`，指标存 `data/labels/replacement_metrics.json`。

**命令**：

```bash
uv run python scripts/evaluate_replacements.py --out data/labels/replacement_metrics.json
```

**结果**：

- 20/20 已标注。
- 4 对被判为有效：Cryptocurrency→Blockchain（1）、Distributed learning→Federated learning（9）、Query language→SQL（10）、Utility computing→Edge computing（11）。
- precision@10 = 0.300（top-10 里 3 个有效），precision@20 = 0.200（20 个里 4 个有效）。
- AI 补标的 9 对里只有 Cryptocurrency→Blockchain 判 1，其余 8 对判 0：Pascal→Segmentation、Java→Source code、Cryptocurrency→Smart contract、Word (group theory)→Language model、Search engine→SQL、Genetic algorithm→Selection、Static analysis→Malware、Replication (statistics)→Latency (audio)。

**踩坑**：

- 替换的标准会直接改变 precision。用“宽泛接替”标准，precision@10 是 0.30；用“严格同功能替换”标准，Cryptocurrency→Blockchain、Query language→SQL 这些都要改判 0，precision 会降到 0.10 左右。海报必须写清楚标准，见 `D-022`。
- 9 对是 AI 补标的，不是人类金标。用户标了 11 对，AI 标了 9 对；报告里要写“1 人 + AI 第二判断”，不能写成“两个人独立标注”。
- 概念标签噪声仍然存在，Pascal (unit)、Word (group theory)、Replication (statistics) 这些对是标签错误，不是替代。

**下一步**：

- 更新 README、PLAN、IDEAS、DECISIONS、PITFALLS 的结果。
- 提交标签和指标，推送仓库。
- 最后做海报和两分钟讲稿。

**AI 交互**：

- 工具/模型：Claude Code。
- 关键提示：用户说“能评估我的我都评估了，剩下的我无法判断，你也可以看看我写的注释，然后自己做一下判断”。
- 输出采纳/拒绝：采纳“宽泛接替”标准补标 9 对；没有改用户已标的 11 对；在文档里明确 9 对是 AI 第二判断，不是人类金标。

**Commit**：fa7ce82

## W-20261126-10 · 2026-11-26 · 会话 01（续）

**目标**：按用户确认的“焦点转移”标准合并替代标签，重算 precision。

**做了什么**：

- 用户同意 5 个改判：rank 4、5、7、13、18 改为 1。
- 把 proposal 合并进 `data/labels/replacement_review.csv`，保留用户原备注，补全 20 对理由。
- 重算 `data/labels/replacement_metrics.json`。
- 更新 README、PLAN、IDEAS、DECISIONS、PITFALLS。

**命令**：

```bash
uv run python scripts/evaluate_replacements.py --out data/labels/replacement_metrics.json
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 9/20 有效：rank 1 Cryptocurrency→Blockchain、4 Machine translation→Language model、5 Machine translation→Transformer、7 Cryptocurrency→Smart contract、9 Distributed learning→Federated learning、10 Query language→SQL、11 Utility computing→Edge computing、13 Residual neural network→Pruning、18 Static analysis→Malware。
- precision@10 = 0.600，precision@20 = 0.450。
- 27 个测试通过，demo 七页 0 异常。

**踩坑**：

- 标准从“严格/宽泛混合”改成“焦点转移”，precision 从 0.30/0.20 到 0.60/0.45。不是模型变好，是口径变了；海报必须写清楚标准。
- 9 对最初由 AI 补判，5 对讨论后改判，最终人工确认；报告写“1 人 + AI 辅助复核”，不是双人独立标注。
- 焦点转移标准偏宽，严格同功能替换会低很多；不要和别的系统直接比。

**下一步**：

- 提交并推送。
- 最后做海报和两分钟讲稿。

**AI 交互**：

- 关键提示：用户说“同意，我都同意。可以解释就行。”
- 输出采纳/拒绝：采纳全部 5 个改判；保留用户原备注；在文档里写清标准变化和标注人。

**Commit**：589e5a1

## W-20261126-11 · 2026-11-26 · 会话 01（续）

**目标**：实现 A：用出生后前三年的特征预测 M5 的五类生命周期。

**做了什么**：

- 新增 `configs/m7.json`：早期窗口 3 年、最少 5 篇、最大出生年 2018、训练 ≤2012、测试 2013-2018。
- 新增 `src/concept_life/early.py`：早期特征、softmax 回归、class weight、macro-F1、混淆矩阵、分层切分。
- 新增 `scripts/m7_early.py`：同分布 5 折和按出生年份切分，写 `runs/m7/early_metrics.json` 和 `data/processed/early_predictions.csv`。
- 新增 `tests/test_early.py`：早期特征不读未来、softmax 能学、macro-F1，测试从 27 到 30。
- `dashboard.py` 和 `app.py` 增加“早期预测”页：指标卡、混淆矩阵、按类指标、测试例子。
- `scripts/smoke_demo.py` 覆盖八个页面。

**命令**：

```bash
uv run python scripts/m7_early.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 1,333 个概念有早期特征。
- 同分布 5 折：accuracy 0.656 ± 0.022，macro-F1 0.482 ± 0.026，多数类 0.476。
- 按出生年份：训练出生 ≤2012 共 365 个，测试 2013-2018 共 968 个；accuracy 0.666，macro-F1 0.455，多数类 0.073。
- 昙花一现 F1 0.78，新兴型召回 0.35，衰退型 F1 0.49，爆发后衰退 F1 0.40，复活型测试只有 4 个，F1 0.15。
- 30 个测试通过，demo 八页 0 异常。

**踩坑**：

- M5 的五类标签有观察窗口偏差，晚出生的概念更容易被标成新兴型/昙花一现。按出生年份切分时，训练集多数类是衰退型，测试集多数类是昙花一现，多数类基线只有 0.073。这个切分是压力测试，不是普通随机切分。
- 早期特征只用 birth 到 birth+2，`tests/test_early.py` 专门验证未来年份不会改变特征。
- 复活型测试只有 4 个，按类 F1 不稳定，不能单独下结论。
- 类型标签来自 M5 聚类，是描述性的，不是现实命运；海报要写“预测生命周期类型”，不要写“预测概念会不会成功”。

**下一步**：

- 提交并推送。
- 最后做海报和两分钟讲稿。

**AI 交互**：

- 关键提示：用户说“先做 A”。
- 输出采纳/拒绝：采纳 5 折 + 出生年份双评估；没有直接用五类标签做随机切分就宣称效果好，而是把时间切分的类别漂移一起报告。

**Commit**：0870a86

## W-20261126-12 · 2026-11-26 · 会话 01（续）

**目标**：实现 B：共现图、Louvain 社区发现、桥接概念和研究地图页。

**做了什么**：

- `uv add networkx`，装到 3.6.1，`pyproject.toml` 和 `uv.lock` 更新。
- 新增 `configs/m8.json`：top 500 概念、边支持度 5、Louvain 分辨率 1.0、地图 top 300、每节点 6 条边。
- 新增 `src/concept_life/community.py`：Louvain 社区发现和 betweenness 桥接分数。
- 新增 `scripts/m8_map.py`：建共现图、跑社区、裁剪地图、写节点/边/总结。
- 新增 `tests/test_map.py`：Louvain 两个块、桥接节点 betweenness 最高，测试从 30 到 32。
- `dashboard.py` 和 `app.py` 增加“研究地图”页：社区着色地图、社区表、桥接榜。
- `scripts/smoke_demo.py` 覆盖九个页面。

**命令**：

```bash
uv add networkx
uv run python scripts/m8_map.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 500 个节点、17,661 条边、8 个社区，modularity 0.328。
- 地图画 300 个节点、1,537 条边。
- 社区大致对应云/系统、ML/CV、软件、图/嵌入、数据库/搜索、概率/因果等。
- 桥接榜前面是 Set (abstract data type)、Process (computing)、Artificial neural network、Scalability、Graph、Benchmark (surveying) 等，很多是泛概念。
- 32 个测试通过，demo 九页 0 异常。

**踩坑**：

- 全图 500 节点、17,661 条边，直接画会糊。地图只画 top 300，每个节点保留最强 6 条边。
- Louvain 有随机性，固定 seed=42；社区编号按大小和最小节点 id 排序。
- betweenness 偏向 hub，前面很多是泛概念，不是真正的跨领域桥梁。这是概念标签噪声，不能包装成“跨领域概念”。
- 当前社区是静态全语料，没有做时间演化。时间滑块和社区匹配是下一步。

**下一步**：

- 提交并推送。
- 最后做海报和两分钟讲稿。
- 如果还有时间，做社区时间演化（I-009 的未完成部分）或地图时间滑块（I-012 的未完成部分）。

**AI 交互**：

- 关键提示：用户说“先推仓库，再做 B”。
- 输出采纳/拒绝：采纳“top 500 建图、top 300 画图、每节点 6 条边”的裁剪方案；没有把 betweenness 高的泛概念包装成真正的桥梁。

**Commit**：54855e6

## W-20261127-01 · 2026-11-27 · 会话 02

**目标**：做一个独立的交互研究地图原型，验证“流动、拖动、点击节点聚焦、邻居按关系放大、点击空白退出”的交互，再决定是否接进 demo。

**做了什么**：

- 下载 D3 7.9.0 到 `experiments/d3.v7.min.js`，本地加载，不依赖网络。
- 新增 `scripts/build_map_html.py`：读 M8 的节点、边、社区总结，生成内嵌数据的 `experiments/map_interactive.html`。
- 力导向布局：拖动节点、滚轮缩放、拖动画布。
- 点击节点聚焦：节点放大 3.4 倍，直接邻居按边权放大，其他节点变暗，邻居被轻量“聚焦力”拉近。
- 点击空白退出聚焦；按钮支持重置视图、重新布局、显示或隐藏全部标签。
- 支持 `?focus=<concept_id>`，方便截图和演示。
- 用 headless Edge 生成初始图和 Transformer 聚焦截图，确认交互和视觉效果。
- 新增 `experiments/README.md`，`.gitignore` 忽略生成的 HTML 和截图，保留生成器和 D3。

**命令**：

```bash
uv run python scripts/build_map_html.py
# 浏览器打开 experiments/map_interactive.html
```

**结果**：

- 300 个节点、1,537 条边。
- 初始图比 Streamlit 静态图散得开，标签只显示 top 9，边更淡。
- 聚焦 Transformer：它变大、变深色描边、有光晕；9 个直接邻居按边权放大；其他节点几乎消失；底部显示“聚焦：Transformer · 社区 1 · 9 个直接邻居”。
- 交互原型还没有接进 Streamlit demo。

**踩坑**：

- 初始力导向图仍然偏密，靠裁剪边和减少标签解决；聚焦模式是主要阅读方式。
- 聚焦只用缩放不够明显，加了放大 3.4 倍、邻居按权重放大、其他节点变暗、raise 到最上层、轻量聚焦力。
- 生成 HTML 内嵌了 300 个节点数据，不适合进 git；生成物和截图都 gitignore，只提交生成器和本地 D3。
- 本地 D3 是 274KB 的第三方库，保留版权头；海报演示离线也能用。

**下一步**：

- 用户确认交互和视觉后，再决定是否替换 `app.py` 的研究地图页。
- 最后做海报和两分钟讲稿。

**AI 交互**：

- 关键提示：用户说“这个地图看上去还不错，但是有点太密集了不好直观的看出联系，能不能做成那种可以流动，拖动的地图，点击某个节点能将他放大，然后对应的接近的节点也会按照关系等比例放大，可以拖动，点击空白处又退出？你可以不用直接将他放到我们的demo中，而是先单独做一个例子，然后感觉不错再替换。”
- 输出采纳/拒绝：采纳“独立 HTML 原型 + 本地 D3 + 力导向 + 点击聚焦”的方案；没有直接改 Streamlit demo。

**Commit**：0c59186

## W-20261127-02 · 2026-11-27 · 会话 02（续）

**目标**：修复聚焦节点被图例挡住的问题，生成单文件版，推仓库。

**做了什么**：

- 发现 Transformer 在图上 x=0.82，聚焦时被右侧图例覆盖。
- 聚焦时隐藏图例，自动把视野平移到“节点 + 邻居”的包围盒；点击空白恢复原视野和图例。
- 新增 `scripts/build_map_standalone.py`，把 D3 内联，生成 `experiments/map_standalone.html`，442KB，双击即可打开。
- 新增 `scripts/build_map_artifact.py`，生成 Artifact 版；Artifact 发布会话认证被 `ANTHROPIC_AUTH_TOKEN` 挡住，没有重试。
- 用 headless Edge 重新截图，确认 Transformer 聚焦后居中、9 个邻居可见、图例隐藏。
- 仓库推送 `7e531b6..91df532`。

**命令**：

```bash
uv run python scripts/build_map_html.py
uv run python scripts/build_map_standalone.py
uv run python scripts/build_map_artifact.py
```

**结果**：

- 聚焦 Transformer 时，视野自动居中，节点和 9 个邻居放大，其他节点压暗，图例隐藏。
- 点击空白恢复原视野和图例。
- 单文件版 442KB，D3 内联，不依赖网络。
- Artifact 版已生成，但当前会话不能发布。

**踩坑**：

- 聚焦节点可能靠近图例或被图例覆盖，只放大不够；必须隐藏图例并自动平移。
- 单文件版内嵌 300 节点数据，数据更新后要重新生成；这个文件是有意提交的分享版。
- Artifact 发布需要 claude.ai 登录；当前 token 会一直拒绝，不能重试。

**下一步**：

- 用户确认交互后，决定是否接进 Streamlit 研究地图页。
- 最后做海报和两分钟讲稿。

**AI 交互**：

- 关键提示：用户说“帮我上传一下吧”。
- 输出采纳/拒绝：仓库已推送；Artifact 不能发布，改为生成单文件版并提交，给用户一个可直接分发的 HTML。

**Commit**：f61b036

## W-20261127-03 · 2026-11-27 · 社区图可读性

**目标**：运行独立原型，改善总览的社区辨识度和聚焦视图的标签重叠。

**改动**：总览按已有社区排列节点，把导航和详情移到画布旁。总览默认展示主要连线，提供概念搜索和社区筛选。概念邻域在画布上展示最多 12 个邻居，侧栏按共同出现的论文数列出该节点在地图内的全部邻居。单文件版沿用原版内嵌数据。

**验证**：浏览器总览显示 300 个节点、8 个社区、261 条主要连线，切换后显示全部 1,537 条线。社区 1 的节点和右侧列表均为 80 项。Transformer 邻域显示 9 个邻居，Artificial neural network 的右侧列出 132 个邻居，画布显示前 12 个。验证了搜索、拖动、缩放和返回总览。脚本核对改版前后的内嵌数据完全一致。

**AI 交互**：用户请 Codex 运行队友的独立社区图并评估视觉效果。Codex 提出并实现社区分组、减少默认连线、按强度展示邻居的改版，在本地浏览器检查交互。

**用户反馈后的调整**：用户希望沿用原力导向地图，并明显减少可见节点。改版以原型为基础，默认每个社区显示一个代表概念。聚焦默认只展开最强的五个邻居，完整图和全部邻居可按需展开。图例移至画布外，标签避让视口边缘和其他标签。浏览器核对精简图 8 个节点，完整图 300 个节点和 1,537 条边。Cloud computing 聚焦默认显示 5 个邻居，可展开全部 51 个。32 个单元测试通过，内嵌图数据与原版一致。

**可读性调整**：根据用户反馈放大精简图节点，常规标签改为 15 px，聚焦主标签改为 18 px。对原力导向位置增加局部间距，标签按实际屏幕空间避让。验证精简总览的 8 个节点和 8 个标签，以及两组各含 6 个节点的邻域无重叠或裁切。32 个单元测试通过。

**完整图演示版**：首屏 300 个节点保留社区色，8 个代表概念有标签，默认无数据连线。悬停显示最多 8 条主要连线。点击时以原坐标为基础做缩放动画，默认聚焦中心和最强的 5 个邻居，其余节点以浅灰小点作参照。浏览器验证了总览 300 个节点和 8 个标签，悬停 8 条连线，Cloud computing 聚焦 6 个高亮节点且原节点坐标一致，退出以及切换精简图均正常。

## W-20261127-04 · 2026-11-27 · 接入交互地图

**目标**：把小组确认的交互版本接入 Streamlit 的研究地图页，保留可离线分享的单文件快照。
**改动**：两个入口共用模板和渲染器，Streamlit 使用当前本地 M8 数据。保留社区表和桥接概念榜。
**验证**：`uv run --locked python scripts/m8_map.py` 用本地样本生成 23 个地图节点、61 条地图边、5 个社区。`uv run --locked python -m unittest discover -s tests -q` 的 32 个测试通过，`uv run --locked python scripts/smoke_demo.py` 的 9 页均为 0 异常。浏览器确认 Streamlit 嵌入图显示 23 个节点，切换精简图显示 5 个，点击 Cloud computing 聚焦最强的 5 个邻居。独立文件保留原有 300 节点的图数据。
**踩坑**：独立文件带有固定快照，直接嵌入会让地图和当前 M8 统计不一致。改为读取同一批本地产物后再渲染。
**下一步**：社区时间演化和时间滑块可独立迭代。
**AI 交互**：用户确认同伴同意新版，要求完成集成并上传。Codex 复用模板，接入 Demo，运行自动化测试并实测浏览器交互。

**Commit**：d1b738b

## W-20261129-01 · 2026-11-29 · 会话 03

**目标**：实现 I-007 链路预测：用 T 年以前的共现图预测 T+1 到 T+2 年新出现的概念连接。

**做了什么**：

- 新增 `configs/m9.json`：三个时间窗 2016/2018/2020、horizon 2 年、训练和未来边支持度 ≥3、负样本 1:10。
- 新增 `src/concept_life/link.py`：时间累计边、负采样、CN、AA、RA、PA、Jaccard、随机基线、AUC、AP、precision@k。
- 新增 `scripts/m9_link.py`：三个窗口评估，输出 `runs/m9/link_metrics.json` 和 `data/processed/link_predictions_2020.csv`。
- 增加 `--core` 模式：用 `configs/queries.json` 的 170 个查询匹配出 66 个干净 CS 概念，生成核心子集指标和预测表。
- `dashboard.py` 和 `app.py` 增加“链路预测”页：全部 500 概念 / 核心 CS 概念切换、预测器指标、2020 top 预测、每窗口指标。
- 新增 `tests/test_link.py`：AUC、AP、共享邻居优先，测试从 32 到 35。
- `scripts/smoke_demo.py` 覆盖十个页面。

**命令**：

```bash
uv run python scripts/m9_link.py
uv run python scripts/m9_link.py --core --metrics runs/m9/link_metrics_core.json --predictions data/processed/link_predictions_core.csv
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 全部 500 概念：Resource Allocation 平均 AUC 0.850、AP 0.415、precision@20 0.933；AA 0.845/0.419；CN 0.837；随机 0.507。
- 核心 66 个 CS 概念：RA AUC 0.790、AP 0.322、precision@20 0.467；随机 0.476。
- 35 个测试通过，demo 十页 0 异常。

**踩坑**：

- 全部 500 概念的指标很高，但 top 边被 `Function (biology)`、`Context (archaeology)`、`Process (computing)` 这类标签噪声占据，不能直接当海报例子。
- 核心 66 个 CS 概念的例子更可读，但指标更低；两套结果都要报，不能只挑高的。
- 负样本按 1:10 采样，AP 对比例敏感；不能和别的负采样比例直接比。
- 未来边支持度 ≥3，低于 3 的未来边被当成负样本，有标签噪声。

**下一步**：

- 更新 README、PLAN、IDEAS、PITFALLS、DECISIONS。
- 提交并推送。
- 最后做海报和两分钟讲稿；社区时间演化和地图时间滑块作为可选扩展。

**AI 交互**：

- 关键提示：用户说“我们已经改好了，可以放入了。现在，我们推进下一个 idea 吧”。
- 输出采纳/拒绝：选择 I-007 链路预测，因为它和趋势预测互补、不依赖新数据；保留全部 500 和核心 66 两套结果，没有只挑指标高的一套。

**Commit**：eb40a36

## W-20261129-02 · 2026-11-29 · 会话 03（续）

**目标**：实现 I-009 社区演化：2010/2015/2020 三个累计快照，Louvain 社区按 Jaccard 匹配，输出出生、延续、合并、分裂、死亡。

**做了什么**：

- 新增 `configs/m10.json`：快照年 2010/2015/2020、边支持度 5、匹配阈值 0.15、Louvain 参数。
- 新增 `src/concept_life/evolution.py`：Jaccard、相邻快照社区匹配、事件标记。
- 新增 `scripts/m10_evolution.py`：三个累计图、Louvain、事件表、summary。
- 新增 `tests/test_evolution.py`：Jaccard、合并/分裂、出生/死亡，测试从 35 到 38。
- `dashboard.py` 和 `app.py` 增加“社区演化”页：社区数量/modularity 图、过渡切换、事件柱状图、事件表、每快照 top 社区。
- `scripts/smoke_demo.py` 覆盖十一个页面。

**命令**：

```bash
uv run python scripts/m10_evolution.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 2010：248 节点、447 边、33 社区，modularity 0.792。
- 2015：399 节点、1,522 边、16 社区，modularity 0.643。
- 2020：499 节点、9,853 边、9 社区，modularity 0.386。
- 2010→2015：延续 30、分裂 1、死亡 13、合并 5。
- 2015→2020：延续 14、分裂 2、死亡 5、合并 4。
- ML/CV 社区从 43 个成员增到 121 个；云/系统社区合并。
- 38 个测试通过，demo 十一页 0 异常。

**踩坑**：

- 节点宇宙固定为全语料 top 500，所以“出生”会低估；主信号是合并，不是出生。
- 社区编号每个快照独立，不能直接按编号追踪；必须用 Jaccard 匹配。
- modularity 从 0.79 降到 0.39，同时图从 447 条边涨到 9,853 条，密度变化也会压低 modularity，不能直接说社区质量下降。
- 社区 top 概念仍有泛概念标签，事件是描述性的。

**下一步**：

- 更新 README、PLAN、IDEAS、PITFALLS、DECISIONS。
- 提交并推送。
- 最后做海报和两分钟讲稿；地图时间滑块作为可选扩展。

**AI 交互**：

- 关键提示：用户说“我手动传上去了，下面做下一个 idea”。
- 输出采纳/拒绝：选择 I-009 社区演化，复用 M8 的图和 Louvain；固定节点宇宙，明确说明出生被低估，没有把合并包装成研究领域正式合并。

**Commit**：dd8c194

## W-20261129-03 · 2026-11-29 · 会话 03（续）

**目标**：实现 I-008 时间感知检索：同一个查询在 2010/2015/2020 的图里扩展词怎么变。

**做了什么**：

- 新增 `configs/m11.json`：10 年窗口、16 个具体 CS 查询、边支持度 3、PMI、top 10。
- 新增 `src/concept_life/time_search.py`：年代图、PMI、邻居排序、精确概念匹配。
- 新增 `scripts/m11_time_search.py`：生成 `data/processed/time_aware_expansions.json`。
- `dashboard.py` 和 `app.py` 增加“时间感知检索”页：查询选择、两个年份对比、扩展词表和新增/消失/共同。
- 新增 `tests/test_time_search.py`：PMI、邻居排序、精确匹配、年代图过滤，测试从 38 到 42。
- `scripts/smoke_demo.py` 覆盖十二个页面。

**命令**：

```bash
uv run python scripts/m11_time_search.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- RNN 2010 只扩到 Artificial neural network，2020 扩到 LSTM、Reservoir computing。
- SVM 从 kernel method、quadratic programming 扩到 structured SVM、Naive Bayes。
- Cryptography 从 public-key、financial cryptography 扩到 post-quantum cryptography、cryptographic primitive。
- Machine translation 从评估和软件可用性扩到 BLEU、example-based MT。
- Random forest 从 ensemble、boosting 扩到 gradient boosting、AdaBoost。
- Knowledge graph、CNN、GAN、federated learning、object detection 在 2010 没有邻居。
- 42 个测试通过，demo 十二页 0 异常。

**踩坑**：

- `Machine learning`、`Database`、`Data mining` 这些 level 0/1 泛概念在 M1 的 level ≥2 过滤里不存在；模糊匹配会把 `machine learning` 随机映射到 `Boosting (machine learning)` 或 `Extreme learning machine`，因为候选 set 的迭代顺序受 Python 哈希随机化影响。
- 修复：候选按概念总量降序排序，只接受精确匹配；模糊匹配阈值从 0.5 提到 0.8。demo 查询换成 16 个确实存在的具体概念。
- 5 年窗口对 2010 太稀疏，很多查询为空；改成 10 年窗口。空列表是年代信息，不是 bug。
- PMI 在支持度 3 的小样本上不稳定；同时显示支持度，不要只看 PMI。

**下一步**：

- 更新 README、PLAN、IDEAS、PITFALLS、DECISIONS。
- 提交并推送。
- 功能到此收口；开始海报和两分钟讲稿。

**AI 交互**：

- 关键提示：用户说“继续，先做功能，后续我们会选择一些最值得我们展示的展示”。
- 输出采纳/拒绝：选择 I-008；发现并修复模糊匹配不确定性；没有调用 Acemap，只做图上的查询扩展。

**Commit**：7fcf7c1

## W-20261129-04 · 2026-11-29 · 会话 03（续，分支 feature/map-time-slider）

**目标**：实现 I-012 的时间滑块地图：先在 2010/2015/2020 三个累计快照上，看研究地图的节点和边怎样长出来、早期小组怎样并进 2020 社区；W-05 已扩展为 2010-2020 逐年。

**做了什么**：

- 新建分支 `feature/map-time-slider`，不改已有的「研究地图」页，新增独立「时间地图」页。
- 新增 `configs/m12.json`：快照年 2010/2015/2020、边支持度 5、Louvain resolution 1.0、seed 42。
- 新增 `scripts/m12_time_map.py`：读 M8 的 top 300 节点坐标和社区摘要，在固定节点宇宙上生成累计快照；W-04 先做 2010/2015/2020 三档，W-05 扩展为 2010-2020 逐年。每年重新跑 Louvain，输出节点、边、当年社区数、modularity。
- 新增 `experiments/time_map_template.html`：固定布局、固定 2020 社区颜色、年份滑块、播放、点击聚焦、空白退出、拖动、缩放、图例当前节点数、`?year=` 深链接。
- 新增 `research_map.render_time_map_html` 和 `scripts/build_time_map.py`：Streamlit 内联 D3；同时生成本地单文件版。
- `dashboard.py` 增加 `load_time_map`，`check_artifacts` 增加快照文件；`app.py` 增加“时间地图”页。
- `tests/test_time_map.py`：渲染器、缺字段、D3 内联、快照输入读取和论文过滤；测试从 42 到 47。
- `scripts/smoke_demo.py` 覆盖十三个页面。

**命令**：

```bash
uv run python scripts/m12_time_map.py
uv run python scripts/build_time_map.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 2010：158 节点、283 条边、19 个当年社区，modularity 0.721。
- 2015：260 节点、1,084 条边、12 个当年社区，modularity 0.588。
- 2020：300 节点、7,294 条边、8 个当年社区，modularity 0.346。
- 浏览器验证：初始 2010 显示 158 节点/283 边/14 个标签；滑块到 2020 显示 300/7,294；点击 Cloud computing 聚焦后 168 个节点压暗、131 条关联边可见，点击空白恢复；播放从 2010 走到 2015；控制台无错误。
- 47 个测试通过，demo 十三页 0 异常。

**踩坑**：

- 2020 年 7,294 条边在固定透明度下是一团灰雾；改成按边数动态降低透明度（`1.8 / sqrt(边数)`，再按支持度微调），2010 年仍保持可读。
- 标签最初直接放在节点组里，后画的节点圆会盖住先画的标签；改成单独的 `labels` 层，始终在所有节点之上。
- 标签贪心避让按投影后的像素框计算；只按每个 2020 社区取前两个候选，避免 300 个标签互相压。
- 时间地图的 2010 节点数少于 M10，因为节点宇宙是 M8 top 300 且只保留有边的节点；不能拿两套社区数直接比较。
- 颜色固定为 2020 社区，不是当年社区；页面和图例都要写清楚，否则会被误读。

**下一步**：

- 更新 README、PLAN、IDEAS、PITFALLS、DECISIONS。
- 在分支上提交并推送；是否合并 main 由用户决定。
- 海报和两分钟讲稿仍未做。

**AI 交互**：

- 关键提示：用户问“地图时间滑块是什么？”，随后说“要做，在新的branch上做”。
- 输出采纳/拒绝：选择独立页面而不是改造现有模板，避免破坏已经接入的研究地图；用固定 2020 布局和颜色换取可跟踪性，把动态社区换色留作后续。浏览器交互验证发现并修复了边过密、标签被节点覆盖两个问题。

**Commit**：4f1b393

## W-20261129-05 · 2026-11-29 · 会话 03（续，分支 feature/map-time-slider）

**目标**：把时间地图从 2010/2015/2020 三档补成 2010 到 2020 每年一档。

**做了什么**：

- `configs/m12.json` 的 `time_map.years` 改成 2010 到 2020 的 11 个年份。
- `scripts/m12_time_map.py` 重新生成 11 个累计快照；节点宇宙仍是 M8 top 300，布局和 2020 社区颜色不变。
- `experiments/time_map_template.html` 的滑块 `max` 改为按 `years.length` 动态设置；播放间隔在超过 6 档时改成 900 毫秒。
- `app.py` 顶部统计从 11 列改成 2010/2015/2020 三列，并显示“共 11 个累计快照”。
- 更新 README、PLAN、IDEAS、DECISIONS、PITFALLS、experiments/README 的年份口径。
- 新增 P-068：逐年社区数上下跳是每年独立 Louvain 的结果，不是 M10 的社区分裂事件。

**命令**：

```bash
uv run python scripts/m12_time_map.py
uv run python scripts/build_time_map.py
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_demo.py
```

**结果**：

- 2010：158 节点 / 283 边 / 19 社区 / 0.721。
- 2011：182 / 355 / 19 / 0.705。
- 2012：196 / 435 / 20 / 0.691。
- 2013：221 / 547 / 20 / 0.676。
- 2014：244 / 755 / 16 / 0.634。
- 2015：260 / 1,084 / 12 / 0.588。
- 2016：274 / 1,533 / 11 / 0.535。
- 2017：290 / 2,371 / 9 / 0.474。
- 2018：297 / 3,543 / 7 / 0.421。
- 2019：299 / 5,221 / 7 / 0.375。
- 2020：300 / 7,294 / 8 / 0.346。
- 快照 JSON 约 2.0 MB，单文件 HTML 约 2.3 MB，仍在页面限制内。
- 浏览器验证了 2013、2017、2020 和 390 像素手机宽度；11 个年份刻度没有重叠。2010 到 2020 的滑块、播放、聚焦、空白退出都正常，控制台无错误。
- Streamlit iframe 内显示 2010、11 个刻度和三列统计；47 个测试通过，13 个页面冒烟 0 异常。

**踩坑**：

- 滑块 `max` 原来硬编码为 2，补到 11 档后只能拖到 2012；改成按 `years.length - 1` 动态设置。
- 顶栏如果按年份数生成 11 列，每列太窄；改成只显示 2010/2015/2020 三个代表年份，其余年份看地图内滑块。
- 播放原来固定 1700 毫秒，11 档要 17 秒；超过 6 档时改成 900 毫秒。
- 2014 的 16 个社区比 2013 的 20 个少，2019 的 7 个到 2020 的 8 个又多一个；这是每年独立 Louvain 的重新划分，不能当社区合并或分裂讲。
- 11 个 4 位年份刻度在 390 像素宽度仍能放下；如果以后扩到 20 档，需要改成隔年显示。

**下一步**：

- 提交并推送 `feature/map-time-slider`。
- 海报和两分钟讲稿仍未做；如果时间够，再考虑把颜色改成按 Jaccard 链式追踪的当年社区。

**AI 交互**：

- 关键提示：用户说“补逐年吧”。
- 输出采纳/拒绝：选择补齐 2010 到 2020 的每一年，而不是扩展到 2005 或 2023；保持原来的 2010/2015/2020 三个锚点，避免引入更早的稀疏年份和 2021 之后的索引滞后。发现并修复滑块上界、11 列统计和播放过慢三个问题。

**Commit**：d7d56dc

## W-20261130-01 · 2026-11-30 · 会话 03（分支 feature/demo-polish）

**目标**：参考 `scholar_rag_demo.mp4` 的视觉组织，把 13 个并列页面组合成以概念为中心的 demo，而不是只换颜色。

**做了什么**：

- 新建 `feature/demo-polish` 分支。
- 新增 `src/concept_life/ui.py`：深色视觉系统、品牌侧栏、hero、story 组件和全局 CSS。
- 新增 `.streamlit/config.toml`：深色主题、紫色主色。
- 新增“概念工作台”：选一个概念，组合时间线、事件、生命周期类型、社区位置、地图邻居、替代候选、时间感知扩展和链路预测。
- 把导航收敛为五个工作区：总览、概念工作台、研究版图、预测与验证、数据与方法；原来的详细功能收进对应 tab。
- 研究版图包含地图、时间地图、生命周期类型、社区演化、时间感知检索；预测与验证包含上升与替代、早期预测、替代复核、趋势回测、链路预测。
- 地图和分时地图模板改成深色表面，和应用一致；保留原来的布局和交互。
- 所有页面函数增加 `show_header` 参数，tab 内隐藏重复的页面大标题。
- 更新 smoke 测试为五个工作区。

**结果**：

- 47 个单元测试通过，五个工作区 AppTest 均为 0 异常。
- 浏览器验证：总览、概念工作台、研究版图、预测与验证都能正常渲染；概念工作台默认 Transformer，显示 969 篇、峰值 2022、4.93%、新兴型、社区 1；社区 tab 显示地图位置和邻居；预测页 tab 不再出现重复大标题。
- 参考视频的深色底、品牌渐变、侧栏、胶囊控件和卡片层级已吸收，但没有照搬聊天界面。

**踩坑**：

- Streamlit 默认白底和 Altair 默认浅色图表会和深色 CSS 冲突；Altair 图表改用透明背景和自定义轴色。
- 地图 iframe 原本是浅色，嵌在深色应用里像一块白板；已给两个地图模板加暗色覆盖。
- tab 内调用旧页面函数会出现重复 `st.title`；用 `show_header=False` 处理。
- Streamlit 的 `Deploy` 在 `[data-testid="stAppToolbar"]`，不是 `stToolbar`，选择器要按实际 DOM 写。

**下一步**：

- 把扩量语料的 338k 结果接入概念工作台（需要数据目录切换）。
- 海报和两分钟讲稿素材从“概念工作台”的主线取。

**AI 交互**：

- 关键提示：用户说“你可以阅读scholar_rag_demo，来看看怎么样让demo更加美观”，随后明确“我们的功能要组合起来，而不是各自为战”。
- 输出采纳/拒绝：吸收参考视频的视觉系统；没有照搬聊天形态；把组合落到“概念工作台 + 5 个工作区”，而不是只加 CSS。

**Commit**：db30af7

## W-20261130-04 · 2026-11-30 · 会话 03（main，A1 poster）

**目标**：按课程要求做一版 A1 竖版 poster，突出“概念生命周期 + 组合式 demo”，不堆模块清单。

**做了什么**：

- 新增 `poster/poster.html`：A1 594 × 841 mm，三栏布局；深色 header、浅色内容区、深色 closing band。
- 内容主线：Problem → Data & pipeline → Event detection → Lifecycle types → Replacement & forecast → Evaluation → Research map → Concept workbench → Lessons → Reproduce / AI collaboration / Next。
- 生成 `assets/transformer_timeline.svg`、`assets/map.png`、`assets/workbench.png`、`assets/repo_qr.png`。
- 用 Playwright 渲染 `poster/poster.pdf`（单页 A1）和 `poster/poster_preview.png`（2245 × 3179）。
- 新增 `poster/README.md`，记录文件、重渲染、打印和改稿检查。
- README 的 M4 状态更新为“A1 poster 已做”，并加入海报目录。

**结果**：

- PDF 1 页，MediaBox 1684.08 × 2385.12 pt，对应 594 × 841 mm。
- 海报主数字使用 42k 主数据：42,460 篇、10,957 个概念、3,003 个事件、30 对替代候选、8 个社区、RA AUC 0.850。
- 338k 扩量只作为“Scale check”写在 lessons，不替换主结果。
- 海报包含 GitHub 二维码和离线 demo 入口。

**踩坑**：

- A1 是固定高度，内容不够时底部会留白；第一版三栏内容只占约 60%，后来增加 bottom cards 和 closing band。
- 直接把 bottom cards 拉满高度会在卡片内部留下大块空白；改成内容自适应 + closing band 吸收剩余高度。
- Chromium 的 PDF 页面数要用 pypdf 检查，不能只看文件大小。

**下一步**：

- 按打印店要求检查出血/边距；当前 12 mm 页边距，内容未出血。
- 两分钟讲稿还没做；海报上的数字和 demo 页面要最后核对一遍。

**AI 交互**：

- 关键提示：用户说“切回main 帮我做一版poster”。
- 输出采纳/拒绝：选择 A1 竖版、浅色内容区 + 深色 header/closing；没有把 13 个页面全部塞进海报，改为“问题—方法—证据—demo—限制”的叙事。

**Commit**：123507f

## W-20261130-05 · 2026-11-30 · 概念工作台问答与两层解读

**目标**：将用户确认的小样接入 Demo，并让问题直接找到对应的图和证据。

**实现**：默认进入 Transformer 的工作台，时间线标出首次出现、爆发和达峰。查询表单联动同页视图，白话解释和判断规则按需展开。邻居查询增加 Acemap 共标样例。

**验证**：在 42,460 篇论文主版数据上执行 AppTest 查询断言、`python -m unittest discover -s tests -q` 和 `python scripts/smoke_demo.py`。50 个单元测试通过，五个工作区零异常。核对了白话与规则切换、邻居、替代候选、指定年代、未知概念和无记录年份。浏览器验证自动选中「社区与邻居」。

**踩坑**：Transformer 与 Voltage 的 877 条共标记录中，有多篇标题明确讨论视觉或语言模型。解释区标明结果是标签共现，并附共标论文示例供核对。

**AI 交互**：用户确认加入分层解读，希望前端减少功能分散并用具体示例说明。Codex 完成查询到证据的本地原型和验证。

**Commit**：44dbe69

## W-20261130-06 · 2026-11-30 · 概念问答快捷入口

**目标**：让读者在输入前就能识别工作台支持的问题。

**实现**：先选择概念，再点击六种证据入口，也可直接输入。无法解析时提示可查问法，避免清空当前结果。增加「火起来」的爆发事件问法。

**验证**：51 个单元测试通过，五个工作区零异常。AppTest 验证空输入和作者问题会保留之前的答案。浏览器验证「关键事件」能直接打开白话解释，提交作者问题后显示建议和当前结果。

**AI 交互**：用户指出自由输入容易超出范围。Codex 加入可点击选项、输入说明和可恢复提示。

**Commit**：bddc91e

## W-20261130-07 · 2026-11-30 · 增加首次访问引导

**目标**：把已确认的首页小样接入正式 Demo，使首次访问者从一个案例理解项目。

**实现**：首页突出项目用途和一个示例入口。示例从主版数据绘制 Transformer 的曲线，图旁解释占比、爆发和达峰。工作台增加术语说明。两个后续按钮分别打开概念选择器和共现邻居。

**验证**：51 个单元测试通过，首页、引导示例及五个工作区冒烟均为零异常。AppTest 覆盖返回首页、换概念、继续探索和术语说明。浏览器确认首页、Transformer 的 10 到 55 篇、共现解释，以及返回首页。

**AI 交互**：用户确认首页小样，要求接入正式 Demo 并添加专业术语的简单注释。Codex 复用已有图表与检测数据，并检查完整引导路径。

**Commit**：52fbf5d

## W-20261130-08 · 2026-11-30 · 把研究版图和预测接入新手引导

**目标**：让首次访问者通过同一个概念理解三种可用的分析方式。

**实现**：新增三步进度、前后切换和短动效。研究版图选取编码器、语言模型、机器翻译三条共现边作为例子。预测步骤让用户揭晓未来样本，并显示当窗前 20 的结果。

**验证**：51 个单元测试通过，三步引导、首页及五个工作区均零异常。AppTest 核对编码器的 208 篇，知识图谱与 Transformer 的 9 篇，2020 核心概念窗口前 20 命中 8 对，以及返回和换概念。浏览器检查版图和揭晓操作。

**AI 交互**：用户转述同伴建议并询问如何改进。Codex 用主版预计算数据串起三步引导，加入术语白话解释与进度提示。

**Commit**：c356b35

## W-20261130-09 · 2026-11-30 · 恢复首页按钮配色

**目标**：恢复「带我看一个例子」原来的深底浅字。

**实现**：首页按钮沿用全局深色按钮样式。

**验证**：三步引导、首页和五个工作区冒烟均无异常。浏览器截图确认首页按钮恢复深底浅字。

**AI 交互**：用户指出浅色底和按钮文字过近。Codex 恢复首页原配色并验证实际画面。

**Commit**：0b277ab

## W-20261130-10 · 2026-11-30 · 提高所有引导按钮的对比度

**目标**：使首页和三步引导的按钮文字清楚，底色和边框容易辨认。

**实现**：主按钮采用蓝底浅字，次按钮和解释开关采用灰蓝底浅字。两类都有浅边框。

**踩坑**：带提示气泡的按钮还有一层容器，直接子元素选择器会漏掉它。按钮中文文本的容器也需要显式继承文字颜色。

**验证**：三步引导、首页和五个工作区冒烟均无异常。浏览器截图确认首页、研究版图和预测步骤显示了主按钮、次按钮与解释开关的新配色。

**AI 交互**：用户指出问题出现在多处按钮，且深色按钮与页面背景太接近。Codex 调整共享样式并检查最后一步的工作台入口。

**Commit**：45dfe6f

## W-20261130-11 · 2026-11-30 · 首页研究版图预览与引导控件对齐

**目标**：让第一次打开 Demo 的人知道研究版图有什么用，并改善时间线解释框与下一步按钮的布局。

**实现**：从 M12 快照读取首末年份的有边节点数，首页说明共现连线并提供入口，直达「时间地图」。时间线步骤把解释开关与下一步排在同一行，统一高度和圆角。

**踩坑**：`st.expander` 的宽度参数不支持 `content`。将收起状态的宽度限制写在该引导区的样式中，展开时沿用原有容器布局。

**验证**：`python -m unittest discover -s tests` 跑完 51 个测试，结果 `OK`。`python scripts/smoke_demo.py` 的三步引导、首页与五个工作区均为 `0 exception(s)`。浏览器将年份从 2010 切到 2020，界面从 158 个概念更新为 300 个。解释开关与下一步的高度均为 42 像素，展开说明后仍可进入研究版图引导。

**下一步**：这版可直接在本地 Demo 试用。

**AI 交互**：用户转述同伴希望首页介绍研究版图，并截图指出两个控件比例不协调。Codex 增加版图预览、复用时间地图并调整控件布局。

**Commit**：a70fed8

## W-20261130-12 · 2026-11-30 · 用 Transformer 小图介绍研究版图

**目标**：让第一次打开 Demo 的用户能从首页看一个研究版图的例子，再决定是否看完整地图。

**实现**：首页与三步引导复用 Transformer 局部图，固定位置呈现 M12 快照中的机器翻译、编码器和语言模型，并提供两个年份对照和共标规则说明。

**踩坑**：本地 Streamlit 进程仍使用已导入的 `ui.py` 样式，重启演示进程后验证最终配色。年份选中态也显式覆盖了控件的 hover 样式。

**验证**：`python -m unittest discover -s tests` 输出 `Ran 51 tests`、`OK`。`uv run --active --no-sync python scripts/smoke_demo.py` 输出首页研究版图示例、三步引导、首页与五个工作区均为 `0 exception(s)`。实际页面默认 2018 年的机器翻译 8 篇、编码器 6 篇，切到 2020 年为 39、47 篇，并出现语言模型 42 篇。浏览器也核对了五篇门槛、返回首页、完整时间地图及三步引导的预测下一步。

**下一步**：在本地试用首页两个入口。

**AI 交互**：用户指出首页要让初次接触者看懂项目，要求研究版图像概念时间线一样先给容易理解的例子。Codex 将直达完整地图的按钮改为局部图示例，并保留页尾的深入入口。

**Commit**：38932df

## W-20261130-13 · 2026-11-30 · 首页全局研究版图引导

**目标**：给研究版图一个独立的新手示例，用整张时间地图介绍点、线、颜色和整体变化。

**实现**：新增「带我看研究版图」入口，复用原时间地图模板和布局，首次体验只提供两个年份的切换。示例显示两个快照的全部节点和连线，限制默认标签数。页尾可打开完整时间地图。

**验证**：`uv run --active --no-sync python -m unittest discover -s tests` 输出 `Ran 52 tests` 和 `OK`，`uv run --active --no-sync python scripts/smoke_demo.py` 中首页全局图、三步引导和各页均为 `0 exception(s)`。浏览器确认 2010 年渲染 158 个节点、283 条连线，2020 年渲染 300 个节点、7,294 条连线，2010 年的 158 个位置在 2020 年均保留。验证了两个首页入口和完整图的逐年滑块。

**下一步**：本地试用全局图的引导。

**AI 交互**：用户澄清同伴希望介绍全局图，并确认制作独立入口。Codex 复用真实时间地图，用首末两个快照解释怎样读图。

**Commit**：5c5c0eb

## W-20261130-14 · 2026-11-30 · 首页双尺度叙事设计

**目标**：记录“宏观社区地图 + 微观概念生命周期”两种首页方案，先不改代码。

**做了什么**：

- 新增 `docs/DEMO_NARRATIVE.md`：比较 A 同屏 Map + Inspector、B 线性叙事、C 线性外壳 + 最后互动三种方案。
- 在 `docs/IDEAS.md` 增加 I-016，状态 `design`。
- 明确当前首页的问题：`page_welcome` 是概念优先的 4 步，研究版图被降级成“Transformer 和谁一起出现”的一步；项目最初想看的两个尺度没有并列出现。

**结论**：

- 不推荐两张并列卡片，它会把“宏观和微观的关系”变成“请二选一”。
- A 同屏联动最像工具，适合现场互动，但叙事弱、需要地图点击回传。
- B 线性叙事最能讲清“为什么做这个项目”，适合两分钟讲稿和录屏，但两个尺度先后出现。
- 推荐 C：线性讲动机和两个尺度，最后一幕切到 Map + Inspector 自由探索；每一幕保留“直接看地图 / 直接看概念”的次要入口。

**下一步**：

- 先定 A/B/C，再改 `page_welcome`；不先写 UI。
- 如果选 C，需要决定地图点击用 D3 postMessage 还是 Altair 轻量地图做选择器。

**Commit**：879e7f6（合并前的本地提交信息沿用 W-13；本条目按合并后的编号记为 W-14）

## W-20261130-15 · 2026-11-30 · 首页三版视觉原型

**目标**：把三个 subagent 独立设计的首页方案落成可对比的静态原型，供人类选择，不接现有 app。

**产出**：

- `experiments/homepage_a.html/png/md`：Map + Concept Inspector 同屏联动；300 个真实节点、2010/2015/2020 快照、Transformer inspector。
- `experiments/homepage_b.html/png/md`：从项目动机出发的六幕线性叙事；宏观社区地图 → 社区转场 → Transformer → 预测。
- `experiments/homepage_c.html/png/md`：线性外壳 + 最后 Map & Inspector；前四幕叙事，最后落到同屏互动。

**边界**：

- 三版都是静态视觉稿，没有修改 `app.py`、现有页面或数据产物。
- A 的点击切换、B/C 的按钮只是原型行为，接 Streamlit 仍需真实路由或 Altair/D3 选择联动。
- 三版地图口径不完全一致：A 用时间地图 2020 快照（300 节点/7,294 边），B 用 M8 全图（500 节点/17,661 边）；正式版要先统一。

**下一步**：人类选一版后，再改 `page_welcome`。

**Commit**：33e2415

## W-20261201-16 · 2026-12-01 · 首页 B2 十二拍导览原型

**目标**：在人类选定 B 线性叙事之后，把“粒度细一点”和“左右切换还是上下切换”落成可比较、可讲解的静态原型，不接现有 app。

**做了什么**：

- 新增 `experiments/homepage_b2.html`：1440 宽纵向长页，5 幕 12 拍；每一拍统一为“问题 → 看这里 → 证据 → 一句话”，可选的“为什么”收进折叠面板。
- 新增底部拍级控制条：`← / →` 切上一拍/下一拍，显示“第 n / 12 拍”，12 个进度点可直接跳转；键盘左右键同样切拍。上下滚动保持浏览器原生行为。
- 新增右侧幕级导航、顶部阅读进度条，并用 IntersectionObserver 把当前拍同步到控制条和导航。
- 新增 `experiments/map_community1.png`：从 `poster/assets/map.png` 裁出的社区 1 局部，替换 B 的示意选区。
- 新增 `experiments/transformer_timeline_zoom.svg`：2013–2023 的 Transformer 份额曲线，让 birth 2015 / burst 2019 / peak 2022 三个点可读。
- 新增同社区对照：Transformer（新兴型）vs CNN（爆发后衰退），用两条 sparkline 说明“社区解释和谁在一起，不解释为什么涨”。
- 新增 `experiments/homepage_b2.md`：记录 12 拍大纲、上下/左右分工、海报判断、接入 Streamlit 的两种方案和边界。
- 更新 `docs/DEMO_NARRATIVE.md` 和 `docs/IDEAS.md`：记录人类选 B、B2 的交互原则和下一步。

**结论**：

- 正式首页推荐“上下滚动阅读、左右按钮控制节奏”，不把整页做成横向轮播。
- B2 的 1440 × 9653 长页不是 A1 海报：宽高比约 1:6.7，A1 约 1:1.41。A1 继续用 `poster/poster.pdf`；B2 适合屏幕长页或长图分享。
- 接入 Streamlit 优先“一拍一屏”（`guide_step` 扩到 0–11），稳定、可被 AppTest 覆盖；整页滚动 + 锚点作为时间允许后的增强。

**验证**：

- Playwright 全页截图：`experiments/homepage_b2.png`，输出尺寸 `(1440, 9653)`。
- 移动端首屏截图：`experiments/homepage_b2_mobile.png`，390 × 844；首屏标题不再拆字，问题卡和底部控制条不重叠。
- 本地资源检查：`../poster/assets/map.png`、`map_community1.png`、`transformer_timeline_zoom.svg`、`../poster/assets/workbench.png` 全部 `OK`。
- 浏览器检查了 hero、地图拍、放大拍、概念拍、验证拍和移动端首屏；控制条显示 `05 / 12`、`07 / 12`、`10 / 12` 等当前拍。
- 未修改 `app.py`，因此没有重跑 unittest 和 smoke；该原型不影响现有 demo。

**踩坑**：

- `npx playwright screenshot` 直接打开带 `#beat-*` 的 URL 时，CSS `scroll-behavior: smooth` 还没滚完就截图，第一张仍是首屏。加 `--wait-for-timeout 1200` 后再截。
- 移动端 390 宽下，36px 的 hero 标题会把“概念”拆成两行；降到 28px，并在 hero 底部留出控制条高度。
- 手写的 2013–2023 SVG 比直接缩放 1995–2023 的 poster SVG 更可读；后者左侧 60% 是空白。
- 幕标题 `04 / CONNECT` 在 92px 栏里会折行，扩到 112px 并降到 11px。

**下一步**：

- 人类确认 B2 的节奏后，把 `page_welcome` 扩成 12 拍；先做“一拍一屏”，保留“直接看地图 / 直接看概念”的跳过入口。
- 统一首页地图口径：B2 的宏观地图用 M8 全图（500/17,661/8），社区演化用 M10 固定 top 500（33/16/9）；正式接入时在页面里写清两者不是同一张图。

**AI 交互**：人类选择 B，提出“这个版本甚至能做成海报”“左右切换还是上下切换”“粒度可以细一点引导”。AI 判断 B2 是长页不是 A1，推荐上下滚动为主、左右按钮控制节奏，并把六幕拆成 12 拍；随后生成静态原型、两张新图、截图和设计说明。

**Commit**：a92771c

## W-20261201-17 · 2026-12-01 · B2 换真实实例与 A1 叙事海报 v2

**目标**：把 B2 首页里的示意图和裁图换成真实数据实例，并参考用户上传的 ScholarRAG A1 海报要素重做一份可直接送印的 Concept Life 海报。

**B2 改动**：

- 研究地图从浅色 `poster/assets/map.png` 换成深色独立地图页截图 `experiments/map_dark.png`，并裁掉截图顶部的浅色应用标题条。
- 社区 1 从模糊的局部裁图改成真实累计篇数横向条形图：Pattern recognition 5,195、ANN 4,129、Deep learning 3,136、Image 2,513、CNN 1,901。
- 邻居图从三节点示意图换成真实的八邻居共现网络 `experiments/ego_network.svg`；支持篇数来自 2020 年时间地图，保留 Encoder 47、Language model 42、Machine translation 39 等语义邻居，Voltage 等同名歧义概念不画。
- 结尾工作台截图换成当前 demo 的 `experiments/workbench_demo.png`。
- 重新生成 `experiments/homepage_b2.png`（1440 × 9610）和移动端首屏（390 × 844）。

**海报 v2**：

- 新增 `poster/poster_v2.html`：A1 竖版 594 × 841 mm，深色背景，三栏内容加底部 Reproduce / AI / Next 带。
- 参考海报要素：巨大渐变标题、作者与课程信息、三栏圆角面板、流水线框图、真实地图与工作台截图、图表、指标卡、二维码。
- 内容结构：问题、Transformer 曲线、五类生命周期、数据、流水线、研究地图、时间地图、局部邻居、证据、替代候选、demo、限制、复现、AI 协作、下一步。
- 新增素材：`poster/assets/map_dark.png`、`workbench_demo.png`、`ego_network.svg`、`transformer_timeline_zoom.svg`。
- 产出 `poster/poster_v2.pdf`、`poster/poster_v2_preview.png`、`poster/poster_v2_pdfpreview.png`，并更新 `poster/README.md`。
- 更新 `docs/DECISIONS.md`：D-039 首页纵向十二拍，D-040 海报 v2 采用 A1 HTML。

**验证**：

- `pdfinfo poster/poster_v2.pdf`：`Pages: 1`，`Page size: 1685.04 x 2383.92 pts (A1)`。
- Playwright 预览：`poster/poster_v2_preview.png` 为 2245 × 3179；PDF 60 dpi 校验图 1405 × 1987。
- B2 全页截图：1440 × 9610；移动端 390 × 844。
- 资源检查：B2 和海报的图片引用全部 `OK`，没有 CDN 或联网资源。
- 未修改 `app.py`，因此没有重跑 unittest 和 smoke。

**踩坑**：

- 独立地图截图顶部有一条约 78 px 的浅色应用标题条，直接嵌入深色页面会露出白边；必须裁掉。
- 社区局部裁图会被容器放大到模糊，标签也被截断；改用真实累计篇数的条形图，比裁图更清楚。
- 海报卡片一开始用固定高度，内容不足时每张卡底部留下大块空白；改成自适应高度后，列内出现大间隙；最终用“三栏 + 底部通栏”重新分配空间。
- 深色海报正文如果保持 8–9 pt，会在 A1 上偏小且留白过多；正文提到 10–11 pt，标题提到 23 pt，可读性和密度更平衡。
- Playwright CLI 的 `pdf --paper-format A1` 可以直接输出单页 A1，但需要等待图片加载；加 `--wait-for-timeout 1500`。

**下一步**：

- 人类检查 v2 海报的版式和数字，确认后按 100% A1 彩印或喷绘。
- B2 首页的“一拍一屏”接入 `page_welcome` 仍未开始。
- 若海报还要更接近参考图的密度，可把三栏中的部分卡片改成跨栏大图，而不是继续缩小字号。

**AI 交互**：人类指出 B2 里的图片“不太好看”，希望换成实例；并上传 ScholarRAG 的 A1 海报，要求参考要素重做，大小和工具由 AI 决定。AI 把 B2 的浅色地图、裁图和示意图换成深色地图、真实条形图、真实邻居网络和当前工作台截图；选择 A1 HTML/Playwright 方案，做出深色三栏加底部通栏的 v2 海报，并保留旧版。

**Commit**：83a26d0

## W-20261201-18 · 2026-12-01 · 海报 v4：先学版式，再做减法

**目标**：回应“海报中间空白大、太琐碎”的反馈，先补海报设计原则，再做一版一主图、三支撑块的 A1 海报。

**先学的规则**（写入 `poster/DESIGN_NOTES.md`）：

- 标题块占顶部 10–15%，标题 2 米外可读，logo 不抢标题。
- 一张 hero figure 占 40–60% 视觉面积；其余内容围绕它。
- 正文 150–300 词，最多 2–3 张图；海报不是论文缩印。
- 视觉层级只有标题、section 标题、支撑文字三层。
- 目标比例约 20% 文字 / 40% 图 / 40% 留白；留白放在大块之间，不放在每张卡片内部。

**v4 结构**：

- 标题块：新 logo `assets/logo_cl.png` + 大标题 Concept Life + 一句话副标题 + 四个总数字。
- Hero：Transformer 2013–2023 份额曲线，占 370 mm 高；BIRTH 2015 / BURST 2019 / PEAK 2022 三张事件卡。
- 三个支撑块：THE QUESTION（三个问题 + “10 links vs 1 story”）、THE MAP（500 概念、8 社区）、THE EVIDENCE（30/30、0.60、0.200 vs 0.033）。
- 底部条：四步方法 + 当前 demo 截图 + 二维码。
- 页脚：一句 takeaway + 课程/作者。

**减法**：删掉 AI 协作、Reproduce、Next、Limits、五类生命周期柱状图、替代候选细节、社区演化细节、局部邻居图、数据公式、重复指标和 15 个小卡片。正文约 200 词。

**产出**：

- `poster/poster_v4.pptx`：可编辑 PPT 源文件，111 个形状。
- `poster/poster_v4.pdf`：A1 单页。
- `poster/poster_v4_preview.png`：2245 × 3179。
- `poster/build_poster_v4_pptx.py`：生成 PPTX 后用本机 PowerPoint 导出 PDF/PNG。
- `poster/DESIGN_NOTES.md`：原则、结构、减法清单、自检清单和参考链接。
- 删除 v2/v3 工作区文件，历史留在 git。

**验证**：

- `pdfinfo poster/poster_v4.pdf`：`Pages: 1`，`Page size: 1683.72 x 2383.92 pts (A1)`。
- `python-pptx` 读回：`slides 1`，`size 594.0 841.0 mm`，`shapes 111`。
- 预览图 2245 × 3179；PDF 文件 0.46 MB，PPTX 0.71 MB。
- 资源引用：`logo_cl.png`、`ppt_bg.png`、`timeline_zoom.png`、`map_dark_focus.png`、`workbench_demo.png`、`repo_qr.png` 全部存在。

**踩坑**：

- 标题块一开始设 120 mm，内容只占 80 mm，底部空一大条；降到 100 mm 后比例正常。
- 三个支撑块固定 200 mm 时，问题块和地图块底部空；问题块加“10 links vs 1 story”对照，地图块去掉重复的三块小统计、改用无图例裁图和两行说明。
- v3 的 15 个 bento 卡片虽然填满网格，但每个框都太碎；v4 只保留一个 hero 和三个支撑块。
- 地图原图右侧有社区图例，放进 190 mm 宽的面板会变成小字；裁成 `map_dark_focus.png`，图例信息用标题“500 / 8”和一行说明承担。
- python-pptx 不支持自动缩排，所有文字位置和字号都要手写；多行字符串里的 `\n` 必须写成转义形式，否则脚本会出现 `SyntaxError`。
- PPTX 转 PDF 用本机 PowerPoint COM（`SaveAs(..., 32)`），比装 LibreOffice 更稳；导出 PNG 用 `Slide.Export(..., 2245, 3179)`。

**下一步**：

- 人类先看 `poster_v4_preview.png`，确认“一个主图 + 三个支撑块”的方向。
- 若方向通过，再检查打印店对深色背景和 A1 出血的要求；必要时把页边距从 14 mm 调到 15 mm。
- B2 首页接入 `page_welcome` 仍未开始。

**AI 交互**：人类指出 v2/v3 海报“中间空白大”“太琐碎”，要求先学习海报怎么做、顶部放 logo/大标题、每个框只放最核心内容。AI 先查了海报设计原则（标题块、hero figure、字数、层级、留白），再重写为 v4：一个主图、三个支撑块、一个底部条；同时把设计原则和减法清单写入 `poster/DESIGN_NOTES.md`。

**Commit**：7950448

## W-20261201-19 · 2026-12-01 · 把 B 线性叙事接入首页

**目标**：把 B 的线性叙事从静态原型接进 `page_welcome`，让首页按“动机 → 社区地图 → 放大到概念 → 概念一生 → 替代与预测 → 自由探索”走，而不是原来的概念优先 4 步。

**做了什么**：

- 首页 hero 改成两个问题并列：研究社区怎么发展、一个概念怎么发展；首屏明确“同一个研究对象 · 宏观与微观”。
- 新增 `guide_macro_map`：第二拍独立展示全局时间地图 preview，补充 M8 的 500 个概念、17,661 条边、8 个社区、modularity 0.328。
- 第三拍复用 `guide_research_map`，从整张地图放大到 Transformer 的局部邻居。
- 第四拍复用 `guide_timeline`，看 Transformer 的生命周期曲线；下一步改到“替代与预测”。
- 新增 `guide_connect`：先列候选替代（优先匹配当前概念，不足两条时补全局示例），再复用 `guide_link_prediction` 做链路预测回测，保留“候选不是因果”的措辞。
- 第六拍提供两个同等入口：研究版图、概念工作台。
- `ui.guide_progress` 支持自定义 labels；首页使用 6 拍进度。
- 删除旧的 `welcome_map_preview`、`open_global_map_example`、`guide_global_map` 和 `guide_global_map_open` 分支。
- 更新 `scripts/smoke_demo.py`，覆盖 6 拍完整路径和五个工作区。
- 更新 `README.md`、`docs/PLAN.md`、`docs/DEMO_NARRATIVE.md`、`docs/IDEAS.md`、`docs/DECISIONS.md`。

**验证**：

- `uv run python scripts/smoke_demo.py`：首页 B 线性叙事 0 exception，首页、总览、概念工作台、研究版图、预测与验证、数据与方法均为 0 exception。
- `uv run python -m unittest discover -s tests -v`：`Ran 52 tests`，`OK`。
- 浏览器打开 `http://localhost:8501`，首页 hero 显示两个问题和两个入口；截图 `experiments/homepage_b_live.png`。
- `python -m py_compile src/concept_life/app.py src/concept_life/ui.py scripts/smoke_demo.py` 通过。

**踩坑**：

- `page_welcome` 已经用 `first_visit_step_{step}` 包了一层容器，`guide_macro_map` 内部再用 `first_visit_step_1` 会触发 `StreamlitDuplicateElementKey`；去掉内层容器。
- 删掉内层 `with` 后整块缩进错误，需要整体 dedent。
- 旧 smoke 测试仍在点“带我看研究版图”“带我看一个例子”，必须同步改成新按钮名，否则测试会找不到按钮。

**下一步**：

- 部署/演示前再走一遍浏览器 6 拍，重点看第二拍 iframe 高度和第四拍“下一步”按钮位置。
- 如果现场讲解需要更细的节奏，再按 B2 把 6 拍拆成 12 拍，不改 `guide_step` 语义。

**AI 交互**：人类要求把 B 合并进主 demo，并 push、merge 到 main。AI 先把 B 的六幕映射到现有组件，新增 `guide_macro_map` 和 `guide_connect`，重排首页步骤，更新 smoke 测试和文档，跑通 52 个测试和全页冒烟。

**Commit**：469a954

## W-20261201-20 · 2026-12-01 · 首页扩成 12 拍并加入进入动画

**目标**：按人类反馈恢复 B2 的 12 拍节奏，并给每一步加入轻量进入动画，不再停留在 6 拍。

**实现**：

- `page_welcome` 的 `guide_step` 从 0–5 扩到 0–11，新增第 2–4 拍（十年变化、地图边界、选择社区）、第 7–9 拍（事件规则、命运对照、替代候选）。
- 新增 `guide_map_change`、`guide_map_limits`、`guide_community`、`guide_event_rules`、`guide_fates`、`guide_replacements`、`guide_backtest`、`guide_explore`。
- 第 1 拍仍是全局地图；第 5 拍复用 `guide_research_map`；第 6 拍复用 `guide_timeline`；第 10 拍用 `guide_link_prediction`。
- 进度显示分成两层：6 个幕级标签 + `st.progress` 的“第 n / 12 拍”文本。
- 动画：步骤容器从下方淡入并轻微去模糊，指标卡和提示框错开进入，进度条宽度过渡；`prefers-reduced-motion` 下全部关闭。
- 更新 `scripts/smoke_demo.py` 覆盖 12 拍完整路径。

**验证**：

- `uv run python scripts/smoke_demo.py`：首页 B 十二拍 0 exception，五个工作区均为 0 exception。
- `uv run python -m unittest discover -s tests`：`Ran 52 tests`，`OK`。
- `python -m py_compile src/concept_life/app.py src/concept_life/ui.py scripts/smoke_demo.py` 通过。

**踩坑**：

- 12 拍需要按幕映射进度：第 1–3 拍是“社区地图”，第 4–5 拍是“放大到概念”，第 6–8 拍是“概念的一生”，第 9–10 拍是“替代与预测”，第 11 拍是“自由探索”；否则进度标签会错位。
- 旧 6 拍 smoke 的按钮名全部变了，必须逐个同步，否则会在找不到按钮时失败。
- 动画不能只加在 `.stButton` 上，Streamlit 的步骤容器才是每次切换会换 key 的节点；动画放在 `[class*="st-key-first_visit_step_"]` 上。

**下一步**：

- 在浏览器里完整走一遍 12 拍，重点看第 2 拍指标卡、第 8 拍两列命运卡和第 10 拍回测展开项。

**AI 交互**：人类认为原 12 拍节奏更好，并建议加动画。AI 把 6 拍扩成 12 拍，新增七个引导函数，加入容器淡入、指标卡进入、进度条过渡和 reduced-motion 分支，更新 smoke 和文档。

**Commit**：c297446

## W-20261201-21 · 2026-12-01 · 首页改用 B2 内嵌版

**目标**：人类认为 B2 静态版的配色、卡片和图案更好，要求首页样式尽可能完全换成 B2；不再继续用 Streamlit 原生组件近似。

**实现**：

- 新增 `src/concept_life/homepage.py`：读取 `experiments/homepage_b2.html`，把 `map_dark.png`、`ego_network.svg`、`transformer_timeline_zoom.svg`、`workbench_demo.png` 内联成 data URI，生成可独立嵌入的 HTML。
- `page_welcome` 用 `st.iframe(..., height=900)` 直接渲染 B2；保留 B2 自带的 12 拍导航、底部控制条、右侧幕导航和进入动画。
- 新 `ui.home_embed_theme`：隐藏侧栏、放宽到 1240px、去掉 iframe 边框并加圆角和阴影。
- iframe 下方保留“打开研究版图 / 进入概念工作台”两个 Streamlit 快捷入口。
- 新增 `apply_workspace_param`：支持 B2 的 `?workspace=研究版图` / `?workspace=概念工作台` 顶层跳转，然后清空 query param 并 rerun。
- B2 的最终 CTA 改成 `target="_top"` 的 query param 链接；即使被 iframe 沙箱拦住，下面的 Streamlit 按钮仍可用。
- 更新 smoke：检查 iframe、两个快捷入口和进入工作台；不再逐拍点击 Streamlit 原生按钮。
- 原生 12 拍函数保留在 `app.py` 作为备用，但 `page_welcome` 不再调用。

**验证**：

- `uv run python scripts/smoke_demo.py`：首页 B2 内嵌导览 0 exception，五个工作区均为 0 exception。
- `uv run python -m unittest discover -s tests`：`Ran 52 tests`，`OK`。
- 浏览器打开 `http://localhost:8501`：首页显示 B2 的深色 hero、两个问题卡、固定顶栏和底部 `01 / 12` 控制条；截图 `experiments/homepage_b2_embed_live.png`。
- 直接访问 `http://localhost:8501/?workspace=概念工作台`：正确进入概念工作台；截图 `experiments/workspace_param_live.png`。
- `python -m py_compile src/concept_life/app.py src/concept_life/ui.py src/concept_life/homepage.py scripts/smoke_demo.py` 通过。

**踩坑**：

- Streamlit 1.67 对 `st.components.v1.html` 给出弃用警告；改用 `st.iframe(html, height=900)`，和现有地图 iframe 一致。
- 第一次截图报 `module 'concept_life.ui' has no attribute 'home_embed_theme'`，原因是 8501 端口还挂着旧的 Streamlit 进程；杀掉监听进程后重启才加载新代码。
- `st.iframe` 的 HTML 里图片路径无法访问，必须内联成 data URI，否则 iframe 里地图、时间线都是裂图。
- B2 的最终 CTA 原来是页内锚点，嵌入后不会路由到工作区；改成 query param 并加 Streamlit 快捷按钮双保险。
- `srcdoc` iframe 的 origin 可能是不透明的，`history.replaceState` 可能抛错；B2 里已加 try/catch，hash 更新失败也不影响切拍。

**下一步**：

- 在浏览器里点一遍 B2 内部 12 拍，确认 iframe 内的固定顶栏和底部 dock 不会遮住内容。
- 若现场需要更稳定的“点击即进入工作台”，优先用 iframe 下方的 Streamlit 按钮，不依赖 iframe 顶层跳转。

**AI 交互**：人类认为 B2 的配色和图案更好，问能不能完全适配。AI 选择把 B2 内嵌为 iframe，而不是继续用 Streamlit 组件近似；内联图片、加 query param 路由和快捷按钮，并重写 smoke 与文档。

**Commit**：3d59c2a

## W-20261201-22 · 2026-12-01 · 撤掉 iframe，首页改为原生 B2 风格

**目标**：人类明确要求“不要内嵌”，首页要是一个引导式 Streamlit 页面，教大家项目在做什么；B2 的视觉可以借用，但不能用 iframe 套壳。

**实现**：

- 删除 `src/concept_life/homepage.py`、`ui.home_embed_theme`、`apply_workspace_param` 和 `st.iframe` 首页。
- `page_welcome` 回到 12 拍原生状态，`guide_step` 0–11。
- 新增 `src/concept_life/home_ui.py`：B2 风格的 hero、品牌 mark、卡片、提示条、结论条、统计块、图片框、条形图、事件卡、候选对和幕级进度。
- 新增 `src/concept_life/home_guides.py`：12 拍的具体内容，地图用 `map_dark.png`、邻居用 `ego_network.svg`、时间线用 `transformer_timeline_zoom.svg`，其余从数据生成。
- 首页 hero 增加 CL 品牌 mark、两个问题卡和并排入口按钮。
- 每拍用 `st.container(key="home_beat_*")` 包成深色卡片，加入进入动画、指标卡淡入和进度条过渡。
- 10 个 worktree 截图验证：hero、地图、社区 bars、ego network、时间线、命运对照、预测验证。

**验证**：

- `uv run python scripts/smoke_demo.py`：首页 B 十二拍、首页、总览、概念工作台、研究版图、预测与验证、数据与方法全部 `0 exception(s)`。
- `uv run python -m unittest discover -s tests`：`Ran 52 tests`，`OK`。
- 浏览器实际点击 12 拍全部通过；hero 截图 `experiments/homepage_native_final.png`。
- `python -m py_compile src/concept_life/app.py src/concept_life/home_ui.py src/concept_life/home_guides.py scripts/smoke_demo.py` 通过。

**踩坑**：

- iframe 虽然最像 B2，但用户明确拒绝；不要再用“内嵌静态页”解决视觉问题。
- `ui.guide_progress` 用 `<ol>` 同时加显式数字，浏览器会显示“1. 1.动机”；原生首页改用 `home_ui.act_progress` 的 flex span，避免列表样式和 CSS 被覆盖。
- B2 的 `history.replaceState` 在 `srcdoc` 里可能失败；已删除 iframe 路径，不再需要。
- 旧 Streamlit 进程会缓存 `ui` 模块；改完必须杀掉 8501 监听进程再截图，否则会看到旧代码的 AttributeError。
- 图片直接内联成 data URI 可以避免 iframe/静态路径问题；原生页面里也可以用 `home_ui.figure` 复用 B2 的真实图。

**下一步**：

- 人类先看 `experiments/homepage_native_final.png` 和 12 拍实际页面，再决定哪些拍的空白需要补内容。
- 如果还有不喜欢的局部，可以继续在 `home_ui.py` / `home_guides.py` 里改，不动数据管线。

**AI 交互**：人类指出内嵌是完全错误的方向，强调只要一个好看的引导式主页。AI 删除 iframe 和 query param 路由，恢复原生 12 拍，新写 `home_ui.py` + `home_guides.py`，用 B2 的配色、卡片和真实图片重做，完整跑通 12 拍和测试。

**Commit**：beb8cd4

## W-20261201-23 · 2026-12-01 · 写模块算法说明和 6-7 分钟讲稿

**目标**：把仓库主要模块、每个模块使用的数据和算法整理成一份可查文档，并准备一份 6-7 分钟的现场讲稿。

**做了什么**：

- 读 `AGENTS.md`、`docs/PLAN.md`、`docs/WORKLOG.md` 最近三条、`docs/PITFALLS.md`、`docs/DECISIONS.md`、`docs/DATA_SOURCES.md`。
- 读 `src/concept_life/` 的 schema、ingest、series、rising、mine、replace、predict、cluster、early、community、link、evolution、time_search、research_map、dashboard、workbench 和 app 入口。
- 读 `scripts/` 的 M0-M12 脚本、`configs/` 全部参数，以及 `runs/` 和 `data/labels/` 的真实指标。
- 新增 `docs/MODULES_ALGORITHMS.md`：数据底座、13 个模块的输入/算法/输出/真实结果、算法速查、评测纪律、复现顺序、文件索引。
- 新增 6-7 分钟讲稿：0:00-6:45 的八段讲稿、时间分配表、超时删减顺序、五个常见追问的一分钟回答；讲稿属于课程提交材料，已移到仓库外，不纳入仓库。
- 更新 `README.md` 文档索引和 `docs/PLAN.md` 的 M4 任务行。

**验证**：

- 文档里的数字逐项对照 `runs/m1/report/summary.json`、`runs/m2/summary.json`、`runs/m3/trend_metrics.json`、`data/labels/replacement_metrics.json`、`runs/m5/clusters_summary.json`、`runs/m7/early_metrics.json`、`runs/m8/community_summary.json`、`runs/m9/link_metrics*.json`、`runs/m10/evolution_summary.json`。
- 讲稿正文 1,256 个汉字；加上英文术语和数字读音约 1,563 个音节；按每分钟 260 到 270 字加停顿估算约 6 分 45 秒，落在 6-7 分钟。
- 模块文档在 `docs/` 下；讲稿在仓库外；README 索引和 PLAN 任务行已同步。

**踩坑**：

- 只按“汉字数除以 260”估算会把讲稿算成 4.8 分钟，因为英文术语、数字和停顿也占时间；改成按音节加停顿估算才落到 6 分 45 秒左右。
- 生命周期聚类 CSV 的中文标签在当前终端里显示为乱码，引用类型数量时以 `docs/PLAN.md` 的 M5 结果和 `runs/m5/clusters_summary.json` 的结构为准，不直接抄终端输出。

**下一步**：

- 现场试讲一遍，按实际语速调整第 3、5 段的长度。
- 决定展示时按首页 12 拍走，还是按“宏观/微观”五幕走；讲稿的时间分配目前按六个工作区写。
- 如果要交 2 分钟版本，从第 0、2、3、5、7 段各留一句即可。

**AI 交互**：人类要求阅读仓库，说明主要模块和功能用了哪些数据算法，写成 doc，并准备 6-7 分钟演讲稿。AI 先按仓库规范读计划和决策，再逐个读源码、脚本、配置和运行指标，按“数据底座 → 微观事件 → 类型与早期预测 → 宏观图与演化 → 预测与验证”的主线写文档和讲稿，并用真实产物核对数字和时长。

**Commit**：未提交（本次只写文档，人类未要求提交）。

## W-20261201-24 · 2026-12-01 · 仓库整理：课程材料外移，只留最终海报

**目标**：把只用于课程提交的文档和旧海报从公开仓库移出，保持仓库聚焦项目本身。

**做了什么**：

- 课程材料移到仓库外的 `course_submission/`：AI 使用报告、6-7 分钟讲稿、B 站文案、讨论区文案、部署说明、海报旧版本和 demo 视频。
- `docs/` 只保留项目文档：PLAN、WORKLOG、DECISIONS、PITFALLS、IDEAS、DATA_SOURCES、DEMO_NARRATIVE、MODULES_ALGORITHMS、AI_USAGE。
- `poster/` 只保留最终版 `Concept_Life_Poster_V5.pdf`、`_web.jpg` 和简短 README；旧版 PDF/PPTX/HTML、素材和 B 站封面移出仓库。
- 旧 A/B/C 首页原型移到 `course_submission/design/`；仓库保留 B2 原型和最终首页截图。
- README 中删掉对 `docs/SPEECH_6_7MIN.md` 的引用，改为“课程提交材料不纳入仓库”。

**验证**：

- `poster/` 只剩最终海报 PDF、web JPG 和 README。
- `docs/` 不再包含 AI_USAGE_REPORT、BILIBILI_VIDEO、ONLINE_DISCUSSION、SPEECH。
- 移动后的 AI 使用报告已在 `course_submission/docs/AI_USAGE_REPORT.pdf` 重新生成：8 页 A4。
- 代码未改，沿用 52 个单元测试和 12 拍冒烟的最近结果。

**Commit**：6f7e2e7

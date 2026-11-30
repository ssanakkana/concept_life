# Homepage A · Map + Concept Inspector

独立静态原型，文件：`experiments/homepage_a.html`，截图：`experiments/homepage_a.png`。没有修改 `app.py`、docs 或 git。

## 布局

1440 × 900 首屏，深色视觉系统（`#080d19` 背景，紫色/青色 accent，圆角卡片）。

- 顶部：Concept Life 品牌、标题「一张地图，两个尺度」、项目一句话，以及 42,460 papers / 10,957 concepts / 8 communities 三个总览数字。
- 左侧约 60%：全局研究社区地图。300 个真实地图节点，按 8 个 Louvain 社区着色；线是 2010/2015/2020 三个累计快照里的共现边。默认年份 2020。
- 右侧约 40%：当前选中概念的 inspector。默认 Transformer：969 篇、峰值 2022、峰值占比 4.93%、新兴型、社区 1；下面有生命轨迹 sparkline、三个事件、两条候选替代/关联信号、社区上下文。
- 底部两个同等权重按钮：「打开完整研究版图」「进入概念工作台」。

## 交互

- 默认高亮 Transformer，地图上有橙色选中环和白色标签。
- 点击地图上任意节点，右侧切换成该概念；示例验证了 Transformer → Deep learning 的切换。
- 2010 / 2015 / 2020 三个年份按钮会重新绘制对应快照的边和统计；节点如果在当年快照里没有边，会变淡。
- 右侧 sparkline 用真实年度 share 数据，事件年份用黄色虚线标出。
- 当前两个底部按钮只弹 toast，表示在完整 demo 中会跳转；原型不接 Streamlit。

## 与「研究版图」全局地图的边界

- 首页这张图是**全局社区地图**，不是 Transformer 的局部邻居图；它负责宏观尺度。
- 选中节点的局部信息在右侧 inspector，负责微观尺度；两者同屏但职责不同。
- 完整 D3 地图仍然属于「研究版图」工作区；首页原型用轻量 SVG 绘制同样的 300 节点/快照边，方便未来在 Streamlit 里用 Altair 或 postMessage 接回。
- 「进入概念工作台」应带着当前选中概念跳转；原型只保留入口语义。

## 数据

- 节点：`data/processed/research_map_nodes.csv`（300 个 top 地图节点）。
- 边：`data/processed/time_map_snapshots.json` 的 2010/2015/2020 累计快照。
- 右侧指标：`data/processed/lifecycle_clusters.csv`、`concept_series.csv`、`events.jsonl`、`replacements.csv`。
- 社区摘要：`runs/m8/community_summary.json`。
- 数据内嵌在 HTML 中，不依赖网络或 CDN。

## 优点

- 宏观和微观同时可见，用户不用先做“看地图还是看概念”的选择。
- 全局地图是第一等公民，概念故事始终带着社区上下文。
- 点击节点即可切换概念，适合 poster session 现场互动。
- 地图、年份、概念卡片都能复用现有产物，不需要新数据。

## 风险

- 2020 快照有 7,294 条边，视觉上仍然偏密；正式版可能需要按 support 或社区过滤。
- 早期快照里选中概念可能没有边；原型保留选中环，但要在正式版说明“该年快照未出现”。
- 300 个节点的标签只能显示 selected + 少量 anchor，其余靠 hover；正式版需要 tooltip 和搜索。
- 从 D3 iframe 把点击回传给 Streamlit 仍需要 postMessage 或轻量 Altair 地图；这个原型验证的是布局和交互语义，不是最终集成方案。
- 右侧 inspector 的 969 来自生命周期聚类，地图节点 total 是 998；正式版要统一口径或写清来源。

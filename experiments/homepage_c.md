# 首页方案 C：线性外壳 + Map & Inspector

静态视觉原型，文件：`experiments/homepage_c.html`。截图：`experiments/homepage_c.png`（1440 × 4559）。不改 app、不改 docs、不提交 git。

## 一句话

先用线性叙事讲清“我们为什么同时想看社区和概念”，最后把页面交给 Map + Inspector，让宏观和微观在同一屏里继续探索。

## 页面结构

1. **动机**：同一张学术地图的远景和近景。左边是社区怎么发展，右边是概念怎么发展；不是两个产品，而是两个尺度。
2. **宏观**：全局研究地图。500 个概念、17,661 条边、8 个社区、modularity 0.328；右侧同时给 2010→2015→2020 的社区数 33→16→9。
3. **转场**：从整张图走进一个社区，定位 Transformer。这里用一条横向的“地图 → 社区 → 概念”带子，避免变成普通的分节标题。
4. **微观**：Transformer 的时间线。969 篇、2015 birth、2019 burst、2022 peak、峰值占比 4.93%、新兴型；右侧是概念 Inspector。
5. **连接**：替代候选和预测。Machine translation→Transformer、Cryptocurrency→Blockchain；P@10 0.60 / trend 0.200 / link AUC 0.850，明确标注“候选不是因果”。
6. **互动**：Map + Inspector。左边全局地图，右边选中概念；底部“打开完整研究版图”和“进入概念工作台”两个同等入口。

## 线性与互动的衔接

- 第 5 节结束处不放普通“下一页”，而是放一个明显的过渡：“现在，换你自己点”，把用户带到最终互动屏。
- 最终互动屏不是另一个页面，而是同一页的最底部；视觉上从“叙事卡片”变成“工具面板”。
- 每一节都有次要入口：宏观节“直接看全局地图”，微观节“直接看概念工作台”，顶部“直接看互动”。这样不想按顺序走的人可以跳。
- 原型里最终 Inspector 用三个真实概念做静态切换（Transformer / Knowledge graph / Cloud computing），数据来自 42k 主数据；只是视觉演示，地图节点本身不是实际可点击的 D3。

## 和现有 `page_welcome` 的复用关系

- 现有 `page_welcome` 已有 `guide_step` 0–3、`guide_timeline`、`guide_research_map`、`guide_link_prediction`。
- 方案 C 可以扩成 5 幕：动机（新）→ 宏观（新，来自 `page_landscape` / 地图与 M10）→ 转场（新）→ 微观（复用 `guide_timeline`）→ 连接（复用 `guide_link_prediction`）。
- 最后的 Map + Inspector 可以先把 `research_map_nodes.csv` / `research_map_edges.csv` 做成 Altair 轻量地图，点击选中；完整 D3 地图继续留在「研究版图」。
- 现有 `welcome_map_preview` 需要改成“宏观社区地图”的入口，而不是 Transformer 的辅助卡。

## 视觉

- 深色底 `#080d19`，紫色 `#8b5cf6` / 青色 `#22d3ee` accent；卡片圆角 16–22px。
- 大标题用“两个观察尺度”做主视觉；地图和时间线分别用亮色 figure 面板，和暗背景形成节奏。
- 宏观页使用浅色地图截图，微观页使用白底时间线图；它们是有意的“纸张地图 / 图表”层，不是全局深色主题的例外。

## 风险

- 这是静态视觉稿，地图不是可点击的 D3，Inspector 的切换只是演示；真正接入需要 Altair selection 或 D3 postMessage。
- 线性部分如果每一节都太高，会变成很长的滚动页；正式版需要控制每节高度，或改成 4 步向导。
- 最终互动屏的地图如果只用截图，用户会尝试点击但没有反馈；必须在正式版里提供真实选中态，或明确标注“视觉预览”。
- 宏观和微观的文案要严格并列，不能又变成“Transformer 是主角，地图是背景”。

## 验收对照

- [x] 第一屏同时出现“社区怎么发展”和“概念怎么发展”。
- [x] 宏观与微观各有一幕，地图不是概念页的配图。
- [x] 有“直接看地图 / 直接看概念 / 直接看互动”的次要入口。
- [x] 最后落到 Map + Inspector，底部有两个同等入口。
- [ ] 真正可点击的地图与 Streamlit 状态联动（原型未实现）。

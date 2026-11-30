# 首页方案 B：线性叙事原型

文件：

- `experiments/homepage_b.html`：1440 宽、纵向滚动的静态原型。
- `experiments/homepage_b.png`：Playwright 全页截图（1440 × 5113）。
- 本文件：设计说明。

## 一句话

从“我们一开始想看两件事”出发，先看整张研究社区地图，再放大到社区里的 Transformer，最后用替代和预测把宏观、微观连接起来，落到自由探索。

## 六幕

### 00 / Hero：为什么做这个项目

主标题：“我们不只想看一个概念。我们想看它所在的世界。”

下面并排放两个问题，但不是两张入口卡：

- 01 MACRO：研究社区怎么发展？
- 02 MICRO：一个概念怎么发展？

中间用“同一个研究对象 · 宏观与微观”连接。这样第一屏先讲动机，不要求用户先选入口。

### 01 / Macro：先看整张地图

主视觉：全局研究社区地图（`poster/assets/map.png`），500 个概念、17,661 条边、8 个社区、modularity 0.328。

右侧说明：Louvain 社区、top 300 地图裁剪、betweenness 的泛概念偏差。

底部用 33 → 16 → 9 表示 2010/2015/2020 的社区数量变化，并明确“社区数下降不一定是研究变少，更常见的是图变密、社区合并”。

### 02 / Zoom：从一个社区，放大到一个概念

左边全局地图压暗，加一个圆形“示意选区”，明确标注“不是精确坐标”。

右边是 Transformer 的局部邻居图：Encoder 47 篇、Language model 42 篇、Machine translation 39 篇（截至 2020 年的累计共现）。

这一幕是宏观到微观的转场：先承认地图很大，再说故事可以从一个点开始。

### 03 / Micro：Transformer 的一生

主视觉：`poster/assets/transformer_timeline.svg`。

指标：969 篇累计论文、birth 2015、burst 2019、peak 2022、峰值占比 4.93%、生命周期类型“新兴型”。

下面解释 birth/burst/peak 的定义，并明确 2023 之后数据不完整。

### 04 / Connect：宏观结构能不能解释微观命运

左侧两条替代候选：

- Machine translation → Transformer（2018→2019，相关 −0.89）
- Cryptocurrency → Blockchain（2016，相关 −0.82）

右侧是趋势/链路指标和 caveat：trend P@10 0.200、random 0.033、RA AUC 0.850、replacement P@10/P@20 0.60/0.45。明确“候选替代不是因果”。

### 05 / Explore：换你来看

深色收尾面板，两个同等入口：

- 打开研究版图
- 进入概念工作台

配工作台截图和 42,460 papers / 10,957 concepts / 5 workspaces / offline 元信息。

## 转场方式

- Hero → Macro：用“↓ 先从整张地图开始”和章节编号。
- Macro → Zoom：地图压暗 + 圆形选区 + 右侧径向邻居图。
- Zoom → Micro：从“它和谁在一起”转到“它什么时候热”。
- Micro → Connect：从单条曲线转到替代/预测。
- Connect → Explore：把方法收束成两个入口。

## 与现有 `page_welcome` 的关系

当前 `page_welcome` 是概念优先的 4 步：欢迎 → Transformer 时间线 → Transformer 局部图 → 链路预测。

这个原型可以复用的部分：

- `guide_timeline` 的时间线和事件解释。
- `guide_research_map` 的 Transformer 局部图数据（Encoder / Language model / Machine translation）。
- `guide_link_prediction` 的替代/预测叙事。
- `page_landscape` 的全局地图和社区演化数据。
- `page_workbench` 作为最终“自由探索”的落点。

需要新增的部分：

- Hero 的“两个问题”动机幕。
- 宏观社区地图独立成一幕，而不是概念页的配图。
- 宏观 → 微观的转场组件。
- 最后两个入口的真实 Streamlit 路由，而不是静态锚点。

## 优点

- 先讲“为什么做”，评审能听懂项目动机。
- 宏观和微观各有一幕，权重自然平衡。
- 适合两分钟讲稿、录屏和 poster 旁白。
- 视觉上是一条连续的路，不是一组并列功能。

## 风险

- 强制顺序；想直接看地图或概念的人要先滚一段。
- 两个尺度先后出现，不能同屏对比。
- 转场如果只是“上一屏/下一屏”，会退化成 PPT。
- 静态原型里的按钮只是锚点；接入 Streamlit 后需要真实的页面状态和返回路径。
- 地图选区和径向图是示意，不是精确坐标；正式版要么用真实节点坐标，要么明确标注示意。

## 静态原型的边界

- 没有修改 `app.py`、`docs/` 或任何现有页面。
- 没有提交 git。
- 所有图片来自 `poster/assets/`，没有 CDN、没有联网。
- 1440 宽截图；移动端只做了基础降级，未单独验证。

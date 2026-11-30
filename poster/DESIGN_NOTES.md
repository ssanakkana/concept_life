# Poster design notes

日期：2026-12-01。对象：`poster_v4.pptx` / `poster_v4.pdf`。

## 先学到的五条规则

1. **标题块占顶部 10–15%**，横跨整张海报；标题 10–15 个词，2 米外能读。作者、单位、课程放在标题下方。logo 放左上或右上，不跟标题抢注意力。
2. **一张主图承担 40–60% 的视觉面积。** 获奖海报的共同点不是信息多，而是有一个“hero figure”，其余内容围绕它。读者 3 秒内应该知道这张海报在讲什么。
3. **正文 150–300 词，最多 2–3 张图。** 海报是视觉摘要，不是论文缩印。能用一张图说明的，不要用三段字。
4. **视觉层级只有三层**：标题 → 三个以内的 section 标题 → 支撑文字。所有 section 标题同字号、同位置；正文统一字号。不要用 10 种字号制造“丰富感”。
5. **留白是设计的一部分。** 目标比例大约是 20% 文字、40% 图、40% 留白。留白应该出现在大块之间，而不是每张卡片内部的空洞。

## 这张海报的结构

```
┌──────────────────────────────────────────────┐
│ logo  Concept Life        [42k] [11k] [3k]  │  标题块 100 mm
│        Every concept has a life.             │
├──────────────────────────────────────────────┤
│                                              │
│        ONE CONCEPT'S LIFE                    │
│        Birth → burst → peak, in one curve.   │  hero 370 mm
│        [ 大时间线图 ]                         │
│        [BIRTH 2015] [BURST 2019] [PEAK 2022] │
│                                              │
├──────────────────────────────────────────────┤
│  THE QUESTION  │  THE MAP      │  THE EVIDENCE│  三块支撑 200 mm
│  三个问题       │  500 / 8      │  30/30 0.60  │
│  10 links vs   │  地图截图      │  0.200       │
│  1 story       │               │              │
├──────────────────────────────────────────────┤
│  HOW IT WORKS →  │  DEMO 截图  │  QR / repo  │  底部条 90 mm
└──────────────────────────────────────────────┘
```

## 做了哪些减法

删掉或移出海报的内容：

- 15 个 bento 小卡片、每个卡片 3–5 行小字。
- AI 协作流程、Reproduce 命令、Next 路线图、Limits 四条、五类生命周期柱状图、替代候选细节、社区演化细节、局部邻居图、数据公式。
- 重复的指标：头部已有 42k/11k/3k，正文不再重复；地图标题已有 500/8，不再放三块小统计。
- 复杂背景：只保留一个暗色渐变和一张 hero 图。

保留下来的内容：

- 一个核心问题：论文列表回答不了一个概念的一生。
- 一个核心证据：Transformer 的 birth → burst → peak 曲线。
- 一个宏观视角：500 个概念、8 个社区的地图。
- 一个可信度：30/30 黄金案例、0.60 replacement P@10、0.200 trend P@10（随机 0.033）。
- 一个落点：demo 截图 + 二维码。

## Logo

`assets/logo_cl.png`：渐变圆角方块 + 一条白色生命周期曲线 + 两个节点。曲线从低处上升、到峰值、再回落，对应 birth/burst/peak；不写字，避免和标题重复。放在标题左侧，34 mm。

## 版式参数

- A1 竖版 594 × 841 mm，页边距 14 mm。
- 标题块 100 mm；hero 370 mm；支撑三块 200 mm；底部条 90 mm；页脚 15 mm。
- 主标题 72 pt；hero 标题 30 pt；section 标题 21 pt；正文 11–12 pt；最小注释 7 pt。
- 三栏支撑宽度 180 / 190 / 180 mm，间隔 8 mm。
- 颜色只用深底、白字、紫/青/绿/琥珀四个强调色。

## 自检清单

1. 退到 2 米外，能否在 3 秒内读出“Concept Life”和“Birth → burst → peak”？
2. 删掉任意一个支撑块，主图是否仍然成立？如果成立，支撑块就是多余的。
3. 每块是否只有一个中心意思？
4. 是否有任何一块底部留白超过 30 mm？如果有，删内容或缩短块高，不要用装饰填。
5. 打印成 A1 后，最小字号是否仍能读？

## 参考

- Sage Research Methods Community, “Looking for inspiration for your next scientific conference poster?”：https://researchmethodscommunity.sagepub.com/blog/looking-for-inspiration-for-your-next-scientific-conference-poster
- MIT Communication Lab, “Towards an #evenbetterposter”：https://mitcommlab.mit.edu/be/2023/09/27/toward-an-evenbetterposter-improving-the-betterposter-template/
- LSE Impact Blog, “How to design an award-winning conference poster”：https://blogs.lse.ac.uk/impactofsocialsciences/2018/05/11/how-to-design-an-award-winning-conference-poster/
- University of Alberta, “Creating strong academic posters”：https://www.ualberta.ca/en/engineering/media-library/student-services/communications-and-writing-resources/creating-strong-academic-posters.pdf
- s-ink.org, “Betterposter poster template”：https://s-ink.org/betterposter-poster-template
- SciFig.ai, “18 Scientific Poster Examples to Learn From in 2026”：https://scifig.ai/blog/scientific-poster-examples

# Group 33 — Concept Life 线上 Discussion 文案

把下面内容复制到课程 Discussion 区，替换两个占位链接即可。

---

## Group 33 — Concept Life：学术概念的一生

### 项目海报

![Concept Life poster](../poster/Concept_Life_Poster_V5.png)

海报文件：`poster/Concept_Life_Poster_V5.png`（附件）；GitHub 原图：https://raw.githubusercontent.com/ssanakkana/concept_life/main/poster/Concept_Life_Poster_V5.png

### 项目 Demo

在线 Demo：`{{DEMO_URL}}`（部署后替换）

首页预览（在线 Demo 部署前可先看这张）：![Concept Life 首页](https://raw.githubusercontent.com/ssanakkana/concept_life/main/experiments/homepage_native_final.png)

如果在线地址暂时不可用，可以在本地运行：

```bash
git clone https://github.com/ssanakkana/concept_life.git
cd concept_life
uv sync
uv run streamlit run src/concept_life/app.py
```

打开 `http://localhost:8501`。首页是一条 12 拍的引导：先看宏观社区地图，再放大到一个概念，最后进入概念工作台。

### 相关资料

- Demo 视频：`{{VIDEO_URL}}`（上传到 B 站 / OneDrive 后替换）
- 项目代码：https://github.com/ssanakkana/concept_life

### 项目简介

本项目研究学术概念的完整生命周期，而不只是返回一个论文列表。我们从 Acemap 的 42,460 篇计算机科学论文、10,957 个概念中，逐年统计每个概念占当年论文总数的比例，检测 birth / burst / peak / decline / dormancy / revival / death；再用概念共现图定位它所在的社区；最后生成候选替代、趋势预测和链路预测，并把这些证据放进一个以概念为中心的工作台。

Demo 用 12 拍线性导览把两个尺度讲清楚：宏观上，500 个概念、17,661 条边、8 个社区的研究地图；微观上，Transformer 从 2015 年出现、2019 年爆发、2022 年达到峰值的一生。所有结果都来自离线预计算产物，演示不调用 API；替代对明确写成“候选”，不写成因果结论。

欢迎各位同学在回复区提出问题、建议或分享相关想法。如果你对我们的项目感兴趣，也欢迎为我们点赞！

感谢大家的阅读！

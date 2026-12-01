# Concept Life A1 poster

A1 竖版，594 × 841 mm。主内容基于 42k Acemap 主数据；扩量实验只作为敏感性分析，不替换主结果。

## V5 最终海报

`Concept_Life_Poster_V5.pdf` 是最终送印版（A1 竖版，13 MB）。讨论区使用转换后的图片：

- `Concept_Life_Poster_V5.png`：120 dpi，2880 × 4320，4.4 MB。
- `Concept_Life_Poster_V5_web.jpg`：适合上传讨论区，1.6 MB。
- `Concept_Life_Poster_V5_small.jpg`：1200 px 宽缩略图，424 KB。

PDF 转图片命令：

```bash
pdftoppm -png -r 120 -singlefile poster/Concept_Life_Poster_V5.pdf poster/Concept_Life_Poster_V5
```

## v4 减法版（历史版本）

`poster_v4.pptx` 是按海报设计原则重做的简化版：一个 logo + 大标题标题块、一张占主导的 Transformer 生命周期图、三个支撑块（问题 / 地图 / 证据）、一个底部方法 + demo + 二维码条。正文控制在约 200 词，不再用 15 个小卡片。

- `poster_v4.pptx`：可编辑源文件，PowerPoint 可直接打开修改。
- `poster_v4.pdf`：A1 单页，直接送印。
- `poster_v4_preview.png`：2245 × 3179 px 预览。
- `build_poster_v4_pptx.py`：重新生成 PPTX / PDF / PNG 的脚本。
- `DESIGN_NOTES.md`：海报设计原则、结构、减法清单和自检清单。
- 素材：`assets/logo_cl.png`、`assets/ppt_bg.png`、`assets/timeline_zoom.png`、`assets/map_dark_focus.png`、`assets/workbench_demo.png`、`assets/repo_qr.png`。

重新生成：

```bash
uv run --with python-pptx --with pywin32 --with pillow \
  python poster/build_poster_v4_pptx.py
```

脚本会先写 `poster_v4.pptx`，然后用本机 PowerPoint 导出 `poster_v4.pdf` 和 `poster_v4_preview.png`。PDF 校验：1 页，A1，Page size 约 1683.7 × 2383.9 pt。

## 旧版（保留）

- `poster.html` / `poster.pdf` / `poster_preview.png`：最早的浅色学术海报，作为历史版本保留。
- 旧版素材：`assets/transformer_timeline.svg`、`assets/map.png`、`assets/workbench.png`。

## 打印

- 纸张：A1 portrait。
- 比例：100%，不要选“适合纸张”。
- 颜色：深色背景，建议彩印或高质量喷绘。
- 页边距 14 mm，内容都在边距内。

## 改内容

v4 的正文、数字和版式都在 `build_poster_v4_pptx.py` 里。改完重新运行脚本，并检查：
1. PDF 仍然只有 1 页。
2. 标题块、hero 图、三个支撑块、底部条没有越界或文字裁切。
3. 地图和工作台截图没有拉伸变形。
4. 二维码指向仓库。
5. 退到 2 米外仍能在 3 秒内读出主标题和 hero 结论。

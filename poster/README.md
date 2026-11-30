# Concept Life A1 poster

A1 竖版，594 × 841 mm。主内容基于 42k Acemap 主数据；扩量实验只作为敏感性分析，不替换主结果。

## v2 叙事版（当前推荐）

`poster_v2.html` 是参考 ScholarRAG 海报要素重做的深色叙事版：大标题、三栏结构、流水线框图、真实地图/工作台截图、生命周期柱状图、证据指标和底部 Reproduce / AI / Next 带。尺寸仍是 A1 竖版。

- `poster_v2.html`：可编辑源文件。
- `poster_v2.pdf`：A1 单页，直接送印。
- `poster_v2_preview.png`：2245 × 3179 px 预览。
- `poster_v2_pdfpreview.png`：60 dpi PDF 校验图。
- 新增素材：`assets/map_dark.png`、`assets/workbench_demo.png`、`assets/ego_network.svg`、`assets/transformer_timeline_zoom.svg`。

渲染命令：

```bash
npx playwright pdf --paper-format A1 --wait-for-timeout 1500 \
  "file:///<repo>/poster/poster_v2.html" "poster/poster_v2.pdf"
```

v2 的 PDF 校验：1 页，A1，MediaBox 约 1685 × 2384 pt。

## 旧版（保留）

- `poster.html`：旧版浅色学术海报源文件。
- `poster.pdf`：旧版 A1 单页。
- `poster_preview.png`：旧版 2245 × 3179 px 预览。
- `assets/transformer_timeline.svg`：Transformer 生命周期图。
- `assets/map.png`：研究地图截图。
- `assets/workbench.png`：概念工作台截图。
- `assets/repo_qr.png`：GitHub 仓库二维码。

## 重新渲染

在仓库根目录用 Playwright 打开 `poster/poster.html`，执行：

```js
await page.pdf({
  path: "poster/poster.pdf",
  width: "594mm",
  height: "841mm",
  printBackground: true,
  preferCSSPageSize: true,
});
```

预览截图使用 2245 × 3179 视口。PDF 应只有 1 页，MediaBox 约为 1684 × 2385 pt。

## 打印

- 纸张：A1 portrait。
- 比例：100%，不要选“适合纸张”。
- 颜色：有深色 header 和 closing band，建议彩印或高质量喷绘。
- 若打印店要求留白，可保留当前 12 mm 页边距；内容已经在该边距内。

## 改内容

v2 的正文和数字在 `poster_v2.html` 里，旧版在 `poster.html` 里。改完重新渲染，并检查：
1. PDF 仍然只有 1 页。
2. 图表和地图没有裁切。
3. 二维码指向仓库。
4. v2 的三栏和底部通栏没有越界或覆盖。

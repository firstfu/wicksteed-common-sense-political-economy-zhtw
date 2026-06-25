# 系統架構大圖

> **何時讀**:每個 session 開場必讀。

## 一句話定位

把 Philip H. Wicksteed《The Common Sense of Political Economy》(1910,**公共領域**,作者 1927 卒)翻成自然、通順的**繁體中文(台灣讀者取向)**,並產出排版 PDF。原始檔:`~/Downloads/wicksteed-the-commonsense-of-political-economy.epub`。

## 翻譯管線(本專案的「架構」)

```
EPUB(Wicksteed_0587.html,單一大 HTML)
  │  tools/prep_chapter.py <start> <end> <tag>   依 byte 範圍抽章 → 結構化區塊 → 切 ~750 字/單元
  ▼  chunks_<tag>.json
  │  tools/gen_workflow.py chunks_<tag>.json <tag>   內嵌資料,產生雙階段 Workflow 腳本
  ▼  workflow_<tag>.js
  │  Claude Code「Workflow」工具(背景跑):pipeline = 翻譯 → subagent 校對潤飾
  │     撞 session 上限 → resumeFromRunId 續跑(完成的讀快取);零星沒潤到 → 主線人工補(見 tools/polish_ch09.py)
  ▼  data/result_<tag>.json(各章定稿譯文)
  │  tools/build_book.py   依序合併各章 result → 排版 HTML
  ▼  Chrome headless --print-to-pdf → 成品 PDF(macOS 內建宋體,CJK 完美)
```

## 資料夾結構

- `政治經濟學常識-第一卷-完整.pdf` / `.html` — 主成品(序+導+第一卷全九章)
- `政治經濟學常識-樣張.pdf` — 早期樣張(已被完整版涵蓋,保留供參)
- `data/result*.json` — 各章定稿譯文(`result.json`=序/導/第一章;`result_chNN.json`=各章)
- `tools/` — 可複用處理腳本(prep_chapter、gen_workflow、build_book、build_pdf、polish_ch09)
- `docs/harness/` — 本文件體系

## 目前進度

**序言＋導論＋第一卷全九章(175 翻譯單元)全部「翻譯＋校對潤飾」兩道關完成,233 頁 PDF。**
未譯:第二卷(7 章)、第三卷(3 章)。

## 原書結構地圖(續譯用 byte offset)

各卷/章在 `Wicksteed_0587.html` 的起始 byte:

| 區段 | start | 區段 | start |
|------|-------|------|-------|
| BOOK II | 950193 | BOOK III | 1438231 |
| ├ II-I 邊際的圖示 | 950640 | ├ III-I 分析示例 | 1439373 |
| ├ II-II 滿足面積圖示法 | 1038740 | ├ III-II 進一步分析 | 1516434 |
| ├ II-III 總滿足曲線 | 1114531 | └ III-III 結論 | 1601148 |
| ├ Appendix(II,III) | 1150866 | (檔尾) | ~1651542 |
| ├ II-IV 買賣·供需 | 1155778 | | |
| ├ II-V 報酬增減理論 | 1214107 | | |
| ├ II-VI 地租律圖示 | 1267079 | | |
| └ II-VII 銀行·票據·通貨 | 1323594 | | |

> 第一卷各章 byte 範圍見 `journal/process.md`。第二卷含大量圖表(`wickg*.gif`),
> 目前抽取器以 `[IMG ...]` 佔位;要在 PDF 內嵌圖需擴充 `build_book.py`。

## 續譯流程(以第二卷第一章為例)

```bash
python3 tools/prep_chapter.py 950640 1038740 b2c01      # → chunks_b2c01.json
python3 tools/gen_workflow.py chunks_b2c01.json b2c01    # → workflow_b2c01.js
# 用 Workflow 工具跑 workflow_b2c01.js(背景);撞額度就 resumeFromRunId 續跑
# 輸出存成 data/result_b2c01.json,擴充 build_book.py 的 PARTS 後:
python3 tools/build_book.py
```

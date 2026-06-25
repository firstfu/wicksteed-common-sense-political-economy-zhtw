# 編碼規範 / 不可踩越的邊界 / 踩過的雷

> **何時讀**:每個 session 開場必讀。只放「一句話就能擋坑」的東西,長機制放 overview.md。

## 編碼規範(= 翻譯風格規範,最重要)

譯文要讀起來像**台灣作者本來就用中文寫的**,不是從英文翻過來的。原書是寫給一般讀者的通俗書,中文也要好讀、口吻自然。

**避免翻譯腔/文言腔**:不堆砌「之/其/乃/乃是/俾/俾能/凡…皆/者/茲/諸/承蒙/就…而言」;
英文長句**拆成數個短句**、重排語序;少用「被」字被動;少用「對於…而言」「就…來說」這類冗贅開頭;名詞化句改動詞句。**準確第一,但在忠於原意下大膽改寫求順。**

### 術語表(台灣通行譯名,須跨章一致)

| 原文 | 譯名 | 原文 | 譯名 |
|------|------|------|------|
| Political Economy | 政治經濟學 | scale of preferences | 偏好順序 |
| Economics / Economy | 經濟學 / 經濟 | relative / collective scale | 相對順序 / 集體順序 |
| marginal / margin | 邊際 | the economic nexus | 經濟連結 |
| utility | 效用 | demand and supply | 供給與需求 |
| (diminishing) returns | 報酬(遞減) | cost of production | 生產成本 |
| value / exchange | 價值 / 交換 | entrepreneur / undertaker | 企業主 |
| administration of resources | 資源的調配/運用 | resources | 資源 |

## 不可踩越的邊界

- **人名一律保留原文,不音譯**:Jevons、Walras、Menger、Adam Smith、Cobbett、Edgeworth、Pareto…
- **結構標記原樣保留**:`[H2]/[H3]/[H4]` 標題、`[QUOTE]` 引文、`[IMG ...]` 圖片、`[^n]` 註腳——不可刪改、不可翻譯標記本身。
- **不可漏譯/增譯/摘要**:逐段對應原文。
- 各章註腳**獨立編號**;合成時 `build_book.py` 以章節 tag 命名空間化錨點,避免 id 衝突。

## 踩過的雷

- **風格指令設「學術典雅」→ 全篇翻譯腔**(之/乃/俾/凡…皆/對於…而言 氾濫)。
  → 真相:subagent 校對者的指令必須**明寫**「台灣讀者自然閱讀、拆長句、刪文言虛詞、放手改寫」,
  只說「通順/典雅」會被往文言帶。→ 規範見上「編碼規範」。

- **Workflow 跑到一半撞 session 上限**(校對階段最易中招,翻譯階段較穩)。
  → 真相:不要重跑。用 `Workflow({resumeFromRunId})` 續跑,已完成的 agent 讀快取、只補失敗的。
  → 零星幾段始終補不到(額度未恢復)時,可在主線由 Claude 親自對照原文人工潤飾(範式見 `tools/polish_ch09.py`),並把 `changed` 設為 true。

- **PDF 工具**:本機未裝 pandoc/weasyprint/wkhtmltopdf。**用 Chrome headless** 列印即可(macOS 內建宋體,CJK 完美):
  `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer --print-to-pdf=OUT.pdf file://IN.html`

- **翻譯資料本體在 `data/result*.json`**;scratchpad 是 session 暫存、會被清掉,定稿務必存回 `data/`。

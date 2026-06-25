# CLAUDE.md — Wicksteed《政治經濟學常識》中譯專案

把 Philip H. Wicksteed《The Common Sense of Political Economy》(1910,公共領域)翻成自然台灣中文 ＋ 排版 PDF。本檔只放路由與索引,內容全在 `docs/harness/`。

## Session 開始順序

1. `docs/harness/reference/overview.md`(系統架構大圖、管線、續譯流程,**必讀**)
2. `docs/harness/reference/boundaries.md`(翻譯風格規範＋術語表＋邊界＋踩過的雷,**必讀**)
3. `docs/harness/journal/process.md` 最近數筆(流水帳)
4. 其餘按需從下方索引讀

## 文件索引(需要時才讀)

| 文件 | 涵蓋 | 何時讀 |
|------|------|--------|
| `reference/overview.md` | 定位、翻譯管線、資料夾結構、原書 byte 地圖、續譯流程 | **必讀** |
| `reference/boundaries.md` | 翻譯風格規範、術語表、結構標記規則、踩過的雷 | **必讀** |

> 新增任何 reference 檔(modules/xxx …)時,archive-to-harness 會在此表補一行。

## 共通規範

- 重要結論用 archive-to-harness 歸檔進 `reference/`;時間線變更記 `journal/process.md` 最上方(寫「為什麼」與「下一步」)。
- 翻譯成果本體在 `data/result*.json`;可複用腳本在 `tools/`。

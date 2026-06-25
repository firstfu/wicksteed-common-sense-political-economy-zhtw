# -*- coding: utf-8 -*-
"""把工作流輸出的繁中譯文(result.json)組裝成排版 HTML。
解析結構標記:[H2]/[H3]/[H4] 標題、[QUOTE] 引文、[IMG ...] 圖片、[^n] 註腳參照。
產出 book.html,之後用 Chrome headless 轉 PDF。"""
import json, re, html as H

RESULT = "result.json"
OUT_HTML = "book.html"

data = json.load(open(RESULT))
translations = data["translations"]
footnotes_txt = data.get("footnotes", "")

# 依序合併所有單元譯文
full = "\n\n".join(t["text"].strip() for t in sorted(translations, key=lambda x: x["i"]))

def esc(s):
    return H.escape(s, quote=False)

def inline(s):
    """行內處理:粗體/斜體 *..*、註腳 [^n] → 上標連結"""
    s = esc(s)
    # 註腳參照
    s = re.sub(r'\[\^(\d+)\]', r'<sup class="fnref"><a href="#fn\1">[\1]</a></sup>', s)
    # markdown 斜體 *text* → <em>
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    return s

# 以空行切段,逐段判斷類型
paras = re.split(r'\n\s*\n', full)
body = []
for p in paras:
    p = p.strip()
    if not p:
        continue
    # 標題可能與標記同行
    m = re.match(r'^\[H([234])\]\s*(.*)$', p, re.S)
    if m:
        lvl, txt = m.group(1), m.group(2).strip()
        body.append(f'<h{lvl}>{inline(txt)}</h{lvl}>')
        continue
    if p.startswith('[QUOTE]'):
        qt = p[len('[QUOTE]'):].strip()
        # 引文內可能有多段
        qparas = re.split(r'\n\s*\n', qt)
        inner = "".join(f'<p>{inline(x.strip())}</p>' for x in qparas if x.strip())
        body.append(f'<blockquote>{inner}</blockquote>')
        continue
    m = re.match(r'^\[IMG\s+([^\]]+)\]$', p)
    if m:
        body.append(f'<p class="imgnote">[圖示:{esc(m.group(1))}]</p>')
        continue
    # 一般段落(可能仍含內嵌標記行,逐行處理保險)
    body.append(f'<p>{inline(p)}</p>')

# 註腳區塊
fn_html = ""
if footnotes_txt.strip():
    items = []
    for line in footnotes_txt.split('\n'):
        line = line.strip()
        mm = re.match(r'^\[\^(\d+)\]\s*(.*)$', line)
        if mm:
            items.append(f'<li id="fn{mm.group(1)}"><span class="fnnum">[{mm.group(1)}]</span> {inline(mm.group(2))}</li>')
    if items:
        fn_html = '<hr class="fnrule"><div class="footnotes"><h3>註腳</h3><ol>' + "".join(items) + '</ol></div>'

html_doc = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title>政治經濟學常識(樣張)</title>
<style>
@page {{
  size: A4;
  margin: 22mm 20mm 24mm 20mm;
  @bottom-center {{ content: counter(page); font-family: "Songti SC", serif; font-size: 10pt; color:#666; }}
}}
html {{ -webkit-print-color-adjust: exact; }}
body {{
  font-family: "Songti SC", "STSong", "PingFang TC", serif;
  font-size: 11.5pt; line-height: 1.95; color:#1a1a1a;
  text-align: justify;
}}
.titlepage {{ text-align:center; page-break-after: always; padding-top: 60mm; }}
.titlepage .cn {{ font-size: 30pt; font-weight:700; letter-spacing:2px; }}
.titlepage .en {{ font-size: 14pt; color:#555; margin-top:14px; font-family:"PingFang TC",serif; }}
.titlepage .meta {{ margin-top:50px; font-size:12pt; color:#444; line-height:2.2; }}
.titlepage .tag {{ margin-top:40px; font-size:10pt; color:#999; }}
h2 {{ font-size:19pt; font-weight:700; margin:2.2em 0 0.9em; padding-bottom:0.3em;
      border-bottom:2px solid #333; page-break-after:avoid; }}
h3 {{ font-size:15pt; font-weight:700; margin:1.8em 0 0.7em; page-break-after:avoid; }}
h4 {{ font-size:13pt; font-weight:700; margin:1.5em 0 0.6em; page-break-after:avoid; }}
p {{ margin:0 0 0.95em; text-indent: 2em; }}
blockquote {{ margin:1.1em 2.2em; padding:0.4em 1.2em; border-left:3px solid #bbb;
              background:#f7f7f5; color:#333; }}
blockquote p {{ text-indent:0; margin:0.4em 0; font-size:11pt; }}
em {{ font-style: italic; }}
sup.fnref a {{ color:#0a58ca; text-decoration:none; font-size:0.75em; }}
.imgnote {{ text-align:center; color:#999; font-size:10pt; text-indent:0; }}
.fnrule {{ margin-top:3em; border:none; border-top:1px solid #ccc; }}
.footnotes {{ font-size:10pt; color:#444; line-height:1.7; }}
.footnotes h3 {{ font-size:12pt; }}
.footnotes p, .footnotes li {{ text-indent:0; }}
.footnotes .fnnum {{ font-weight:700; margin-right:4px; }}
</style>
</head>
<body>
<div class="titlepage">
  <div class="cn">政治經濟學常識</div>
  <div class="en">The Common Sense of Political Economy</div>
  <div class="meta">
    Philip H. Wicksteed 著(1910)<br>
    繁體中文譯本 · 樣張<br>
    <span style="font-size:11pt;color:#666;">序言 · 導論 · 第一卷 第一章</span>
  </div>
  <div class="tag">機器翻譯 + 逐塊校對潤飾 · 僅供研讀</div>
</div>
{"".join(body)}
{fn_html}
</body>
</html>'''

open(OUT_HTML, "w", encoding="utf-8").write(html_doc)
print(f"已產生 {OUT_HTML}:{len(body)} 個區塊,{'含' if fn_html else '無'}註腳")

# -*- coding: utf-8 -*-
"""全書合併組裝:把各章譯文(result*.json)依序合成單一排版 HTML。
- 章節順序:序/導/第一卷/第一章(result.json)→ 第二~九章(result_ch02..ch09)
- 各章註腳獨立編號,以章節 tag 命名空間化錨點(避免 id 衝突),並排在各章內容之後
- 解析結構標記 [H2]/[H3]/[H4]/[QUOTE]/[IMG]/[^n]
產出 book_full.html,之後用 Chrome headless 轉 PDF。"""
import json, re, html as H

# 依序合併的各章檔案與其 tag
PARTS = [
    ("result.json", "smp"),       # 序言＋導論＋第一卷＋第一章
    ("result_ch02.json", "c02"),
    ("result_ch03.json", "c03"),
    ("result_ch04.json", "c04"),
    ("result_ch05.json", "c05"),
    ("result_ch06.json", "c06"),
    ("result_ch07.json", "c07"),
    ("result_ch08.json", "c08"),
    ("result_ch09.json", "c09"),
]

def esc(s):
    return H.escape(s, quote=False)

def inline(s, tag):
    """行內處理:註腳 [^n] → 命名空間化上標連結;markdown 斜體 *..* → <em>"""
    s = esc(s)
    s = re.sub(r'\[\^(\d+)\]',
               lambda m: f'<sup class="fnref"><a id="{tag}_fn{m.group(1)}_ref" href="#{tag}_fn{m.group(1)}">[{m.group(1)}]</a></sup>',
               s)
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    return s

def render_part(translations, footnotes_txt, tag, first):
    """把一章的譯文與註腳轉成 HTML 區塊清單"""
    full = "\n\n".join(t["text"].strip() for t in sorted(translations, key=lambda x: x["i"]))
    paras = re.split(r'\n\s*\n', full)
    out = []
    for p in paras:
        p = p.strip()
        if not p:
            continue
        m = re.match(r'^\[H([234])\]\s*(.*)$', p, re.S)
        if m:
            lvl, txt = m.group(1), m.group(2).strip()
            # 卷/章的主要標題(h2)另起一頁,讓版面乾淨
            cls = ' class="chapstart"' if (lvl == '2' and not first) else ''
            out.append(f'<h{lvl}{cls}>{inline(txt, tag)}</h{lvl}>')
            first = False
            continue
        if p.startswith('[QUOTE]'):
            qt = p[len('[QUOTE]'):].strip()
            inner = "".join(f'<p>{inline(x.strip(), tag)}</p>'
                            for x in re.split(r'\n\s*\n', qt) if x.strip())
            out.append(f'<blockquote>{inner}</blockquote>')
            continue
        m = re.match(r'^\[IMG\s+([^\]]+)\]$', p)
        if m:
            out.append(f'<p class="imgnote">[圖示:{esc(m.group(1))}]</p>')
            continue
        out.append(f'<p>{inline(p, tag)}</p>')
    # 該章註腳
    if footnotes_txt and footnotes_txt.strip():
        items = []
        for line in footnotes_txt.split('\n'):
            mm = re.match(r'^\[\^(\d+)\]\s*(.*)$', line.strip())
            if mm:
                items.append(f'<li id="{tag}_fn{mm.group(1)}">'
                             f'<span class="fnnum">[{mm.group(1)}]</span> '
                             f'{inline(mm.group(2), tag)}</li>')
        if items:
            out.append('<div class="footnotes"><h4>本章註腳</h4><ol>'
                       + "".join(items) + '</ol></div>')
    return out, first

body = []
first = True
total_units = 0
for path, tag in PARTS:
    d = json.load(open(path))
    total_units += len(d["translations"])
    blocks, first = render_part(d["translations"], d.get("footnotes", ""), tag, first)
    body += blocks

html_doc = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title>政治經濟學常識 · 第一卷</title>
<style>
@page {{
  size: A4; margin: 22mm 20mm 24mm 20mm;
  @bottom-center {{ content: counter(page); font-family:"Songti SC",serif; font-size:10pt; color:#666; }}
}}
html {{ -webkit-print-color-adjust: exact; }}
body {{ font-family:"Songti SC","STSong","PingFang TC",serif; font-size:11.5pt;
        line-height:1.95; color:#1a1a1a; text-align:justify; }}
.titlepage {{ text-align:center; page-break-after:always; padding-top:55mm; }}
.titlepage .cn {{ font-size:30pt; font-weight:700; letter-spacing:2px; }}
.titlepage .en {{ font-size:14pt; color:#555; margin-top:14px; font-family:"PingFang TC",serif; }}
.titlepage .meta {{ margin-top:48px; font-size:12pt; color:#444; line-height:2.2; }}
.titlepage .tag {{ margin-top:38px; font-size:10pt; color:#999; }}
h2 {{ font-size:19pt; font-weight:700; margin:2.2em 0 0.9em; padding-bottom:0.3em;
      border-bottom:2px solid #333; page-break-after:avoid; }}
h2.chapstart {{ page-break-before:always; }}
h3 {{ font-size:15pt; font-weight:700; margin:1.8em 0 0.7em; page-break-after:avoid; }}
h4 {{ font-size:13pt; font-weight:700; margin:1.5em 0 0.6em; page-break-after:avoid; }}
p {{ margin:0 0 0.95em; text-indent:2em; }}
blockquote {{ margin:1.1em 2.2em; padding:0.4em 1.2em; border-left:3px solid #bbb;
              background:#f7f7f5; color:#333; }}
blockquote p {{ text-indent:0; margin:0.4em 0; font-size:11pt; }}
em {{ font-style:italic; }}
sup.fnref a {{ color:#0a58ca; text-decoration:none; font-size:0.75em; }}
.imgnote {{ text-align:center; color:#999; font-size:10pt; text-indent:0; }}
.footnotes {{ font-size:9.5pt; color:#555; line-height:1.6; margin-top:2em;
              border-top:1px solid #ccc; padding-top:0.6em; }}
.footnotes h4 {{ font-size:11pt; color:#666; margin:0.4em 0; }}
.footnotes li {{ text-indent:0; margin-bottom:0.2em; }}
.footnotes .fnnum {{ font-weight:700; margin-right:4px; }}
</style>
</head>
<body>
<div class="titlepage">
  <div class="cn">政治經濟學常識</div>
  <div class="en">The Common Sense of Political Economy</div>
  <div class="meta">
    Philip H. Wicksteed 著(1910)<br>
    繁體中文譯本<br>
    <span style="font-size:11pt;color:#666;">序言 · 導論 · 第一卷(系統與建構,全九章)</span>
  </div>
  <div class="tag">機器翻譯 ＋ 逐塊校對潤飾(自然台灣中文)· 僅供研讀</div>
</div>
{"".join(body)}
</body>
</html>'''

open("book_full.html", "w", encoding="utf-8").write(html_doc)
print(f"已產生 book_full.html:{len(PARTS)} 個部分、共 {total_units} 個翻譯單元、{len(body)} 區塊")

# -*- coding: utf-8 -*-
"""可重複套用的「抽取＋切塊」工具:給定原書 byte 範圍與標籤,
抽出該章的結構化區塊、收集其使用到的註腳,並切成翻譯單元。
用法: python3 prep_chapter.py <start> <end> <tag>
輸出: chunks_<tag>.json
"""
import re, json, html as htmllib, sys

SRC = "epub_extract/Wicksteed_0587.html"
RAW = open(SRC, encoding="utf-8").read()

start, end, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
seg = RAW[start:end]

# 全書註腳定義對照表
foot_defs = {}
for m in re.finditer(r'id="(lf0587_footnote_nt\d+)"[^>]*>(.*?)</div>', RAW, re.S):
    foot_defs[m.group(1)] = m.group(2)

def clean_inline(s):
    s = re.sub(r'<span class="ital">(.*?)</span>', r'*\1*', s, flags=re.S)
    s = re.sub(r'<span class="i">(.*?)</span>', r'*\1*', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = htmllib.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()

fn_order, fn_map = [], {}
def fn_placeholder(m):
    fid = m.group(1)
    if fid not in fn_map:
        fn_order.append(fid); fn_map[fid] = len(fn_order)
    return f' [^{fn_map[fid]}] '
seg2 = re.sub(r'<a href="#(lf0587_footnote_nt\d+)"[^>]*>.*?</a>', fn_placeholder, seg, flags=re.S)

cit_spans = [(m.start(), m.end()) for m in re.finditer(r'<div class="cit">.*?</div>', seg2, re.S)]
def in_cit(pos): return any(a <= pos < b for a, b in cit_spans)

token_re = re.compile(
    r'<h2[^>]*>(?P<h2>.*?)</h2>|<h3[^>]*>(?P<h3>.*?)</h3>|<h4[^>]*>(?P<h4>.*?)</h4>'
    r'|<div class="cit">(?P<cit>.*?)</div>|<p[^>]*>(?P<p>.*?)</p>'
    r'|<img[^>]*src="(?P<img>[^"]+)"[^>]*>', re.S)

blocks = []
for m in token_re.finditer(seg2):
    if m.group('h2') is not None: blocks.append({"type":"h2","text":clean_inline(m.group('h2'))})
    elif m.group('h3') is not None: blocks.append({"type":"h3","text":clean_inline(m.group('h3'))})
    elif m.group('h4') is not None: blocks.append({"type":"h4","text":clean_inline(m.group('h4'))})
    elif m.group('cit') is not None:
        paras = re.findall(r'<p[^>]*>(.*?)</p>', m.group('cit'), re.S)
        blocks.append({"type":"quote","text":"\n\n".join(clean_inline(p) for p in paras)})
    elif m.group('p') is not None:
        if in_cit(m.start()): continue
        t = clean_inline(m.group('p'))
        if t: blocks.append({"type":"p","text":t})
    elif m.group('img') is not None:
        blocks.append({"type":"img","src":m.group('img')})

footnotes = []
for fid in fn_order:
    raw = re.sub(r'<a [^>]*>.*?</a>', '', foot_defs.get(fid, ""), flags=re.S)
    footnotes.append({"n":fn_map[fid], "text":clean_inline(raw)})

# 切塊(~750 字,標題不單獨結尾)
TARGET = 750
chunks, cur, cw = [], [], 0
def wc(b): return len((b.get("text") or "").split())
def render(b):
    t=b["type"]
    if t=="h2": return f"[H2] {b['text']}"
    if t=="h3": return f"[H3] {b['text']}"
    if t=="h4": return f"[H4] {b['text']}"
    if t=="quote": return f"[QUOTE]\n{b['text']}"
    if t=="img": return f"[IMG {b['src']}]"
    return b["text"]
for b in blocks:
    cur.append(b); cw += wc(b)
    if cw >= TARGET and b["type"] not in ("h2","h3","h4"):
        chunks.append(cur); cur=[]; cw=0
if cur: chunks.append(cur)

out_chunks = [{"i":i, "text":"\n\n".join(render(b) for b in ch),
               "words":sum(wc(b) for b in ch)} for i,ch in enumerate(chunks)]
json.dump({"tag":tag, "chunks":out_chunks, "footnotes":footnotes},
          open(f"chunks_{tag}.json","w"), ensure_ascii=False, indent=1)
print(f"[{tag}] 區塊 {len(blocks)}、註腳 {len(footnotes)}、翻譯單元 {len(out_chunks)}、"
      f"英文 {sum(wc(b) for b in blocks)} 字")

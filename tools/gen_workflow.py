# -*- coding: utf-8 -*-
"""產生 Workflow 腳本:把切好的翻譯單元內嵌成 JS literal,
建立「翻譯 → 校對潤飾」的 pipeline。每個 chunk 先由譯者翻成繁中,
再交由驗證者 subagent 對照原文校對正確性與通順度。"""
import json, sys

CHUNKS_FILE = sys.argv[1] if len(sys.argv) > 1 else "chunks.json"
TAG = sys.argv[2] if len(sys.argv) > 2 else "sample"
data = json.load(open(CHUNKS_FILE))
chunks = data["chunks"]
footnotes = data["footnotes"]

CHUNKS_JS = json.dumps(chunks, ensure_ascii=False)
FOOT_JS = json.dumps(footnotes, ensure_ascii=False)

script = '''export const meta = {
  name: 'wicksteed-translate-''' + TAG + '''',
  description: '翻譯 Wicksteed 政治經濟學常識(''' + TAG + ''')成繁體中文,逐塊校對潤飾',
  phases: [
    { title: '翻譯' },
    { title: '校對' },
  ],
}

const CHUNKS = ''' + CHUNKS_JS + ''';
const FOOTNOTES = ''' + FOOT_JS + ''';

// 共用術語/風格指引,翻譯與校對都遵守
const STYLE = `
這是 Philip Wicksteed《The Common Sense of Political Economy》(1910,公共領域),一本寫給一般讀者的經濟學入門書。

【最重要的要求:給台灣讀者看的自然中文】
譯文要讀起來像「台灣作者本來就用中文寫的」,而不是「從英文翻過來的」。原文是寫給普通讀者的通俗書,中文也要好讀、口吻自然,不可以是文謅謅的翻譯腔。

務必避免以下「翻譯腔/文言腔」毛病:
- 不要堆砌文言虛詞:盡量不用「之、其、乃、乃是、俾、俾能、凡…皆、者、茲、諸、承蒙、就…而言」。改用白話:「的、它、就是、以便、所有…都、領受/得到」等。
- 英文長句要「拆成數個短句」。中文一句別塞三四個子句;遇到 which/that/and 串起來的長句,拆開、重新安排語序,讓人一口氣讀得順。
- 少用「被」字被動;能用主動就主動。
- 少用「對於…而言」「就…來說」這類冗贅開頭;能省則省。
- 名詞化太重的句子改成動詞句(例:「作出一番交代」→「說明清楚」)。
- 用台灣慣用的詞彙與語感(例:「斟酌、權衡、安排、運用、劃分」等),避免生硬。

【其他規則】
- 一律繁體中文。人名保留原文(如 Jevons、Walras、Menger、Adam Smith),不音譯。
- 經濟學術語用台灣通行譯名:Political Economy=政治經濟學;marginal=邊際;utility=效用;
  diminishing returns=報酬遞減;value=價值;exchange=交換;resources=資源;
  administration of resources=資源的調配/運用;scale of preferences=偏好順序;relative scale=相對順序;
  the economic nexus=經濟連結;demand and supply=供給與需求。
- 準確第一:不可漏譯、誤譯、亂加。但在「忠於原意」的前提下,要大膽調整語序與斷句,讓中文順。
- 結構標記原樣保留、各自獨立成行:[H2]/[H3]/[H4] 標題行、[QUOTE] 引文標記、[IMG ...] 圖片標記。
- 註腳標記 [^1] [^2] 等原樣保留在對應位置,不可刪改或翻譯。
- 只輸出譯文本身,不要任何說明或開場白。
`;

function translatePrompt(c) {
  return `你是專業的經濟學典籍中譯者。${STYLE}

請把下列段落(編號 ${c.i})完整翻成繁體中文。逐段對應,不可遺漏、不可摘要。

--- 原文開始 ---
${c.text}
--- 原文結束 ---`;
}

function verifyPrompt(c, draft) {
  return `你是台灣的資深中文編輯,專門把「翻譯腔很重的譯稿」改寫成「台灣讀者讀起來通順自然的中文」。${STYLE}

以下是「英文原文」與一份「初譯稿」。初譯稿可能準確,但常常讀起來像機器翻譯——句子太長、文言虛詞太多、語序照搬英文。

請你做兩件事:
1. 【對照原文校正】確認沒有誤譯、漏譯、亂加;術語、人名、結構標記([H2]/[QUOTE]/[^n] 等)正確保留。
2. 【大幅潤飾改寫】把每一句都唸唸看:會不會像翻譯腔?如果會,就改寫——拆長句、刪掉「之/乃/俾/凡…皆/對於…而言」等贅詞、調整語序、改被動為主動,直到它讀起來像中文母語者原本就這樣寫。在不改變原意的前提下,放手改寫,不要客氣。

輸出最終定稿。只輸出定稿譯文,不要附說明或對照。

--- 英文原文 ---
${c.text}

--- 初譯稿 ---
${draft}`;
}

const TRANS_SCHEMA = {
  type: 'object',
  properties: { translation: { type: 'string', description: '繁體中文譯文,保留所有結構標記' } },
  required: ['translation'],
  additionalProperties: false,
};
const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    polished: { type: 'string', description: '校對潤飾後的最終繁中定稿' },
    changed: { type: 'boolean', description: '是否有實質修改' },
  },
  required: ['polished', 'changed'],
  additionalProperties: false,
};

log(`開始翻譯 ${CHUNKS.length} 個單元 + ${FOOTNOTES.length} 條註腳`);

// 主管線:翻譯 → 校對,逐塊獨立流動
const results = await pipeline(
  CHUNKS,
  (c) => agent(translatePrompt(c), { schema: TRANS_SCHEMA, phase: '翻譯', label: `翻譯 #${c.i}` }),
  (t, c) => {
    if (!t) return null;
    return agent(verifyPrompt(c, t.translation), { schema: VERIFY_SCHEMA, phase: '校對', label: `校對 #${c.i}` })
      .then(v => ({ i: c.i, text: v ? v.polished : t.translation, changed: v ? v.changed : false }));
  }
);

// 註腳:同樣翻譯+校對(數量少,單階段處理)
const footText = FOOTNOTES.map(f => `[^${f.n}] ${f.text}`).join('\\n');
let footTrans = '';
if (FOOTNOTES.length) {
  const fr = await agent(
    `${STYLE}\\n請把下列註腳翻成繁體中文,逐條對應,保留 [^n] 編號標記,只輸出譯文:\\n\\n${footText}`,
    { schema: TRANS_SCHEMA, phase: '校對', label: '翻譯註腳' }
  );
  footTrans = fr ? fr.translation : footText;
}

const ordered = results.filter(Boolean).sort((a, b) => a.i - b.i);
log(`完成:${ordered.length}/${CHUNKS.length} 單元`);
return { translations: ordered, footnotes: footTrans };
'''

open(f"workflow_{TAG}.js", "w").write(script)
print(f"已產生 workflow_{TAG}.js ({len(script)} 字元),內嵌 {len(chunks)} 單元 + {len(footnotes)} 註腳")

"""Custom web UIs for the fork-B projects (served by the n8n workflow itself through Respond to Webhook).
Apple-like light glass, responsive, no emoji/icons on buttons. Plain JS + inline SVG charts.
n8n serves webhook HTML inside a sandboxed iframe, so the API URL is absolute and the API webhook allows CORS."""

N8N = "https://n8n.saizul.com"

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Hind+Siliguri:wght@400;500;600;700&display=swap');
*{box-sizing:border-box}
:root{--ink:#0f1b2d;--ink2:#2b3a52;--mute:#5b6b80;--line:#e6ebf3;--blue:#0071e3;--violet:#5e5ce6;--green:#1f9d55;--amber:#c27c0e;--red:#d93a3f;--bg:#f3f6fb}
html,body{margin:0;background:radial-gradient(900px 520px at 10% -10%,rgba(0,113,227,.15),transparent 60%),radial-gradient(800px 520px at 100% 0%,rgba(191,90,242,.12),transparent 60%),radial-gradient(700px 500px at 50% 115%,rgba(48,209,88,.08),transparent 60%),var(--bg);
 font-family:'Inter','Hind Siliguri',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:var(--ink2);-webkit-font-smoothing:antialiased;min-height:100vh}
.wrap{max-width:1180px;margin:0 auto;padding:28px 18px 60px}
.glass{background:rgba(255,255,255,.78);backdrop-filter:blur(22px) saturate(160%);-webkit-backdrop-filter:blur(22px) saturate(160%);border:1px solid rgba(255,255,255,.9);
 box-shadow:0 1px 0 rgba(255,255,255,.9) inset,0 30px 70px -34px rgba(16,40,90,.32),0 8px 22px -14px rgba(16,40,90,.14);border-radius:26px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:18px}
.kick{display:inline-block;padding:6px 12px;border-radius:999px;background:rgba(0,113,227,.09);color:var(--blue);font:600 11.5px/1 Inter,sans-serif;letter-spacing:.09em}
.brand{font-size:13px;color:var(--mute)}.brand a{color:var(--blue);text-decoration:none;font-weight:600}
h1{margin:12px 0 8px;font-size:clamp(26px,3.6vw,40px);line-height:1.08;letter-spacing:-.03em;color:var(--ink);font-weight:800}
.lead{margin:0;max-width:820px;font-size:16px;line-height:1.6;color:var(--mute)}
.bn{margin-top:6px;font-size:14.5px;color:#6a7890}
.flow{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 22px}
.flow span{padding:8px 12px;border-radius:12px;background:#fff;border:1px solid var(--line);font-size:12.5px;font-weight:600;color:var(--ink)}
.flow span.ai{border-color:rgba(94,92,230,.35);background:rgba(94,92,230,.06)}
.flow i{font-style:normal;color:#9aa6b8;align-self:center}
.grid{display:grid;grid-template-columns:400px 1fr;gap:18px;align-items:start}
@media(max-width:980px){.grid{grid-template-columns:1fr}}
.panel{padding:22px}
label{display:block;font-size:13px;font-weight:650;color:var(--ink);margin:14px 0 6px}
label:first-child{margin-top:0}
input,select,textarea{width:100%;font:inherit;font-size:14.5px;color:var(--ink);background:#fff;border:1px solid #d5ddea;border-radius:13px;padding:11px 12px;transition:border-color .2s,box-shadow .2s}
textarea{min-height:260px;line-height:1.5;resize:vertical;font-size:13.5px}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 4px rgba(0,113,227,.14)}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.hint{font-size:12px;color:#8090a6;margin-top:6px;line-height:1.45}
.btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
button{font:inherit;font-weight:650;font-size:14.5px;border-radius:14px;padding:12px 16px;cursor:pointer;border:1px solid #d5ddea;background:#fff;color:var(--ink);transition:transform .12s,box-shadow .2s,background .2s}
button:hover{transform:translateY(-1px)}
button.primary{flex:1;border:0;color:#fff;background:linear-gradient(135deg,#0a84ff,#5e5ce6);box-shadow:0 14px 28px -12px rgba(10,132,255,.6),inset 0 1px 0 rgba(255,255,255,.35)}
button:disabled{opacity:.6;cursor:wait;transform:none}
button.sm{padding:7px 11px;font-size:12.5px;border-radius:10px}
.empty{padding:40px 26px;text-align:center;color:var(--mute)}
.empty b{display:block;color:var(--ink);font-size:18px;margin-bottom:6px}
.steps{list-style:none;margin:18px auto 0;padding:0;max-width:420px;text-align:left}
.steps li{display:flex;gap:10px;align-items:center;padding:10px 12px;border-radius:12px;margin:6px 0;background:#fff;border:1px solid var(--line);font-size:14px;color:#8a97aa}
.steps li .dot{width:10px;height:10px;border-radius:50%;background:#d5ddea;flex:none}
.steps li.on{color:var(--ink)}.steps li.on .dot{background:var(--blue);box-shadow:0 0 0 5px rgba(0,113,227,.15);animation:p 1.1s infinite}
.steps li.done{color:var(--ink)}.steps li.done .dot{background:var(--green)}
@keyframes p{50%{box-shadow:0 0 0 9px rgba(0,113,227,.05)}}
.err{margin:12px 0;padding:14px 16px;border-radius:14px;background:#fff1f1;border:1px solid #f5c2c4;color:#9b1c22;font-size:14px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:14px}
@media(max-width:720px){.kpis{grid-template-columns:repeat(2,1fr)}}
.kpi{padding:16px;border-radius:18px;background:#fff;border:1px solid var(--line)}
.kpi .v{font-size:28px;font-weight:800;color:var(--ink);letter-spacing:-.02em}
.kpi .l{font-size:12px;color:var(--mute);margin-top:2px;text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px 20px;margin:14px 0;box-shadow:0 12px 32px -24px rgba(16,40,90,.3)}
.card h3{margin:0 0 10px;font-size:16px;color:var(--ink);letter-spacing:-.01em}
.card h3 small{font-weight:500;color:var(--mute);font-size:12.5px;margin-left:6px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:820px){.two{grid-template-columns:1fr}}
.chip{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:650;margin:2px 4px 2px 0;white-space:nowrap}
.pos{background:#e6f6ec;color:#17733f}.neg{background:#fde8e9;color:#a8262b}.neu{background:#eef1f6;color:#4d5b70}.mix{background:#fff3dc;color:#8a5a00}
.flag{background:#2b1d3d;color:#fff}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);padding:9px 10px;background:#f5f7fb;font-weight:650}
td{padding:10px;border-top:1px solid #eef2f7;vertical-align:top;color:var(--ink)}
.tbl{overflow-x:auto;border:1px solid var(--line);border-radius:14px}
.reply{background:#f6f9ff;border:1px solid #dfe8fb;border-radius:12px;padding:10px 12px;margin-top:6px;font-size:13.5px;line-height:1.55;color:var(--ink2)}
.status{font-size:12px;font-weight:650}
.muted{color:var(--mute)}
.note{margin-top:18px;padding:14px 16px;border-radius:16px;background:linear-gradient(180deg,#fffaf0,#fff6e0);border:1px solid #f3d995;font-size:13px;line-height:1.6;color:#6b4e00}
.foot{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.foot a{padding:10px 16px;border-radius:999px;font-weight:600;font-size:14px;text-decoration:none;border:1px solid #d5ddea;color:var(--ink);background:#fff}
.foot a.p{background:linear-gradient(135deg,#0a84ff,#5e5ce6);color:#fff;border:0}
ul.clean{margin:6px 0 0 18px;padding:0;line-height:1.6}
.small{font-size:12.5px}
"""

HEAD = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><meta name="description" content="__DESC__"><meta name="robots" content="noindex">
<style>""" + CSS + "__EXTRA_CSS__</style></head><body>"

FOOT_HTML = r"""<div class="note"><b>Free-model demo.</b> This public demo runs on free AI models (Groq gpt-oss and OpenRouter free models), so accuracy is limited. With paid, better models the output is much better.<br>নোট: এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।</div>
<div class="foot"><a class="p" href="https://saizul.com/ai-automation-projects/" target="_blank" rel="noopener">More live demos</a><a href="https://saizul.com/contact/" target="_blank" rel="noopener">Build this for my business</a><a href="__REPO__" target="_blank" rel="noopener">Workflows on GitHub</a></div>
<p class="small muted" style="margin-top:14px">Built with self-hosted n8n (4 connected workflows) and free AI models by Saizul Amin. All sample data is fictional.</p>"""

COMMON_JS = r"""
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const arr = x => Array.isArray(x) ? x : (x ? [x] : []);
function copyText(t, btn){
  const done = () => { if (btn) { const o = btn.textContent; btn.textContent = 'Copied'; setTimeout(() => btn.textContent = o, 1400); } };
  try { if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).then(done, fallback); return; } } catch (e) {}
  fallback();
  function fallback(){ const ta = document.createElement('textarea'); ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); done(); } catch (e) { if (btn) btn.textContent = 'Select and copy'; } ta.remove(); }
}
function runSteps(labels){
  const box = $('#out'); let i = 0, t0 = Date.now();
  box.innerHTML = '<div class="card empty"><b>Running 4 connected workflows</b><span id="elapsed">0 s</span><ul class="steps">' + labels.map((l, k) => '<li id="st' + k + '"><span class="dot"></span>' + esc(l) + '</li>').join('') + '</ul></div>';
  const tick = () => { const s = Math.round((Date.now() - t0) / 1000); const e = $('#elapsed'); if (e) e.textContent = s + ' s · free models can take 20-90 s';
    const want = Math.min(labels.length - 1, Math.floor(s / 9));
    while (i <= want) { const li = $('#st' + i); if (li) { li.className = 'on'; if (i > 0) $('#st' + (i - 1)).className = 'done'; } i++; } };
  tick(); return setInterval(tick, 1000);
}
async function callApi(url, body){
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  let j; try { j = await r.json(); } catch (e) { throw new Error('The demo server did not answer correctly (HTTP ' + r.status + '). Please try again in a minute.'); }
  if (!j || j.ok === false) throw new Error((j && j.error) || 'Something went wrong. Please try again.');
  return j;
}
function donut(parts, size){
  size = size || 150; const tot = parts.reduce((a, p) => a + p.v, 0) || 1; const r = size / 2 - 14, c = 2 * Math.PI * r; let off = 0;
  let s = '<svg viewBox="0 0 ' + size + ' ' + size + '" width="' + size + '" height="' + size + '" role="img"><circle cx="' + size/2 + '" cy="' + size/2 + '" r="' + r + '" fill="none" stroke="#eef1f6" stroke-width="18"/>';
  for (const p of parts) { if (!p.v) continue; const len = c * p.v / tot;
    s += '<circle cx="' + size/2 + '" cy="' + size/2 + '" r="' + r + '" fill="none" stroke="' + p.c + '" stroke-width="18" stroke-dasharray="' + len + ' ' + (c - len) + '" stroke-dashoffset="' + (-off) + '" transform="rotate(-90 ' + size/2 + ' ' + size/2 + ')"/>'; off += len; }
  return s + '</svg>';
}
function legend(parts){ return '<div style="display:flex;flex-direction:column;gap:6px;font-size:13px">' + parts.map(p => '<span><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:' + p.c + ';margin-right:7px"></span>' + esc(p.l) + ' <b style="color:#0f1b2d">' + p.v + '</b></span>').join('') + '</div>'; }
"""


def page(title, desc, extra_css, body_html, js, repo):
    return (HEAD.replace("__TITLE__", title).replace("__DESC__", desc).replace("__EXTRA_CSS__", extra_css)
            + body_html.replace("__FOOT__", FOOT_HTML.replace("__REPO__", repo))
            + "<script>" + COMMON_JS + js + "</script></body></html>")


# ------------------------------------------------------------------------------------------------
# B1 · AI Review & Reputation Manager
# ------------------------------------------------------------------------------------------------
SAMPLE_REVIEWS = """2026-11-17 | 5 | Google | Kacchi ta oshadharon chilo, mangsho onek naram. Staff ra khub friendly.
2026-11-18 | 4 | Facebook | Good food, but we waited 35 minutes for a table on Friday night.
2026-11-20 | 2 | Delivery app | খাবার ঠান্ডা অবস্থায় পেয়েছি, ডেলিভারি দেড় ঘণ্টা দেরি হয়েছে।
2026-11-22 | 5 | Google | Best borhani in Dhanmondi. Price is fair for the portion.
2026-11-25 | 1 | Facebook | After eating the chicken tikka my son had food poisoning. I want a full refund and I will complain to the consumer rights authority.
2026-11-27 | 3 | Google | Taste was ok, but the washroom was dirty and the AC was not working.
2026-11-29 | 4 | Delivery app | Packaging valo chilo, kintu borhani te ice beshi.
2026-12-01 | 2 | Google | Waiter was rude when I asked for the bill twice. Will not come back.
2026-12-03 | 5 | Facebook | জন্মদিনের অনুষ্ঠান করেছি, পুরো টিম অসাধারণ সার্ভিস দিয়েছে। ধন্যবাদ!
2026-12-05 | 1 | Delivery app | Ordered 2 kacchi, got 1. Charged for 2. Need my money back.
2026-12-06 | 4 | Google | Love the new set menu, good value for families.
2026-12-08 | 2 | Google | Prices went up 20% in a month and the portion is smaller. Disappointed.
2026-12-10 | 5 | Facebook | Ekdom ghorer moto rannar shad. Firni must try!
2026-12-11 | 3 | Delivery app | Rider could not find the address and kept calling, food was fine though.
2026-12-12 | 1 | Google | Found a hair in my biryani. The manager did not even apologise.
2026-12-13 | 5 | Google | Fast service at lunch, clean tables, staff remembered my order."""

REVIEWS_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 4 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Review &amp; Reputation Manager</h1>
<p class="lead">Paste a batch of customer reviews from Google, Facebook or a delivery app in English, Bangla or Banglish. Four n8n workflows score sentiment by aspect, draft a brand-safe reply for every review, hold risky ones (refund, legal, food safety) for a manager and turn the batch into a weekly action list.</p>
<p class="bn">বাংলা, ইংরেজি বা বাংলিশ রিভিউ দিন: প্রতিটির সেন্টিমেন্ট, নিরাপদ উত্তর আর সাপ্তাহিক করণীয় তালিকা পাবেন।</p>
<div class="flow"><span>Reviews in</span><i>→</i><span class="ai">SW1 · Sentiment + aspects (AI + rules)</span><i>→</i><span class="ai">SW2 · Reply drafter + approval routing</span><i>→</i><span class="ai">SW3 · Insights + weekly actions</span><i>→</i><span>Dashboard</span></div>
<div class="grid">
<div class="glass panel">
<label for="biz">Business name (fictional)</label><input id="biz" value="Dhanmondi Spice Kitchen" maxlength="80">
<div class="row2"><div><label for="type">Business type</label><select id="type"><option>Restaurant</option><option>Clinic / hospital</option><option>Online shop</option><option>Hotel / resort</option><option>Salon / spa</option><option>Software / SaaS</option></select></div>
<div><label for="tone">Reply tone</label><select id="tone"><option>Warm and personal</option><option>Professional</option><option>Friendly and casual</option></select></div></div>
<label for="sign">Reply signed as</label><input id="sign" value="Rumana, Guest Relations" maxlength="60">
<label for="rv">Reviews (one per line)</label><textarea id="rv" placeholder="date | rating | platform | review text"></textarea>
<div class="hint">Format: <b>date | rating 1-5 | platform | text</b>. Date, rating and platform are optional; a plain line of text also works. 3 to 25 reviews. Use fictional reviews only.</div>
<div class="btns"><button id="go" class="primary">Analyse reviews</button><button id="sample">Load sample</button><button id="clear">Clear</button></div>
</div>
<div id="out"><div class="glass empty"><b>Your reputation dashboard appears here</b>Load the sample (16 reviews for a fictional Dhaka restaurant) or paste your own, then press Analyse reviews.</div></div>
</div>
__FOOT__
</div>"""

REVIEWS_JS = r"""
const API = '__API__';
const SAMPLE = __SAMPLE__;
$('#sample').onclick = () => { $('#rv').value = SAMPLE; $('#biz').value = 'Dhanmondi Spice Kitchen'; };
$('#clear').onclick = () => { $('#rv').value = ''; };
const SC = { Positive: ['pos', '#22a45d'], Negative: ['neg', '#e0484e'], Neutral: ['neu', '#9aa6b8'], Mixed: ['mix', '#e6a019'] };
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Analysing…';
  const timer = runSteps(['Validating and parsing reviews', 'SW1 · Sentiment + aspect scoring', 'SW2 · Drafting brand-safe replies', 'SW3 · Insights and weekly action list', 'Building dashboard']);
  try {
    const j = await callApi(API, { business: $('#biz').value, type: $('#type').value, tone: $('#tone').value, signoff: $('#sign').value, reviews: $('#rv').value });
    clearInterval(timer); render(j);
  } catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Analyse reviews';
};
function bars(rows){
  const max = Math.max(1, ...rows.map(r => r.pos + r.neg + r.neu));
  return '<svg viewBox="0 0 520 ' + (rows.length * 34 + 10) + '" width="100%" role="img">' + rows.map((r, i) => {
    const y = i * 34 + 6, w = 280, s = w / max; let x = 140;
    let g = '<text x="0" y="' + (y + 16) + '" font-size="13" fill="#2b3a52">' + esc(r.aspect) + '</text>';
    for (const [k, c] of [['pos', '#22a45d'], ['neu', '#c3ccda'], ['neg', '#e0484e']]) { if (r[k]) { g += '<rect x="' + x + '" y="' + y + '" width="' + (r[k] * s) + '" height="22" rx="5" fill="' + c + '"/>'; x += r[k] * s; } }
    return g + '<text x="' + (x + 6) + '" y="' + (y + 16) + '" font-size="12" fill="#5b6b80">+' + r.pos + ' / -' + r.neg + '</text>';
  }).join('') + '</svg>';
}
function trend(weeks){
  if (weeks.length < 2) return '<p class="muted small">Add dates to see a weekly trend.</p>';
  const W = 520, Hh = 170, pad = 34, n = weeks.length, X = i => pad + i * (W - pad * 2) / (n - 1), Y = v => 20 + (5 - v) * (Hh - 50) / 4;
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img">';
  for (let v = 1; v <= 5; v++) s += '<line x1="' + pad + '" x2="' + (W - pad) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="#eef1f6"/><text x="6" y="' + (Y(v) + 4) + '" font-size="11" fill="#8a97aa">' + v + '</text>';
  s += '<polyline fill="none" stroke="#0a84ff" stroke-width="3" stroke-linejoin="round" points="' + weeks.map((w, i) => X(i) + ',' + Y(w.avg)).join(' ') + '"/>';
  weeks.forEach((w, i) => { s += '<circle cx="' + X(i) + '" cy="' + Y(w.avg) + '" r="5" fill="#fff" stroke="#0a84ff" stroke-width="3"/><text x="' + X(i) + '" y="' + (Hh - 8) + '" font-size="11" fill="#5b6b80" text-anchor="middle">' + esc(w.week) + '</text><text x="' + X(i) + '" y="' + (Y(w.avg) - 10) + '" font-size="11.5" fill="#0f1b2d" text-anchor="middle" font-weight="700">' + w.avg.toFixed(1) + '</text>'; });
  return s + '</svg>';
}
function render(j){
  const st = j.stats, ins = j.insights || {};
  const parts = ['Positive', 'Mixed', 'Neutral', 'Negative'].map(k => ({ l: k, v: st.sentiment[k] || 0, c: SC[k][1] }));
  const repC = st.reputation >= 70 ? '#1f9d55' : st.reputation >= 45 ? '#c27c0e' : '#d93a3f';
  let h = '<div class="kpis"><div class="kpi"><div class="v" style="color:' + repC + '">' + st.reputation + '</div><div class="l">Reputation score /100</div></div>' +
    '<div class="kpi"><div class="v">' + st.avg_rating.toFixed(2) + '</div><div class="l">Average rating</div></div>' +
    '<div class="kpi"><div class="v">' + st.positive_pct + '%</div><div class="l">Positive</div></div>' +
    '<div class="kpi"><div class="v" style="color:#d93a3f">' + st.escalations + '</div><div class="l">Held for manager</div></div></div>';
  h += '<div class="card"><h3>Summary <small>' + esc(j.business) + ' · ' + st.total + ' reviews</small></h3><p style="margin:0 0 6px;line-height:1.6">' + esc(ins.summary_en) + '</p><p class="muted" style="margin:0;line-height:1.6">' + esc(ins.summary_bn) + '</p></div>';
  h += '<div class="two"><div class="card"><h3>Sentiment</h3><div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">' + donut(parts, 150) + legend(parts) + '</div></div>' +
       '<div class="card"><h3>Rating trend <small>weekly average</small></h3>' + trend(j.trend || []) + '</div></div>';
  h += '<div class="card"><h3>Aspects <small>what people praise and complain about</small></h3>' + bars(j.aspects || []) + '</div>';
  h += '<div class="two"><div class="card"><h3>Top praise</h3><ul class="clean">' + arr(ins.praise).map(t => '<li><b>' + esc(t.theme) + '</b> <span class="muted small">(' + esc(arr(t.review_ids).join(', ')) + ')</span></li>').join('') + '</ul></div>' +
       '<div class="card"><h3>Top complaints</h3><ul class="clean">' + arr(ins.complaints).map(t => '<li><b>' + esc(t.theme) + '</b>: ' + esc(t.root_cause) + ' <span class="muted small">(' + esc(arr(t.review_ids).join(', ')) + ')</span></li>').join('') + '</ul></div></div>';
  h += '<div class="card"><h3>Weekly action list</h3><div class="tbl"><table><tr><th>Priority</th><th>Action</th><th>Owner</th><th>Measure</th></tr>' + arr(ins.actions).map(a => '<tr><td><span class="chip ' + (a.priority === 'High' ? 'neg' : a.priority === 'Medium' ? 'mix' : 'neu') + '">' + esc(a.priority) + '</span></td><td>' + esc(a.action) + '</td><td>' + esc(a.owner) + '</td><td class="muted">' + esc(a.metric) + '</td></tr>').join('') + '</table></div></div>';
  h += '<div class="card"><h3>Reviews and drafted replies <small>' + st.ready + ' ready to post · ' + st.review + ' need a quick check · ' + st.escalations + ' held</small></h3><div style="text-align:right;margin-bottom:8px"><button class="sm" id="copyall">Copy all ready replies</button></div><div class="tbl"><table><tr><th>#</th><th>Review</th><th>Sentiment</th><th>Reply + status</th></tr>' +
    j.items.map(it => { const sc = SC[it.sentiment] || SC.Neutral; const stc = it.status === 'Ready to post' ? '#1f9d55' : it.status === 'Hold for manager' ? '#d93a3f' : '#c27c0e';
      return '<tr><td class="muted">' + esc(it.id) + '</td><td style="min-width:220px">' + esc(it.text) + '<div class="muted small" style="margin-top:4px">' + esc([it.date, it.platform, it.rating ? it.rating + '★' : ''].filter(Boolean).join(' · ')) + '</div></td>' +
        '<td style="min-width:130px"><span class="chip ' + sc[0] + '">' + esc(it.sentiment) + '</span>' + arr(it.aspects).map(a => '<span class="chip ' + (a.sentiment === 'Positive' ? 'pos' : a.sentiment === 'Negative' ? 'neg' : 'neu') + '">' + esc(a.aspect) + '</span>').join('') + arr(it.flags).map(f => '<span class="chip flag">' + esc(f) + '</span>').join('') + '</td>' +
        '<td style="min-width:280px"><span class="status" style="color:' + stc + '">' + esc(it.status) + '</span> <span class="muted small">' + esc(it.route) + '</span><div class="reply">' + esc(it.reply) + '</div><div style="margin-top:6px"><button class="sm cp" data-t="' + esc(it.reply) + '">Copy reply</button></div></td></tr>'; }).join('') + '</table></div></div>';
  h += '<p class="small muted">Engine: ' + esc(j.engine) + ' · processed in ' + esc(j.seconds) + ' s</p>';
  $('#out').innerHTML = h;
  document.querySelectorAll('.cp').forEach(b => b.onclick = () => copyText(b.dataset.t, b));
  $('#copyall').onclick = e => copyText(j.items.filter(i => i.status === 'Ready to post').map(i => '#' + i.id + '\n' + i.reply).join('\n\n'), e.target);
}
"""

# ------------------------------------------------------------------------------------------------
# B2 · AI Proposal & Quote Generator
# ------------------------------------------------------------------------------------------------
SAMPLE_BRIEF = """Hi, we are Green Leaf Organics (fictional), an organic grocery shop in Dhaka with one outlet and about 300 products.
We want to start selling online before Pohela Boishakh (14 April 2027).
What we need:
- A mobile-friendly e-commerce website in Bangla and English
- Payment by bKash, Nagad and cash on delivery
- Automatic courier booking and delivery tracking for customers
- Stock sync with the POS software in our shop (it has an API)
- WhatsApp order confirmation and delivery updates to customers
- An AI chat assistant that answers product questions in Bangla
- An admin dashboard with daily sales and best-selling products
- Basic SEO setup for our 50 most important products
Our budget is around 4 to 5 lakh taka. The owner and one staff member will manage the site after launch, so training is needed.
Please send a proposal with timeline and cost."""

PROPOSAL_EXTRA_CSS = r"""
.doc{background:#fff;border:1px solid var(--line);border-radius:22px;padding:34px 36px;box-shadow:0 30px 70px -40px rgba(16,40,90,.35)}
.doc h2{font-size:24px;letter-spacing:-.02em;color:var(--ink);margin:0 0 4px}
.doc h4{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--blue);margin:26px 0 8px}
.doc p{line-height:1.65;margin:6px 0}
.doc .meta{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:13px;color:var(--mute);margin:8px 0 18px}
.tot td{font-weight:700;background:#f7f9fd}
.doc td:last-child,.doc th:last-child{white-space:nowrap}
.big{font-size:30px;font-weight:800;color:var(--ink);letter-spacing:-.02em}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end;margin-bottom:10px}
.email{border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:8px 0;background:#fafcff}
.email b{color:var(--ink)}
@media(max-width:600px){.doc{padding:22px 18px}}
@media print{body{background:#fff}.wrap>*:not(.grid),.grid>.glass,.toolbar,.noprint,.foot,.note,.flow,.top{display:none!important}.grid{display:block}.doc{border:0;box-shadow:none;padding:0}.card{box-shadow:none;break-inside:avoid}}
"""

PROPOSAL_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 4 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Proposal &amp; Quote Generator</h1>
<p class="lead">Paste a client brief or RFQ. AI extracts the requirements, a code-driven rate card prices every feature (the AI never does the maths), and a writer workflow turns it into a client-ready proposal with timeline, payment milestones, terms and a follow-up email sequence. Print it or save it as PDF.</p>
<p class="bn">ক্লায়েন্টের ব্রিফ দিন: ফিচার, খরচ, টাইমলাইন আর ফলো-আপ ইমেইলসহ পুরো প্রপোজাল তৈরি হবে।</p>
<div class="flow"><span>Brief / RFQ in</span><i>→</i><span class="ai">SW1 · Requirement extractor (AI)</span><i>→</i><span class="ai">SW2 · Estimator (rate card in code + AI scope)</span><i>→</i><span class="ai">SW3 · Proposal + follow-up writer (AI)</span><i>→</i><span>Printable proposal</span></div>
<div class="grid">
<div class="glass panel">
<div class="row2"><div><label for="client">Client name (fictional)</label><input id="client" value="Green Leaf Organics" maxlength="80"></div>
<div><label for="agency">Your company</label><input id="agency" value="Demo Studio" maxlength="80"></div></div>
<div class="row2"><div><label for="cur">Currency</label><select id="cur"><option value="BDT">BDT (Taka)</option><option value="USD">USD</option></select></div>
<div><label for="rate">Blended hourly rate</label><input id="rate" type="number" min="1" step="1" value="1500"></div></div>
<div class="row2"><div><label for="urg">Urgency</label><select id="urg"><option>Standard</option><option>Rush (+20%)</option></select></div>
<div><label for="lang">Proposal language</label><select id="lang"><option>English</option><option>Bangla</option></select></div></div>
<label for="brief">Client brief / RFQ</label><textarea id="brief" placeholder="Paste the client's email or requirement document"></textarea>
<div class="hint">The hourly rate is <b>sample data</b> for this demo (default BDT 1,500 or USD 15 per hour). Change it to your own. All totals are calculated in code from the rate card.</div>
<div class="btns"><button id="go" class="primary">Generate proposal</button><button id="sample">Load sample</button></div>
</div>
<div id="out"><div class="glass empty"><b>Your proposal appears here</b>Load the sample brief (a fictional organic grocery shop in Dhaka) or paste your own, then press Generate proposal.</div></div>
</div>
__FOOT__
</div>"""

PROPOSAL_JS = r"""
const API = '__API__';
const SAMPLE = __SAMPLE__;
$('#sample').onclick = () => { $('#brief').value = SAMPLE; $('#client').value = 'Green Leaf Organics'; };
$('#cur').onchange = () => { $('#rate').value = $('#cur').value === 'USD' ? 15 : 1500; };
const money = (v, c) => (c === 'USD' ? 'USD ' : 'BDT ') + Math.round(v).toLocaleString('en-US');
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Generating…';
  const timer = runSteps(['Validating the brief', 'SW1 · Extracting requirements', 'SW2 · Pricing with the rate card', 'SW3 · Writing proposal and follow-ups', 'Laying out the document']);
  try {
    const j = await callApi(API, { client: $('#client').value, agency: $('#agency').value, currency: $('#cur').value, rate: Number($('#rate').value), urgency: $('#urg').value, language: $('#lang').value, brief: $('#brief').value });
    clearInterval(timer); render(j);
  } catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Generate proposal';
};
function gantt(phases, weeks){
  const W = 640, rowH = 30, Hh = phases.length * rowH + 34, L = 170, sc = (W - L - 10) / Math.max(1, weeks);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img">';
  for (let w = 0; w <= weeks; w++) { const x = L + w * sc; s += '<line x1="' + x + '" x2="' + x + '" y1="0" y2="' + (Hh - 22) + '" stroke="#eef1f6"/>' + (w < weeks ? '<text x="' + (x + sc / 2) + '" y="' + (Hh - 6) + '" font-size="10.5" fill="#8a97aa" text-anchor="middle">W' + (w + 1) + '</text>' : ''); }
  const cols = ['#0a84ff', '#5e5ce6', '#bf5af2', '#30b0c7', '#22a45d', '#ff9f0a'];
  phases.forEach((p, i) => { const y = i * rowH + 4; s += '<text x="0" y="' + (y + 16) + '" font-size="12.5" fill="#2b3a52">' + esc(p.name) + '</text><rect x="' + (L + p.start * sc + 2) + '" y="' + y + '" width="' + Math.max(8, p.weeks * sc - 4) + '" height="20" rx="6" fill="' + cols[i % cols.length] + '"/>'; });
  return s + '</svg>';
}
function render(j){
  const e = j.estimate, c = e.currency, w = j.writing, r = j.req;
  let h = '<div class="toolbar"><button class="sm" id="pr">Print / save as PDF</button><button class="sm" id="cpEmail">Copy cover email</button></div>';
  h += '<div class="doc"><div class="kick" style="margin-bottom:10px">PROPOSAL · ' + esc(j.ref) + '</div><h2>' + esc(w.title) + '</h2><div class="meta"><span>For <b>' + esc(j.client) + '</b></span><span>From <b>' + esc(j.agency) + '</b></span><span>Date ' + esc(j.date) + '</span><span>Valid until ' + esc(j.valid_until) + '</span></div>';
  h += '<div class="kpis"><div class="kpi"><div class="v">' + money(e.total, c) + '</div><div class="l">Total investment</div></div><div class="kpi"><div class="v">' + e.weeks + ' weeks</div><div class="l">Timeline</div></div><div class="kpi"><div class="v">' + e.hours + ' h</div><div class="l">Estimated effort</div></div><div class="kpi"><div class="v" style="color:' + (e.feasible ? '#1f9d55' : '#d93a3f') + '">' + (e.feasible ? 'On time' : 'Tight') + '</div><div class="l">Deadline check</div></div></div>';
  h += '<h4>Cover letter</h4>' + w.cover_letter.split(/\n+/).map(p => '<p>' + esc(p) + '</p>').join('');
  h += '<h4>Executive summary</h4><p>' + esc(w.executive_summary) + '</p>';
  h += '<h4>Goals we heard</h4><ul class="clean">' + arr(r.objectives).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul>';
  h += '<h4>Approach</h4><ul class="clean">' + arr(w.approach).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul>';
  h += '<h4>Scope and investment</h4><div class="tbl"><table><tr><th>#</th><th>Feature</th><th>Deliverables</th><th>Size</th><th style="text-align:right">Hours</th><th style="text-align:right">Cost</th></tr>' +
    e.lines.map((l, i) => '<tr><td class="muted">' + (i + 1) + '</td><td><b>' + esc(l.feature) + '</b><div class="muted small">' + esc(l.category_label) + (l.must_have ? '' : ' · optional') + '</div></td><td class="small">' + esc(l.deliverables) + '</td><td>' + esc(l.size) + '</td><td style="text-align:right">' + l.hours + '</td><td style="text-align:right">' + money(l.cost, c) + '</td></tr>').join('') +
    e.extras.map(x => '<tr><td></td><td colspan="3">' + esc(x.label) + '</td><td style="text-align:right">' + (x.hours || '') + '</td><td style="text-align:right">' + money(x.cost, c) + '</td></tr>').join('') +
    '<tr class="tot"><td></td><td colspan="3">Total (' + esc(e.rate_note) + ')</td><td style="text-align:right">' + e.hours + '</td><td style="text-align:right">' + money(e.total, c) + '</td></tr></table></div>';
  h += '<h4>Timeline</h4>' + gantt(e.phases, e.weeks) + (e.deadline_note ? '<p class="small muted">' + esc(e.deadline_note) + '</p>' : '');
  h += '<h4>Payment milestones</h4><div class="tbl"><table><tr><th>Milestone</th><th>When</th><th style="text-align:right">Share</th><th style="text-align:right">Amount</th></tr>' + e.milestones.map(m => '<tr><td>' + esc(m.name) + '</td><td class="muted">' + esc(m.when) + '</td><td style="text-align:right">' + m.pct + '%</td><td style="text-align:right">' + money(m.amount, c) + '</td></tr>').join('') + '</table></div>';
  h += '<div class="two"><div><h4>Assumptions</h4><ul class="clean">' + arr(e.assumptions).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul></div><div><h4>Risks and how we handle them</h4><ul class="clean">' + arr(e.risks).map(o => '<li><b>' + esc(o.risk) + '</b>: ' + esc(o.mitigation) + '</li>').join('') + '</ul></div></div>';
  h += '<h4>Out of scope</h4><ul class="clean">' + arr(e.out_of_scope).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul>';
  h += '<h4>Terms</h4><ul class="clean">' + arr(j.terms).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul>';
  if (arr(r.open_questions).length) h += '<h4>Questions before we start</h4><ul class="clean">' + arr(r.open_questions).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul>';
  h += '<h4>Next step</h4><p>' + esc(w.next_step) + '</p></div>';
  h += '<div class="card noprint"><h3>Follow-up sequence <small>stops when the client replies</small></h3>' + arr(w.followups).map(f => '<div class="email"><div class="muted small">Day ' + esc(f.day) + '</div><b>' + esc(f.subject) + '</b><p style="margin:6px 0 0;line-height:1.55;white-space:pre-line">' + esc(f.body) + '</p><button class="sm cp" style="margin-top:8px" data-t="' + esc(f.subject + '\n\n' + f.body) + '">Copy email</button></div>').join('') + '</div>';
  h += '<div class="card noprint"><h3>Discovery call agenda</h3><ul class="clean">' + arr(w.call_agenda).map(o => '<li>' + esc(o) + '</li>').join('') + '</ul></div>';
  h += '<p class="small muted noprint">Rate card: ' + esc(e.rate_note) + ' (sample data). Engine: ' + esc(j.engine) + ' · processed in ' + esc(j.seconds) + ' s</p>';
  $('#out').innerHTML = h;
  $('#pr').onclick = () => window.print();
  $('#cpEmail').onclick = ev => copyText(w.cover_letter, ev.target);
  document.querySelectorAll('.cp').forEach(b => b.onclick = () => copyText(b.dataset.t, b));
}
"""

import json as _json


def reviews_html(api, repo):
    return page("AI Review & Reputation Manager · live n8n demo · Saizul Amin",
                "Live n8n demo: AI sentiment and aspect analysis for customer reviews in English and Bangla, brand-safe replies, escalation and weekly actions.",
                "", REVIEWS_BODY, REVIEWS_JS.replace("__API__", api).replace("__SAMPLE__", _json.dumps(SAMPLE_REVIEWS, ensure_ascii=False)), repo)


def proposal_html(api, repo):
    return page("AI Proposal & Quote Generator · live n8n demo · Saizul Amin",
                "Live n8n demo: turn a client brief into a priced proposal with a code-driven rate card, timeline, milestones and follow-up emails.",
                PROPOSAL_EXTRA_CSS, PROPOSAL_BODY, PROPOSAL_JS.replace("__API__", api).replace("__SAMPLE__", _json.dumps(SAMPLE_BRIEF, ensure_ascii=False)), repo)

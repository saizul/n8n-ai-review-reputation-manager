#!/usr/bin/env python3
"""Fork-B multi-workflow case studies (FREE models only, fictional sample data only).
 reviews  · AI Review & Reputation Manager   (szCsRev*)
 proposal · AI Proposal & Quote Generator    (szCsProp*)
Each project = 1 public main workflow with THREE entry points
  1. n8n Form (/form/demo-...)            -> server-rendered result page
  2. GET  /webhook/<ui-path>              -> custom web UI (ui_b.py), served by the workflow
  3. POST /webhook/<ui-path>-api          -> JSON API used by that UI (CORS *, errors returned as JSON)
plus 3 sub-workflows called with Execute Workflow.
Usage: SZ_OUT=outdir python3 projects_b.py [reviews proposal]
"""
import sys, uuid
from szlib import *
import ui_b

N8N_URL = "https://n8n.saizul.com"
GHB = "https://github.com/saizul/"


def model_js():
    return "ctx.models = (ctx.models || []).concat(String(r.model || 'free model').replace(/^.*\\//, ''));\n"


def arch_note(wf, text, h=300):
    wf.note(text, [-480, -420], 470, h)


def ai_sub(wid, name, note, brief_js, parse_js):
    wf = WF(name, wid)
    wf.note(note, [-460, -300], 440, 240)
    wf.sub_trigger([0, 0])
    wf.code("Brief", "const ctx = $input.first().json.ctx || {};\n" + brief_js + "\nreturn [{ json: { ctx, gbody } }];", [220, 0])
    llm = "Free LLM (Groq gpt-oss → OpenRouter :free)"
    wf.llm(llm, [440, 0])
    wf.code("Validate + guard", "const ctx = $('Brief').first().json.ctx; const r = $input.first().json;\n" + model_js() + parse_js + "\nreturn [{ json: { ctx } }];", [660, 0])
    wf.chain("Called by parent workflow", "Brief", llm, "Validate + guard")
    return wf.dump()


def dual_main(wf, form_title, form_desc, form_path, fields, button, start_js, calls, render_js, shape_js,
              ui_path, ui_html, title, rate=(15, 60)):
    """Form path (y=0), UI page (y=-300), JSON API path (y=320). All share the same sub-workflows."""
    form_trigger(wf, form_title, form_desc, form_path, fields, [0, 0], button)
    wf.code("Start + validate (form)", RATE(*rate) + "const f = $input.first().json;\n" + start_js + "\nreturn [{ json: { ctx } }];", [220, 0])
    names = ["Demo form", "Start + validate (form)"]
    x = 220
    for label, wid in calls:
        x += 220
        names.append(wf.call(label + " ", wid, [x, 0]))
    x += 220
    names.append(wf.code("Render result page", "const ctx = $input.first().json.ctx;\n" + render_js + "\nreturn [{ json: { html } }];", [x, 0]))
    names.append(completion(wf, "Show result", "={{ $json.html }}", [x + 220, 0], title))
    wf.chain(*names)
    xe = x + 220

    # custom UI page
    wf.add("Web UI page (GET)", "n8n-nodes-base.webhook", 2, {"httpMethod": "GET", "path": ui_path, "responseMode": "responseNode", "options": {}},
           [0, -300], webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, wf.id + "ui-get")))
    wf.add("Serve custom UI (HTML)", "n8n-nodes-base.respondToWebhook", 1.1, {
        "respondWith": "text", "responseBody": ui_html,
        "options": {"responseHeaders": {"entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"},
                                                     {"name": "Cache-Control", "value": "public, max-age=300"}]}}}, [220, -300])
    wf.link("Web UI page (GET)", "Serve custom UI (HTML)")

    # JSON API for the UI
    wf.add("UI API (POST, CORS)", "n8n-nodes-base.webhook", 2, {"httpMethod": "POST", "path": ui_path + "-api", "responseMode": "responseNode",
                                                             "options": {"allowedOrigins": "*"}},
           [0, 320], webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, wf.id + "api-post")))
    st = wf.add("Start + validate (API)", "n8n-nodes-base.code", 2, {"jsCode": JS_LIB + RATE(*rate) + "const f = $input.first().json.body || {};\n" + start_js + "\nreturn [{ json: { ctx } }];"},
                [220, 320], onError="continueErrorOutput")
    wf.link("UI API (POST, CORS)", st)
    prev, x = st, 220
    for label, wid in calls:
        x += 220
        n = wf.call(label, wid, [x, 320])
        wf.nodes[-1]["onError"] = "continueErrorOutput"
        wf.link(prev, n)
        prev = n
    x += 220
    wf.code("Shape JSON for UI", "const ctx = $input.first().json.ctx;\n" + shape_js + "\nreturn [{ json: { out } }];", [x, 320])
    wf.link(prev, "Shape JSON for UI")
    wf.add("Respond JSON", "n8n-nodes-base.respondToWebhook", 1.1, {"respondWith": "json", "responseBody": "={{ JSON.stringify($json.out) }}", "options": {}}, [x + 220, 320])
    wf.link("Shape JSON for UI", "Respond JSON")
    wf.add("Respond error (JSON)", "n8n-nodes-base.respondToWebhook", 1.1, {
        "respondWith": "json",
        "responseBody": "={{ JSON.stringify({ ok: false, error: String((($json.error || {}).message) || $json.error || $json.message || 'Something went wrong, please try again.').replace(/^Error:\\s*/, '').slice(0, 300) }) }}",
        "options": {}}, [x, 560])
    wf.link(st, "Respond error (JSON)", out=1)
    for label, wid in calls:
        wf.link(label, "Respond error (JSON)", out=1)


# ============================================================================================
# B1 · AI Review & Reputation Manager
# ============================================================================================
ASPECTS = {
    "Restaurant": ["Food quality", "Service", "Wait time", "Delivery", "Price / value", "Cleanliness", "Ambience", "Portion size", "Hygiene / safety", "Order accuracy"],
    "Clinic / hospital": ["Doctor", "Staff", "Wait time", "Billing", "Cleanliness", "Facilities", "Appointment", "Reports"],
    "Online shop": ["Product quality", "Delivery", "Packaging", "Price / value", "Customer support", "Order accuracy", "Returns / refund", "Website / app"],
    "Hotel / resort": ["Room", "Cleanliness", "Staff", "Food", "Location", "Price / value", "Check-in", "Facilities"],
    "Salon / spa": ["Service quality", "Staff", "Wait time", "Hygiene", "Price / value", "Booking", "Ambience"],
    "Software / SaaS": ["Features", "Ease of use", "Support", "Pricing", "Performance", "Bugs", "Onboarding", "Integrations"],
}
FLAGS = ["Refund request", "Legal threat", "Health / safety", "Staff conduct", "Order error", "Possible fake / spam"]

REV_START = r"""
const TYPES = %s;
const type = TYPES.includes(f.type) ? f.type : 'Restaurant';
const business = clip(String(f.business || '').trim() || 'Demo business', 80);
const tone = ['Warm and personal', 'Professional', 'Friendly and casual'].includes(f.tone) ? f.tone : 'Warm and personal';
const signoff = clip(String(f.signoff || '').trim() || 'The team', 60);
const lines = String(f.reviews || '').slice(0, 12000).split(/\r?\n+/).map(s => s.trim()).filter(s => s.length >= 3);
if (lines.length < 3) throw new Error('Please paste at least 3 reviews, one per line (or press Load sample).');
const items = lines.slice(0, 25).map((l, i) => {
  const parts = l.split('|').map(s => s.trim()); let date = '', rating = null, platform = '', text = l;
  if (parts.length >= 2) { text = parts[parts.length - 1];
    for (const p of parts.slice(0, -1)) { if (/^\d{4}-\d{2}-\d{2}$/.test(p)) date = p; else if (/^[1-5](\.\d)?$/.test(p)) rating = Number(p); else if (p) platform = clip(p, 30); } }
  return { id: 'R' + (i + 1), date, rating, platform, text: clip(text, 600) };
}).filter(x => x.text.length >= 3);
const ctx = { business, type, tone, signoff, items, truncated: lines.length > 25, t0: Date.now(), models: [] };
""" % json.dumps(list(ASPECTS))


def reviews():
    ai_sub("szCsRevSenti0001", "CS-R · Reviews · 1 Sentiment + aspects (AI + rules)",
           "## Sub-workflow 1 · Sentiment + aspect scoring\nOne free-LLM call classifies every review (Positive, Negative, Neutral, Mixed), scores it -1..1 and tags aspects from a fixed list per business type.\n\n"
           "A **rules layer** then adds risk flags with Bangla + English keyword patterns (refund, legal threat, food/health safety, staff conduct) so a missed AI flag never lets a risky review auto-post.",
           r"""const AS = %s[ctx.type] || [];
const FL = %s;
const items = ctx.items.map(x => ({ id: x.id, rating: x.rating, text: x.text }));
""" % (json.dumps(ASPECTS), json.dumps(FLAGS)) + gbody(
               "`You are a customer-experience analyst for a ${ctx.type} called ${ctx.business} (fictional). Reviews can be English, Bangla (Bengali script) or Banglish (Bangla in Latin letters). Classify EVERY review below.\nAllowed aspects: ${AS.join(', ')}.\nAllowed flags: ${FL.join(', ')} (only when clearly present).\nFor each review return: id, sentiment (Positive, Negative, Neutral or Mixed), score (-1 to 1), language (English, Bangla or Banglish), aspects (1-3 items, each {aspect, sentiment}), flags (array, may be empty; use Possible fake / spam only for obvious spam, promotions or gibberish, never for a genuine complaint), summary (max 12 English words).\nReviews: ${JSON.stringify(items)}`",
               schema=S({"items": LIST({"id": STR, "sentiment": STR, "score": NUM, "language": STR, "aspects": LIST({"aspect": STR, "sentiment": STR}), "flags": ARR, "summary": STR})}),
               temp=0.2, fast=True, max_tokens=7000),
           r"""const AS = %s[ctx.type] || [];
const FL = %s;
const SENT = ['Positive', 'Negative', 'Neutral', 'Mixed'];
const norm = (v, list, d) => list.find(x => x.toLowerCase() === String(v || '').toLowerCase().trim()) || d;
const out = arr((gjson(r) || {}).items); const byId = {}; for (const o of out) byId[String(o.id || '').trim().toUpperCase()] = o;
const RULES = [
  ['Refund request', /refund|money back|charged (me )?(for|twice)|টাকা ফেরত|ফেরত চাই|taka ferot|ferot chai/i],
  ['Legal threat', /consumer rights|lawyer|legal action|court|police|sue |ভোক্তা অধিকার|মামলা|আইনি|case korbo|mamla/i],
  ['Health / safety', /food poison|poisoning|diarrh|vomit|sick after|allerg|hair in|cockroach|insect|expired|rotten|পেট খারাপ|বমি|তেলাপোকা|চুল পেয়েছি|pocha|nosto khabar/i],
  ['Staff conduct', /rude|misbehav|insult|shout|harass|খারাপ ব্যবহার|অভদ্র|baje behave/i],
  ['Order error', /got 1|wrong (item|order)|missing item|ordered \d+.*got \d+|ভুল অর্ডার|কম দিয়েছে/i]];
ctx.items = ctx.items.map(x => {
  const o = byId[x.id] || {};
  let sentiment = norm(o.sentiment, SENT, 'Neutral');
  let score = Math.max(-1, Math.min(1, Number(o.score)));
  if (!isFinite(score)) score = sentiment === 'Positive' ? 0.7 : sentiment === 'Negative' ? -0.7 : 0;
  if (x.rating && x.rating <= 2 && sentiment === 'Positive') sentiment = 'Mixed';
  if (x.rating && x.rating >= 4 && sentiment === 'Negative') sentiment = 'Mixed';
  const aspects = arr(o.aspects).map(a => ({ aspect: norm(a && a.aspect, AS, ''), sentiment: norm(a && a.sentiment, ['Positive', 'Negative', 'Neutral'], 'Neutral') })).filter(a => a.aspect).slice(0, 3);
  const flags = new Set(arr(o.flags).map(fl => norm(fl, FL, '')).filter(Boolean));
  const ruleFlags = RULES.filter(([, re]) => re.test(x.text)).map(([n]) => n);
  for (const rf of ruleFlags) flags.add(rf);
  const est = x.rating || Math.max(1, Math.min(5, Math.round(3 + 2 * score)));
  return Object.assign({}, x, { sentiment, score: Math.round(score * 100) / 100, language: norm(o.language, ['English', 'Bangla', 'Banglish'], /[ঀ-৿]/.test(x.text) ? 'Bangla' : 'English'),
    aspects, flags: [...flags], rule_flags: ruleFlags, summary: clip(o.summary, 90), est_rating: est });
});""" % (json.dumps(ASPECTS), json.dumps(FLAGS)))

    ai_sub("szCsRevReply0002", "CS-R · Reviews · 2 Reply drafter + approval routing",
           "## Sub-workflow 2 · Brand-safe reply drafter\nFree LLM drafts one reply per review in the reviewer's language (Banglish is answered in Bangla script), in the chosen tone.\n\n"
           "Code then **guards** every reply (no liability admission, no public compensation or discount offers, no emoji, length cap) and **routes** it: Ready to post, Quick check by a team lead, or Hold for manager (refund, legal, health/safety, order error).",
           r"""const items = ctx.items.map(x => ({ id: x.id, text: x.text, sentiment: x.sentiment, language: x.language, flags: x.flags }));
""" + gbody(
               "`You reply to public customer reviews for ${ctx.business}, a ${ctx.type} (fictional). Tone: ${ctx.tone}. Sign every reply as \"${ctx.signoff}\".\nRules: reply in the reviewer's language (English review -> English; Bangla or Banglish review -> Bangla in Bengali script). Max 55 words. Mention one specific detail from the review. For negative or mixed reviews: apologise sincerely, never blame the customer, never admit legal liability, never promise refunds, discounts or free items in public, and invite them to message the page inbox so a manager can look into it. If the review mentions health, food safety or legal action, keep it short, neutral and move it to private contact. No emoji, no hashtags, no invented facts.\nReturn replies for EVERY review: {replies: [{id, reply}]}.\nReviews: ${JSON.stringify(items)}`",
               schema=S({"replies": LIST({"id": STR, "reply": STR})}), temp=0.5, max_tokens=6000),
           r"""const got = {}; for (const o of arr((gjson(r) || {}).replies)) got[String(o.id || '').trim().toUpperCase()] = String(o.reply || '').trim();
const BAD = /(we|i) (admit|accept) (full )?(liability|responsibility|fault)|lawsuit|we will refund|full refund|guarantee(d)? (a )?refund|\d+\s?%\s?(off|discount)|free (meal|item|dish|order)|compensat|ক্ষতিপূরণ|টাকা ফেরত দেব|ছাড় দেব/i;
const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F000}-\u{1F2FF}]/gu;
const safe = (x) => x.language === 'English'
  ? (x.sentiment === 'Positive' ? 'Thank you so much for your kind words. We are glad you enjoyed your visit and hope to welcome you again soon. ' : 'Thank you for telling us about this, and we are sorry your experience fell short. Please message our page inbox with your order details so our manager can look into it personally. ') + '- ' + ctx.signoff
  : (x.sentiment === 'Positive' ? 'আপনার সুন্দর মতামতের জন্য অনেক ধন্যবাদ। আবার আপনাকে স্বাগত জানাতে পেরে আমরা খুশি হব। ' : 'বিষয়টি জানানোর জন্য ধন্যবাদ, আপনার অভিজ্ঞতা ভালো না হওয়ায় আমরা দুঃখিত। অনুগ্রহ করে আমাদের পেজের ইনবক্সে অর্ডারের তথ্যসহ মেসেজ দিন, আমাদের ম্যানেজার নিজে বিষয়টি দেখবেন। ') + '- ' + ctx.signoff;
ctx.items = ctx.items.map(x => {
  let reply = (got[x.id] || '').replace(EMOJI, '').replace(/#\w+/g, '').trim(); let guard = '';
  if (!reply) { reply = safe(x); guard = 'AI reply missing, safe template used'; }
  else if (BAD.test(reply)) { reply = safe(x); guard = 'Unsafe wording blocked, safe template used'; }
  if (reply.split(/\s+/).length > 80) reply = reply.split(/\s+/).slice(0, 75).join(' ') + ' - ' + ctx.signoff;
  const f = x.flags || [];
  let status = 'Ready to post', route = 'Auto-post allowed';
  if (f.includes('Legal threat') || f.includes('Health / safety')) { status = 'Hold for manager'; route = 'Manager + safety lead, call the customer within 2 hours'; }
  else if (f.includes('Refund request') || f.includes('Order error')) { status = 'Hold for manager'; route = 'Manager checks the order and refund policy today'; }
  else if (x.sentiment === 'Negative' || x.sentiment === 'Mixed' || f.includes('Staff conduct')) { status = 'Quick check'; route = 'Team lead approves before posting'; }
  return Object.assign({}, x, { reply: clip(reply, 700), status, route, guard });
});""")

    ai_sub("szCsRevInsig0003", "CS-R · Reviews · 3 Insights + weekly action list",
           "## Sub-workflow 3 · Insights\nCode computes every number (reputation score, average rating, sentiment split, aspect matrix, weekly trend). The free LLM only names the themes, root causes and a weekly action list, and writes the owner summary in English and Bangla.",
           r"""const it = ctx.items, n = it.length;
const cnt = { Positive: 0, Negative: 0, Neutral: 0, Mixed: 0 }; for (const x of it) cnt[x.sentiment]++;
const avg = it.reduce((a, x) => a + (x.rating || x.est_rating), 0) / n;
const posPct = Math.round(100 * cnt.Positive / n);
const risky = it.filter(x => x.flags.includes('Legal threat') || x.flags.includes('Health / safety')).length;
const reputation = Math.max(0, Math.min(100, Math.round(0.6 * ((avg - 1) / 4 * 100) + 0.4 * posPct - 3 * risky)));
const asp = {}; for (const x of it) for (const a of x.aspects) { const k = asp[a.aspect] = asp[a.aspect] || { aspect: a.aspect, pos: 0, neg: 0, neu: 0 }; k[a.sentiment === 'Positive' ? 'pos' : a.sentiment === 'Negative' ? 'neg' : 'neu']++; }
const aspects = Object.values(asp).sort((a, b) => (b.pos + b.neg + b.neu) - (a.pos + a.neg + a.neu)).slice(0, 8);
const wk = {}; const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
for (const x of it) { if (!x.date) continue; const d = new Date(x.date + 'T00:00:00Z'); if (isNaN(d)) continue; const m = new Date(d.getTime() - ((d.getUTCDay() + 6) % 7) * 86400e3); const key = m.toISOString().slice(0, 10);
  const w = wk[key] = wk[key] || { key, week: MON[m.getUTCMonth()] + ' ' + m.getUTCDate(), sum: 0, n: 0 }; w.sum += (x.rating || x.est_rating); w.n++; }
const trend = Object.values(wk).sort((a, b) => a.key < b.key ? -1 : 1).map(w => ({ week: w.week, avg: Math.round(w.sum / w.n * 100) / 100, n: w.n }));
ctx.stats = { total: n, sentiment: cnt, avg_rating: Math.round(avg * 100) / 100, positive_pct: posPct, reputation,
  escalations: it.filter(x => x.status === 'Hold for manager').length, review: it.filter(x => x.status === 'Quick check').length, ready: it.filter(x => x.status === 'Ready to post').length };
ctx.aspects = aspects; ctx.trend = trend;
const compact = it.map(x => ({ id: x.id, s: x.sentiment, a: x.aspects.map(a => a.aspect + ':' + a.sentiment[0]).join(','), f: x.flags.join(','), t: clip(x.summary || x.text, 90) }));
""" + gbody(
               "`You are a reputation consultant for ${ctx.business}, a ${ctx.type} (fictional). Stats (computed, do not change them): ${JSON.stringify(ctx.stats)}. Aspect matrix: ${JSON.stringify(aspects)}. Weekly trend: ${JSON.stringify(trend)}. Reviews: ${JSON.stringify(compact)}.\nReturn: summary_en (2-3 sentences for the owner, cite the most important numbers exactly as given), summary_bn (2 sentences in Bangla, Bengali script), praise (2-3 items {theme, review_ids}), complaints (2-4 items {theme, root_cause (one short likely cause), review_ids}), actions (4-6 items {priority: High, Medium or Low, action (concrete, this week), owner (a role), metric (how to measure)}). Use only review ids that exist.`",
               schema=S({"summary_en": STR, "summary_bn": STR, "praise": LIST({"theme": STR, "review_ids": ARR}), "complaints": LIST({"theme": STR, "root_cause": STR, "review_ids": ARR}),
                         "actions": LIST({"priority": STR, "action": STR, "owner": STR, "metric": STR})}), temp=0.4, max_tokens=4000),
           r"""const g = gjson(r) || {}; const ids = new Set(ctx.items.map(x => x.id));
const okIds = a => arr(a).map(s => String(s).trim().toUpperCase()).filter(s => ids.has(s)).slice(0, 6);
ctx.insights = { summary_en: clip(g.summary_en, 600), summary_bn: clip(g.summary_bn, 500),
  praise: arr(g.praise).slice(0, 3).map(t => ({ theme: clip(t.theme, 90), review_ids: okIds(t.review_ids) })),
  complaints: arr(g.complaints).slice(0, 4).map(t => ({ theme: clip(t.theme, 90), root_cause: clip(t.root_cause, 160), review_ids: okIds(t.review_ids) })),
  actions: arr(g.actions).slice(0, 6).map(a => ({ priority: ['High', 'Medium', 'Low'].includes(a.priority) ? a.priority : 'Medium', action: clip(a.action, 220), owner: clip(a.owner, 60), metric: clip(a.metric, 140) })) };
if (!ctx.insights.actions.length) throw new Error('The free AI model returned no action list. Please try again.');""")

    wf = WF("CASE R · AI Review & Reputation Manager (public demo · main)", "szCsRevMain00001")
    arch_note(wf, "## AI Review & Reputation Manager\nThree entry points share the same sub-workflows:\n- **Form** `/form/demo-review-manager`\n- **Custom web UI** `GET /webhook/review-manager`\n- **JSON API** `POST /webhook/review-manager-api` (used by the UI)\n\nFlow: reviews in → **SW1** sentiment + aspects (AI) + risk-flag rules → **SW2** brand-safe replies + approval routing → **SW3** stats in code + AI themes and weekly actions → dashboard.\n\nIn production: Google Business Profile, Facebook page reviews and delivery-app feeds in; approved replies posted by API; weekly report to email/Telegram. Fictional data · free models.", h=360)
    calls = [("SW1 · Sentiment + aspects", "szCsRevSenti0001"), ("SW2 · Replies + routing", "szCsRevReply0002"), ("SW3 · Insights + actions", "szCsRevInsig0003")]
    dual_main(wf, "AI Review & Reputation Manager · live demo",
              "Paste customer reviews (English, Bangla or Banglish), one per line as `date | rating | platform | text`. Four connected workflows score sentiment by aspect, draft brand-safe replies, hold risky reviews for a manager and build a weekly action list. A sample set for a fictional Dhaka restaurant is pre-filled.\n\nPrefer a richer dashboard? Open the custom UI: " + N8N_URL + "/webhook/review-manager",
              "demo-review-manager", [
                  field("Business name (fictional)", "business", extra={"defaultValue": "Dhanmondi Spice Kitchen"}),
                  field("Business type", "type", "dropdown", options=list(ASPECTS)),
                  field("Reply tone", "tone", "dropdown", options=["Warm and personal", "Professional", "Friendly and casual"]),
                  field("Reply signed as", "signoff", extra={"defaultValue": "Rumana, Guest Relations"}),
                  field("Reviews (one per line)", "reviews", "textarea", required=True, extra={"defaultValue": ui_b.SAMPLE_REVIEWS}),
              ], "Analyse reviews", REV_START, calls,
              r"""
const s = ctx.stats, ins = ctx.insights;
const sc = { Positive: '#1f9d55', Negative: '#d93a3f', Neutral: '#7b8798', Mixed: '#c27c0e' };
const html = '<div style="text-align:center">' + BADGE('Reputation ' + s.reputation + '/100', s.reputation >= 70 ? '#1f9d55' : s.reputation >= 45 ? '#c27c0e' : '#d93a3f') + ' ' + BADGE('Avg rating ' + s.avg_rating, '#0a84ff') + ' ' + BADGE(s.escalations + ' held for manager', '#d93a3f') + '</div>' +
  '<div ' + CARD + '><b>Summary</b>' + P(esc(ins.summary_en)) + P(esc(ins.summary_bn)) + TABLE([['Reviews', s.total], ['Positive', s.positive_pct + '%'], ['Sentiment', Object.entries(s.sentiment).map(([k, v]) => k + ' ' + v).join(' · ')], ['Ready / check / held', s.ready + ' / ' + s.review + ' / ' + s.escalations]]) + '</div>' +
  '<div ' + CARD + '><b>Aspects</b>' + GRID(['Aspect', 'Praise', 'Complaints'], ctx.aspects.map(a => [esc(a.aspect), String(a.pos), String(a.neg)])) + '</div>' +
  '<div ' + CARD + '><b>Weekly action list</b>' + GRID(['Priority', 'Action', 'Owner', 'Measure'], ins.actions.map(a => [esc(a.priority), esc(a.action), esc(a.owner), esc(a.metric)])) + '</div>' +
  '<div ' + CARD + '><b>Replies</b>' + GRID(['#', 'Review', 'Sentiment / flags', 'Reply · status'], ctx.items.map(x => [esc(x.id), esc(x.text), '<b style="color:' + sc[x.sentiment] + '">' + esc(x.sentiment) + '</b><br><small>' + esc(x.flags.join(', ')) + '</small>', esc(x.reply) + '<br><small><b>' + esc(x.status) + '</b> · ' + esc(x.route) + '</small>'])) + '</div>' +
  P('<small>A richer dashboard with charts: <a href="' + 'https://n8n.saizul.com/webhook/review-manager' + '">open the custom UI</a>.</small>') + FOOT;""",
              r"""
const out = { ok: true, business: ctx.business, type: ctx.type, stats: ctx.stats, aspects: ctx.aspects, trend: ctx.trend, insights: ctx.insights, truncated: ctx.truncated,
  items: ctx.items.map(x => ({ id: x.id, date: x.date, rating: x.rating, platform: x.platform, text: x.text, sentiment: x.sentiment, score: x.score, language: x.language, aspects: x.aspects, flags: x.flags, reply: x.reply, status: x.status, route: x.route, guard: x.guard })),
  engine: [...new Set(ctx.models)].join(' + '), seconds: Math.round((Date.now() - ctx.t0) / 100) / 10 };""",
              "review-manager", ui_b.reviews_html(N8N_URL + "/webhook/review-manager-api", GHB + "n8n-ai-review-reputation-manager"), "Reviews analysed")
    return wf.dump()


# ============================================================================================
# B2 · AI Proposal & Quote Generator
# ============================================================================================
CATS = {"ux_ui": "UX/UI design", "frontend": "Front-end pages", "backend": "Back-end / database", "integration": "Third-party integration",
        "ai": "AI assistant / chatbot", "automation": "Workflow automation", "mobile": "Mobile app", "reporting": "Dashboard / reporting",
        "content_seo": "Content + SEO setup", "training": "Training + handover", "custom": "Other / custom"}
HRS = {"ux_ui": [10, 24, 48], "frontend": [12, 28, 56], "backend": [12, 32, 64], "integration": [8, 20, 40], "ai": [12, 30, 60],
       "automation": [6, 16, 32], "mobile": [24, 56, 110], "reporting": [8, 20, 40], "content_seo": [6, 14, 28], "training": [4, 8, 16], "custom": [10, 24, 48]}

PROP_START = r"""
const currency = f.currency === 'USD' ? 'USD' : 'BDT';
let rate = Number(f.rate); const lim = currency === 'USD' ? [1, 500] : [100, 50000];
if (!isFinite(rate) || rate < lim[0] || rate > lim[1]) rate = currency === 'USD' ? 15 : 1500;
const brief = String(f.brief || '').trim().slice(0, 6000);
if (brief.length < 60) throw new Error('Please paste the client brief (a few sentences at least) or press Load sample.');
const now = new Date(Date.now() + 6 * 3600e3);
const sdq = $getWorkflowStaticData('global'); sdq.seq = (sdq.seq || 0) + 1;
const ctx = { client: clip(String(f.client || '').trim() || 'Sample Client', 80), agency: clip(String(f.agency || '').trim() || 'Demo Studio', 80), currency, rate,
  rush: /rush/i.test(String(f.urgency || '')), language: /bang/i.test(String(f.language || '')) ? 'Bangla' : 'English', brief,
  today: now.toISOString().slice(0, 10), ref: 'PRP-' + now.toISOString().slice(0, 10).replace(/-/g, '') + '-' + String(100 + sdq.seq % 900), t0: Date.now(), models: [] };
"""

MONEY_STRIP = r"""const noMoney = s => String(s || '').replace(/(BDT|USD|Tk\.?|taka|টাকা|৳|\$)\s?[\d][\d,.]*(\s?(lakh|lac|k|thousand|লাখ|হাজার))?/gi, '[see pricing]').replace(/[\d][\d,.]*\s?(lakh|lac|লাখ)\s?(taka|টাকা)?/gi, '[see pricing]');
"""


def proposal():
    ai_sub("szCsPropReqs0001", "CS-P · Proposal · 1 Requirement extractor (AI)",
           "## Sub-workflow 1 · Requirement extractor\nFree LLM turns a messy client email or RFQ into structured requirements: objectives, features mapped to rate-card categories with size S/M/L, integrations, deadline, budget mentioned, assumptions and open questions.\n\nCode validates every category and size against the rate card, caps the list and checks the deadline date.",
           r"""const CATS = %s;
""" % json.dumps(CATS) + gbody(
               "`You are a solutions architect at a software agency. Extract structured requirements from this client brief. Brief: \"\"\"${ctx.brief}\"\"\"\nToday is ${ctx.today}.\nAllowed feature categories (use the key): ${Object.entries(CATS).map(([k, v]) => k + ' = ' + v).join('; ')}.\nReturn: project_title (short), project_type, summary (2 sentences), objectives (3-5), features (each {feature (short name), category (key), size (S, M or L by effort), must_have (true/false), notes}), split big asks into separate features, 4-14 features; integrations (list), platforms (list), languages (list), deadline (YYYY-MM-DD if a date is stated or clearly implied, else empty), budget_mentioned (exactly as written, else empty), open_questions (3-6 questions to ask the client), assumptions (3-5).`",
               schema=S({"project_title": STR, "project_type": STR, "summary": STR, "objectives": ARR, "features": LIST({"feature": STR, "category": STR, "size": STR, "must_have": BOOL, "notes": STR}),
                         "integrations": ARR, "platforms": ARR, "languages": ARR, "deadline": STR, "budget_mentioned": STR, "open_questions": ARR, "assumptions": ARR}), temp=0.2, fast=True, max_tokens=5000),
           r"""const CATS = %s; const g = gjson(r) || {};
const features = arr(g.features).map(x => {
  let c = String(x.category || '').toLowerCase().trim(); if (!CATS[c]) { const hit = Object.entries(CATS).find(([k, v]) => v.toLowerCase() === c); c = hit ? hit[0] : 'custom'; }
  const size = ['S', 'M', 'L'].includes(String(x.size || '').toUpperCase().trim()) ? String(x.size).toUpperCase().trim() : 'M';
  return { feature: clip(x.feature, 80), category: c, size, must_have: x.must_have !== false, notes: clip(x.notes, 200) };
}).filter(x => x.feature).slice(0, 16);
if (!features.length) throw new Error('No features could be found in the brief. Please describe what the client needs.');
let deadline = /^\d{4}-\d{2}-\d{2}$/.test(String(g.deadline || '').trim()) ? String(g.deadline).trim() : '';
if (deadline && deadline <= ctx.today) deadline = '';
ctx.req = { project_title: clip(g.project_title, 90) || 'Project proposal', project_type: clip(g.project_type, 60), summary: clip(g.summary, 400), objectives: arr(g.objectives).slice(0, 5).map(s => clip(s, 160)),
  features, integrations: arr(g.integrations).slice(0, 10).map(s => clip(s, 60)), platforms: arr(g.platforms).slice(0, 6).map(s => clip(s, 40)), languages: arr(g.languages).slice(0, 4).map(s => clip(s, 30)),
  deadline, budget_mentioned: clip(g.budget_mentioned, 80), open_questions: arr(g.open_questions).slice(0, 6).map(s => clip(s, 200)), assumptions: arr(g.assumptions).slice(0, 5).map(s => clip(s, 200)) };""" % json.dumps(CATS))

    ai_sub("szCsPropEst00002", "CS-P · Proposal · 2 Estimator (rate card in code + AI scope)",
           "## Sub-workflow 2 · Estimator\n**All numbers come from code**: a sample rate card gives hours per category and size, then discovery, QA (15%), project management (10%), deployment, contingency (10% + 2% per large feature, max 20%) and the rush multiplier. Totals are rounded, the phase plan and payment milestones are calculated, and the deadline is checked.\n\nThe free LLM only writes deliverables per line, risks with mitigations, assumptions and out-of-scope items. Any price it writes is stripped.",
           r"""const CATS = %s, HRS = %s;
const R = ctx.req, mult = ctx.rush ? 1.2 : 1, rate = ctx.rate, cur = ctx.currency;
const lines = R.features.map(x => { const h = HRS[x.category][{ S: 0, M: 1, L: 2 }[x.size]]; return { feature: x.feature, category: x.category, category_label: CATS[x.category], size: x.size, must_have: x.must_have, hours: h, cost: h * rate * mult }; });
const build = lines.reduce((a, l) => a + l.hours, 0);
const qaH = Math.round(build * 0.15), pmH = Math.round(build * 0.10), discH = 16, depH = 10;
const large = lines.filter(l => l.size === 'L').length, contPct = Math.min(20, 10 + 2 * large);
const extras = [{ label: 'Discovery + planning workshop', hours: discH }, { label: 'QA, testing + client UAT (15%%)', hours: qaH }, { label: 'Project management (10%%)', hours: pmH }, { label: 'Deployment + launch', hours: depH }].map(x => Object.assign(x, { cost: x.hours * rate * mult }));
const sub = lines.reduce((a, l) => a + l.cost, 0) + extras.reduce((a, x) => a + x.cost, 0);
extras.push({ label: 'Contingency (' + contPct + '%%)' + (ctx.rush ? ' · rush +20%% already in rates' : ''), hours: 0, cost: sub * contPct / 100 });
const step = cur === 'USD' ? 10 : 500, rnd = v => Math.round(v / step) * step;
lines.forEach(l => l.cost = rnd(l.cost)); extras.forEach(x => x.cost = rnd(x.cost));
const total = lines.reduce((a, l) => a + l.cost, 0) + extras.reduce((a, x) => a + x.cost, 0);
const hours = build + qaH + pmH + discH + depH;
const hc = c => lines.filter(l => c.includes(l.category)).reduce((a, l) => a + l.hours, 0), wk = (h, cap) => Math.max(1, Math.ceil(h / (cap || 60)));
const des = wk(hc(['ux_ui']) + 8), bld = wk(hc(['frontend', 'backend', 'mobile', 'custom', 'content_seo'])), integ = wk(hc(['integration', 'ai', 'automation', 'reporting'])), qaw = wk(qaH, 40);
const bStart = 1 + Math.ceil(des / 2), iStart = bStart + Math.floor(bld / 2), endB = Math.max(bStart + bld, iStart + integ);
const phases = [{ name: 'Discovery', start: 0, weeks: 1 }, { name: 'UX/UI design', start: 1, weeks: des }, { name: 'Build', start: bStart, weeks: bld }, { name: 'Integrations + AI', start: iStart, weeks: integ }, { name: 'QA + UAT', start: endB, weeks: qaw }, { name: 'Launch + training', start: endB + qaw, weeks: 1 }];
const weeks = endB + qaw + 1;
const addDays = d => new Date(Date.parse(ctx.today) + d * 86400e3).toISOString().slice(0, 10);
const launch = addDays(weeks * 7 + 3);
let feasible = true, deadline_note = 'Estimated launch around ' + launch + ' if we start within 3 working days.';
if (R.deadline) { feasible = launch <= R.deadline; deadline_note = feasible ? 'Estimated launch ' + launch + ', before the requested date ' + R.deadline + '.' : 'Requested date ' + R.deadline + ' is earlier than the estimated launch ' + launch + ': phase the optional features after launch or choose rush delivery.'; }
const ms = [['Project start (on signing)', 'Week 1', 30], ['Design approval', 'Week ' + (1 + des), 30], ['UAT sign-off', 'Week ' + (endB + qaw), 30], ['Launch + handover', 'Week ' + weeks, 10]];
let acc = 0; const milestones = ms.map(([name, when, pct], i) => { const amount = i < ms.length - 1 ? rnd(total * pct / 100) : total - acc; acc += amount; return { name, when, pct, amount }; });
ctx.est = { currency: cur, rate, rate_note: cur + ' ' + rate.toLocaleString('en-US') + '/hour blended' + (ctx.rush ? ' x 1.2 rush' : ''), lines, extras, total, hours, weeks, phases, milestones, feasible, deadline_note, launch };
const forAi = lines.map((l, i) => ({ i, feature: l.feature, category: l.category_label, size: l.size, notes: (R.features[i] || {}).notes }));
""" % (json.dumps(CATS), json.dumps(HRS)) + gbody(
               "`You write the scope section of a software proposal for ${ctx.client}. Project: ${R.project_title}. Summary: ${R.summary}. Integrations: ${R.integrations.join(', ')}. Timeline: ${weeks} weeks.\nFeature lines: ${JSON.stringify(forAi)}.\nDo NOT mention any price, hours or currency. Return: deliverables (one item per line: {i, text} where text lists concrete deliverables in max 18 words), risks (3-5 items {risk, mitigation}), assumptions (4-6 short items, include who provides content, API access and third-party accounts), out_of_scope (3-5 short items).`",
               schema=S({"deliverables": LIST({"i": NUM, "text": STR}), "risks": LIST({"risk": STR, "mitigation": STR}), "assumptions": ARR, "out_of_scope": ARR}), temp=0.3, fast=True, max_tokens=4000),
           MONEY_STRIP + r"""const g = gjson(r) || {}; const E = ctx.est;
const dv = {}; for (const d of arr(g.deliverables)) dv[Number(d.i)] = noMoney(clip(d.text, 200));
E.lines.forEach((l, i) => l.deliverables = dv[i] || ('Design, build and test: ' + l.feature));
E.risks = arr(g.risks).slice(0, 5).map(x => ({ risk: noMoney(clip(x.risk, 120)), mitigation: noMoney(clip(x.mitigation, 200)) }));
E.assumptions = [...new Set(ctx.req.assumptions.concat(arr(g.assumptions)).map(s => noMoney(clip(s, 200))))].slice(0, 8);
E.out_of_scope = arr(g.out_of_scope).slice(0, 5).map(s => noMoney(clip(s, 160)));
if (!E.risks.length) E.risks = [{ risk: 'Third-party API access is delayed', mitigation: 'Request credentials in week 1 and build against sandbox accounts first.' }];""")

    ai_sub("szCsPropWrite003", "CS-P · Proposal · 3 Proposal + follow-up writer (AI)",
           "## Sub-workflow 3 · Writer\nFree LLM writes the cover letter, executive summary, approach, next step, a 3-email follow-up sequence (day 2, 5, 10) and a discovery-call agenda, in English or Bangla.\n\nCode strips any money figure from the AI text (prices only come from the estimator), enforces three follow-ups and adds fixed terms.",
           r"""const R = ctx.req, E = ctx.est;
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script (simple, professional)' : 'clear professional English';
""" + gbody(
               "`You are the account manager at ${ctx.agency}, writing to ${ctx.client}. Write in ${L}. Project: ${R.project_title}. Client summary: ${R.summary}. Objectives: ${JSON.stringify(R.objectives)}. Features: ${E.lines.map(l => l.feature).join('; ')}. Timeline ${E.weeks} weeks, phases ${E.phases.map(p => p.name).join(', ')}. Deadline note: ${E.deadline_note}. Open questions: ${JSON.stringify(R.open_questions)}.\nNever write any price, amount, hourly rate or currency (the pricing table is added separately). Do not invent past clients, awards or statistics. Do not say whether the price fits the client's budget. Sign the cover letter as \"The ${ctx.agency} team\" (no name placeholders).\nReturn: title (proposal title), cover_letter (max 170 words, 3 short paragraphs separated by \\n), executive_summary (max 90 words), approach (4-5 bullets), next_step (1-2 sentences), followups (exactly 3 items {day (2, 5 or 10), subject, body (max 80 words)}), call_agenda (4-6 items).`",
               schema=S({"title": STR, "cover_letter": STR, "executive_summary": STR, "approach": ARR, "next_step": STR, "followups": LIST({"day": NUM, "subject": STR, "body": STR}), "call_agenda": ARR}),
               temp=0.6, max_tokens=4000),
           MONEY_STRIP + r"""const g = gjson(r) || {};
const days = [2, 5, 10]; const fu = arr(g.followups).slice(0, 3).map((x, i) => ({ day: days[i], subject: noMoney(clip(x.subject, 120)), body: noMoney(clip(x.body, 700)) }));
while (fu.length < 3) fu.push({ day: days[fu.length], subject: 'Following up on our proposal', body: 'Hello, I wanted to check whether you had a chance to review the proposal. Happy to answer any questions on a short call this week.' });
const cover = noMoney(clip(g.cover_letter, 1600)).replace(/\[(your|sender|account manager)[^\]]*\]/gi, 'The ' + ctx.agency + ' team').replace(/within (your|the) (stated )?budget/gi, 'to your goals');
if (cover.length < 80) throw new Error('The free AI model returned an incomplete proposal. Please try again.');
ctx.writing = { title: noMoney(clip(g.title, 120)) || ctx.req.project_title, cover_letter: cover, executive_summary: noMoney(clip(g.executive_summary, 900)),
  approach: arr(g.approach).slice(0, 5).map(s => noMoney(clip(s, 220))), next_step: noMoney(clip(g.next_step, 300)), followups: fu, call_agenda: arr(g.call_agenda).slice(0, 6).map(s => noMoney(clip(s, 160))) };
ctx.terms = ['This proposal is valid for 30 days from the date above.', 'Payment by milestone as shown in the table; work starts after the first payment.',
  'Two rounds of revisions are included in each design stage; extra changes are quoted at the same hourly rate before work starts.',
  'Source code and intellectual property transfer to the client after the final payment.', '30 days of free bug fixes after launch; ongoing support available as a monthly plan.',
  'Third-party costs (hosting, domain, SMS, payment gateway fees, AI usage) are paid directly by the client.', 'The client provides content, product data and API access within 5 working days of each request.'];""")

    wf = WF("CASE P · AI Proposal & Quote Generator (public demo · main)", "szCsPropMain0001")
    arch_note(wf, "## AI Proposal & Quote Generator\nThree entry points share the same sub-workflows:\n- **Form** `/form/demo-proposal-generator`\n- **Custom web UI** `GET /webhook/proposal-generator`\n- **JSON API** `POST /webhook/proposal-generator-api` (used by the UI)\n\nFlow: brief / RFQ → **SW1** requirement extraction (AI) → **SW2** estimator: rate card + totals in code, AI writes scope text → **SW3** proposal + follow-up writer (AI, money figures stripped) → printable proposal.\n\nIn production: briefs arrive by email or CRM, the proposal is saved to Google Docs/PDF and the follow-ups are scheduled in Gmail or the CRM. Sample rate card · fictional client · free models.", h=380)
    calls = [("SW1 · Extract requirements", "szCsPropReqs0001"), ("SW2 · Estimate (rate card)", "szCsPropEst00002"), ("SW3 · Write proposal", "szCsPropWrite003")]
    dual_main(wf, "AI Proposal & Quote Generator · live demo",
              "Paste a client brief or RFQ. Four connected workflows extract the requirements, price every feature with a sample rate card (all totals calculated in code, never by AI), and write a client-ready proposal with timeline, payment milestones, terms and a follow-up email sequence. A sample brief (fictional Dhaka grocery shop) is pre-filled.\n\nPrinter-friendly version with charts: " + N8N_URL + "/webhook/proposal-generator",
              "demo-proposal-generator", [
                  field("Client name (fictional)", "client", extra={"defaultValue": "Green Leaf Organics"}),
                  field("Your company", "agency", extra={"defaultValue": "Demo Studio"}),
                  field("Currency", "currency", "dropdown", options=["BDT", "USD"]),
                  field("Blended hourly rate (sample, BDT 1500 or USD 15 if empty)", "rate", "number", placeholder="1500"),
                  field("Urgency", "urgency", "dropdown", options=["Standard", "Rush (+20%)"]),
                  field("Proposal language", "language", "dropdown", options=["English", "Bangla"]),
                  field("Client brief / RFQ", "brief", "textarea", required=True, extra={"defaultValue": ui_b.SAMPLE_BRIEF}),
              ], "Generate proposal", PROP_START, calls,
              r"""
const E = ctx.est, W = ctx.writing, R = ctx.req, c = E.currency;
const m = v => c + ' ' + Math.round(v).toLocaleString('en-US');
const html = '<div style="text-align:center">' + BADGE('Total ' + m(E.total), '#0a84ff') + ' ' + BADGE(E.weeks + ' weeks · ' + E.hours + ' h', '#5e5ce6') + ' ' + BADGE(E.feasible ? 'Deadline OK' : 'Deadline tight', E.feasible ? '#1f9d55' : '#d93a3f') + '</div>' +
  '<div ' + CARD + '><b>' + esc(W.title) + '</b>' + P('<small>' + esc(ctx.ref) + ' · for ' + esc(ctx.client) + ' · from ' + esc(ctx.agency) + ' · ' + esc(ctx.today) + '</small>') + BLOG(W.cover_letter) + H('Executive summary') + P(esc(W.executive_summary)) + H('Approach') + UL(W.approach) + '</div>' +
  '<div ' + CARD + '><b>Scope and investment</b>' + GRID(['Feature', 'Deliverables', 'Size', 'Hours', 'Cost'], E.lines.map(l => [esc(l.feature), esc(l.deliverables), l.size, String(l.hours), m(l.cost)]).concat(E.extras.map(x => [esc(x.label), '', '', String(x.hours || ''), m(x.cost)])).concat([['<b>Total</b>', esc(E.rate_note), '', '<b>' + E.hours + '</b>', '<b>' + m(E.total) + '</b>']])) + '</div>' +
  '<div ' + CARD + '><b>Timeline + payments</b>' + P(esc(E.deadline_note)) + GRID(['Phase', 'Starts', 'Weeks'], E.phases.map(p => [esc(p.name), 'Week ' + (p.start + 1), String(p.weeks)])) + GRID(['Milestone', 'When', '%', 'Amount'], E.milestones.map(x => [esc(x.name), esc(x.when), x.pct + '%', m(x.amount)])) + '</div>' +
  '<div ' + CARD + '><b>Risks, assumptions, terms</b>' + H('Risks') + UL(E.risks.map(x => x.risk + ': ' + x.mitigation)) + H('Assumptions') + UL(E.assumptions) + H('Out of scope') + UL(E.out_of_scope) + H('Terms') + UL(ctx.terms) + H('Questions for the client') + UL(R.open_questions) + '</div>' +
  '<div ' + CARD + '><b>Follow-up sequence</b>' + W.followups.map(f => H('Day ' + f.day + ' · ' + esc(f.subject)) + P(nl2br(f.body))).join('') + '</div>' +
  P('<small>Print-ready layout with a Gantt chart: <a href="https://n8n.saizul.com/webhook/proposal-generator">open the custom UI</a>.</small>') + FOOT;""",
              r"""
const out = { ok: true, ref: ctx.ref, client: ctx.client, agency: ctx.agency, date: ctx.today, valid_until: new Date(Date.parse(ctx.today) + 30 * 86400e3).toISOString().slice(0, 10),
  req: ctx.req, estimate: ctx.est, writing: ctx.writing, terms: ctx.terms, engine: [...new Set(ctx.models)].join(' + '), seconds: Math.round((Date.now() - ctx.t0) / 100) / 10 };""",
              "proposal-generator", ui_b.proposal_html(N8N_URL + "/webhook/proposal-generator-api", GHB + "n8n-ai-proposal-quote-generator"), "Proposal ready", rate=(15, 60))
    return wf.dump()


ALL = {"reviews": reviews, "proposal": proposal}

if __name__ == "__main__":
    for k in sys.argv[1:] or list(ALL):
        ALL[k]()
    print("built", sys.argv[1:] or list(ALL), "into", OUT)

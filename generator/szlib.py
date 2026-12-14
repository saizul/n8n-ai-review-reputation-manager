"""Shared generator library for saizul.com public n8n demos.
FREE MODELS ONLY (user rule):
  - Groq free:        openai/gpt-oss-120b (main), openai/gpt-oss-20b (fast), whisper-large-v3-turbo (audio)
  - OpenRouter :free: nvidia/nemotron-3-ultra-550b-a55b:free (text fallback),
                      nvidia/nemotron-3.5-super-vl:free (vision), google/gemma-4-31b-it:free (vision fallback)
Credentials are referenced by id only (predefined credential types groqApi / openRouterApi); no keys in files.
Every LLM call = Groq node (retry) -> on error -> OpenRouter :free fallback node.
"""
import json, os, uuid, textwrap

OUT = os.environ.get("SZ_OUT", "out")
GROQ = {"groqApi": {"id": "GROQ_CREDENTIAL_ID", "name": "Groq"}}
OPENR = {"openRouterApi": {"id": "OPENROUTER_CREDENTIAL_ID", "name": "OpenRouter"}}
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_STT = "https://api.groq.com/openai/v1/audio/transcriptions"
OR_URL = "https://openrouter.ai/api/v1/chat/completions"
M_MAIN, M_FAST = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
M_OR_TEXT, M_OR_VL, M_OR_VL2 = "nvidia/nemotron-3-ultra-550b-a55b:free", "nvidia/nemotron-3.5-super-vl:free", "google/gemma-4-31b-it:free"
ALLOWED_MODELS = {M_MAIN, M_FAST, M_OR_TEXT, M_OR_VL, M_OR_VL2, "whisper-large-v3-turbo"}

NOTE_EN = "Note: this public demo runs on free AI models, so accuracy is limited. With paid, better models the output is much better."
NOTE_BN = "নোট: এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।"
DEMO_NOTE = NOTE_EN + "\n" + NOTE_BN

JS_LIB = r"""
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pick = (o, ...keys) => { for (const k of keys) { if (o && o[k] !== undefined && o[k] !== null && o[k] !== '') return o[k]; } return ''; };
const clip = (s, n) => String(s ?? '').slice(0, n);
function gtext(r){
  if (r && r.error) throw new Error('The free AI model is busy right now (' + clip(JSON.stringify(r.error), 160) + '). Please try again in a minute.');
  const m = (((r || {}).choices || [])[0] || {}).message;
  if (!m) throw new Error('The free AI model did not answer (' + clip(JSON.stringify(r), 160) + '). Please try again in a minute.');
  let t = m.content; if (Array.isArray(t)) t = t.map(x => x.text || '').join('');
  t = String(t || '').replace(/【[^】]*】/g, '').trim();
  if (!t) throw new Error('The free AI model returned an empty answer. Please try again.');
  return t;
}
function gjson(r){
  const t = gtext(r).replace(/^```(?:json)?\s*/i, '').replace(/```\s*$/, '').trim();
  try { return JSON.parse(t); } catch (e) {
    const a = t.indexOf('{'), b = t.lastIndexOf('}');
    if (a >= 0 && b > a) { try { return JSON.parse(t.slice(a, b + 1)); } catch (e2) {} }
    throw new Error('The free AI model answered in a broken format. Please press back and try again.');
  }
}
function gsources(r){
  const m = ((((r || {}).choices) || [])[0] || {}).message || {}; const out = [];
  for (const t of (m.executed_tools || [])) {
    for (const x of String(t.output || '').matchAll(/【\d+†([^†】]+)†([^】\s]+)】/g)) {
      const d = x[2].trim(); const title = x[1].replace(/\s*L\d+:\s*/g, ' ').replace(/\\\|/g, '|').replace(/\s+/g, ' ').trim();
      if (/^[a-z0-9.-]+\.[a-z]{2,}$/i.test(d) && !out.find(o => o.title === title)) out.push({ title, uri: 'https://' + d });
    }
  }
  return out;
}
const arr = x => Array.isArray(x) ? x : (x ? [x] : []);
const CARD = 'style="background:#fff;border:1px solid #e6ebf3;border-radius:18px;padding:18px 20px;margin:14px 0;text-align:left;box-shadow:0 12px 32px -20px rgba(16,40,90,.28);color:#2b3a52;line-height:1.55"';
const H = (t) => '<h3 style="margin:18px 0 8px;font-size:16.5px;font-weight:700;letter-spacing:-.01em;color:#0f1b2d;text-align:left">' + t + '</h3>';
const P = (t) => '<p style="margin:7px 0;text-align:left;line-height:1.6;color:#2b3a52">' + t + '</p>';
const UL = (a) => '<ul style="text-align:left;margin:8px 0 8px 20px;line-height:1.6;color:#2b3a52">' + arr(a).map(x => '<li>' + esc(typeof x === 'object' ? JSON.stringify(x) : x) + '</li>').join('') + '</ul>';
const BADGE = (t, c) => '<span style="display:inline-block;padding:5px 12px;border-radius:999px;background:' + c + ';color:#fff;font-size:12.5px;font-weight:650;letter-spacing:.01em;box-shadow:0 6px 16px -8px ' + c + '">' + esc(t) + '</span>';
const TABLE = (rows) => '<table style="width:100%;border-collapse:collapse;font-size:14.5px;text-align:left;margin-top:8px">' + rows.map(r => '<tr><td style="color:#5b6b80;padding:9px 12px 9px 0;vertical-align:top;border-top:1px solid #eef2f7;width:38%">' + esc(r[0]) + '</td><td style="padding:9px 0;border-top:1px solid #eef2f7;color:#0f1b2d;font-weight:600">' + esc(r[1]) + '</td></tr>').join('') + '</table>';
const GRID = (head, rows) => '<div style="overflow-x:auto;border:1px solid #e6ebf3;border-radius:14px;margin-top:8px"><table style="width:100%;border-collapse:collapse;background:#fff;font-size:13.5px;text-align:left"><tr style="background:#f3f6fb">' + head.map(h => '<th style="padding:10px 12px;font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:#5b6b80;font-weight:650">' + esc(h) + '</th>').join('') + '</tr>' + rows.map(r => '<tr>' + r.map(c => '<td style="padding:10px 12px;border-top:1px solid #eef2f7;vertical-align:top;color:#0f1b2d">' + c + '</td>').join('') + '</tr>').join('') + '</table></div>';
const LANG = l => /bang|বাং/i.test(String(l)) ? 'Bangla written in Bengali script (বাংলা অক্ষরে), never Banglish/Latin letters' : 'English';
const BLOG = t => String(t || '').split(/\n/).map(l => l.trim()).filter(Boolean).map(l => /^#{1,4} /.test(l) ? '<h4 style="margin:12px 0 4px;text-align:left">' + esc(l.replace(/^#+ /, '')) + '</h4>' : P(esc(l))).join('');
const nl2br = s => esc(s).replace(/\n/g, '<br>');
const NOTE = '<div style="margin:22px 0 6px;padding:14px 16px;border-radius:16px;background:linear-gradient(180deg,#fffaf0,#fff6e0);border:1px solid #f3d995;font-size:13px;text-align:left;line-height:1.6;color:#6b4e00"><b style="display:block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#b26a00;margin-bottom:4px">Free-model demo</b>__NOTE_EN__<br>__NOTE_BN__</div>';
const FOOT = NOTE + '<div style="margin-top:18px;display:flex;flex-wrap:wrap;gap:8px;justify-content:center"><a href="https://saizul.com/ai-automation-projects/" target="_blank" style="padding:10px 16px;border-radius:999px;background:linear-gradient(135deg,#0a84ff,#5e5ce6);color:#fff;font-weight:600;font-size:14px;text-decoration:none">More live demos</a><a href="https://saizul.com/contact/" target="_blank" style="padding:10px 16px;border-radius:999px;background:#fff;border:1px solid #d5ddea;color:#0f1b2d;font-weight:600;font-size:14px;text-decoration:none">Build this for my business</a></div><p style="margin-top:14px;font-size:12px;color:#8a97aa;text-align:center;line-height:1.55">Built with self-hosted n8n + free AI models (Groq gpt-oss / OpenRouter :free) by Saizul Amin. All data is sample/fake. In production this connects to your real channels, CRM and systems.</p>';
""".replace("__NOTE_EN__", NOTE_EN).replace("__NOTE_BN__", NOTE_BN)


def RATE(limit=30, daily=None):
    daily = daily or limit * 5
    return r"""
const sd = $getWorkflowStaticData('global');
const _now = new Date(Date.now() + 6 * 3600e3).toISOString();
const hour = _now.slice(0, 13), day = _now.slice(0, 10);
if (!sd.rl || sd.rl.h !== hour) sd.rl = { h: hour, n: 0 };
if (!sd.rd || sd.rd.d !== day) sd.rd = { d: day, n: 0 };
sd.rl.n++; sd.rd.n++;
if (sd.rl.n > %d) throw new Error('This public demo has reached its hourly limit (free AI quota). Please try again later. / ডেমোর ঘণ্টাভিত্তিক সীমা শেষ, একটু পরে চেষ্টা করুন।');
if (sd.rd.n > %d) throw new Error('This public demo has reached its daily limit (free AI quota). Please try again tomorrow. / আজকের সীমা শেষ, আগামীকাল চেষ্টা করুন।');
""" % (limit, daily)


def S(props, req=None):
    return {"type": "OBJECT", "properties": props}

STR = {"type": "STRING"}
NUM = {"type": "NUMBER"}
BOOL = {"type": "BOOLEAN"}
ARR = {"type": "ARRAY", "items": {"type": "STRING"}}
def LIST(props): return {"type": "ARRAY", "items": S(props)}


def hint(s):
    """Compact JSON-shape hint for the prompt."""
    t = s.get("type")
    if t == "OBJECT":
        return "{" + ", ".join(f'"{k}": {hint(v)}' for k, v in s["properties"].items()) + "}"
    if t == "ARRAY":
        return "[" + hint(s["items"]) + ", ...]"
    return {"STRING": "string", "NUMBER": "number", "BOOLEAN": "true|false"}.get(t, "string")


def gbody(prompt_js, schema=None, search=False, temp=0.5, parts_js=None, fast=False, max_tokens=3500):
    """JS that builds an OpenAI-compatible chat body into variable gbody (Groq first)."""
    s = "const prompt = " + prompt_js + ";\n"
    if schema:
        s += "const _jp = prompt + %s;\n" % json.dumps("\n\nReturn ONLY one valid JSON object, no markdown, no extra text, with exactly this shape: " + hint(schema))
    else:
        s += "const _jp = prompt;\n"
    if parts_js:  # vision: parts_js must be a JS array of OpenAI content parts; first text part gets the JSON hint
        s += "const _parts = %s; if (_parts[0] && _parts[0].type === 'text') _parts[0].text += _jp.slice(prompt.length);\n" % parts_js
        s += "const gbody = { model: %s, temperature: %s, max_tokens: 4000, messages: [{ role: 'user', content: _parts }] };\n" % (json.dumps(M_OR_VL), temp)
    else:
        s += "const gbody = { model: %s, temperature: %s, reasoning_effort: 'low', max_completion_tokens: %d, messages: [{ role: 'user', content: _jp }] };\n" % (
            json.dumps(M_FAST if fast else M_MAIN), temp, max_tokens)
    if schema and not search:
        s += "gbody.response_format = { type: 'json_object' };\n"
    if search:
        s += "gbody.tools = [{ type: 'browser_search' }];\n"
    return s



# ---- Demo UI theme (matches saizul.com: Apple blue, soft glass, Inter + Hind Siliguri) ----
_CSS_BASE = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Hind+Siliguri:wght@400;500;600;700&display=swap');
:root{--font-family:'Inter','Hind Siliguri',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;--font-weight-bold:650;
--font-size-body:14px;--font-size-label:14px;--font-size-input:15px;--font-size-header:26px;--font-size-paragraph:15px;--font-size-subheader:15px;
--font-size-html-h1:26px;--font-size-html-h2:21px;--font-size-html-h3:17px;--font-size-html-h4:15px;
--color-background:#f3f6fb;--color-card-bg:rgba(255,255,255,.92);--color-card-border:rgba(15,27,45,.08);--color-card-shadow:rgba(16,40,90,.10);
--color-link:#0071e3;--color-header:#0f1b2d;--color-label:#1d2b40;--color-input-border:#d5ddea;--color-input-text:#0f1b2d;
--color-focus-border:#0071e3;--color-submit-btn-bg:#0071e3;--color-submit-btn-text:#fff;--color-required:#e5484d;--color-html-text:#2b3a52;
--color-html-link:#0071e3;--color-header-subtext:#5b6b80;--border-radius-card:28px;--card-border-radius:28px;--border-radius-input:14px;
--padding-card:34px;--card-padding:34px;--padding-form-input:13px 14px;--submit-btn-height:54px;--checkbox-size:20px;
--box-shadow-card:0 1px 0 rgba(255,255,255,.9) inset,0 30px 80px -30px rgba(16,40,90,.28),0 8px 24px -12px rgba(16,40,90,.12)}
body{background:radial-gradient(900px 520px at 12% -8%,rgba(0,113,227,.16),transparent 60%),radial-gradient(800px 520px at 100% 0%,rgba(191,90,242,.13),transparent 60%),radial-gradient(700px 500px at 50% 110%,rgba(48,209,88,.08),transparent 60%),#f3f6fb;min-height:100vh;-webkit-font-smoothing:antialiased}
.container{padding-top:44px;padding-bottom:56px}
.card{backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid rgba(15,27,45,.07)}
.form-header{text-align:left}
.form-header::before{content:'● LIVE n8n DEMO · SAIZUL AMIN';display:inline-block;margin-bottom:16px;padding:6px 12px;border-radius:999px;background:rgba(0,113,227,.08);color:#0071e3;font:600 11.5px/1 'Inter',sans-serif;letter-spacing:.09em}
.form-header h1{font-weight:800;letter-spacing:-.025em;line-height:1.15;color:#0f1b2d;text-align:left}
.form-header p{color:#5b6b80;line-height:1.6;text-align:left;margin-top:10px}
label,.form-label{font-weight:600;color:#1d2b40;letter-spacing:-.005em}
.form-input,input[type=text],input[type=email],input[type=number],input[type=date],input[type=password],textarea,select{border-radius:14px!important;border:1px solid #d5ddea!important;background:#fff!important;color:#0f1b2d!important;transition:border-color .2s,box-shadow .2s}
textarea{min-height:120px;line-height:1.55}
.form-input:focus,input:focus,textarea:focus,select:focus{outline:none!important;border-color:#0071e3!important;box-shadow:0 0 0 4px rgba(0,113,227,.15)!important}
::placeholder{color:#97a3b6;opacity:1}
.multiselect{display:flex;flex-wrap:wrap;gap:8px}
.multiselect-option{display:flex;align-items:center;gap:8px;padding:9px 14px;border:1px solid #d5ddea;border-radius:999px;background:#fff;transition:all .2s}
.multiselect-option:has(input:checked){border-color:#0071e3;background:rgba(0,113,227,.07)}
.multiselect-option label{font-weight:500}
input[type=checkbox],input[type=radio]{accent-color:#0071e3}
.file-input-wrapper{border:1.5px dashed #b9c6da!important;border-radius:16px!important;background:rgba(0,113,227,.03)!important}
#submit-btn{border-radius:16px;font-weight:650;font-size:16px;letter-spacing:-.01em;background:linear-gradient(135deg,#0a84ff,#5e5ce6);box-shadow:0 14px 30px -12px rgba(10,132,255,.6),inset 0 1px 0 rgba(255,255,255,.35);transition:transform .15s,box-shadow .2s}
#submit-btn:hover{transform:translateY(-1px);box-shadow:0 18px 36px -12px rgba(10,132,255,.7),inset 0 1px 0 rgba(255,255,255,.35)}
#submit-btn svg{fill:#fff}
.error-show{color:#e5484d}
@media (max-width:520px){:root{--padding-card:22px;--card-padding:22px;--font-size-header:22px}.container{padding-top:20px}}
"""
FORM_CSS = _CSS_BASE + ":root{--container-width:560px}"
RESULT_CSS = _CSS_BASE + r""":root{--container-width:760px}
.form-header::before{content:'✓ RESULT · LIVE n8n DEMO'}
.card table{border-radius:12px;overflow:hidden}
.card h3,.card h4{color:#0f1b2d;letter-spacing:-.01em}
.card a{color:#0071e3}
"""
CHAT_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Hind+Siliguri:wght@400;500;600&display=swap');
:root{--chat--color-primary:#0071e3;--chat--color-primary-shade-50:#0062c4;--chat--color-primary-shade-100:#0053a6;--chat--color-secondary:#5e5ce6;--chat--color-secondary-shade-50:#4f4dd1;
--chat--color-white:#ffffff;--chat--color-light:#f3f6fb;--chat--color-light-shade-50:#e6ebf3;--chat--color-light-shade-100:#d5ddea;--chat--color-medium:#c0c9d8;--chat--color-dark:#0f1b2d;
--chat--color-disabled:#97a3b6;--chat--color-typing:#5b6b80;--chat--spacing:1rem;--chat--border-radius:18px;--chat--transition-duration:.2s;
--chat--font-family:'Inter','Hind Siliguri',-apple-system,BlinkMacSystemFont,sans-serif;
--chat--header--background:linear-gradient(135deg,#0b1020,#1b2450);--chat--header--color:#fff;--chat--heading--font-size:1.6em;--chat--subtitle--line-height:1.5;
--chat--message--font-size:15px;--chat--message--line-height:1.55;--chat--message--border-radius:18px;
--chat--message--bot--background:#ffffff;--chat--message--bot--color:#0f1b2d;--chat--message--bot--border:1px solid #e3e8f1;
--chat--message--user--background:linear-gradient(135deg,#0a84ff,#5e5ce6);--chat--message--user--color:#fff;
--chat--input--border-radius:16px;--chat--input--border:1px solid #d5ddea;--chat--input--send--button--color:#0071e3;
--chat--body--background:radial-gradient(700px 400px at 0% 0%,rgba(0,113,227,.08),transparent 60%),#f3f6fb;--chat--footer--background:#ffffff}
html,body{background:radial-gradient(900px 520px at 12% -8%,rgba(0,113,227,.16),transparent 60%),radial-gradient(800px 520px at 100% 0%,rgba(191,90,242,.13),transparent 60%),#eef2f8!important}
.chat-layout{max-width:880px;margin:24px auto!important;height:calc(100vh - 48px)!important;border-radius:28px;overflow:hidden;border:1px solid rgba(15,27,45,.08);box-shadow:0 30px 80px -30px rgba(16,40,90,.35)}
.chat-header{padding:22px 28px!important}.chat-header p{opacity:.75}
.chat-message{box-shadow:0 8px 20px -14px rgba(16,40,90,.35)}
.chat-message.chat-message-from-user{background:linear-gradient(135deg,#0071e3,#5e5ce6)!important;color:#fff!important}
.chat-message.chat-message-from-user *{color:#fff!important}
.chat-message.chat-message-from-bot{background:#fff!important;color:#0f1b2d!important}
.chat-footer{border-top:1px solid #e6ebf3}
@media (max-width:700px){.chat-layout{margin:0!important;height:100vh!important;border-radius:0;border:0}}
"""


def _apply_theme(nodes):
    for n in nodes:
        t, p = n["type"], n["parameters"]
        if t == "n8n-nodes-base.formTrigger" or (t == "n8n-nodes-base.form" and p.get("operation") != "completion"):
            p.setdefault("options", {})["customCss"] = FORM_CSS
        elif t == "n8n-nodes-base.form":
            p.setdefault("options", {})["customCss"] = RESULT_CSS
        elif t == "@n8n/n8n-nodes-langchain.chatTrigger":
            p.setdefault("options", {})["customCss"] = CHAT_CSS

class WF:
    def __init__(self, name, wid, tags=None):
        assert len(wid) == 16, wid
        self.name, self.id = name, wid
        self.nodes, self.conns = [], {}
        self.alias = {}  # llm primary node -> fallback node (both feed the next node)
        self.tags = tags or []

    def add(self, name, type_, ver, params, pos, **extra):
        n = {"parameters": params, "id": str(uuid.uuid5(uuid.NAMESPACE_URL, self.id + name)),
             "name": name, "type": type_, "typeVersion": ver, "position": list(pos)}
        n.update(extra)
        self.nodes.append(n)
        return name

    def link(self, a, b, out=0, kind="main", inp=0):
        c = self.conns.setdefault(a, {}).setdefault(kind, [])
        while len(c) <= out:
            c.append([])
        c[out].append({"node": b, "type": kind, "index": inp})
        if kind == "main" and a in self.alias and out == 0:
            self.link(self.alias[a], b, 0, kind, inp)

    def chain(self, *names):
        for a, b in zip(names, names[1:]):
            self.link(a, b)

    def code(self, name, js, pos, lib=True):
        return self.add(name, "n8n-nodes-base.code", 2, {"jsCode": (JS_LIB if lib else "") + js}, pos)

    def llm(self, name, pos, body_field="gbody", vision=False):
        """Free-model call: primary node + OpenRouter :free fallback on error. Returns primary name.
        The node feeding `name` must expose $json.<body_field>; fallback re-reads it from that same item."""
        if vision:
            primary_url, cred, ctype, fb_model = OR_URL, OPENR, "openRouterApi", M_OR_VL2
        else:
            primary_url, cred, ctype, fb_model = GROQ_URL, GROQ, "groqApi", M_OR_TEXT
        self.add(name, "n8n-nodes-base.httpRequest", 4.2, {
            "method": "POST", "url": primary_url,
            "authentication": "predefinedCredentialType", "nodeCredentialType": ctype,
            "sendBody": True, "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify($json.%s) }}" % body_field,
            "options": {"timeout": 150000},
        }, pos, credentials=cred, retryOnFail=True, maxTries=2, waitBetweenTries=5000, onError="continueErrorOutput")
        fb = name + " · fallback"
        # fallback: same request on an OpenRouter :free model; Groq-only fields removed
        self.add(fb, "n8n-nodes-base.httpRequest", 4.2, {
            "method": "POST", "url": OR_URL,
            "authentication": "predefinedCredentialType", "nodeCredentialType": "openRouterApi",
            "sendBody": True, "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify(Object.assign({}, $('%s').item.json.%s, { model: '%s', tools: undefined, reasoning_effort: undefined, max_completion_tokens: undefined, max_tokens: 4000 })) }}" % ("__PREV__", body_field, fb_model),
            "options": {"timeout": 150000},
        }, [pos[0], pos[1] + 200], credentials=OPENR, retryOnFail=True, maxTries=2, waitBetweenTries=8000)
        self.alias[name] = fb
        self.link(name, fb, 1)
        return name

    def note(self, text, pos, w=460, h=260, color=5):
        p = {"content": text, "height": h, "width": w, "color": color}
        self.add("Note " + str(len(self.nodes)), "n8n-nodes-base.stickyNote", 1, p, pos)

    def sub_trigger(self, pos=(0, 0), name="Called by parent workflow"):
        return self.add(name, "n8n-nodes-base.executeWorkflowTrigger", 1.1, {"inputSource": "passthrough"}, pos)

    def call(self, name, wid, pos, each=False):
        return self.add(name, "n8n-nodes-base.executeWorkflow", 1.2, {
            "source": "database", "workflowId": {"__rl": True, "value": wid, "mode": "id"},
            "mode": "each" if each else "once", "options": {"waitForSubWorkflow": True}}, pos)

    def _fix_fallbacks(self):
        # resolve __PREV__ = the node feeding each llm primary
        for prim, fb in self.alias.items():
            prev = None
            for a, kinds in self.conns.items():
                for outs in kinds.get("main", []):
                    if any(c["node"] == prim for c in outs):
                        prev = a
            assert prev, "no input for " + prim
            for n in self.nodes:
                if n["name"] == fb:
                    n["parameters"]["jsonBody"] = n["parameters"]["jsonBody"].replace("__PREV__", prev)

    def dump(self, out=None):
        self._fix_fallbacks()
        _apply_theme(self.nodes)
        raw = json.dumps(self.nodes)
        assert "gemini" not in raw.lower() and "googlePalm" not in raw and "openAiApi" not in raw, self.name
        for bad in ("szGoogle", "szFacebook", "szTelegram", "szOpenAiKey", "PRIVATE_CREDENTIAL_ID"):
            assert bad not in raw, (self.name, bad)
        wf = {"id": self.id, "name": self.name, "nodes": self.nodes, "connections": self.conns,
              "active": False, "settings": {"executionOrder": "v1", "timezone": "Asia/Dhaka",
                                            "saveDataSuccessExecution": "all", "saveManualExecutions": True,
                                            "callerPolicy": "workflowsFromSameOwner"},
              "pinData": {}, "tags": []}
        d = out or OUT
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.id + ".json"), "w") as f:
            json.dump(wf, f, indent=1, ensure_ascii=False)
        return self.id


def field(label, name, type_="text", required=False, placeholder=None, options=None, extra=None):
    f = {"fieldLabel": label, "fieldName": name, "fieldType": type_, "requiredField": required}
    if placeholder:
        f["placeholder"] = placeholder
    if options:
        f["fieldOptions"] = {"values": [{"option": o} for o in options]}
    if extra:
        f.update(extra)
    return f


def form_trigger(wf, title, desc, path, fields, pos, button="Run the AI agent"):
    return wf.add("Demo form", "n8n-nodes-base.formTrigger", 2.5, {
        "formTitle": title, "formDescription": desc + "\n\n" + DEMO_NOTE,
        "formFields": {"values": fields},
        "responseMode": "lastNode",
        "options": {"path": path, "buttonLabel": button, "appendAttribution": False, "ignoreBots": True},
    }, pos, webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, path)))


_RES_STYLE = ("<style>@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Hind+Siliguri:wght@400;500;600;700&display=swap');"
              "html,body{margin:0;min-height:100%;background:radial-gradient(900px 520px at 12% -8%,rgba(0,113,227,.14),transparent 60%),"
              "radial-gradient(800px 520px at 100% 0%,rgba(191,90,242,.12),transparent 60%),#f3f6fb;"
              "font-family:'Inter','Hind Siliguri',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:#2b3a52;-webkit-font-smoothing:antialiased}"
              ".szr{max-width:800px;margin:40px auto 56px;padding:0 16px;box-sizing:border-box}"
              ".szr-card{font-size:15px;line-height:1.55;background:rgba(255,255,255,.95);border:1px solid rgba(15,27,45,.07);border-radius:28px;padding:32px 30px;"
              "box-shadow:0 30px 80px -30px rgba(16,40,90,.28),0 8px 24px -12px rgba(16,40,90,.12)}"
              ".szr-k{display:inline-block;margin-bottom:12px;padding:6px 12px;border-radius:999px;background:rgba(48,209,88,.12);color:#1f8a3d;"
              "font:600 11.5px/1 'Inter',sans-serif;letter-spacing:.09em}"
              ".szr h1{margin:0 0 14px;font-size:28px;font-weight:800;letter-spacing:-.025em;color:#0f1b2d;line-height:1.15}"
              ".szr table td,.szr table th{font-family:inherit}.szr a{color:#0071e3}"
              "@media (max-width:560px){.szr{margin:16px auto}.szr-card{padding:22px 18px;border-radius:22px}.szr h1{font-size:23px}}</style>")


def completion(wf, name, html_expr, pos, title="Result"):
    assert html_expr.startswith("=")
    wrapped = ("=" + _RES_STYLE + '<div class="szr"><div class="szr-card"><div class="szr-k">✓ RESULT · LIVE n8n DEMO</div><h1>'
               + title.replace("&", "&amp;").replace("<", "&lt;") + "</h1>" + html_expr[1:] + "</div></div>")
    assert "{{" not in _RES_STYLE
    return wf.add(name, "n8n-nodes-base.form", 2.5, {
        "operation": "completion", "respondWith": "showText",
        "responseText": wrapped, "options": {"formTitle": title},
    }, pos, webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, wf.id + name)))


def form_page(wf, name, fields, pos, title, desc="", button="Continue", json_expr=None):
    p = {"operation": "page", "options": {"formTitle": title, "formDescription": desc, "buttonLabel": button}}
    if json_expr:
        p.update({"defineForm": "json", "jsonOutput": json_expr})
    else:
        p.update({"defineForm": "fields", "formFields": {"values": fields}})
    return wf.add(name, "n8n-nodes-base.form", 2.5, p, pos, webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, wf.id + name)))


def html_field(expr):
    return {"fieldLabel": "Info", "fieldName": "info", "fieldType": "html", "html": expr}

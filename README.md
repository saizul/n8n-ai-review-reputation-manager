# AI Review & Reputation Manager

Four connected n8n workflows turn a batch of customer reviews from Google, Facebook or a delivery app into a reputation dashboard. AI scores every review by sentiment and aspect, a rules layer flags refund, legal and food-safety risks, every review gets a brand-safe reply in the reviewer's language, and the batch becomes a weekly action list with owners. It runs behind its own web dashboard, an n8n form and a JSON API.

**Live web UI:** https://n8n.saizul.com/webhook/review-manager  
**n8n form version:** https://n8n.saizul.com/form/demo-review-manager  
**Case study:** https://saizul.com/project/?id=ai-review-manager

![Live dashboard: reputation score, sentiment, weekly rating trend and aspect analysis for 16 sample reviews](screenshots/ui-dashboard.webp)

> **Note:** This public demo runs on free AI models (Groq gpt-oss and OpenRouter free models), so accuracy is limited. With paid, better models the output is much better.
>
> **নোট:** এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।

## The problem

Restaurants, clinics, hotels and online shops collect reviews on several platforms, in English, Bangla and Banglish. Owners reply late or not at all, copy the same answer everywhere, and sometimes reply in public to a refund demand or a food-safety complaint in a way that makes it worse. Nobody turns the reviews into a list of what to fix this week.

## Architecture

```mermaid
flowchart LR
  S0["Reviews in<br/><small>Google · Facebook · delivery apps</small>"]
  S1["SW1 · Sentiment + aspects<br/><small>AI + risk-flag rules</small>"]
  S2["SW2 · Reply drafter<br/><small>AI · reviewer's language</small>"]
  S3["Guard + routing<br/><small>rules · ready / check / hold</small>"]
  S4["SW3 · Insights<br/><small>stats in code + AI themes</small>"]
  S5["Dashboard<br/><small>score · trend · aspects</small>"]
  S6["Weekly actions<br/><small>owner + metric</small>"]
  S0 --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  classDef ai fill:#eef0ff,stroke:#5e5ce6
  class S1 ai
  class S2 ai
  class S4 ai
```

One main workflow has **three entry points** that share the same three sub-workflows:

| Entry point | URL | Returns |
|---|---|---|
| Custom web UI | `GET /webhook/review-manager` | HTML page (in `ui/index.html`), served by a Respond to Webhook node |
| JSON API | `POST /webhook/review-manager-api` | JSON used by the web UI (CORS enabled, errors returned as `{ok:false,error}`) |
| n8n form | `/form/demo-review-manager` | Server-rendered result page |

## Workflows (4)

| File | Workflow | What it does |
|---|---|---|
| `workflows/sub-1-sentiment-aspects-ai-rules.json` | CS-R · Reviews · 1 Sentiment + aspects (AI + rules) | One free-LLM call classifies every review (Positive, Negative, Neutral or Mixed), scores it from -1 to 1 and tags aspects from a fixed list per business type. Bangla and English keyword rules add refund, legal, health-safety, staff-conduct and order-error flags the model might miss. |
| `workflows/sub-2-reply-drafter-approval-routing.json` | CS-R · Reviews · 2 Reply drafter + approval routing | Free LLM drafts a reply per review in the reviewer's language and chosen tone. Code blocks unsafe wording (liability admissions, public refunds or discounts), strips emoji, caps length and routes each reply: Ready to post, Quick check by a team lead, or Hold for manager. |
| `workflows/sub-3-insights-weekly-action-list.json` | CS-R · Reviews · 3 Insights + weekly action list | Code computes the reputation score, average rating, sentiment split, aspect matrix and weekly trend. The free LLM only names praise and complaint themes with likely root causes and writes a prioritised weekly action list plus an owner summary in English and Bangla. |
| `workflows/main-ai-review-reputation-manager.json` | CASE R · AI Review & Reputation Manager (public demo · main) | Serves the custom dashboard, the n8n form and a JSON API from one workflow. Parses up to 25 reviews (date, rating, platform, text), applies an hourly and daily rate limit, calls the three sub-workflows and returns errors as friendly JSON. |

### Workflow canvases

**Main n8n workflow: web UI, form and JSON API entry points sharing three sub-workflows, with error routing**

![Main n8n workflow: web UI, form and JSON API entry points sharing three sub-workflows, with error routing](screenshots/workflow-main.webp)

**Sub-workflow 1: sentiment and aspect scoring with free-model fallback**

![Sub-workflow 1: sentiment and aspect scoring with free-model fallback](screenshots/workflow-sw1-sentiment.webp)

**Sub-workflow 2: reply drafter with guard and approval routing**

![Sub-workflow 2: reply drafter with guard and approval routing](screenshots/workflow-sw2-replies.webp)

**Sub-workflow 3: stats in code, AI themes and weekly actions**

![Sub-workflow 3: stats in code, AI themes and weekly actions](screenshots/workflow-sw3-insights.webp)

### More screenshots

**Weekly action list and drafted replies with approval status (ready, quick check, held for manager)**

![Weekly action list and drafted replies with approval status (ready, quick check, held for manager)](screenshots/ui-actions-replies.webp)

**Custom web UI served by the n8n workflow itself**

![Custom web UI served by the n8n workflow itself](screenshots/ui-start.webp)

## Try the demo

1. Open the live dashboard and press Load sample (16 reviews for a fictional Dhaka restaurant), or paste your own fictional reviews.
2. Press Analyse reviews and read the reputation score, sentiment chart, aspect bars and weekly trend.
3. Scroll to the replies: risky reviews (food poisoning, refund, legal threat) are held for a manager, the rest are ready to copy.

## What it changes

- Every review gets a reply draft in seconds, in the reviewer's own language
- Refund, legal and food-safety complaints never auto-post: a manager sees them first
- One reputation score and trend for all platforms instead of checking each app
- A weekly action list with owners turns complaints into fixes
- In production: Google Business Profile and Facebook Graph API in, approved replies posted by API, weekly report to email or Telegram

## Run it on your own n8n

1. Create two credentials in n8n: **Groq** (free key from console.groq.com) and **OpenRouter** (free key from openrouter.ai). Only free models are used: Groq `openai/gpt-oss-120b` and `openai/gpt-oss-20b`, with OpenRouter `:free` NVIDIA Nemotron as the automatic fallback.
2. Import the JSON files from `workflows/`, sub-workflows first, main last:
   - `workflows/sub-1-sentiment-aspects-ai-rules.json` — CS-R · Reviews · 1 Sentiment + aspects (AI + rules)
   - `workflows/sub-2-reply-drafter-approval-routing.json` — CS-R · Reviews · 2 Reply drafter + approval routing
   - `workflows/sub-3-insights-weekly-action-list.json` — CS-R · Reviews · 3 Insights + weekly action list
   - `workflows/main-ai-review-reputation-manager.json` — CASE R · AI Review & Reputation Manager (public demo · main)
3. Open every HTTP Request node and select your Groq or OpenRouter credential (the files contain placeholders, never keys).
4. In the main workflow, point each *Execute Workflow* node to the imported sub-workflow (n8n gives imported workflows new ids).
5. In the *Serve custom UI (HTML)* node, change the API URL inside the HTML to your own `/webhook/...-api` address (or regenerate it from `generator/`).
6. Publish the sub-workflows, then the main workflow, and open the webhook URL in a browser.

`generator/` holds the Python that builds every workflow JSON and the web UI (`SZ_OUT=out python3 projects_b.py`). Every public entry point has an hourly and daily rate limit and validates its input. All sample data is fictional.

## FAQ

**Can it post replies to Google and Facebook automatically?**  
Yes. The production version reads reviews from the Google Business Profile API and Facebook page ratings, and posts replies by API after approval. The demo only drafts them.

**Does it understand Bangla and Banglish reviews?**  
Yes. Reviews in Bengali script and Bangla written in English letters are analysed, and the reply is written in Bengali script. English reviews get English replies.

**How do you stop the AI from saying something risky in public?**  
Two layers: keyword rules flag refund, legal and health-safety reviews so they are held for a manager, and a guard replaces any reply that admits liability or offers money or discounts in public with a safe template.

**Where do the numbers on the dashboard come from?**  
From code, not from the AI. Reputation score, averages, sentiment split, aspect counts and the weekly trend are calculated in the workflow, so they are always consistent.

**Can I use it for a clinic, hotel or online shop?**  
Yes. The business type switches the aspect list (for example doctor, billing and reports for a clinic, or packaging and returns for a shop).

## Built by

Saizul Amin — AI agent and automation developer, Dhaka, Bangladesh. Want this connected to your real systems? https://saizul.com/ai-automation-services/ · https://saizul.com/contact/

More live demos: https://saizul.com/ai-automation-projects/

License: MIT

# Rayeva AI Systems — Applied AI for Sustainable Commerce

> AI-powered modules that reduce manual catalog effort, automate B2B proposals, and ground every decision in real sustainability logic.

Built with **Flask + Google Gemini (Free Tier)** · SQLite · Pydantic · Clean Architecture

---

## 🚀 Modules Implemented

### ✅ Module 1 — AI Auto-Category & Tag Generator
Accepts a product name, description, material, and brand. Returns:
- **Primary category** (from predefined taxonomy of 8 categories)
- **Sub-category** (from subcategory list per primary)
- **5–10 SEO tags** (lowercase, hyphen-separated)
- **Sustainability filters** (plastic-free, vegan, compostable, etc.)
- **Confidence score** + AI reasoning
- Full result stored in `product_tags` database table

**Endpoint:** `POST /api/categorize`

### ✅ Module 2 — AI B2B Proposal Generator
Accepts client name, industry, budget (INR), requirements, employee count, and sustainability goals. Returns:
- **Recommended product mix** (4–8 items with unit prices, quantities, supplier type)
- **Budget allocation** (% breakdown across categories)
- **Cost breakdown** (subtotal, GST, logistics, total — enforced to stay within budget)
- **Impact positioning** (plastic saved kg, CO₂ avoided, % local sourcing, narrative summary)
- Full result stored in `b2b_proposals` database table

**Endpoint:** `POST /api/proposal`

---

## 🏗️ Architecture Overview

```
rayeva-ai/
├── app.py                  # Flask app factory, blueprint registration
├── config.py               # Environment-based config (API key, DB URL)
├── requirements.txt
├── .env.example
│
├── ai/                     # ── AI Layer (only Claude calls live here)
│   ├── client.py           # Anthropic SDK wrapper + prompt/response logger
│   ├── categorizer.py      # Module 1: prompt builder + parser + DB save
│   └── proposal.py         # Module 2: prompt builder + parser + DB save
│
├── business/               # ── Business Logic Layer (no AI calls here)
│   ├── categories.py       # Predefined category taxonomy + sustainability filters
│   └── validators.py       # Pydantic input schemas for both modules
│
├── models/
│   └── db.py               # SQLAlchemy models: ProductTag, B2BProposal, AILog
│
├── routes/
│   ├── categorizer.py      # Blueprint: GET /categorizer, POST /api/categorize
│   └── proposal.py         # Blueprint: GET /proposal, POST /api/proposal
│
└── templates/              # Jinja2 HTML (dark eco-themed UI)
    ├── base.html
    ├── index.html
    ├── categorizer.html
    └── proposal.html
```

### Key Architectural Decisions

| Decision | Reasoning |
|---|---|
| `ai/` layer is isolated | AI prompts and API calls never live in routes or business logic. Swap Claude for any LLM without touching routes. |
| `business/categories.py` | Predefined category list lives as a Python constant, not hardcoded in prompts. Prompt is built dynamically — change categories once, affects all prompts. |
| Pydantic validation | All inputs are validated before reaching AI — prevents wasted API tokens on bad data. |
| `AILog` table | Every prompt + response + token count is stored. Enables prompt debugging, cost tracking, and audit trails without touching application logs. |
| Budget validation in code | After AI returns the proposal, `proposal.py` checks total ≤ budget. Business rules are enforced in Python, not trusted to LLM output alone. |

---

## 🧠 AI Prompt Design

### Module 1 Prompt Strategy
- **System prompt** tells Claude it is Rayeva's catalog specialist and must return *only* valid JSON.
- **User prompt** injects the full predefined category list and filter list at runtime — Claude selects from real options, not imagined ones.
- **Schema** is provided verbatim in the prompt with field names, types, and rules. This keeps outputs consistent.
- **Reasoning field** requested to make AI decisions auditable.

### Module 2 Prompt Strategy
- **System prompt** establishes Claude as a B2B sustainability consultant — shifts tone to professional procurement.
- **Business constraints** (budget, currency, INR pricing) are injected directly into the prompt so the AI grounds proposals in real market values.
- **Schema** enforces that `budget_allocation` percentages sum to 100 and `cost_breakdown.total <= budget`.
- **Post-generation validation** in Python catches the rare case where the AI overruns the budget.

---

## 📐 API Reference

### POST /api/categorize
```json
{
  "product_name": "Bamboo Toothbrush Pack of 4",
  "description": "Soft bristles, BPA-free, biodegradable handle",
  "material": "Bamboo",
  "brand": "EcoRoot"
}
```
Response:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "primary_category": "Personal Care & Beauty",
    "sub_category": "Oral Care",
    "seo_tags": ["bamboo-toothbrush", "eco-toothbrush", "zero-waste-oral-care", ...],
    "sustainability_filters": ["plastic-free", "biodegradable", "vegan"],
    "confidence_score": 0.97,
    "reasoning": "Bamboo toothbrush is a direct oral care product...",
    "tokens_used": 412
  }
}
```

### POST /api/proposal
```json
{
  "client_name": "GreenNest Hospitality",
  "industry": "Hospitality",
  "budget": 150000,
  "requirements": "Eco-friendly amenities for 80 rooms",
  "employee_count": 120,
  "sustainability_goals": "Eliminate single-use plastics by Q4"
}
```

---

## 🏗️ Architecture Outline: Modules 3 & 4

### Module 3 — AI Impact Reporting Generator
**Approach:** Triggered post-order. Accepts order line items, quantities, and supplier metadata.

**Logic-based estimation (not pure LLM):**
- `plastic_saved_kg` = Σ (product_weight × plastic_intensity_factor) per item
- `carbon_avoided_kg` = distance_saved × transport_mode_factor for local vs. imported
- Local sourcing % = count(local_supplier_items) / total_items

**AI role:** Only the human-readable summary statement is AI-generated. Numerical estimates use deterministic Python formulas grounded in reference data (WRAP reports, IPCC transport factors).

**Storage:** Impact record attached to each `Order` model with FK.

### Module 4 — AI WhatsApp Support Bot
**Stack:** Twilio WhatsApp API (webhook) → Flask route → Claude → Response

**Flow:**
1. User messages WhatsApp number
2. Twilio sends webhook `POST /webhook/whatsapp`
3. Extract user phone + message
4. Look up `Order` by phone number from DB
5. Classify intent: `order_status` / `return_policy` / `refund_escalation` / `general`
6. For `order_status`: inject real DB data into prompt (order ID, status, ETA)
7. For `refund_escalation`: skip AI, flag for human agent via Slack webhook
8. AI generates WhatsApp-formatted response (short, no markdown)
9. Log full conversation to `WhatsAppLog` table (phone, message, response, intent, timestamp)

**Escalation rule:** If sentiment score < -0.5 OR keyword in ["refund", "fraud", "complaint"], bypass AI and route to human queue.

---

## 🛠️ Setup & Run

```bash
# 1. Clone and enter directory
git clone <repo>
cd rayeva-ai

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 5. Run
python app.py
```

Open `http://localhost:5000`

---

## 🔍 Monitoring

- `GET /api/logs` — view all AI prompt/response logs with token counts
- `GET /api/categorize/history` — last 20 categorized products
- `GET /api/proposal/history` — last 20 B2B proposals
- `GET /api/proposal/<id>` — retrieve a specific proposal

---

## 📊 Evaluation Alignment

| Criteria | Implementation |
|---|---|
| Structured AI Outputs | Strict JSON schemas enforced via prompt + post-parse validation |
| Business Logic Grounding | Categories, filters, budget caps enforced in Python, not left to AI |
| Clean Architecture | `ai/`, `business/`, `routes/`, `models/` fully separated |
| Practical Usefulness | Real INR pricing, actual sustainability taxonomy, DB persistence |
| Creativity & Reasoning | AI explains its reasoning; confidence scores; impact narrative generation |

---

*Built for Rayeva AI Systems Assignment — Full Stack / AI Intern Role*

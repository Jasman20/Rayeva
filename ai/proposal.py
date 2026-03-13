import json
from ai.client import ai_client
from models.db import db, B2BProposal


SYSTEM_PROMPT = """You are Rayeva's B2B sustainability consultant AI. You create structured, 
data-driven procurement proposals for businesses transitioning to sustainable products.

You always respond ONLY with valid JSON — no markdown, no explanation, no preamble.
Proposals must be realistic, budget-respecting, and sustainability-focused."""


def build_prompt(client_name: str, industry: str, budget: float,
                 requirements: str, employee_count: int, sustainability_goals: str) -> str:
    return f"""Generate a B2B sustainable product procurement proposal.

CLIENT INFORMATION:
- Company: {client_name}
- Industry: {industry or 'General Business'}
- Budget: ₹{budget:,.0f} (Indian Rupees)
- Employee Count: {employee_count or 'Not specified'}
- Requirements: {requirements or 'General sustainable product sourcing'}
- Sustainability Goals: {sustainability_goals or 'Reduce environmental footprint'}

Generate a proposal with this exact JSON schema:
{{
  "client_name": "{client_name}",
  "total_budget": {budget},
  "product_mix": [
    {{
      "product": "<product name>",
      "category": "<category>",
      "quantity": <number>,
      "unit_price": <price in INR>,
      "total_price": <quantity * unit_price>,
      "sustainability_benefit": "<key eco benefit>",
      "supplier_type": "<local/certified/fair-trade>"
    }}
  ],
  "budget_allocation": {{
    "kitchen_and_pantry": <percentage as float>,
    "office_and_stationery": <percentage as float>,
    "cleaning_and_hygiene": <percentage as float>,
    "personal_care": <percentage as float>,
    "packaging": <percentage as float>
  }},
  "cost_breakdown": {{
    "subtotal": <float>,
    "estimated_gst": <float>,
    "logistics": <float>,
    "total": <float>
  }},
  "impact_positioning": {{
    "plastic_reduction_kg": <estimated kg>,
    "carbon_offset_kg": <estimated kg CO2>,
    "local_suppliers_percent": <0-100>,
    "summary": "<2-3 sentence compelling impact statement for the client>"
  }},
  "recommended_timeline": "<e.g. 2-week delivery, quarterly replenishment>",
  "notes": "<any important notes about the proposal>"
}}

Rules:
- product_mix must have 4 to 8 products
- All prices in INR, realistic market rates for India
- budget_allocation percentages must sum to 100
- cost_breakdown.total must be <= {budget}
- Impact figures should be reasonable estimations, not inflated
- Tailor recommendations to the client's industry and goals"""


def run_proposal_generator(client_name: str, industry: str = None,
                           budget: float = 0, requirements: str = None,
                           employee_count: int = None,
                           sustainability_goals: str = None) -> dict:
    """
    Module 2 core function.
    Calls AI, parses result, stores in DB, returns structured proposal.
    """
    prompt = build_prompt(client_name, industry, budget, requirements,
                          employee_count, sustainability_goals)
    result = ai_client.complete(prompt, SYSTEM_PROMPT, module="proposal")

    if not result["success"]:
        return {
            "success": False,
            "error": result["error"],
            "data": None
        }

    parsed = ai_client.parse_json_response(result["text"])

    if not parsed:
        return {
            "success": False,
            "error": "AI returned malformed JSON. Please try again.",
            "data": None
        }

    # Business validation: ensure budget not exceeded
    total = parsed.get("cost_breakdown", {}).get("total", 0)
    if total > budget * 1.05:  # allow 5% tolerance
        return {
            "success": False,
            "error": f"AI proposal exceeded budget (₹{total:,.0f} > ₹{budget:,.0f}). Please retry.",
            "data": None
        }

    # Persist to database
    record = B2BProposal(
        client_name=client_name,
        industry=industry,
        budget=budget,
        requirements=requirements,
        product_mix=json.dumps(parsed.get("product_mix", [])),
        budget_allocation=json.dumps(parsed.get("budget_allocation", {})),
        cost_breakdown=json.dumps(parsed.get("cost_breakdown", {})),
        impact_summary=parsed.get("impact_positioning", {}).get("summary", ""),
        raw_ai_response=result["text"],
        prompt_used=result["prompt"]
    )
    db.session.add(record)
    db.session.commit()

    return {
        "success": True,
        "error": None,
        "data": {
            "id": record.id,
            **parsed,
            "tokens_used": result["tokens"]
        }
    }

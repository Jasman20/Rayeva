import json
from ai.client import ai_client
from business.categories import CATEGORY_LIST_STR, FILTER_LIST_STR
from models.db import db, ProductTag


SYSTEM_PROMPT = """You are Rayeva's AI catalog specialist. Your job is to categorize sustainable 
and eco-friendly products accurately and generate high-quality SEO metadata.

You always respond ONLY with valid JSON — no markdown, no explanation, no preamble.
The JSON must strictly follow the schema provided in each request."""


def build_prompt(product_name: str, description: str, material: str, brand: str) -> str:
    return f"""Categorize the following product and generate SEO metadata.

PRODUCT DETAILS:
- Name: {product_name}
- Description: {description or 'Not provided'}
- Material: {material or 'Not provided'}
- Brand: {brand or 'Not provided'}

AVAILABLE CATEGORIES (choose primary_category and sub_category from here):
{CATEGORY_LIST_STR}

AVAILABLE SUSTAINABILITY FILTERS (choose only applicable ones):
{FILTER_LIST_STR}

Respond with this exact JSON schema:
{{
  "primary_category": "<one of the main categories above>",
  "sub_category": "<one of the sub-categories under the chosen primary>",
  "seo_tags": ["<tag1>", "<tag2>", "<tag3>", "<tag4>", "<tag5>"],
  "sustainability_filters": ["<filter1>", "<filter2>"],
  "confidence_score": <float between 0.0 and 1.0>,
  "reasoning": "<1-2 sentence explanation of categorization>"
}}

Rules:
- seo_tags: 5 to 10 tags, lowercase, hyphen-separated where needed, no duplicates
- sustainability_filters: only pick filters clearly applicable to this product
- confidence_score: honest estimate of how confident you are
- reasoning: short, factual, no fluff"""


def run_categorizer(product_name: str, description: str = None,
                    material: str = None, brand: str = None) -> dict:
    """
    Module 1 core function.
    Calls AI, parses result, stores in DB, returns structured response.
    """
    prompt = build_prompt(product_name, description, material, brand)
    result = ai_client.complete(prompt, SYSTEM_PROMPT, module="categorizer")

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

    # Validate required fields exist
    required = ["primary_category", "sub_category", "seo_tags", "sustainability_filters"]
    for field in required:
        if field not in parsed:
            return {
                "success": False,
                "error": f"AI response missing required field: {field}",
                "data": None
            }

    # Persist to database
    record = ProductTag(
        product_name=product_name,
        description=description,
        primary_category=parsed["primary_category"],
        sub_category=parsed.get("sub_category", ""),
        seo_tags=json.dumps(parsed.get("seo_tags", [])),
        sustainability_filters=json.dumps(parsed.get("sustainability_filters", [])),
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
            "product_name": product_name,
            "primary_category": parsed["primary_category"],
            "sub_category": parsed.get("sub_category"),
            "seo_tags": parsed.get("seo_tags", []),
            "sustainability_filters": parsed.get("sustainability_filters", []),
            "confidence_score": parsed.get("confidence_score"),
            "reasoning": parsed.get("reasoning"),
            "tokens_used": result["tokens"]
        }
    }

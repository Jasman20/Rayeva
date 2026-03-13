from flask import Blueprint, request, jsonify, render_template
from pydantic import ValidationError
from business.validators import ProductInput
from ai.categorizer import run_categorizer
from models.db import ProductTag

categorizer_bp = Blueprint("categorizer", __name__)


@categorizer_bp.route("/categorizer")
def categorizer_page():
    recent = ProductTag.query.order_by(ProductTag.created_at.desc()).limit(5).all()
    return render_template("categorizer.html", recent=[r.to_dict() for r in recent])


@categorizer_bp.route("/api/categorize", methods=["POST"])
def categorize():
    """
    POST /api/categorize
    Body: { product_name, description?, material?, brand? }
    Returns structured JSON with category, tags, and sustainability filters.
    """
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"success": False, "error": "Request body must be JSON"}), 400

        validated = ProductInput(**data)
    except ValidationError as e:
        errors = [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
        return jsonify({"success": False, "error": "; ".join(errors)}), 422
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

    result = run_categorizer(
        product_name=validated.product_name,
        description=validated.description,
        material=validated.material,
        brand=validated.brand
    )

    status = 200 if result["success"] else 500
    return jsonify(result), status


@categorizer_bp.route("/api/categorize/history")
def categorize_history():
    """GET /api/categorize/history — returns last 20 categorized products."""
    records = ProductTag.query.order_by(ProductTag.created_at.desc()).limit(20).all()
    return jsonify({"success": True, "data": [r.to_dict() for r in records]})

from flask import Blueprint, request, jsonify, render_template
from pydantic import ValidationError
from business.validators import ProposalInput
from ai.proposal import run_proposal_generator
from models.db import B2BProposal

proposal_bp = Blueprint("proposal", __name__)


@proposal_bp.route("/proposal")
def proposal_page():
    recent = B2BProposal.query.order_by(B2BProposal.created_at.desc()).limit(5).all()
    return render_template("proposal.html", recent=[r.to_dict() for r in recent])


@proposal_bp.route("/api/proposal", methods=["POST"])
def generate_proposal():
    """
    POST /api/proposal
    Body: { client_name, industry?, budget, requirements?, employee_count?, sustainability_goals? }
    Returns structured JSON proposal with product mix, cost breakdown, and impact summary.
    """
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"success": False, "error": "Request body must be JSON"}), 400

        validated = ProposalInput(**data)
    except ValidationError as e:
        errors = [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
        return jsonify({"success": False, "error": "; ".join(errors)}), 422
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

    result = run_proposal_generator(
        client_name=validated.client_name,
        industry=validated.industry,
        budget=validated.budget,
        requirements=validated.requirements,
        employee_count=validated.employee_count,
        sustainability_goals=validated.sustainability_goals
    )

    status = 200 if result["success"] else 500
    return jsonify(result), status


@proposal_bp.route("/api/proposal/<int:proposal_id>")
def get_proposal(proposal_id):
    """GET /api/proposal/:id — retrieve a stored proposal."""
    record = B2BProposal.query.get_or_404(proposal_id)
    return jsonify({"success": True, "data": record.to_dict()})


@proposal_bp.route("/api/proposal/history")
def proposal_history():
    """GET /api/proposal/history — returns last 20 proposals."""
    records = B2BProposal.query.order_by(B2BProposal.created_at.desc()).limit(20).all()
    return jsonify({"success": True, "data": [r.to_dict() for r in records]})

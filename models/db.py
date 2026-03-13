from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class ProductTag(db.Model):
    """Stores Module 1: Auto-categorized product results."""
    __tablename__ = "product_tags"

    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    primary_category = db.Column(db.String(100), nullable=False)
    sub_category = db.Column(db.String(100), nullable=True)
    seo_tags = db.Column(db.Text, nullable=True)          # JSON array string
    sustainability_filters = db.Column(db.Text, nullable=True)  # JSON array string
    raw_ai_response = db.Column(db.Text, nullable=True)
    prompt_used = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "product_name": self.product_name,
            "description": self.description,
            "primary_category": self.primary_category,
            "sub_category": self.sub_category,
            "seo_tags": json.loads(self.seo_tags) if self.seo_tags else [],
            "sustainability_filters": json.loads(self.sustainability_filters) if self.sustainability_filters else [],
            "created_at": self.created_at.isoformat()
        }


class B2BProposal(db.Model):
    """Stores Module 2: AI-generated B2B proposals."""
    __tablename__ = "b2b_proposals"

    id = db.Column(db.Integer, primary_key=True)
    client_name = db.Column(db.String(255), nullable=False)
    industry = db.Column(db.String(100), nullable=True)
    budget = db.Column(db.Float, nullable=False)
    requirements = db.Column(db.Text, nullable=True)
    product_mix = db.Column(db.Text, nullable=True)         # JSON
    budget_allocation = db.Column(db.Text, nullable=True)   # JSON
    cost_breakdown = db.Column(db.Text, nullable=True)      # JSON
    impact_summary = db.Column(db.Text, nullable=True)
    raw_ai_response = db.Column(db.Text, nullable=True)
    prompt_used = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "client_name": self.client_name,
            "industry": self.industry,
            "budget": self.budget,
            "requirements": self.requirements,
            "product_mix": json.loads(self.product_mix) if self.product_mix else [],
            "budget_allocation": json.loads(self.budget_allocation) if self.budget_allocation else {},
            "cost_breakdown": json.loads(self.cost_breakdown) if self.cost_breakdown else {},
            "impact_summary": self.impact_summary,
            "created_at": self.created_at.isoformat()
        }


class AILog(db.Model):
    """Logs all AI prompt/response pairs for audit and debugging."""
    __tablename__ = "ai_logs"

    id = db.Column(db.Integer, primary_key=True)
    module = db.Column(db.String(50), nullable=False)       # e.g. "categorizer", "proposal"
    prompt = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    model_used = db.Column(db.String(100), nullable=True)
    tokens_used = db.Column(db.Integer, nullable=True)
    success = db.Column(db.Boolean, default=True)
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

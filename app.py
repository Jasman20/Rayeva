import os
from flask import Flask, render_template, jsonify
from config import Config
from models.db import db
from routes.categorizer import categorizer_bp
from routes.proposal import proposal_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(categorizer_bp)
    app.register_blueprint(proposal_bp)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/logs")
    def ai_logs():
        from models.db import AILog
        logs = AILog.query.order_by(AILog.created_at.desc()).limit(50).all()
        return jsonify({
            "success": True,
            "data": [{
                "id": l.id,
                "module": l.module,
                "model": l.model_used,
                "tokens": l.tokens_used,
                "ok": l.success,
                "error": l.error_message,
                "at": l.created_at.isoformat()
            } for l in logs]
        })

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "error": "not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"success": False, "error": "server error"}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
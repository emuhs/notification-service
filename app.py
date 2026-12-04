import json
import os
import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG_PATH = os.path.join(BASE_DIR, "config.json")


def load_config(config_path: str = DEFAULT_CONFIG_PATH) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def create_app(config_path: str = DEFAULT_CONFIG_PATH) -> Flask:
    app = Flask(__name__)
    app.config["NOTIFICATION_CONFIG"] = load_config(config_path)
    # In-memory store keyed by user_id -> list of notification dicts in chronological order
    app.config["NOTIFICATIONS_DB"] = {}

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.post("/notifications")
    def send_notification():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be valid JSON."}), 400

        user_id = data.get("user_id")
        recipient = data.get("recipient")
        message = data.get("message")
        due_date = data.get("due_date")

        errors = []
        if not isinstance(user_id, str) or not user_id.strip():
            errors.append("'user_id' is required and must be a non-empty string.")
        if not isinstance(recipient, str) or not recipient.strip():
            errors.append("'recipient' is required and must be a non-empty string.")
        if not isinstance(message, str) or not message.strip():
            errors.append("'message' is required and must be a non-empty string.")
        if not isinstance(due_date, str) or not due_date.strip():
            errors.append("'due_date' is required and must be a non-empty string.")

        cfg = app.config["NOTIFICATION_CONFIG"]
        channel = data.get("channel") or cfg.get("default_channel", "email")
        channels = cfg.get("channels", {})

        if channel not in channels or not channels[channel].get("enabled", False):
            valid_channels = [k for k, v in channels.items() if v.get("enabled")]
            errors.append(
                f"Invalid or disabled channel '{channel}'. Valid channels: {valid_channels}"
            )

        if errors:
            return jsonify({"error": "Validation failed", "details": errors}), 400

        template = channels[channel]["template"]
        formatted_message = template.format(
            recipient=recipient.strip(),
            message=message.strip(),
            due_date=due_date.strip(),
        )

        record = {
            "notification_id": str(uuid.uuid4()),
            "user_id": user_id.strip(),
            "recipient": recipient.strip(),
            "channel": channel,
            "message": message.strip(),
            "formatted_message": formatted_message,
            "due_date": due_date.strip(),
            "status": "delivered",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        db = app.config["NOTIFICATIONS_DB"]
        db.setdefault(record["user_id"], []).append(record)

        return jsonify(record), 201

    @app.get("/notifications/<user_id>")
    def get_notification_history(user_id: str):
        db = app.config["NOTIFICATIONS_DB"]
        history = db.get(user_id, [])
        return jsonify({
            "user_id": user_id,
            "count": len(history),
            "notifications": history,
        }), 200

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5001, debug=False)
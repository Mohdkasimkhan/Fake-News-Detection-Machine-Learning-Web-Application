
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db

history_bp = Blueprint("history", __name__)

history_collection = db["analysis_history"]


@history_bp.route("/history", methods=["GET"])
@jwt_required()
def get_history():

    user_id = get_jwt_identity()

    records = list(
        history_collection.find(
            {"user_id": user_id}
        ).sort("created_at", -1).limit(50)
    )

    history = []

    for record in records:
        history.append({
            "id": str(record["_id"]),
            "news": record["news"],
            "prediction": record["prediction"],
            "ai_explanation": record.get(
                "ai_explanation",
                "AI explanation not available for this analysis."
            ),
            "created_at": record["created_at"].isoformat()
        })

    return jsonify({
        "history": history,
        "total": len(history)
    }), 200

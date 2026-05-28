from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify, request

from .model import load_model, predict_task


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "priority_model.joblib"


def create_app(model_path: str | Path | None = None) -> Flask:
    app = Flask(__name__)
    selected_model_path = Path(model_path or os.getenv("MODEL_PATH", DEFAULT_MODEL_PATH))
    model = load_model(selected_model_path) if selected_model_path.exists() else None

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.post("/predict")
    def predict():
        if model is None:
            return (
                jsonify(
                    {
                        "error": "Model not found. Run `python -m src.train` first.",
                    }
                ),
                503,
            )

        payload = request.get_json(silent=True) or {}
        task = payload.get("task")
        if not isinstance(task, str) or not task.strip():
            return jsonify({"error": "Request body must include a non-empty task"}), 400

        prediction = predict_task(model, task)
        return jsonify(prediction)

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug, use_reloader=False)

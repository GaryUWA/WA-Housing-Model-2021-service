import json
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

# Model files downloaded by src/download_model.py
MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

# Load the model and its feature info at startup; the app won't start if either is missing
model = joblib.load(MODELS_DIR / "rent_model.joblib")
with open(MODELS_DIR / "model_info.json", encoding="utf-8") as f:
    model_info = json.load(f)
FEATURES = model_info["features"]

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    """Confirm the service is running."""
    return jsonify({"status": "ok"}), 200


@app.route("/predict", methods=["POST"])
def predict():
    """Return predicted median weekly rent for one suburb profile."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided."}), 400

    # Put the features in the order the model was trained on
    try:
        input_df = pd.DataFrame([data])[FEATURES]
    except KeyError as e:
        return jsonify({"error": f"Missing feature: {e}"}), 400

    prediction = model.predict(input_df)[0]
    return jsonify({"predicted_rent": round(float(prediction))}), 200
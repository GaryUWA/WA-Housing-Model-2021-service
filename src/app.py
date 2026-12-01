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
RANGES = model_info["feature_ranges"]

app = Flask(__name__)


def validate_input(data):
    """Return an error message if the input is invalid, otherwise None."""
    if not isinstance(data, dict):
        return "Request body must be a JSON object."

    missing = [name for name in FEATURES if name not in data]
    if missing:
        return f"Missing features: {', '.join(missing)}."

    unknown = [name for name in data if name not in FEATURES]
    if unknown:
        return f"Unknown features: {', '.join(unknown)}."

    for name in FEATURES:
        value = data[name]

        # Reject booleans, which Python treats as integers
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"{name} must be a number."

        # Keep inputs within the range the model was trained on
        low, high = RANGES[name]["min"], RANGES[name]["max"]
        if not low <= value <= high:
            return f"{name} must be between {low} and {high}."

    return None


@app.route("/health", methods=["GET"])
def health():
    """Confirm the service is running."""
    return jsonify({"status": "ok"}), 200


@app.route("/predict", methods=["POST"])
def predict():
    """Return predicted median weekly rent for one suburb profile."""
    data = request.get_json(silent=True)
    error = validate_input(data)
    if error:
        return jsonify({"error": error}), 400

    # Put the features in the order the model was trained on
    input_df = pd.DataFrame([data])[FEATURES]

    prediction = model.predict(input_df)[0]
    return jsonify({"predicted_rent": round(float(prediction))}), 200

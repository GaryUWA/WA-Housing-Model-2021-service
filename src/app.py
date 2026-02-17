import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify

app = Flask(__name__)

# Define paths to model artifacts
MODEL_PATH = os.path.join('models', 'housing_stress_model.joblib')
SCALER_PATH = os.path.join('models', 'scaler.joblib')

# Load model and scaler on startup
try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print("Model and Scaler loaded successfully.")
except Exception as e:
    print(f"Error loading model artifacts: {e}")

@app.route('/health', methods=['GET'])
def health_check():
    """Verify service status"""
    return jsonify({"status": "healthy", "model_loaded": model is not None}), 200

@app.route('/predict', methods=['POST'])
def predict():
    """Process features and return housing stress prediction"""
    try:
        # Extract json payload
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Convert to dataframe
        input_df = pd.DataFrame([data])
        
        # Reorder columns to match training order from scaler
        input_df = input_df[scaler.feature_names_in_]

        # Standardise features using loaded scaler
        scaled_data = scaler.transform(input_df)

        # Generate index prediction
        prediction = model.predict(scaled_data)

        # Return formatted result
        return jsonify({
            "predicted_housing_stress_index": round(float(prediction[0]), 2),
            "status": "success"
        }), 200

    except KeyError as e:
        return jsonify({"error": f"Missing required feature: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Initialise local development server
    app.run(host='0.0.0.0', port=5000, debug=True)
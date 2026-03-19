import joblib
import os
from django.conf import settings
import numpy as np

# =========================================================
# LOAD MODEL ONCE (Important for Performance)
# =========================================================
MODEL_PATH = os.path.join(settings.BASE_DIR, "construction", "ai_models")

import pandas as pd

try:
    model = joblib.load(os.path.join(MODEL_PATH, "construction_cost_model_v2.pkl"))
    state_encoder = joblib.load(os.path.join(MODEL_PATH, "state_encoder.pkl"))
    city_encoder = joblib.load(os.path.join(MODEL_PATH, "city_encoder.pkl"))
except Exception as e:
    print(f"Error loading AI models: {e}")
    model = None
    state_encoder = None
    city_encoder = None


# =========================================================
# AI MULTIPLIER PREDICTON
# =========================================================
def predict_cost_multiplier(
    state,
    city_type,
    labor_index,
    transport_index,
    demand_index,
    inflation,
    urbanization
):
    """
    Main AI prediction logic.
    """
    try:
        # Check if components are loaded
        if not all([model, state_encoder, city_encoder]):
            return 1.0

        # Encode categorical values safely
        state_encoded = state_encoder.transform([state])[0]
        city_encoded = city_encoder.transform([city_type])[0]

        # Use DataFrame to avoid "X does not have valid feature names" warning
        input_data = pd.DataFrame([{
            "state": state_encoded,
            "city_type": city_encoded,
            "labor_index": labor_index,
            "transport_index": transport_index,
            "demand_index": demand_index,
            "inflation": inflation,
            "urbanization": urbanization
        }])

        prediction = model.predict(input_data)

        return float(prediction[0])

    except Exception as e:
        print(f"Prediction error: {e}")
        # If anything fails (e.g. unknown state) → fallback multiplier
        return 1.0

# User-requested alias
ai_multiplyvalue = predict_cost_multiplier


# =========================================================
# FEATURE IMPORTANCE (For Explainability)
# =========================================================
def get_feature_importance():
    try:
        if not model:
            return {}

        feature_names = [
            "state",
            "city_type",
            "labor_index",
            "transport_index",
            "demand_index",
            "inflation",
            "urbanization"
        ]

        importances = model.feature_importances_

        return {
            feature: round(float(importance), 4)
            for feature, importance in zip(feature_names, importances)
        }

    except Exception:
        return {}


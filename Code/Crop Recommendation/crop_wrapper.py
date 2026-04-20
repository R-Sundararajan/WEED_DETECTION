# import numpy as np
# import joblib
# import os
# from weather_api import get_weather
# from soil_mapping import soil_profiles

# # -----------------------------
# # Helper: model loader
# # -----------------------------
# def get_model_path(filename: str) -> str:
#     possible_paths = [
#         os.path.join(os.path.dirname(__file__), "models", filename),
#         os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", filename),
#         os.path.join(r"Model", filename),
#     ]
#     for path in possible_paths:
#         if os.path.exists(path):
#             return path
#     raise FileNotFoundError(f"❌ Model file '{filename}' not found in {possible_paths}")

# try:
#     xgb_model = joblib.load(get_model_path("crop_model_xgb.pkl"))
#     label_encoder = joblib.load(get_model_path("label_encoder.pkl"))
# except Exception as e:
#     print(f"⚠️ Could not load XGBoost model: {e}")
#     xgb_model, label_encoder = None, None

# try:
#     rf_model = joblib.load(get_model_path("crop_model.pkl"))
# except Exception as e:
#     print(f"⚠️ Could not load Random Forest model: {e}")
#     rf_model = None

# # -----------------------------
# # Core function
# # -----------------------------
# def predict_crop(location: str, soil_type: str, model_type="xgb"):
#     """
#     Predict top 3 crops for a farmer based on location + soil type.
#     Weather data is fetched live, soil profile is hardcoded.
#     """

#     if soil_type not in soil_profiles:
#         raise ValueError(f"Invalid soil type: {soil_type}")

#     # Fetch weather data
#     temp, humidity, rainfall = get_weather(location)

#     # Soil profile values
#     soil_data = soil_profiles[soil_type]
#     features = [
#         soil_data["N"],
#         soil_data["P"],
#         soil_data["K"],
#         temp,
#         humidity,
#         soil_data["ph"],
#         rainfall,
#     ]

#     input_vector = np.array(features).reshape(1, -1)

#     # Predict
#     if model_type == "xgb" and xgb_model:
#         preds = xgb_model.predict_proba(input_vector)[0]
#         top_idx = np.argsort(preds)[::-1][:3]
#         crops = label_encoder.inverse_transform(top_idx)
#         return list(zip(crops, preds[top_idx]))

#     elif model_type == "rf" and rf_model:
#         preds = rf_model.predict_proba(input_vector)[0]
#         top_idx = np.argsort(preds)[::-1][:3]
#         crops = rf_model.classes_[top_idx]
#         return list(zip(crops, preds[top_idx]))

#     else:
#         raise RuntimeError(f"Model '{model_type}' is not available.")
import os
import joblib
import numpy as np
import requests
from soil_mapping import soil_profiles   # make sure soil_mapping.py defines soil_profiles

# -------------------------------
# 1. Soil Normalization
# -------------------------------
def normalize_soil_type(user_input: str) -> str:
    valid_soils = ["alluvial", "black", "red", "laterite", "loamy", "sandy", "peaty"]
    soil_aliases = {
        "red soil": "red",
        "black soil": "black",
        "alluvial soil": "alluvial",
        "laterite soil": "laterite",
        "loamy soil": "loamy",
        "sandy soil": "sandy",
        "peat soil": "peaty",
        "peaty soil": "peaty"
    }

    clean = user_input.strip().lower()
    if clean in soil_aliases:
        return soil_aliases[clean]
    if clean in valid_soils:
        return clean

    raise ValueError(
        f"⚠️ I didn’t recognize the soil type '{user_input}'. "
        f"Please choose from: {', '.join(valid_soils)}"
    )

# -------------------------------
# 2. Weather Fetcher (WeatherAPI)
# -------------------------------
import os
from dotenv import load_dotenv
from pathlib import Path

# Get project root (go up folders)
env_path = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(env_path)

api_key = os.getenv("SECRET_API")

WEATHER_API_KEY = api_key
WEATHER_URL = "http://api.weatherapi.com/v1/current.json"

def get_weather(location: str):
    try:
        params = {"key": WEATHER_API_KEY, "q": location, "aqi": "no"}
        response = requests.get(WEATHER_URL, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        temp_c = data["current"]["temp_c"]
        humidity = data["current"]["humidity"]
        rainfall = data["current"].get("precip_mm", 0.0)

        return {"temperature": temp_c, "humidity": humidity, "rainfall": rainfall}

    except Exception as e:
        raise RuntimeError(f"⚠️ Could not fetch weather for {location}. Error: {e}")

# -------------------------------
# 3. Model Loader
# -------------------------------
def load_model(model_name="crop_model_xgb.pkl", le_name="label_encoder.pkl"):
    search_paths = [
        os.path.join(os.getcwd(), "models"),
        r"WeedDetection\Model"
    ]

    for path in search_paths:
        model_path = os.path.join(path, model_name)
        le_path = os.path.join(path, le_name)

        if os.path.exists(model_path) and os.path.exists(le_path):
            model = joblib.load(model_path)
            label_encoder = joblib.load(le_path)
            return model, label_encoder

    raise FileNotFoundError("⚠️ Could not find trained model or label encoder.")

# -------------------------------
# 4. Crop Recommendation
# -------------------------------
def recommend_crops(location: str, soil_type: str, model_choice="xgb"):
    try:
        # Normalize soil type
        soil = normalize_soil_type(soil_type)
        if soil not in soil_profiles:
            raise ValueError(f"⚠️ No soil profile data for '{soil}'")

        # Fetch weather
        weather = get_weather(location)

        # Soil profile values
        soil_data = soil_profiles[soil]

        features = [
            soil_data["N"],
            soil_data["P"],
            soil_data["K"],
            weather["temperature"],
            weather["humidity"],
            soil_data["ph"],
            weather["rainfall"],
        ]
        input_vector = np.array(features).reshape(1, -1)

        # Load model
        if model_choice == "xgb":
            model, label_encoder = load_model("crop_model_xgb.pkl", "label_encoder.pkl")
        else:
            model, label_encoder = load_model("crop_model.pkl", "label_encoder.pkl")

        # Predict probabilities
        probs = model.predict_proba(input_vector)[0]
        top_indices = probs.argsort()[-3:][::-1]
        top_crops = label_encoder.inverse_transform(top_indices)

        return {
            "location": location,
            "soil": soil,
            "weather": weather,
            "recommendations": list(top_crops)
        }

    except Exception as e:
        return {"error": str(e)}

# -------------------------------
# 5. Self-test
# -------------------------------
if __name__ == "__main__":
    result = recommend_crops("Chennai", "Red soil", model_choice="xgb")
    print(result)

import joblib
import pandas as pd

# Load trained model
model = joblib.load("Model\crop_model.pkl")

# Example input (N, P, K, Temperature, Humidity, pH, Rainfall)
data = {
    "N": [90],
    "P": [40],
    "K": [40],
    "temperature": [20],
    "humidity": [80],
    "ph": [6.5],
    "rainfall": [200]
}

sample = pd.DataFrame(data)

# Predict crop
prediction = model.predict(sample)
print("Recommended crop:", prediction[0])

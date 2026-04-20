import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import joblib
import os

# Make sure models folder exists
os.makedirs(r"Model", exist_ok=True)

# Load dataset
data = pd.read_csv(r"Datasets\Crop recommendation\Crop_recommendation.csv")

X = data.drop("label", axis=1)
y = data["label"]

# Encode crop labels (string -> number)
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Save the encoder too (for decoding predictions later)
joblib.dump(label_encoder, "Model\label_encoder.pkl")

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42
)

# Train XGBoost classifier
model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    use_label_encoder=False,
    eval_metric="mlogloss"
)

model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("XGBoost Accuracy:", accuracy_score(y_test, y_pred))

# Save model
joblib.dump(model, r"Model\crop_model_xgb.pkl")
print("Model saved as Model\crop_model_xgb.pkl")

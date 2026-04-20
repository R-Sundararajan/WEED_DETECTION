# soil_mapping.py

# Approximate soil nutrient profiles (N, P, K, pH) based on common Indian soils
soil_profiles = {
    "sandy":     {"N": 40,  "P": 20,  "K": 20,  "ph": 6.0},
    "clay":      {"N": 90,  "P": 40,  "K": 50,  "ph": 6.8},
    "loamy":     {"N": 65,  "P": 35,  "K": 40,  "ph": 6.5},
    "black":     {"N": 100, "P": 45,  "K": 60,  "ph": 7.2},
    "red":       {"N": 55,  "P": 25,  "K": 30,  "ph": 6.3},
    "laterite":  {"N": 45,  "P": 30,  "K": 25,  "ph": 5.5},
    "alluvial":  {"N": 70,  "P": 40,  "K": 50,  "ph": 6.7}
}

# Approximate weather profiles (temperature °C, humidity %, rainfall mm)
location_profiles = {
    "Madurai":     {"temperature": 32, "humidity": 70, "rainfall": 140},
    "Chennai":     {"temperature": 33, "humidity": 80, "rainfall": 120},
    "Coimbatore":  {"temperature": 28, "humidity": 75, "rainfall": 200},
    "Delhi":       {"temperature": 25, "humidity": 60, "rainfall": 100},
    "Jaipur":      {"temperature": 29, "humidity": 50, "rainfall": 60},
    "Patna":       {"temperature": 27, "humidity": 68, "rainfall": 160},
    "Hyderabad":   {"temperature": 30, "humidity": 65, "rainfall": 110},
    "Bangalore":   {"temperature": 26, "humidity": 72, "rainfall": 210},
    "Lucknow":     {"temperature": 24, "humidity": 62, "rainfall": 130},
    "Kolkata":     {"temperature": 29, "humidity": 75, "rainfall": 190}
}

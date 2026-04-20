import requests
import os
from dotenv import load_dotenv
from pathlib import Path

# Get project root (go up folders)
env_path = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(env_path)

api_key = os.getenv("SECRET_API")


API_KEY = api_key
url = "http://api.weatherapi.com/v1/current.json"

params = {"key": API_KEY, "q": "Chennai", "aqi": "no"}
r = requests.get(url, params=params)

print(r.status_code)
print(r.text)

from pathlib import Path
import os

import requests
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
BASE_URL = os.getenv("AZURE_OPENAI_BASE_URL")

headers = {
    "api-key": API_KEY
}

response = requests.get(
    BASE_URL,
    headers=headers,
    timeout=30,
)

print("Status:", response.status_code)
print(response.text[:1000])
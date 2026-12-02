from dotenv import load_dotenv
import os
import requests

load_dotenv()

api_key = os.getenv("AZURE_OPENAI_API_KEY")
base_url = os.getenv("AZURE_OPENAI_BASE_URL")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")

url = f"{base_url}/deployments?api-version={api_version}"

response = requests.post(
    url,
    headers={"api-key": api_key},
    json={}
)

print("Status:", response.status_code)
print(response.text[:1000])
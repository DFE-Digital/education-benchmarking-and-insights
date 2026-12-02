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

response.raise_for_status()

deployments = response.json()

print("\nAvailable deployments")
print("-" * 80)

for d in deployments:
    print(
        f"Phase: {d['phaseName']:<15}"
        f"Deployment: {d['deployment']:<25}"
        f"Model: {d['model']:<25}"
        f"Version: {d['modelVersion']}"
    )

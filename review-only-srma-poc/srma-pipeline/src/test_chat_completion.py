from dotenv import load_dotenv
import os
import requests

load_dotenv()

# Mandatory dry-run protection
SAMPLE_SIZE = 3

api_key = os.getenv("AZURE_OPENAI_API_KEY")
base_url = os.getenv("AZURE_OPENAI_BASE_URL")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

required_settings = {
    "AZURE_OPENAI_API_KEY": api_key,
    "AZURE_OPENAI_BASE_URL": base_url,
    "AZURE_OPENAI_API_VERSION": api_version,
    "AZURE_OPENAI_DEPLOYMENT": deployment,
}

missing_settings = [
    name
    for name, value in required_settings.items()
    if not value
]

if missing_settings:
    raise ValueError(
        "Missing environment settings: "
        + ", ".join(missing_settings)
    )

url = (
    f"{base_url.rstrip('/')}"
    f"/deployments/{deployment}"
    f"/chat/completions"
    f"?api-version={api_version}"
)

payload = {
    "messages": [
        {
            "role": "user",
            "content": "Reply with the single word: connected"
        }
    ],
    "max_completion_tokens": 20
}

print("Deployment:", deployment)
print("API version:", api_version)
print("Request URL:", url)
print()

try:
    response = requests.post(
        url,
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )

    print("Status:", response.status_code)
    print("Content-Type:", response.headers.get("content-type"))
    print("Response body:")
    print(response.text[:5000])

    response.raise_for_status()

    response_data = response.json()
    message = response_data["choices"][0]["message"]["content"]

    print()
    print("Model response:", message)

except requests.exceptions.Timeout:
    print("The request timed out.")

except requests.exceptions.RequestException as exc:
    print()
    print("Request failed:", exc)

    if exc.response is not None:
        print("Response status:", exc.response.status_code)
        print("Response body:")
        print(exc.response.text[:5000])

    raise
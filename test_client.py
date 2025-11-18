import requests
import json
import os

# ----------------------------------------------------------------------
# !!! IMPORTANT: REPLACE THIS URL !!!
# Get this URL from the output of your gcloud deployment command.
# ----------------------------------------------------------------------
FUNCTION_URL = "YOUR_CLOUD_FUNCTION_URL_HERE"

# Example code to translate (e.g., Python to Java)
payload = {
    "source_code": "def fibonacci(n):\n  a, b = 0, 1\n  for _ in range(n):\n    yield a\n    a, b = b, a + b",
    "target_language": "Java"
}

print("--- Serverless Code Translator Test Client ---")
print(f"Target Endpoint: {FUNCTION_URL}")
print(f"Translating code to {payload['target_language']}...")
print("\n[Source Code (Python)]")
print("------------------------")
print(payload['source_code'])
print("------------------------")

try:
    # Send a POST request with JSON data
    response = requests.post(FUNCTION_URL, json=payload)
    
    # Raise an exception for bad status codes (4xx or 5xx errors)
    response.raise_for_status() 

    # The response should be in JSON format
    data = response.json()
    
    if 'translated_code' in data:
        print("\n✅ Translation Successful!")
        print("[Translated Code]")
        print("-----------------")
        # The value is the translated code in a markdown block
        print(data['translated_code'])
        print("-----------------")
    else:
        # Handle API or internal function errors returned by the serverless function
        print("\n❌ Error from Function:")
        # Display the error message returned by your main.py function
        print(data.get('error', 'Unknown error structure received.'))

except requests.exceptions.RequestException as e:
    print(f"\n❌ An error occurred connecting to the service:")
    print(f"   Ensure the FUNCTION_URL is correct and the function is deployed.")
    print(f"   Details: {e}")

# -*- coding: utf-8 -*-
import os
import requests
import ssl
import sys
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Тестирование подключения к Yandex GPT API
api_key = os.getenv("YANDEX_API_KEY")
folder_id = os.getenv("YANDEX_FOLDER_ID")
endpoint = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

if not api_key or not folder_id:
    print("[ERROR] YANDEX_API_KEY or YANDEX_FOLDER_ID not set in .env file")
    sys.exit(1)

print(f"Testing connection to: {endpoint}")
print(f"Python version: {sys.version}")
print(f"SSL version: {ssl.OPENSSL_VERSION}")
print("-" * 60)

# Test 1: Simple GET request
print("\n1. Testing simple connection...")
try:
    response = requests.get("https://llm.api.cloud.yandex.net", timeout=10)
    print(f"[OK] Connection successful. Status: {response.status_code}")
except requests.exceptions.SSLError as e:
    print(f"[ERROR] SSL error: {e}")
except requests.exceptions.ConnectionError as e:
    print(f"[ERROR] Connection error: {e}")
except Exception as e:
    print(f"[ERROR] Other error: {type(e).__name__}: {e}")

# Test 2: POST request to API
print("\n2. Testing POST request to API...")
payload = {
    "modelUri": f"gpt://{folder_id}/yandexgpt/latest",
    "completionOptions": {
        "stream": False,
        "temperature": 0.2,
        "maxTokens": 100,
    },
    "messages": [{"role": "user", "text": "Hello"}],
}

headers = {
    "Authorization": f"Api-Key {api_key}",
    "Content-Type": "application/json"
}

try:
    response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
    print(f"[OK] Request sent. Status: {response.status_code}")
    if response.status_code == 200:
        print(f"[OK] Response received: {response.json()}")
    else:
        print(f"[ERROR] API error: {response.text}")
except requests.exceptions.SSLError as e:
    print(f"[ERROR] SSL error: {e}")
    print("\n[INFO] SSL verification failed. This may indicate:")
    print("  - Outdated SSL certificates on your system")
    print("  - Network firewall/proxy intercepting HTTPS traffic")
    print("  - Python certifi package needs update: pip install --upgrade certifi")
    print("\nPlease fix SSL configuration before using in production.")
except requests.exceptions.ConnectionError as e:
    print(f"[ERROR] Connection error: {e}")
except requests.exceptions.Timeout as e:
    print(f"[ERROR] Timeout: {e}")
except Exception as e:
    print(f"[ERROR] Other error: {type(e).__name__}: {e}")

print("\n" + "=" * 60)
print("Diagnostics completed")

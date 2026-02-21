"""Quick manual API test script"""
import requests
import json
import time

root = "http://127.0.0.1:8000"

# Check root
print("\n" + "="*50)
print("Testing Bumblebee Backend API")
print("="*50)

try:
    start = time.time()
    r = requests.get(root + "/", timeout=10)
    duration = time.time() - start
    print(f"\n✓ GET / -> Status {r.status_code} ({duration:.2f}s)")
    print(f"  {r.text}")
except Exception as e:
    print(f"\n✗ GET / failed: {e}")

# Try chat endpoint
payload = {
    "message": "Hello, how do I attach the wheel?",
    "session_id": "test-session-1",
    "user_context": {}
}
try:
    start = time.time()
    r = requests.post(root + "/chat", json=payload, timeout=20)
    duration = time.time() - start
    print(f"\n✓ POST /chat -> Status {r.status_code} ({duration:.2f}s)")
    data = r.json()
    print(f"  Response: {data.get('response', 'N/A')[:150]}...")
except Exception as e:
    print(f"\n✗ POST /chat failed: {e}")

print("\n" + "="*50)

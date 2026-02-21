"""
Integration tests for Bumblebee AI Mentor Backend
Tests API endpoints with actual HTTP requests
"""
import requests
import json
import base64
import time
from typing import Dict, Any

ROOT = "http://127.0.0.1:8000"
TIMEOUT = 20  # Give API time to respond

def print_result(test_name: str, status_code: int, response_text: str, duration: float):
    """Pretty print test results."""
    status_emoji = "✓" if 200 <= status_code < 300 else "✗"
    print(f"{status_emoji} {test_name}")
    print(f"  Status: {status_code} | Duration: {duration:.2f}s")
    try:
        if response_text:
            data = json.loads(response_text)
            if isinstance(data, dict) and 'response' in data:
                print(f"  Response: {data['response'][:100]}...")
            else:
                print(f"  Response: {response_text[:100]}...")
    except:
        print(f"  Response: {response_text[:100]}...")


def test_root():
    """Test root endpoint."""
    print('\n=== Testing GET / ===')
    try:
        start = time.time()
        r = requests.get(ROOT + "/", timeout=TIMEOUT)
        duration = time.time() - start
        print_result("GET /", r.status_code, r.text, duration)
    except Exception as e:
        print(f"✗ GET / failed: {e}")


def test_chat():
    """Test chat endpoint."""
    print('\n=== Testing POST /chat ===')
    payload = {
        'message': 'Hi, how do I attach the left wheel to the axle?',
        'session_id': 'integration-session-1',
        'user_context': {}
    }
    try:
        start = time.time()
        r = requests.post(ROOT + '/chat', json=payload, timeout=TIMEOUT)
        duration = time.time() - start
        print_result("POST /chat", r.status_code, r.text, duration)
    except Exception as e:
        print(f"✗ POST /chat failed: {e}")


def test_chat_multiple():
    """Test multiple chat messages in same session."""
    print('\n=== Testing Multiple Chat Messages (Same Session) ===')
    session_id = 'integration-session-2'
    messages = [
        'Hello, how do I start?',
        'What about the wheel?',
        'And the battery?'
    ]
    
    for i, msg in enumerate(messages, 1):
        payload = {
            'message': msg,
            'session_id': session_id,
            'user_context': {}
        }
        try:
            start = time.time()
            r = requests.post(ROOT + '/chat', json=payload, timeout=TIMEOUT)
            duration = time.time() - start
            print_result(f"POST /chat (message {i}/{len(messages)})", r.status_code, r.text, duration)
        except Exception as e:
            print(f"✗ POST /chat (message {i}) failed: {e}")


def test_vision():
    """Test vision upload endpoint."""
    print('\n=== Testing POST /upload-vision ===')
    # 1x1 PNG
    img_b64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
    img_bytes = base64.b64decode(img_b64)
    files = {'file': ('test.png', img_bytes, 'image/png')}
    data = {'session_id': 'integration-session-3'}
    
    try:
        start = time.time()
        r = requests.post(ROOT + '/upload-vision', files=files, data=data, timeout=TIMEOUT)
        duration = time.time() - start
        print_result("POST /upload-vision", r.status_code, r.text, duration)
    except Exception as e:
        print(f"✗ POST /upload-vision failed: {e}")


def test_invalid_requests():
    """Test error handling with invalid requests."""
    print('\n=== Testing Error Handling ===')
    
    # Missing message field
    try:
        start = time.time()
        r = requests.post(ROOT + '/chat', json={'session_id': 'test'}, timeout=TIMEOUT)
        duration = time.time() - start
        print_result("POST /chat (missing message)", r.status_code, r.text, duration)
    except Exception as e:
        print(f"✗ Invalid request test failed: {e}")
    
    # Invalid file upload
    files = {'file': ('test.txt', b'not an image', 'text/plain')}
    data = {'session_id': 'test'}
    try:
        start = time.time()
        r = requests.post(ROOT + '/upload-vision', files=files, data=data, timeout=TIMEOUT)
        duration = time.time() - start
        print_result("POST /upload-vision (invalid file)", r.status_code, r.text, duration)
    except Exception as e:
        print(f"✗ Invalid file upload test failed: {e}")


def main():
    """Run all integration tests."""
    print("=" * 70)
    print("Bumblebee AI Mentor - Integration Tests")
    print("=" * 70)
    print(f"Target: {ROOT}")
    
    try:
        # Quick connectivity test
        test_root()
    except:
        print("\n✗ Cannot connect to server. Make sure it's running:")
        print("  python -m uvicorn backend.main:app --reload")
        return
    
    test_chat()
    test_chat_multiple()
    test_vision()
    test_invalid_requests()
    
    print("\n" + "=" * 70)
    print("Integration Tests Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()

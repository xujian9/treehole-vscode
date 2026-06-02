import urllib.request
import urllib.error
import json

url = "http://localhost:8000/api/posts"

try:
    req = urllib.request.Request(url)
    response = urllib.request.urlopen(req)
    print("✓ Status:", response.status)
    print("✓ Response:", response.read().decode('utf-8')[:200])
except urllib.error.HTTPError as e:
    print("✗ HTTP Error:", e.code)
    print("✗ Reason:", e.reason)
    print("✗ Headers:", dict(e.headers))
    try:
        body = e.read().decode('utf-8')
        print("✗ Body:", body[:500])
    except:
        pass
except Exception as e:
    print("✗ Exception:", type(e).__name__)
    print("✗ Message:", str(e))

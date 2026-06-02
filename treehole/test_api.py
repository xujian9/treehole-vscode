import urllib.request
import json

try:
    url = "http://localhost:8000/api/posts"
    req = urllib.request.urlopen(url)
    print("Status:", req.status)
    print("Response:", req.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
    # 尝试读取错误响应
    if hasattr(e, 'read'):
        print("Error body:", e.read().decode('utf-8'))

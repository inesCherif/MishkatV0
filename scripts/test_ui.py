import subprocess
import time
import requests
import sys
import os

def test_ui_server():
    print("Starting API Server...")
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.api.server:app", "--port", "8002"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.path.join(os.path.dirname(__file__), "..")
    )
    
    time.sleep(5) # Wait for startup
    
    base_url = "http://localhost:8002"
    
    try:
        # 1. Test Root URL (HTML)
        print("Testing Root URL (UI)...")
        resp = requests.get(f"{base_url}/")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]
        assert "Mishkatv0" in resp.text
        print("Root URL passed.")

        # 2. Test Static CSS
        print("Testing Static CSS...")
        resp = requests.get(f"{base_url}/static/css/style.css")
        assert resp.status_code == 200
        assert "css" in resp.headers["content-type"]
        print("Static CSS passed.")

        # 3. Test Static JS
        print("Testing Static JS...")
        resp = requests.get(f"{base_url}/static/js/app.js")
        assert resp.status_code == 200
        assert "javascript" in resp.headers["content-type"]
        print("Static JS passed.")

        # 4. Test Search API (still works)
        print("Testing Search API...")
        resp = requests.get(f"{base_url}/search", params={"q": "prayer"})
        assert resp.status_code == 200
        print("Search API passed.")

    except Exception as e:
        print(f"Test FAILED: {e}")
        out, err = process.communicate()
        print("Server Output:", out.decode())
        print("Server Error:", err.decode())
    finally:
        print("Stopping server...")
        process.terminate()
        process.wait()

if __name__ == "__main__":
    test_ui_server()

import subprocess
import time
import requests
import sys
import os

def test_server():
    print("Starting API Server...")
    # Run uvicorn as a subprocess
    # We assume we are in the project root
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.api.server:app", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.path.join(os.path.dirname(__file__), "..")
    )
    
    time.sleep(5) # Wait for startup
    
    base_url = "http://localhost:8001"
    
    try:
        # 1. Health Check
        print("Testing /health...")
        resp = requests.get(f"{base_url}/health")
        assert resp.status_code == 200
        print("Health check passed.")

        # 2. Search
        print("Testing /search?q=prayer...")
        resp = requests.get(f"{base_url}/search", params={"q": "prayer", "limit": 5})
        assert resp.status_code == 200
        data = resp.json()
        assert data['total'] > 0
        assert len(data['results']) <= 5
        print(f"Search passed. Found {data['total']} results.")

        # 3. Get Hadith by ID
        # Pick an ID from the search results to test
        hadith_id = data['results'][0]['id']
        print(f"Testing /hadith/{hadith_id}...")
        resp = requests.get(f"{base_url}/hadith/{hadith_id}")
        assert resp.status_code == 200
        h_data = resp.json()
        assert h_data['id'] == hadith_id
        print("Get Hadith passed.")

        # 4. Invalid ID
        print("Testing /hadith/invalid_id_123...")
        resp = requests.get(f"{base_url}/hadith/invalid_id_123")
        assert resp.status_code == 404
        print("Invalid ID test passed.")

    except Exception as e:
        print(f"Test FAILED: {e}")
        # Print server output if failed
        out, err = process.communicate()
        print("Server Output:", out.decode())
        print("Server Error:", err.decode())
    finally:
        print("Stopping server...")
        process.terminate()
        process.wait()

if __name__ == "__main__":
    test_server()

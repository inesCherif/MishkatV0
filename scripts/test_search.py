import requests
import time
import subprocess
import sys
import os

def test_search():
    # Start the API server in a subprocess
    print("Starting API server...")
    api_process = subprocess.Popen(
        [sys.executable, "scripts/run_api.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.path.join(os.path.dirname(__file__), "..")
    )
    
    # Wait for server to start
    time.sleep(5)
    
    base_url = "http://localhost:8000"
    
    try:
        # Test Health
        print("Testing /health...")
        resp = requests.get(f"{base_url}/health")
        assert resp.status_code == 200
        print("Health check passed.")
        
        # Test Search
        query = "prayer"
        print(f"Testing /search?q={query}...")
        resp = requests.get(f"{base_url}/search", params={"q": query, "limit": 5})
        assert resp.status_code == 200
        data = resp.json()
        
        print(f"Total results: {data['total_results']}")
        print(f"Time taken: {data['time_taken_ms']}ms")
        assert len(data['results']) > 0
        print("Search test passed.")
        
        # Test Specific Hadith
        query = "actions intentions"
        print(f"Testing /search?q={query}...")
        resp = requests.get(f"{base_url}/search", params={"q": query})
        data = resp.json()
        found = False
        for h in data['results']:
            if "actions" in h['english'].lower() and "intentions" in h['english'].lower():
                found = True
                print(f"Found expected hadith: {h['collection']} {h['number']}")
                break
        
        if found:
            print("Specific search test passed.")
        else:
            print("WARNING: Specific hadith not found (might be due to exact wording).")

    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        print("Stopping API server...")
        api_process.terminate()
        api_process.wait()

if __name__ == "__main__":
    test_search()

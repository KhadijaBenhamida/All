import requests
import time

start = time.time()
try:
    r = requests.get('http://localhost:8000/', timeout=15)
    elapsed = time.time() - start
    print(f'✓ SUCCESS in {elapsed:.1f}s')
    print(f'Status: {r.status_code}')
    print(f'Response: {r.json()}')
except Exception as e:
    elapsed = time.time() - start
    print(f'✗ FAILED after {elapsed:.1f}s')
    print(f'Error: {e}')

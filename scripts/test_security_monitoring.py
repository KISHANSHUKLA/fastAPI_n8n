
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_rate_limiting():
    print("Testing Rate Limiting...")
    
    # Try to hit login endpoint > 10 times in a minute
    success_count = 0
    blocked_count = 0
    
    for i in range(15):
        try:
            # We don't care about valid credentials, just the rate limit
            response = requests.post(f"{BASE_URL}/auth/login", data={"username": "foo", "password": "bar"})
            if response.status_code == 429:
                print(f"Request {i+1}: Blocked (429)")
                blocked_count += 1
            else:
                print(f"Request {i+1}: Allowed ({response.status_code})")
                success_count += 1
        except Exception as e:
            print(f"Request failed: {e}")
            
    if blocked_count > 0:
        print("✓ Rate limiting verified!")
    else:
        print("x Rate limiting failed (no requests were blocked)")

def test_audit_logs():
    print("\nTesting Audit Logs...")
    # Trigger some requests
    requests.get(f"{BASE_URL}/auth/users/me") # Should follow auth endpoint logic, assuming 401
    
    # Verify in DB (Need to connect to DB or use a temporary script... 
    # Actually let's just use python to query the DB directly since we have the models)
    from app.core.database import SessionLocal
    from app.models.audit import AuditLog
    
    db = SessionLocal()
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(5).all()
    if logs:
        print(f"✓ Found {len(logs)} audit logs.")
        for log in logs:
            print(f"  - [{log.method}] {log.url} -> {log.status_code}")
    else:
        print("x No audit logs found.")
    db.close()

if __name__ == "__main__":
    test_rate_limiting()
    test_audit_logs()

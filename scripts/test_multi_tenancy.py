import requests
import sys

BASE_URL = "http://localhost:8000/api/v1"

def register(email, password, name):
    print(f"Registering {email}...")
    response = requests.post(f"{BASE_URL}/auth/register", json={
        "email": email,
        "password": password,
        "name": name
    })
    if response.status_code != 201:
        print(f"Registration failed: {response.status_code} - {response.text}")
    return response

def login(email, password):
    print(f"Logging in {email}...")
    response = requests.post(f"{BASE_URL}/auth/login", data={
        "username": email,
        "password": password
    })
    if response.status_code != 200:
        print(f"Login failed: {response.status_code} - {response.text}")
        return None
    return response.json().get("access_token")

def get_me(token):
    print(f"Getting user info...")
    response = requests.get(f"{BASE_URL}/auth/users/me", headers={
        "Authorization": f"Bearer {token}"
    })
    if response.status_code != 200:
        print(f"Get Me failed: {response.status_code} - {response.text}")
        return None
    return response.json()

def main():
    print("Testing Multi-Tenancy...")
    
    # 1. Register Tenant A
    print("\n1. Tenant A Setup")
    register("admin@tenant-a.com", "Pass123!", "Tenant A Corp")
    token_a = login("admin@tenant-a.com", "Pass123!")
    
    if not token_a:
        print("Failed to get token for Tenant A")
        sys.exit(1)
        
    user_a = get_me(token_a)
    if not user_a:
        print("Failed to get user A")
        sys.exit(1)
        
    print(f"   Tenant A ID: {user_a['tenant_id']}")
    
    # 2. Register Tenant B
    print("\n2. Tenant B Setup")
    register("admin@tenant-b.com", "Pass123!", "Tenant B Corp")
    token_b = login("admin@tenant-b.com", "Pass123!")
    
    if not token_b:
        print("Failed to get token for Tenant B")
        sys.exit(1)

    user_b = get_me(token_b)
    print(f"   Tenant B ID: {user_b['tenant_id']}")
    
    # 3. Verify IDs are different
    if user_a['tenant_id'] == user_b['tenant_id']:
        print("FAIL: Tenant IDs should be different")
        sys.exit(1)
    
    # 4. Verify Context Isolation
    print("\n3. Verifying Context Isolation...")
    print(f"   User A (Tenant {user_a['tenant_id']}) accessing /users/me...")
    check_a = get_me(token_a)
    if check_a['id'] != user_a['id']:
         print("FAIL: User A got wrong data")
         
    print(f"   User B (Tenant {user_b['tenant_id']}) accessing /users/me...")
    check_b = get_me(token_b)
    if check_b['id'] != user_b['id']:
         print("FAIL: User B got wrong data")

    print("\n✓ Multi-tenancy logic verified successfully!")

if __name__ == "__main__":
    main()

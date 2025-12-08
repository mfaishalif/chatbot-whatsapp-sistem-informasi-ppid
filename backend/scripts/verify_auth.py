from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_auth_flow():
    print("Testing authentication flow...")
    
    # 1. Test /api/token (Form Data - Swagger UI style)
    print("\n1. Testing /api/token (Form Data)...")
    login_data_form = {
        "username": "admin",
        "password": "password"
    }
    response = client.post("/api/token", data=login_data_form)
    
    if response.status_code != 200:
        print(f"Login failed: {response.status_code} - {response.text}")
        return

    token = response.json()
    print("Login successful (Form Data), token received.")
    access_token = token["access_token"]
    
    # 2. Test /api/login (JSON - Frontend style)
    print("\n2. Testing /api/login (JSON)...")
    login_data_json = {
        "username": "admin",
        "password": "password"
    }
    response = client.post("/api/login", json=login_data_json)
    
    if response.status_code != 200:
        print(f"Login failed: {response.status_code} - {response.text}")
        return
        
    print("Login successful (JSON), token received.")

    # 3. Access protected endpoint
    print("\n3. Attempting to access /api/me...")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.get("/api/me", headers=headers)
    
    if response.status_code == 200:
        user = response.json()
        print(f"Successfully accessed /api/me. User: {user['username']}")
        assert user['username'] == "admin"
        print("Verification PASSED.")
    else:
        print(f"Failed to access /api/me: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_auth_flow()

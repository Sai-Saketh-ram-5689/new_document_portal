import requests

BASE_URL = "http://127.0.0.1:8000"  # make sure this matches your uvicorn port
USERNAME = "testuser"
EMAIL = "test@example.com"
PASSWORD = "testpassword"

def signup(username, email, password):
    r = requests.post(f"{BASE_URL}/auth/signup", data={
        "username": username,
        "email": email,
        "password": password
    })
    try:
        print("Signup Response:", r.json())
    except Exception:
        print("Signup Raw Response:", r.text, "| Status:", r.status_code)

def login(username, password):
    r = requests.post(f"{BASE_URL}/auth/login", data={
        "username": username,
        "password": password
    })
    try:
        print("Login Response:", r.json())
        return r.json()
    except Exception:
        print("Login Raw Response:", r.text, "| Status:", r.status_code)
        return None

def get_protected_data(token):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    try:
        print("Protected Response:", r.json())
    except Exception:
        print("Protected Raw Response:", r.text, "| Status:", r.status_code)


# === Run Flow ===
signup(USERNAME, EMAIL, PASSWORD)
login_response = login(USERNAME, PASSWORD)

if login_response and "access_token" in login_response:
    token = login_response["access_token"]
    get_protected_data(token)

import requests

SUPERSET_URL = "http://localhost:8088"
USERNAME = "admin"
PASSWORD = "admin"


login = requests.post(
    f"{SUPERSET_URL}/api/v1/security/login",
    json={"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}
)
print("Login status:", login.status_code)
token = login.json()["access_token"]
print("Token получен")


csrf = requests.get(
    f"{SUPERSET_URL}/api/v1/security/csrf_token/",
    headers={"Authorization": f"Bearer {token}"}
)
csrf_token = csrf.json()["result"]

headers = {
    "Authorization": f"Bearer {token}",
    "X-CSRFToken": csrf_token,
    "Content-Type": "application/json",
    "Referer": SUPERSET_URL,
}


dbs = requests.get(f"{SUPERSET_URL}/api/v1/database/", headers=headers).json()
print("Существующие базы:", [(d["id"], d["database_name"]) for d in dbs["result"]])
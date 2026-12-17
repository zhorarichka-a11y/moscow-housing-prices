import requests

SUPERSET_URL = "http://localhost:8088"
USERNAME = "admin"
PASSWORD = "admin"

# Используем Session — он хранит cookie
session = requests.Session()

# 1. Логин
login = session.post(
    f"{SUPERSET_URL}/api/v1/security/login",
    json={"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}
)
login.raise_for_status()
token = login.json()["access_token"]
print("Токен получен")

# 2. CSRF (session автоматически сохранит cookie из ответа)
csrf = session.get(
    f"{SUPERSET_URL}/api/v1/security/csrf_token/",
    headers={"Authorization": f"Bearer {token}"}
)
csrf_token = csrf.json()["result"]

# 3. Добавляем заголовки в саму сессию
session.headers.update({
    "Authorization": f"Bearer {token}",
    "X-CSRFToken": csrf_token,
    "Content-Type": "application/json",
    "Referer": SUPERSET_URL,
})

# 4. Проверяем существующие базы
existing = session.get(f"{SUPERSET_URL}/api/v1/database/").json()["result"]
db_id = None
for db in existing:
    if db["database_name"] == "Cursach":
        db_id = db["id"]
        print(f"База уже существует, ID: {db_id}")
        break

# 5. Создаём, если нет
if db_id is None:
    payload = {
        "database_name": "Cursach",
        "sqlalchemy_uri": "postgresql://postgres:postgres@host.docker.internal:5432/cursach",
        "expose_in_sqllab": True,
        "allow_ctas": True,
        "allow_cvas": True,
        "allow_run_async": True,
    }
    resp = session.post(f"{SUPERSET_URL}/api/v1/database/", json=payload)
    if resp.status_code == 201:
        db_id = resp.json()["id"]
        print(f"База создана, ID: {db_id}")
    else:
        print(f"Ошибка: {resp.status_code} {resp.text}")
        raise SystemExit(1)

print(f"Готово. database_id = {db_id}")
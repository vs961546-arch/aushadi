import re

from werkzeug.security import generate_password_hash

from app import create_app


def make_app(tmp_path):
    return create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-key-not-for-production",
        "UPLOAD_FOLDER": tmp_path / "uploads",
    })


def test_public_routes_and_missing_pages(tmp_path):
    client = make_app(tmp_path).test_client()
    assert client.get("/").status_code == 200
    assert client.get("/health").json == {"status": "ok"}
    assert client.get("/scanner").status_code == 200
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200
    assert client.get("/does-not-exist").status_code == 404


def test_protected_pages_require_login(tmp_path):
    client = make_app(tmp_path).test_client()
    assert client.get("/dashboard").status_code == 302
    assert client.get("/admin/").status_code == 302
    assert client.post("/admin/medicine/add").status_code == 302


def test_register_and_login_use_password_hashing(monkeypatch, tmp_path):
    import routes.auth as auth_routes

    users = {}

    def find_user(email):
        return users.get(email)

    def create_user(name, email, password_hash):
        users[email] = {
            "user_id": 7, "name": name, "email": email,
            "password_hash": password_hash, "role": "user",
        }

    monkeypatch.setattr(auth_routes.repository, "get_user_by_email", find_user)
    monkeypatch.setattr(auth_routes.repository, "create_user", create_user)
    client = make_app(tmp_path).test_client()
    registered = client.post("/register", data={
        "name": "Test User", "email": "test@example.org", "password": "a-secure-passphrase",
    })
    assert registered.status_code == 302
    assert users["test@example.org"]["password_hash"] != "a-secure-passphrase"
    assert client.post("/login", data={
        "email": "test@example.org", "password": "a-secure-passphrase",
    }).status_code == 302
    with client.session_transaction() as session:
        assert session["user_id"] == 7
        assert session["role"] == "user"


def test_non_admin_cannot_access_admin_routes(tmp_path):
    client = make_app(tmp_path).test_client()
    with client.session_transaction() as session:
        session["user_id"] = 4
        session["role"] = "user"
    assert client.get("/admin/").status_code == 403


def test_login_rejects_external_next_redirect(monkeypatch, tmp_path):
    import routes.auth as auth_routes

    user = {
        "user_id": 8, "name": "Test User", "email": "test@example.org",
        "password_hash": generate_password_hash("a-secure-passphrase"), "role": "user",
    }
    monkeypatch.setattr(auth_routes.repository, "get_user_by_email", lambda _email: user)
    client = make_app(tmp_path).test_client()
    response = client.post(
        "/login?next=%2F%5C%5Cexample.org",
        data={"email": user["email"], "password": "a-secure-passphrase"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")


def test_admin_dashboard_renders_for_admin(monkeypatch, tmp_path):
    import routes.admin as admin_routes

    monkeypatch.setattr(admin_routes.repository, "admin_summary", lambda: {
        "total_medicines": 1, "total_users": 2, "total_searches": 3,
    })
    monkeypatch.setattr(admin_routes.repository, "list_medicines", lambda: [{
        "medicine_id": 1, "brand_name": "Test Record", "generic_name": None,
        "composition": None, "strength": "5 mg", "dosage_form": None,
        "manufacturer": None, "uses": None, "warnings": None,
        "precautions": None, "source_reference": None,
    }])
    monkeypatch.setattr(admin_routes.repository, "list_feedback", lambda: [])
    client = make_app(tmp_path).test_client()
    with client.session_transaction() as session:
        session["user_id"] = 1
        session["role"] = "admin"
    response = client.get("/admin/")
    assert response.status_code == 200
    assert b"Test Record" in response.data


def test_search_renders_ranked_database_candidates(monkeypatch, tmp_path):
    import routes.medicine as medicine_routes

    record = {
        "medicine_id": 11, "brand_name": "Example Record",
        "generic_name": "Example ingredient", "composition": None,
        "strength": "5 mg", "dosage_form": None, "manufacturer": None,
        "uses": None, "warnings": None, "precautions": None, "source_reference": None,
    }
    monkeypatch.setattr(medicine_routes.repository, "find_medicine_by_name", lambda query: [record])
    client = make_app(tmp_path).test_client()
    response = client.get("/search?q=Example")
    assert response.status_code == 200
    assert b"Example Record" in response.data
    assert b"not OCR confidence" in response.data


def test_chat_endpoint_validates_empty_question(tmp_path):
    client = make_app(tmp_path).test_client()
    response = client.post("/chat", json={"message": " "})
    assert response.status_code == 400
    assert "error" in response.json


def test_registration_form_enforces_csrf(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "csrf-test-key",
        "UPLOAD_FOLDER": tmp_path / "uploads",
    })
    client = app.test_client()
    page = client.get("/register")
    token = re.search(
        r'name="csrf_token" value="([^"]+)"', page.get_data(as_text=True)
    ).group(1)
    rejected = client.post("/register", data={"name": "User"})
    assert rejected.status_code == 400
    validated = client.post("/register", data={
        "csrf_token": token,
        "name": "Test User",
        "email": "valid@example.org",
        "password": "short",
    })
    assert validated.status_code == 400
    assert b"password between" in validated.data

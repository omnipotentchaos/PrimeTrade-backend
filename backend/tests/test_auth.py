"""
PrimeTrade Backend - Test Suite: Authentication

Tests for register, login, and protected /me endpoint.
"""


class TestHealthCheck:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestRegistration:
    def test_register_success(self, client):
        response = client.post("/api/v1/auth/register", json={
            "email": "admin@test.com",
            "username": "admin_user",
            "password": "SecurePass1",
            "full_name": "Admin User",
        })
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["user"]["role"] == "admin"  # First user = admin

    def test_register_second_user(self, client):
        # First user (admin)
        client.post("/api/v1/auth/register", json={
            "email": "admin@test.com",
            "username": "admin_user",
            "password": "SecurePass1",
        })
        # Second user (regular)
        response = client.post("/api/v1/auth/register", json={
            "email": "user@test.com",
            "username": "regular_user",
            "password": "SecurePass1",
        })
        assert response.status_code == 201
        assert response.json()["user"]["role"] == "user"

    def test_register_duplicate_email(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "dup@test.com",
            "username": "user1",
            "password": "SecurePass1",
        })
        response = client.post("/api/v1/auth/register", json={
            "email": "dup@test.com",
            "username": "user2",
            "password": "SecurePass1",
        })
        assert response.status_code == 409

    def test_register_weak_password(self, client):
        response = client.post("/api/v1/auth/register", json={
            "email": "weak@test.com",
            "username": "weakuser",
            "password": "short",
        })
        assert response.status_code == 422


class TestLogin:
    def _register(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "login@test.com",
            "username": "loginuser",
            "password": "SecurePass1",
        })

    def test_login_success(self, client):
        self._register(client)
        response = client.post("/api/v1/auth/login", json={
            "email": "login@test.com",
            "password": "SecurePass1",
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_wrong_password(self, client):
        self._register(client)
        response = client.post("/api/v1/auth/login", json={
            "email": "login@test.com",
            "password": "WrongPass1",
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        response = client.post("/api/v1/auth/login", json={
            "email": "nobody@test.com",
            "password": "SecurePass1",
        })
        assert response.status_code == 401


class TestMe:
    def test_get_me_authenticated(self, client):
        reg = client.post("/api/v1/auth/register", json={
            "email": "me@test.com",
            "username": "meuser",
            "password": "SecurePass1",
        })
        token = reg.json()["access_token"]
        response = client.get("/api/v1/auth/me", headers={
            "Authorization": f"Bearer {token}",
        })
        assert response.status_code == 200
        assert response.json()["username"] == "meuser"

    def test_get_me_unauthenticated(self, client):
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401

    def test_get_me_invalid_token(self, client):
        response = client.get("/api/v1/auth/me", headers={
            "Authorization": "Bearer invalid.token.here",
        })
        assert response.status_code == 401

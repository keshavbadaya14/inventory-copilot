from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import app.api.auth as auth_api
from app.database.base import Base
from app.database.session import get_db
from app.models.password_reset_token import PasswordResetToken
from app.main import app


def _register_and_login(
    client: TestClient,
    email: str,
    password: str,
    verification_tokens: dict[str, str],
) -> str:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 202
    token = verification_tokens[email]
    verified = client.post("/auth/verify-email", json={"token": token})
    assert verified.status_code == 200
    login = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def test_accounts_cannot_read_or_list_each_others_inventory(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as db:
            yield db

    verification_tokens: dict[str, str] = {}

    def capture_verification(email: str, token: str) -> None:
        verification_tokens[email] = token

    monkeypatch.setattr(auth_api, "send_verification_email", capture_verification)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            first_token = _register_and_login(
                client,
                "first@example.com",
                "first-account-password",
                verification_tokens,
            )
            first_headers = {"Authorization": f"Bearer {first_token}"}
            created = client.post(
                "/products",
                headers=first_headers,
                json={
                    "sku": "SAME-SKU",
                    "name": "First account product",
                    "category": "Test",
                    "unit_price": 12.5,
                    "reorder_level": 3,
                },
            )
            assert created.status_code == 200
            product_id = created.json()["id"]
            client_id = str(uuid4())
            conversation_headers = {
                **first_headers,
                "X-Copilot-Client-ID": client_id,
            }
            conversation = client.post(
                "/api/copilot/conversations",
                headers=conversation_headers,
            )
            assert conversation.status_code == 201
            conversation_id = conversation.json()["id"]

            second_token = _register_and_login(
                client,
                "second@example.com",
                "second-account-password",
                verification_tokens,
            )
            second_headers = {"Authorization": f"Bearer {second_token}"}
            second_products = client.get("/products", headers=second_headers)
            assert second_products.status_code == 200
            assert second_products.json()["items"] == []
            assert client.get(
                f"/products/{product_id}",
                headers=second_headers,
            ).status_code == 404
            second_conversations = client.get(
                "/api/copilot/conversations",
                headers={
                    **second_headers,
                    "X-Copilot-Client-ID": client_id,
                },
            )
            assert second_conversations.status_code == 200
            assert second_conversations.json() == []
            assert client.get(
                f"/api/copilot/conversations/{conversation_id}",
                headers={
                    **second_headers,
                    "X-Copilot-Client-ID": client_id,
                },
            ).status_code == 404

            second_created = client.post(
                "/products",
                headers=second_headers,
                json={
                    "sku": "SAME-SKU",
                    "name": "Second account product",
                    "category": "Test",
                    "unit_price": 8,
                    "reorder_level": 2,
                },
            )
            assert second_created.status_code == 200
            first_products = client.get("/products", headers=first_headers)
            assert [
                product["name"] for product in first_products.json()["items"]
            ] == ["First account product"]
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_business_routes_require_authentication():
    response = TestClient(app).get("/products")

    assert response.status_code == 401


def test_password_reset_is_generic_expiring_and_single_use(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as db:
            yield db

    verification_tokens: dict[str, str] = {}
    reset_tokens: list[str] = []

    def capture_verification(email: str, token: str) -> None:
        verification_tokens[email] = token

    def capture_reset(email: str, token: str) -> None:
        reset_tokens.append(token)

    monkeypatch.setattr(auth_api, "send_verification_email", capture_verification)
    monkeypatch.setattr(auth_api, "send_password_reset_email", capture_reset)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            unknown = client.post(
                "/auth/password-reset/request",
                json={"email": "unknown@example.com"},
            )
            assert unknown.status_code == 202
            assert unknown.json()["message"] == (
                "If an active account exists for this address, a reset email will be sent."
            )
            assert reset_tokens == []

            email = "reset-account@example.com"
            original_password = "original-account-password"
            original_access_token = _register_and_login(
                client,
                email,
                original_password,
                verification_tokens,
            )
            requested = client.post(
                "/auth/password-reset/request",
                json={"email": email},
            )
            assert requested.status_code == unknown.status_code
            assert requested.json() == unknown.json()
            assert len(reset_tokens) == 1

            with Session(engine) as db:
                token_record = db.query(PasswordResetToken).one()
                token_record.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
                db.commit()

            expired = client.post(
                "/auth/password-reset/confirm",
                json={
                    "token": reset_tokens[0],
                    "password": "replacement-account-password",
                },
            )
            assert expired.status_code == 400

            requested_again = client.post(
                "/auth/password-reset/request",
                json={"email": email},
            )
            assert requested_again.status_code == 202
            assert len(reset_tokens) == 2
            replacement_password = "replacement-account-password"
            reset = client.post(
                "/auth/password-reset/confirm",
                json={
                    "token": reset_tokens[1],
                    "password": replacement_password,
                },
            )
            assert reset.status_code == 200

            assert client.post(
                "/auth/login",
                json={"email": email, "password": original_password},
            ).status_code == 401
            assert client.post(
                "/auth/login",
                json={"email": email, "password": replacement_password},
            ).status_code == 200
            assert client.get(
                "/auth/me",
                headers={"Authorization": f"Bearer {original_access_token}"},
            ).status_code == 401
            assert client.post(
                "/auth/password-reset/confirm",
                json={
                    "token": reset_tokens[1],
                    "password": "another-replacement-password",
                },
            ).status_code == 400
    finally:
        app.dependency_overrides.clear()
        engine.dispose()

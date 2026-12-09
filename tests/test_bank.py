from decimal import Decimal

import pytest

from bank import create_app
from bank.services import BankError, BankService


@pytest.fixture
def svc():
    return BankService()


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    return app.test_client()


def login(client, user="alice", pwd="alice123"):
    return client.post("/login", data={"username": user, "password": pwd}, follow_redirects=True)


# ---------- service layer (unit tests) ----------
def test_authenticate_valid_and_invalid(svc):
    assert svc.authenticate("alice", "alice123").number == "ACC1001"
    assert svc.authenticate("alice", "wrong") is None
    assert svc.authenticate("nobody", "x") is None


def test_balance_enquiry(svc):
    assert svc.get_balance("ACC1001") == Decimal("5000.00")


def test_transfer_updates_both_balances(svc):
    svc.transfer("ACC1001", "ACC1002", "250.50", "rent")
    assert svc.get_balance("ACC1001") == Decimal("4749.50")
    assert svc.get_balance("ACC1002") == Decimal("3250.50")


def test_transfer_insufficient_funds(svc):
    with pytest.raises(BankError, match="Insufficient"):
        svc.transfer("ACC1003", "ACC1001", "99999")


@pytest.mark.parametrize("amt", ["0", "-5", "abc", "", "10.123", "nan"])
def test_transfer_invalid_amounts(svc, amt):
    with pytest.raises(BankError):
        svc.transfer("ACC1001", "ACC1002", amt)


def test_transfer_same_or_unknown_account(svc):
    with pytest.raises(BankError):
        svc.transfer("ACC1001", "ACC1001", "10")
    with pytest.raises(BankError):
        svc.transfer("ACC1001", "ACC9999", "10")


def test_history_for_both_parties_newest_first(svc):
    svc.transfer("ACC1001", "ACC1002", "10")
    svc.transfer("ACC1002", "ACC1001", "5")
    h = svc.history("ACC1001")
    assert [t.id for t in h] == [2, 1]
    assert len(svc.history("ACC1003")) == 0


# ---------- web + API (integration tests) ----------
def test_health(client):
    assert client.get("/health").get_json() == {"status": "UP"}


def test_login_flow_and_dashboard(client):
    assert client.get("/dashboard").status_code == 302
    r = login(client)
    assert b"Welcome, Alice Rao" in r.data
    assert b"5,000.00" in r.data


def test_bad_login_shows_error(client):
    assert b"Invalid username or password" in login(client, pwd="bad").data


def test_ui_transfer_and_history(client):
    login(client)
    r = client.post("/transfer", data={"to_account": "acc1002", "amount": "100", "note": "lunch"},
                    follow_redirects=True)
    assert b"Transferred 100" in r.data
    assert b"lunch" in r.data


def test_api_requires_auth(client):
    assert client.get("/api/balance").status_code == 401


def test_api_end_to_end(client):
    assert client.post("/api/login", json={"username": "bob", "password": "bob123"}).status_code == 200
    assert client.get("/api/balance").get_json()["balance"] == "3000.00"
    r = client.post("/api/transfer", json={"to_account": "ACC1003", "amount": "500"})
    assert r.status_code == 201
    assert client.get("/api/balance").get_json()["balance"] == "2500.00"
    assert len(client.get("/api/transactions").get_json()) == 1
    assert client.post("/api/transfer", json={"to_account": "ACC1003", "amount": "-1"}).status_code == 400


def test_api_bad_login(client):
    assert client.post("/api/login", json={"username": "bob", "password": "x"}).status_code == 401

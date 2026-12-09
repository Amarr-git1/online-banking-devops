"""Business logic for the simulated bank. All data is fake and kept in memory."""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from werkzeug.security import check_password_hash, generate_password_hash


class BankError(Exception):
    """Raised for any invalid banking operation."""


@dataclass
class Account:
    number: str
    owner: str
    username: str
    password_hash: str
    balance: Decimal


@dataclass
class Transaction:
    id: int
    from_account: str
    to_account: str
    amount: Decimal
    timestamp: str
    note: str = ""


class BankService:
    def __init__(self):
        self._accounts = {}
        self._transactions = []
        self._seed()

    def _seed(self):
        demo = [
            ("ACC1001", "Alice Rao", "alice", "alice123", "5000.00"),
            ("ACC1002", "Bob Kumar", "bob", "bob123", "3000.00"),
            ("ACC1003", "Charu Shetty", "charu", "charu123", "1500.00"),
        ]
        for number, owner, user, pwd, bal in demo:
            self._accounts[number] = Account(
                number, owner, user, generate_password_hash(pwd), Decimal(bal)
            )

    # ---- authentication -------------------------------------------------
    def authenticate(self, username, password):
        for acc in self._accounts.values():
            if acc.username == (username or "").strip().lower() and check_password_hash(
                acc.password_hash, password or ""
            ):
                return acc
        return None

    def get_account(self, number):
        acc = self._accounts.get(number)
        if acc is None:
            raise BankError("Account not found")
        return acc

    # ---- balance enquiry ------------------------------------------------
    def get_balance(self, number):
        return self.get_account(number).balance

    # ---- fund transfer simulation ---------------------------------------
    @staticmethod
    def parse_amount(raw):
        try:
            amount = Decimal(str(raw).strip())
        except (InvalidOperation, ValueError):
            raise BankError("Amount must be a valid number")
        if not amount.is_finite():
            raise BankError("Amount must be a valid number")
        if amount <= 0:
            raise BankError("Amount must be greater than zero")
        if amount.as_tuple().exponent < -2:
            raise BankError("Amount can have at most 2 decimal places")
        return amount

    def transfer(self, from_number, to_number, raw_amount, note=""):
        amount = self.parse_amount(raw_amount)
        sender = self.get_account(from_number)
        if to_number not in self._accounts:
            raise BankError("Destination account not found")
        if to_number == from_number:
            raise BankError("Cannot transfer to the same account")
        receiver = self._accounts[to_number]
        if sender.balance < amount:
            raise BankError("Insufficient funds")
        sender.balance -= amount
        receiver.balance += amount
        txn = Transaction(
            id=len(self._transactions) + 1,
            from_account=from_number,
            to_account=to_number,
            amount=amount,
            timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            note=(note or "").strip()[:100],
        )
        self._transactions.append(txn)
        return txn

    # ---- transaction history --------------------------------------------
    def history(self, number):
        self.get_account(number)
        return [
            t
            for t in reversed(self._transactions)
            if number in (t.from_account, t.to_account)
        ]

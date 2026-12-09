from functools import wraps

from flask import (Blueprint, current_app, flash, jsonify, redirect,
                   render_template, request, session, url_for)

from .services import BankError

bp = Blueprint("bank", __name__)


def svc():
    return current_app.extensions["bank"]


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "account" not in session:
            if request.path.startswith("/api/"):
                return jsonify(error="Authentication required"), 401
            return redirect(url_for("bank.login"))
        return view(*args, **kwargs)

    return wrapped


# ---------------- health (used by Docker + Jenkins smoke test) -------------
@bp.get("/health")
def health():
    return jsonify(status="UP")


# ---------------- web UI ---------------------------------------------------
@bp.route("/", methods=["GET"])
def index():
    return redirect(url_for("bank.dashboard" if "account" in session else "bank.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        acc = svc().authenticate(request.form.get("username"), request.form.get("password"))
        if acc:
            session.clear()
            session["account"] = acc.number
            return redirect(url_for("bank.dashboard"))
        flash("Invalid username or password", "error")
    return render_template("login.html")


@bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("bank.login"))


@bp.get("/dashboard")
@login_required
def dashboard():
    acc = svc().get_account(session["account"])
    return render_template("dashboard.html", acc=acc, txns=svc().history(acc.number))


@bp.route("/transfer", methods=["GET", "POST"])
@login_required
def transfer():
    acc = svc().get_account(session["account"])
    if request.method == "POST":
        try:
            t = svc().transfer(
                acc.number,
                request.form.get("to_account", "").strip().upper(),
                request.form.get("amount"),
                request.form.get("note", ""),
            )
            flash(f"Transferred {t.amount} to {t.to_account} (Txn #{t.id})", "success")
            return redirect(url_for("bank.dashboard"))
        except BankError as e:
            flash(str(e), "error")
    return render_template("transfer.html", acc=acc)


# ---------------- JSON API -------------------------------------------------
@bp.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    acc = svc().authenticate(data.get("username"), data.get("password"))
    if not acc:
        return jsonify(error="Invalid credentials"), 401
    session.clear()
    session["account"] = acc.number
    return jsonify(message="Login successful", account=acc.number)


@bp.get("/api/balance")
@login_required
def api_balance():
    num = session["account"]
    return jsonify(account=num, balance=str(svc().get_balance(num)))


@bp.post("/api/transfer")
@login_required
def api_transfer():
    data = request.get_json(silent=True) or {}
    try:
        t = svc().transfer(session["account"], str(data.get("to_account", "")).upper(),
                           data.get("amount"), data.get("note", ""))
    except BankError as e:
        return jsonify(error=str(e)), 400
    return jsonify(id=t.id, from_account=t.from_account, to_account=t.to_account,
                   amount=str(t.amount), timestamp=t.timestamp), 201


@bp.get("/api/transactions")
@login_required
def api_transactions():
    txns = svc().history(session["account"])
    return jsonify([{"id": t.id, "from": t.from_account, "to": t.to_account,
                     "amount": str(t.amount), "timestamp": t.timestamp,
                     "note": t.note} for t in txns])

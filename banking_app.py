import requests
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

AUTH_URL = "http://localhost:5001"

accounts = {}


def create_accounts():
    with open("creds.csv", "r") as users:
        for line in users:
            line_user, _ = line.split(",")
            accounts[line_user] = Account(line_user, 5.00)


@app.get("/")
def login_page():
    return render_template("login.html")


@app.post("/login")
def try_login():
    auth = requests.post(
        f"{AUTH_URL}/login",
        json={
            "username": request.form["username"],
            "password": request.form["password"],
        },
        timeout=3,
    )
    if auth.status_code != 200:
        return render_template("login.html", error=True)
    dashboard_redirect = redirect(url_for("dashboard"))
    dashboard_redirect.set_cookie(
        "session_token",
        auth.json()["session_token"],
        httponly=True,
    )
    return dashboard_redirect


@app.route("/dashboard")
def dashboard():
    session_token = request.cookies.get("session_token")
    if not session_token:
        return redirect(url_for("login_page"))
    auth = requests.post(
        f"{AUTH_URL}/check_token", json={"session_token": session_token}, timeout=3
    )
    if auth.status_code != 200:
        return jsonify(error="invalid or expired session"), 401
    return render_template("dashboard.html", user=auth.json()["user"], balance=5.00)


@app.route("/deposit", methods=["POST"])
def deposit():
    data = request.json
    acc = accounts.get(data['name'])
    if not acc:
        return jsonify({"error": "Account not found"}), 404
    new_balance = acc.deposit(data['amount'])
    return jsonify({"balance": new_balance})


@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    acc = accounts.get(data['name'])
    if not acc:
        return jsonify({"error": "Account not found"}), 404
    new_balance = acc.withdraw(data['amount'])
    if new_balance is None:
        return jsonify({"error": "Insufficient funds"}), 400
    return jsonify({"balance": new_balance})


class Account:
    def __init__(self, user, balance):
        self.user = user
        self._balance = balance

    def deposit(self, amount):
        self._balance += amount
        return self._balance

    def withdraw(self, amount):
        if amount > self._balance:
            return None
        self._balance -= amount
        return self._balance

    def get_balance(self):
        return self._balance


if __name__ == "__main__":
    create_accounts()
    print("[BANKING APP] Running.")
    app.run(debug=True, port=5000)

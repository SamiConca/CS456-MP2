import requests
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

AUTH_URL = "http://localhost:5001"

accounts = {}


def create_accounts():
    with open("privileges.csv", "r") as users:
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
    if auth.status_code == 429:
        return render_template("login.html", lockout=True)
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
    result = check_session_token()
    if result is None:
        return redirect(url_for("login_page"))

    acc = accounts.get(result.json()["user"])
    current_balance = acc.get_balance()
    return render_template("dashboard.html", user=result.json()["user"], privilege=account_privilege(result.json()["user"]))

@app.route("/balance", methods=["QUERY"])
def balance():
    result = check_session_token()
    if result is None:
        return jsonify(error="Invalid or expired session. Please click log out, then log back in."), 401

    data = request.json
    if account_privilege(result.json()["user"]) != "administrator" and result.json()["user"] != data["name"]:
        return jsonify(error="Account does not have privilege to complete this action."), 401
    
    acc = accounts.get(data['name'])
    if not acc:
        return jsonify(error="Account not found."), 404
        
    current_balance = acc.get_balance()
    return jsonify({"balance": current_balance})

@app.route("/deposit", methods=["POST"])
def deposit():
    result = check_session_token()
    if result is None:
        return jsonify(error="Invalid or expired session. Please click log out, then log back in."), 401
    
    data = request.json
    if account_privilege(result.json()["user"]) != "administrator" and result.json()["user"] != data["name"]:
        return jsonify(error="Account does not have privilege to complete this action."), 401
        
    acc = accounts.get(data['name'])
    if not acc:
        return jsonify(error="Account not found."), 404
        
    new_balance = acc.deposit(data['amount'])
    return jsonify({"balance": new_balance})


@app.route("/withdraw", methods=["POST"])
def withdraw():
    result = check_session_token()
    if result is None:
        return jsonify(error="Invalid or expired session. Please click log out, then log back in."), 401
    
    data = request.json
    if account_privilege(result.json()["user"]) != "administrator" and result.json()["user"] != data["name"]:
        return jsonify(error="Account does not have privilege to complete this action."), 401
    
    acc = accounts.get(data['name'])
    if not acc:
        return jsonify(error="Account not found."), 404
        
    new_balance = acc.withdraw(data['amount'])
    if new_balance is None:
        return jsonify(error="Insufficient funds."), 400
    return jsonify({"balance": new_balance})


@app.route("/logout")
def logout():
    session_token = request.cookies.get("session_token")
    if session_token:
        requests.post(f"{AUTH_URL}/logout", json={"session_token": session_token}, timeout=3)
    response = redirect(url_for("login_page"))
    response.set_cookie("session_token", "", expires=0)
    return response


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


def check_session_token():
    session_token = request.cookies.get("session_token")
    if not session_token:
        return None
    auth = requests.post(
        f"{AUTH_URL}/check_token", json={"session_token": session_token}, timeout=3
    )
    if auth.status_code != 200:
        return None
    return auth


# This isn't as runtime efficient because it's done every time we perform something that checks access, but it is more secure if access does change during runtime
def account_privilege(username):
    with open("privileges.csv", "r") as perms:
        for row in perms:
            user, privilege = row.strip().split(",")
            if username == user:
                return privilege
    return "standard"


if __name__ == "__main__":
    create_accounts()
    print("[BANKING APP] Running.")
    app.run(debug=True, port=5000)

import requests
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

AUTH_URL = "http://localhost:5001"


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


if __name__ == "__main__":
    app.run(debug=True, port=5000)

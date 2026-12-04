from datetime import datetime, timedelta, timedelta
import bcrypt
import requests
import random
import string

from flask import Flask, jsonify, request

app = Flask(__name__)

active_session_tokens = []

SESSION_TABLE = []

def generate_token():
    length = 8
    characters = string.ascii_letters + string.digits
    random_string = ''.join(random.choices(characters, k=length))
    return random_string

@app.post("/login")
def authenticate_login():
    data = request.get_json()
    user = data["username"]
    pw = data["password"]

    with open("creds.csv", "r") as credentials:
        # Read every line and try each credential pair until we get a match
        while line := credentials.readline():
            line_user, line_hash = line.split(",")
            if line_user != user:
                continue
            if bcrypt.checkpw(pw.encode("utf-8"), line_hash.rstrip().encode("utf-8")):
                print("[AUTHENTICATION] Login Successful!")
                session_token = generate_token()
                active_session_tokens.append(session_token)
                expiry = datetime.now() + timedelta(minutes=5)
                session_record = SessionRecord(user, expire_at=expiry)
                SESSION_TABLE.append((session_token, session_record))
                return jsonify(session_token=session_token), 200 ## Temp
    
    print("[AUTHENTICATION] Login Failed.")
    return jsonify({"Error": "Username or password incorrect"}), 401


@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    for session_token, session_record in SESSION_TABLE:
        if session_record.expire_at < datetime.now():
            SESSION_TABLE.remove((session_token, session_record))
            print(f"[AUTHENTICATION] Session expired for user: {session_record.user}")
            continue

        if session_token == token:
            return jsonify(user=session_record.user), 200

    return jsonify(error="invalid or expired session"), 401


def expire():
    for session_token, session_record in SESSION_TABLE:
        if session_record.expire_at < datetime.now():
            session_record.expired = True
            active_session_tokens.remove(session_token)
            print(f"[AUTHENTICATION] Session expired for user: {session_record.user}")
    SESSION_TABLE.remove((session_token, session_record))


def logout():
    token = request.get_json()["session_token"]

    for session_token, session_record in SESSION_TABLE:
        if session_token == token:
            SESSION_TABLE.remove((session_token, session_record))
            active_session_tokens.remove(session_token)
            print(f"[AUTHENTICATION] User {session_record.user} logged out.")
            return jsonify(message="Logged out successfully"), 200

    return jsonify(error="invalid or expired session"), 401


class SessionRecord:
    def __init__(self, user, expire_at):
        self.user = user
        self.expire_at = expire_at
        self.expired = False


if __name__ == "__main__":
    print("[AUTHENTICATION] Running.")
    app.run(debug=True, port=5001)

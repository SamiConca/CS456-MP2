from datetime import datetime, timedelta, timedelta
import bcrypt
import requests
import random
import string

from flask import Flask, jsonify, request

app = Flask(__name__)
active_session_tokens = []
SESSION_TABLE = []
lock_out_table = {}
login_table = []

def generate_token():
    length = 64
    characters = string.ascii_letters + string.digits
    random_string = ''.join(random.choices(characters, k=length))
    return random_string

def check_login_attempts(username, current_time):

    if username in lock_out_table:
        if current_time - lock_out_table[username]["lockout_time"] < timedelta(minutes=.5):
            print("[AUTHENTICATION] User is currently locked out.")
            return "lock", jsonify({"Error": "Please try again later."}), 429
        else:
            del lock_out_table[username]
            return "ok", None, None

    else:
        user_attempts = [attempt for attempt in login_table if attempt["username"] == username and current_time - attempt["timestamp"] <= timedelta(minutes=5)]

        if len(user_attempts) >= 5:
            lock_out_table[username] = {
                "lockout_time": current_time
            }

            print("[AUTHENTICATION] User has exceeded the maximum number of login attempts.")

            return "lock", jsonify({
                "Error": "Too many failed login attempts. Please try again later."
            }), 429

        return "ok", None, None


@app.post("/login")
def authenticate_login():
    data = request.get_json()
    user = data["username"]
    pw = data["password"]

    current_time = datetime.now()

    # Check lockout before checking credentials
    lock_status, response, status_code = check_login_attempts(user, current_time)

    if lock_status == "lock":
        return response, status_code

    with open("creds.csv", "r") as credentials:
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

                return jsonify(session_token=session_token), 200

    print("[AUTHENTICATION] Login Failed.")
    login_table.append({"username": user,"timestamp": current_time})
    lock_status, response, status_code = check_login_attempts(user, current_time)
    if lock_status == "lock":
        return response, status_code
    return jsonify({"Error": "Username or password incorrect"}), 401


@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    if not token:
        return jsonify(error="invalid or expired session"), 401

    for index, (stored_token, session) in enumerate(SESSION_TABLE):
        if stored_token != token:
            continue

        if session.expire_at < datetime.now():
            SESSION_TABLE.pop(index)
            if stored_token in active_session_tokens:
                active_session_tokens.remove(token)
            print(f"[AUTHENTICATION] Session expired for user: {session.user}")
            return jsonify(error="invalid or expired session"), 401

        session.expire_at = datetime.now() + timedelta(minutes=5)
        return jsonify(user=session.user), 200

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

import bcrypt
import requests
import random
import string

from flask import Flask, jsonify, request

app = Flask(__name__)

active_session_tokens = []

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
                active_session_tokens.append((user, session_token))
                return jsonify(session_token=session_token), 200 ## Temp
    
    print("[AUTHENTICATION] Login Failed.")
    return jsonify({"Error": "Username or password incorrect"}), 401


@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    # TODO
    # Should check session against active table
    # Check it is not expired, update expiry
    # Should return user owning token

    for user, session_token in active_session_tokens:
        if session_token == token:
            return jsonify(user=user), 200

    return jsonify(error="invalid or expired session"), 401


if __name__ == "__main__":
    print("[AUTHENTICATION] Running.")
    app.run(debug=True, port=5001)

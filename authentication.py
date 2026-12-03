import requests
import random
import string

from flask import Flask, jsonify, request

app = Flask(__name__)

user_table = {
    "admin": {
        "password": "admin",
        "permission": "admin"
    },
    "user": {
        "password": "password",
        "permission": "user"
    }
}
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

    print("Made it here")
    if user in user_table and user_table[user]["password"] == pw:
        print("[AUTHENTICATION] Login Successful!")
        session_token = generate_token()
        active_session_tokens.append(session_token)

        return jsonify(session_token=session_token), 200 ## Temp
    else:
        print("[AUTHENTICATION] Login Failed.")
        return jsonify({"Error": "Username or password incorrect"}), 401



@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    # TODO
    # Should check session against active table
    # Check it is not expired, update expiry
    # Should return user owning token

    return jsonify(user="ribbit"), 200


if __name__ == "__main__":
    print("[AUTHENTICATION] Running.")
    app.run(debug=True, port=5001)

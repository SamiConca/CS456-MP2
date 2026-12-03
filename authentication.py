import requests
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


@app.post("/login")
def authenticate_login():
    data = request.get_json()
    user = data["username"]
    pw = data["password"]

    print("Made it here")
    if user in user_table and user_table[user]["password"] == pw:
        print("[AUTHENTICATION] Login Successful!")

        ##TODO: Generate a new session token, add it to the list, return it in return
        
        return jsonify(session_token="Test1234"), 200 ## Temp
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

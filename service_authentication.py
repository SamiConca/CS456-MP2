import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.post("/login")
def authenticate_login():
    data = request.get_json()
    user = input["username"]
    pw = input["password"]

    # TODO

    return jsonify(user_id=7), 200

@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    # TODO

    return jsonify(user="ribbit", 200)

if __name__ == '__main__':
    app.run(debug=True, port=5001)

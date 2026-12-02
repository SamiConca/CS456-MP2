import requests
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.post("/login")
def authenticate_login():
    data = request.get_json()
    user = data["username"]
    pw = data["password"]

    # TODO
    # Should verify credentials and generate a token

    return jsonify(session_token="Test1234"), 200


@app.post("/check_token")
def authenticate_session():
    token = request.get_json()["session_token"]

    # TODO
    # Should check session against active table
    # Check it is not expired, update expiry
    # Should return user owning token

    return jsonify(user="ribbit"), 200


if __name__ == "__main__":
    app.run(debug=True, port=5001)

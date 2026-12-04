import secrets
from flask import Flask, request, make_response

app = Flask(__name__)

USERS = {
    "user1": {"password": "password1", "role": "user"},
    "user2": {"password": "password2", "role": "user"},
    "admin": {"password": "adminpass", "role": "admin"},
}

SESSIONS = {}

# The login page: a username box, a password box, and a button
LOGIN_PAGE = """
<h1>Login</h1>
<form method="post" action="/login">
  <input name="username" placeholder="Username">
  <input name="password" type="password" placeholder="Password">
  <button type="submit">Log in</button>
</form>
"""

# Show login page
@app.route("/")
@app.route("/login", methods=["GET"])
def login_page():
    return LOGIN_PAGE

# Give the user a token after verifying username and password
@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    user = USERS.get(username)

    if user is None or user["password"] != password:
        return "Wrong username or password", 401

    token = secrets.token_hex(32)   # random token
    SESSIONS[token] = username      # save it on the server
    response = make_response(f"Logged in as {username}")
    response.set_cookie("session_token", token)  # give it to the browser
    return response

# Start the website on port 8000
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)

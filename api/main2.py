from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# ----------------- Flask Setup -----------------
app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "SUPER_SECRET_KEY"   # keep consistent with FastAPI secret if needed
CORS(app, supports_credentials=True)

# ----------------- In-Memory User Store -----------------
users = {}  # { email: {username, email, password_hash} }

# ----------------- Routes -----------------

# Home page -> loads index.html
@app.route("/")
def home():
    current_user = session.get("user")  # check if user is logged in
    return render_template("index.html", username=current_user)


# Signup route
@app.route("/auth/signup", methods=["POST"])
def signup():
    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    if not username or not email or not password:
        return jsonify({"detail": "All fields are required"}), 400

    if email in users:
        return jsonify({"detail": "Email already registered"}), 400

    users[email] = {
        "username": username,
        "email": email,
        "password": generate_password_hash(password)
    }

    return jsonify({"msg": "User created successfully", "username": username})

# Login route
@app.route("/auth/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")

    # find user by username
    user = next((u for u in users.values() if u["username"] == username), None)

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"detail": "Invalid credentials"}), 401

    # set session
    session["user"] = user["username"]

    return jsonify({"msg": "Login successful", "username": user["username"]})

# Get current user
@app.route("/auth/me", methods=["GET"])
def me():
    if "user" not in session:
        return jsonify({"detail": "Unauthorized"}), 401
    return jsonify({"username": session["user"]})

# Logout
@app.route("/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"msg": "Logged out"})


# ----------------- Main Entry -----------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)

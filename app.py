"""
Task 4: Build a REST API with Flask
Objective: Create a REST API that manages user data (CRUD).

Endpoints:
    GET    /users          -> list all users
    GET    /users/<id>     -> get a single user
    POST   /users          -> create a new user
    PUT    /users/<id>     -> update an existing user
    DELETE /users/<id>     -> delete a user

Users are stored in-memory in a Python dictionary. Data resets whenever
the server restarts.
"""

from flask import Flask, request, jsonify

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------
users = {
    1: {"id": 1, "name": "Alice", "email": "alice@example.com", "age": 24},
    2: {"id": 2, "name": "Bob", "email": "bob@example.com", "age": 29},
}

# Keeps track of the next id to assign to a new user
next_id = 3


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def error_response(message, status_code):
    return jsonify({"error": message}), status_code


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    """Simple welcome/health-check route."""
    return jsonify({
        "message": "Welcome to the Flask User Management REST API",
        "endpoints": {
            "GET /users": "list all users",
            "GET /users/<id>": "get a single user",
            "POST /users": "create a new user",
            "PUT /users/<id>": "update an existing user",
            "DELETE /users/<id>": "delete a user",
        }
    })


@app.route("/users", methods=["GET"])
def get_users():
    """Return the full list of users."""
    return jsonify(list(users.values())), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Return a single user by id."""
    user = users.get(user_id)
    if user is None:
        return error_response(f"User with id {user_id} not found", 404)
    return jsonify(user), 200


@app.route("/users", methods=["POST"])
def create_user():
    """Create a new user from JSON body {name, email, age}."""
    global next_id

    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    name = data.get("name")
    email = data.get("email")
    age = data.get("age")

    if not name or not email:
        return error_response("Fields 'name' and 'email' are required", 400)

    new_user = {
        "id": next_id,
        "name": name,
        "email": email,
        "age": age,
    }
    users[next_id] = new_user
    next_id += 1

    return jsonify(new_user), 201


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    """Update an existing user. Only provided fields are changed."""
    user = users.get(user_id)
    if user is None:
        return error_response(f"User with id {user_id} not found", 404)

    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    user["name"] = data.get("name", user["name"])
    user["email"] = data.get("email", user["email"])
    user["age"] = data.get("age", user["age"])

    return jsonify(user), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    """Delete a user by id."""
    user = users.pop(user_id, None)
    if user is None:
        return error_response(f"User with id {user_id} not found", 404)

    return jsonify({"message": f"User with id {user_id} deleted", "user": user}), 200


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(e):
    return error_response("Resource not found", 404)


@app.errorhandler(405)
def method_not_allowed(e):
    return error_response("Method not allowed", 405)


if __name__ == "__main__":
    app.run(debug=True)

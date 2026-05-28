"""Authentication routes — register, login, refresh token."""

from datetime import datetime, timezone

import bcrypt
from flask import Blueprint, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)

from app import mongo

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user.
    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - email
            - password
          properties:
            username:
              type: string
              example: johndoe
            email:
              type: string
              example: john@example.com
            password:
              type: string
              example: securepassword123
    responses:
      201:
        description: User created successfully
      400:
        description: Validation error
      409:
        description: User already exists
    """
    data = request.get_json()

    if not data:
        return {"error": "No data provided"}, 400

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Validation
    if not username or not email or not password:
        return {"error": "Username, email, and password are required."}, 400

    if len(username) < 3:
        return {"error": "Username must be at least 3 characters."}, 400

    if len(password) < 8:
        return {"error": "Password must be at least 8 characters."}, 400

    if "@" not in email or "." not in email:
        return {"error": "Invalid email address."}, 400

    # Check if user exists
    if mongo.db.users.find_one({"$or": [{"email": email}, {"username": username}]}):
        return {"error": "A user with that email or username already exists."}, 409

    # Hash password
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    # Create user
    user = {
        "username": username,
        "email": email,
        "password": hashed.decode("utf-8"),
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }

    result = mongo.db.users.insert_one(user)

    # Generate tokens
    user_id = str(result.inserted_id)
    access_token = create_access_token(identity=user_id)
    refresh_token = create_refresh_token(identity=user_id)

    return {
        "message": "User created successfully.",
        "user": {
            "id": user_id,
            "username": username,
            "email": email,
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
    }, 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Login and receive tokens.
    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              example: john@example.com
            password:
              type: string
              example: securepassword123
    responses:
      200:
        description: Login successful
      401:
        description: Invalid credentials
    """
    data = request.get_json()

    if not data:
        return {"error": "No data provided."}, 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return {"error": "Email and password are required."}, 400

    # Find user
    user = mongo.db.users.find_one({"email": email})
    if not user:
        return {"error": "Invalid email or password."}, 401

    # Check password
    if not bcrypt.checkpw(password.encode("utf-8"), user["password"].encode("utf-8")):
        return {"error": "Invalid email or password."}, 401

    # Generate tokens
    user_id = str(user["_id"])
    access_token = create_access_token(identity=user_id)
    refresh_token = create_refresh_token(identity=user_id)

    return {
        "message": "Login successful.",
        "user": {
            "id": user_id,
            "username": user["username"],
            "email": user["email"],
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
    }, 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token.
    ---
    tags:
      - Auth
    security:
      - Bearer: []
    responses:
      200:
        description: New access token
    """
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)

    return {"access_token": access_token}, 200

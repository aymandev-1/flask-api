"""User routes — get profile, update profile, delete account."""

from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app import mongo

users_bp = Blueprint("users", __name__)


@users_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    """Get current user's profile.
    ---
    tags:
      - Users
    security:
      - Bearer: []
    responses:
      200:
        description: User profile
      404:
        description: User not found
    """
    user_id = get_jwt_identity()
    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})

    if not user:
        return {"error": "User not found."}, 404

    return {
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "created_at": user["created_at"].isoformat(),
        }
    }, 200


@users_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    """Update current user's profile.
    ---
    tags:
      - Users
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            username:
              type: string
              example: newusername
    responses:
      200:
        description: Profile updated
    """
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return {"error": "No data provided."}, 400

    update_fields = {}

    if "username" in data:
        username = data["username"].strip()
        if len(username) < 3:
            return {"error": "Username must be at least 3 characters."}, 400

        # Check uniqueness
        existing = mongo.db.users.find_one({"username": username, "_id": {"$ne": ObjectId(user_id)}})
        if existing:
            return {"error": "Username already taken."}, 409

        update_fields["username"] = username

    if not update_fields:
        return {"error": "No valid fields to update."}, 400

    update_fields["updated_at"] = datetime.now(timezone.utc)

    mongo.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_fields},
    )

    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})

    return {
        "message": "Profile updated.",
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
        },
    }, 200


@users_bp.route("/me", methods=["DELETE"])
@jwt_required()
def delete_account():
    """Delete current user's account.
    ---
    tags:
      - Users
    security:
      - Bearer: []
    responses:
      200:
        description: Account deleted
    """
    user_id = get_jwt_identity()

    # Delete user's items
    mongo.db.items.delete_many({"owner_id": user_id})

    # Delete user
    mongo.db.users.delete_one({"_id": ObjectId(user_id)})

    return {"message": "Account deleted successfully."}, 200


@users_bp.route("/<user_id>", methods=["GET"])
def get_user(user_id):
    """Get a user's public profile.
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        type: string
        required: true
    responses:
      200:
        description: User profile
      404:
        description: User not found
    """
    try:
        user = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        return {"error": "Invalid user ID."}, 400

    if not user:
        return {"error": "User not found."}, 404

    return {
        "user": {
            "id": str(user["_id"]),
            "username": user["username"],
            "created_at": user["created_at"].isoformat(),
        }
    }, 200

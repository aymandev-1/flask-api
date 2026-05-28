"""Items routes — full CRUD with ownership and pagination."""

from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app import mongo

items_bp = Blueprint("items", __name__)


@items_bp.route("", methods=["POST"])
@jwt_required()
def create_item():
    """Create a new item.
    ---
    tags:
      - Items
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
          properties:
            name:
              type: string
              example: My Item
            description:
              type: string
              example: A description of my item
            tags:
              type: array
              items:
                type: string
              example: ["python", "api"]
    responses:
      201:
        description: Item created
      400:
        description: Validation error
    """
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return {"error": "No data provided."}, 400

    name = data.get("name", "").strip()
    if not name:
        return {"error": "Item name is required."}, 400

    item = {
        "name": name,
        "description": data.get("description", "").strip(),
        "tags": data.get("tags", []),
        "owner_id": user_id,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }

    result = mongo.db.items.insert_one(item)

    return {
        "message": "Item created.",
        "item": {
            "id": str(result.inserted_id),
            "name": item["name"],
            "description": item["description"],
            "tags": item["tags"],
            "owner_id": item["owner_id"],
            "created_at": item["created_at"].isoformat(),
        },
    }, 201


@items_bp.route("", methods=["GET"])
def list_items():
    """List all items with pagination.
    ---
    tags:
      - Items
    parameters:
      - in: query
        name: page
        type: integer
        default: 1
      - in: query
        name: limit
        type: integer
        default: 20
      - in: query
        name: search
        type: string
        description: Search items by name
    responses:
      200:
        description: List of items
    """
    page = max(1, request.args.get("page", 1, type=int))
    limit = min(100, max(1, request.args.get("limit", 20, type=int)))
    search = request.args.get("search", "").strip()

    query = {}
    if search:
        query["name"] = {"$regex": search, "$options": "i"}

    skip = (page - 1) * limit
    total = mongo.db.items.count_documents(query)
    items_cursor = mongo.db.items.find(query).sort("created_at", -1).skip(skip).limit(limit)

    items = []
    for item in items_cursor:
        items.append({
            "id": str(item["_id"]),
            "name": item["name"],
            "description": item.get("description", ""),
            "tags": item.get("tags", []),
            "owner_id": item["owner_id"],
            "created_at": item["created_at"].isoformat(),
        })

    return {
        "items": items,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        },
    }, 200


@items_bp.route("/<item_id>", methods=["GET"])
def get_item(item_id):
    """Get a single item by ID.
    ---
    tags:
      - Items
    parameters:
      - in: path
        name: item_id
        type: string
        required: true
    responses:
      200:
        description: Item details
      404:
        description: Item not found
    """
    try:
        item = mongo.db.items.find_one({"_id": ObjectId(item_id)})
    except Exception:
        return {"error": "Invalid item ID."}, 400

    if not item:
        return {"error": "Item not found."}, 404

    return {
        "item": {
            "id": str(item["_id"]),
            "name": item["name"],
            "description": item.get("description", ""),
            "tags": item.get("tags", []),
            "owner_id": item["owner_id"],
            "created_at": item["created_at"].isoformat(),
        }
    }, 200


@items_bp.route("/<item_id>", methods=["PUT"])
@jwt_required()
def update_item(item_id):
    """Update an item (owner only).
    ---
    tags:
      - Items
    security:
      - Bearer: []
    parameters:
      - in: path
        name: item_id
        type: string
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            description:
              type: string
            tags:
              type: array
              items:
                type: string
    responses:
      200:
        description: Item updated
      403:
        description: Not the owner
      404:
        description: Item not found
    """
    user_id = get_jwt_identity()

    try:
        item = mongo.db.items.find_one({"_id": ObjectId(item_id)})
    except Exception:
        return {"error": "Invalid item ID."}, 400

    if not item:
        return {"error": "Item not found."}, 404

    if item["owner_id"] != user_id:
        return {"error": "You don't have permission to edit this item."}, 403

    data = request.get_json()
    if not data:
        return {"error": "No data provided."}, 400

    update_fields = {}
    if "name" in data:
        name = data["name"].strip()
        if not name:
            return {"error": "Item name cannot be empty."}, 400
        update_fields["name"] = name
    if "description" in data:
        update_fields["description"] = data["description"].strip()
    if "tags" in data:
        update_fields["tags"] = data["tags"]

    if not update_fields:
        return {"error": "No valid fields to update."}, 400

    update_fields["updated_at"] = datetime.now(timezone.utc)

    mongo.db.items.update_one(
        {"_id": ObjectId(item_id)},
        {"$set": update_fields},
    )

    updated = mongo.db.items.find_one({"_id": ObjectId(item_id)})

    return {
        "message": "Item updated.",
        "item": {
            "id": str(updated["_id"]),
            "name": updated["name"],
            "description": updated.get("description", ""),
            "tags": updated.get("tags", []),
            "owner_id": updated["owner_id"],
        },
    }, 200


@items_bp.route("/<item_id>", methods=["DELETE"])
@jwt_required()
def delete_item(item_id):
    """Delete an item (owner only).
    ---
    tags:
      - Items
    security:
      - Bearer: []
    parameters:
      - in: path
        name: item_id
        type: string
        required: true
    responses:
      200:
        description: Item deleted
      403:
        description: Not the owner
      404:
        description: Item not found
    """
    user_id = get_jwt_identity()

    try:
        item = mongo.db.items.find_one({"_id": ObjectId(item_id)})
    except Exception:
        return {"error": "Invalid item ID."}, 400

    if not item:
        return {"error": "Item not found."}, 404

    if item["owner_id"] != user_id:
        return {"error": "You don't have permission to delete this item."}, 403

    mongo.db.items.delete_one({"_id": ObjectId(item_id)})

    return {"message": "Item deleted."}, 200

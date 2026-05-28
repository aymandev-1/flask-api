"""Health check endpoint."""

from datetime import datetime, timezone

from flask import Blueprint

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health():
    """Health check.
    ---
    tags:
      - System
    responses:
      200:
        description: API is running
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "1.0.0",
    }, 200

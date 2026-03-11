import os
from functools import wraps

import jwt
from flask import jsonify, request

JWT_SECRET = os.getenv("JWT_SECRET", "euronext-2024")


def create_token(user):
    payload = {
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    if isinstance(token, bytes):
        return token.decode("utf-8")
    return token


def decode_token(token):
    return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])


def auth_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "missing bearer token"}), 401

        token = header.split(" ", 1)[1]
        try:
            request.user = decode_token(token)
        except Exception:
            return jsonify({"error": "invalid token"}), 401

        return fn(*args, **kwargs)

    return wrapper

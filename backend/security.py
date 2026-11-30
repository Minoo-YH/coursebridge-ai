from flask import jsonify
from flask_limiter import Limiter

limiter = Limiter(
    key_func=lambda: "public-demo",
    storage_uri="memory://",
    default_limits=[],
    headers_enabled=True,
)


def rate_limit_exceeded(error):
    return jsonify(
        error="Demo request limit reached. Please try again later."
    ), 429
import redis
from flask import Flask, Response, jsonify

from app.config import Config


def create_app(config=Config):
    app = Flask(__name__)
    app.config.from_object(config)
    redis_client = redis.Redis(
        host=app.config["REDIS_HOST"],
        port=app.config["REDIS_PORT"],
        decode_responses=True,
    )
    app.extensions["redis_client"] = redis_client
    app.extensions["request_count"] = 0

    @app.before_request
    def count_request():
        app.extensions["request_count"] += 1

    @app.route("/")
    def hello():
        try:
            count = app.extensions["redis_client"].incr("visitor_count")
            return f"Hello, DevOps! 🚀 You are visitor number {count}."
        except redis.RedisError:
            return "Hello! (Database connection failed) 🚨", 500

    @app.route("/healthz")
    def healthz():
        return jsonify({"status": "healthy"}), 200

    @app.route("/ready")
    def ready():
        try:
            app.extensions["redis_client"].ping()
            return jsonify({"status": "ready", "database": "connected"}), 200
        except redis.RedisError:
            return jsonify({"status": "not ready", "database": "disconnected"}), 503

    @app.route("/metrics")
    def metrics():
        request_count = app.extensions["request_count"]
        body = (
            "# HELP app_http_requests_total Total HTTP requests handled by this process.\n"
            "# TYPE app_http_requests_total counter\n"
            f"app_http_requests_total {request_count}\n"
        )
        return Response(body, mimetype="text/plain; version=0.0.4; charset=utf-8")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=app.config["PORT"])

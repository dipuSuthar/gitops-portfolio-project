import redis

from app.main import create_app


class FakeRedis:
    def __init__(self):
        self.visitors = 0
        self.available = True

    def incr(self, key):
        if not self.available:
            raise redis.RedisError("Redis unavailable")
        self.visitors += 1
        return self.visitors

    def ping(self):
        if not self.available:
            raise redis.RedisError("Redis unavailable")


class TestConfig:
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    PORT = 5000


def make_client(monkeypatch):
    app = create_app(TestConfig)
    fake_redis = FakeRedis()
    monkeypatch.setitem(app.extensions, "redis_client", fake_redis)
    return app.test_client(), fake_redis


def test_home_counts_visitors(monkeypatch):
    client, _ = make_client(monkeypatch)

    response = client.get("/")

    assert response.status_code == 200
    assert b"visitor number 1" in response.data


def test_readiness_reports_redis_failure(monkeypatch):
    client, fake_redis = make_client(monkeypatch)
    fake_redis.available = False

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json == {"status": "not ready", "database": "disconnected"}


def test_metrics_exposes_request_counter(monkeypatch):
    client, _ = make_client(monkeypatch)

    response = client.get("/metrics")

    assert response.status_code == 200
    assert b"app_http_requests_total 1" in response.data

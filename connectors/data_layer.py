import os
import socket
from urllib.parse import urlparse


def _check_tcp(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def get_data_layer_status() -> dict:
    db_url = os.getenv("DATABASE_URL", "sqlite:///./soc_platform.db")
    redis_url = os.getenv("REDIS_URL", "")

    if db_url.startswith("sqlite"):
        db_status = {
            "engine": "SQLite (Local Prototype)",
            "configured_for_postgres": False,
            "reachable": True,
            "target": db_url,
        }
    else:
        parsed_db = urlparse(db_url)
        host = parsed_db.hostname or "127.0.0.1"
        port = parsed_db.port or 5432
        db_status = {
            "engine": "PostgreSQL 16",
            "configured_for_postgres": True,
            "reachable": _check_tcp(host, port),
            "target": f"{host}:{port}/{parsed_db.path.lstrip('/')}",
        }

    if redis_url:
        parsed_redis = urlparse(redis_url)
        r_host = parsed_redis.hostname or "127.0.0.1"
        r_port = parsed_redis.port or 6379
        redis_status = {
            "engine": "Redis 7",
            "configured": True,
            "reachable": _check_tcp(r_host, r_port),
            "target": f"{r_host}:{r_port}",
        }
    else:
        redis_status = {
            "engine": "Redis 7",
            "configured": False,
            "reachable": False,
            "target": "Not configured (set REDIS_URL)",
        }

    return {
        "database": db_status,
        "redis": redis_status,
    }
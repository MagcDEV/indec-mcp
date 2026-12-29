from dataclasses import replace

import pytest
from starlette.testclient import TestClient

from indec_mcp.hosted import MAX_BODY_BYTES, Settings, build_app
from indec_mcp.mirror import Mirror
from indec_mcp.snapshot import SnapshotUpdater

from .fixture_db import build

H = {"accept": "application/json, text/event-stream", "content-type": "application/json"}
INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}}
CALL = {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "latest_indicators", "arguments": {}}}


def client(db, updater=None, **overrides):
    settings = replace(Settings(db_path=db), **overrides)
    return TestClient(build_app(Mirror(db), settings, updater=updater))


@pytest.fixture
def db(tmp_path):
    return build(tmp_path / "indec.duckdb")


def test_mcp_over_http_initialize_and_call(db):
    with client(db) as c:
        assert c.post("/mcp", headers=H, json=INIT).json()["result"]["serverInfo"]["name"] == "indec"
        res = c.post("/mcp", headers=H, json=CALL).json()["result"]
        assert not res.get("isError")
        assert res["structuredContent"]["inflacion_ipc_nacional"]["periodo"] == "2026-09"


def test_health_reports_readiness(db, tmp_path):
    with client(db) as c:
        h = c.get("/healthz").json()
        assert h["mirror_ready"] is True and h["datasets"] == 6
    with client(tmp_path / "missing.duckdb") as c:
        r = c.get("/healthz")
        assert r.status_code == 200 and r.json()["mirror_ready"] is False


def test_tools_explain_when_first_sync_is_pending(tmp_path):
    with client(tmp_path / "missing.duckdb") as c:
        res = c.post("/mcp", headers=H, json=CALL).json()["result"]
        assert res["isError"] and "inicial en curso" in res["content"][0]["text"]


def test_landing_page_advertises_https_endpoint(db):
    with client(db) as c:
        j = c.get("/", headers={"x-forwarded-proto": "https", "host": "indec.up.railway.app"}).json()
        assert j["mcp_endpoint"] == "https://indec.up.railway.app/mcp"
        assert "no oficial" in j["disclaimer"].lower()


def test_per_ip_burst_is_enforced_and_other_ips_are_unaffected(db):
    # X-Forwarded-For mode (CLIENT_IP_HEADER unset), for proxies that append.
    with client(db, per_ip_burst=3, per_ip_per_minute=3, ip_header=None) as c:
        a = {**H, "x-forwarded-for": "203.0.113.1"}
        codes = [c.post("/mcp", headers=a, json=INIT).status_code for _ in range(4)]
        assert codes == [200, 200, 200, 429]
        r = c.post("/mcp", headers=a, json=INIT)
        assert int(r.headers["retry-after"]) >= 1 and r.json()["error"]["code"] == -32000
        # Forging XFF doesn't help: the rightmost (proxy-appended) entry is the one counted.
        forged = {**H, "x-forwarded-for": "9.9.9.9, 203.0.113.1"}
        assert c.post("/mcp", headers=forged, json=INIT).status_code == 429
        b = {**H, "x-forwarded-for": "203.0.113.2"}
        assert c.post("/mcp", headers=b, json=INIT).status_code == 200


def test_health_and_landing_are_not_rate_limited(db):
    with client(db, per_ip_burst=1, per_ip_per_minute=1) as c:
        assert all(c.get("/healthz").status_code == 200 for _ in range(5))
        assert all(c.get("/health").status_code == 200 for _ in range(5))
        assert c.get("/health").json() == c.get("/healthz").json()


def test_oversized_bodies_are_rejected(db):
    with client(db) as c:
        assert c.post("/mcp", headers=H, content=b"x" * (MAX_BODY_BYTES + 1)).status_code == 413


def test_settings_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("INDEC_DB", str(tmp_path / "x.duckdb"))
    monkeypatch.setenv("PORT", "9999")
    monkeypatch.setenv("RATE_PER_IP_PER_MINUTE", "5")
    monkeypatch.setenv("SYNC_ENABLED", "0")
    monkeypatch.setenv("DUCKDB_MEMORY_LIMIT", "512MB")
    monkeypatch.setenv("MIRROR_SNAPSHOT_URL", "https://storage.googleapis.com/b/indec.duckdb.gz")
    monkeypatch.setenv("MIRROR_REFRESH_SECONDS", "600")
    monkeypatch.setenv("SNAPSHOT_REDIRECT_URL", "https://storage.googleapis.com/b/indec.duckdb.gz")
    s = Settings.from_env()
    assert (s.port, s.per_ip_per_minute, s.sync_enabled) == (9999, 5.0, False)
    assert s.db_path == tmp_path / "x.duckdb"
    assert s.duckdb_memory_limit == "512MB"
    assert s.mirror_snapshot_url == "https://storage.googleapis.com/b/indec.duckdb.gz"
    assert s.mirror_refresh_seconds == 600.0
    assert s.snapshot_redirect_url == "https://storage.googleapis.com/b/indec.duckdb.gz"


def test_settings_from_env_blank_urls_become_none(monkeypatch):
    monkeypatch.setenv("MIRROR_SNAPSHOT_URL", "   ")
    monkeypatch.setenv("SNAPSHOT_REDIRECT_URL", "")
    s = Settings.from_env()
    assert s.mirror_snapshot_url is None
    assert s.snapshot_redirect_url is None


def test_snapshot_redirect_url(db):
    target = "https://storage.googleapis.com/example-bucket/indec.duckdb.gz"
    with client(db, snapshot_redirect_url=target) as c:
        for method in ("GET", "HEAD"):
            r = c.request(method, "/snapshot/indec.duckdb.gz", follow_redirects=False)
            assert r.status_code == 302
            assert r.headers["location"] == target
            assert "max-age=300" in r.headers["cache-control"]


def test_updater_triggers_refresh_when_due(db, monkeypatch):
    triggers = []
    up = SnapshotUpdater(db, "https://example.test/indec.duckdb.gz", check_every_s=60)
    monkeypatch.setattr(up, "due", lambda: True)
    monkeypatch.setattr(up, "trigger_refresh", lambda: triggers.append(1) or True)
    with client(db, updater=up) as c:
        h = c.get("/healthz").json()
        assert h["mirror_source"] == "snapshot"
        assert len(triggers) == 1
        assert c.post("/mcp", headers=H, json=INIT).status_code == 200
        assert len(triggers) == 2


def test_default_keys_rate_limits_on_x_real_ip(db):
    with client(db, per_ip_burst=2, per_ip_per_minute=2) as c:
        h = {**H, "x-real-ip": "203.0.113.50"}
        # Varying X-Forwarded-For (as Railway's internal hops do) must not reset the bucket.
        codes = [c.post("/mcp", headers={**h, "x-forwarded-for": f"100.64.0.{i}"}, json=INIT).status_code
                 for i in range(3)]
        assert codes == [200, 200, 429]
        assert c.post("/mcp", headers={**H, "x-real-ip": "203.0.113.51"}, json=INIT).status_code == 200

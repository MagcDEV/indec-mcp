import gzip
import json

import httpx

from indec_mcp.gcs_sync import (
    METADATA_TOKEN_URL,
    compress_and_validate,
    fetch_metadata_token,
    seed_existing_db,
    upload_to_gcs,
)
from indec_mcp.snapshot import validate

from .fixture_db import build


def test_fetch_metadata_token_from_env(monkeypatch):
    monkeypatch.setenv("GCS_ACCESS_TOKEN", "tok-env-123")
    assert fetch_metadata_token() == "tok-env-123"


def test_fetch_metadata_token_from_metadata_server(monkeypatch):
    monkeypatch.delenv("GCS_ACCESS_TOKEN", raising=False)
    seen = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen["url"] = str(req.url)
        seen["flavor"] = req.headers.get("metadata-flavor")
        return httpx.Response(200, json={"access_token": "tok-meta-456"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        assert fetch_metadata_token(client=c) == "tok-meta-456"
    assert seen == {"url": METADATA_TOKEN_URL, "flavor": "Google"}


def test_upload_to_gcs_uploads_media_and_patches_cache_control(tmp_path):
    gz = tmp_path / "indec.duckdb.gz"
    payload = gzip.compress(b"hello duckdb")
    gz.write_bytes(payload)
    calls = []

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append({
            "method": req.method,
            "url": str(req.url),
            "auth": req.headers.get("authorization"),
            "content_type": req.headers.get("content-type"),
            "body": req.content,
        })
        return httpx.Response(200, json={"name": "dir/indec.duckdb.gz"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        upload_to_gcs(
            gz,
            "my-bucket",
            "dir/indec.duckdb.gz",
            token="secret-tok",
            cache_control="public, max-age=300",
            client=c,
        )

    assert len(calls) == 2
    post, patch = calls
    assert post["method"] == "POST"
    assert post["url"] == (
        "https://storage.googleapis.com/upload/storage/v1/b/my-bucket/o"
        "?uploadType=media&name=dir%2Findec.duckdb.gz"
    )
    assert post["auth"] == "Bearer secret-tok"
    assert post["content_type"] == "application/gzip"
    assert post["body"] == payload

    assert patch["method"] == "PATCH"
    assert patch["url"] == (
        "https://storage.googleapis.com/storage/v1/b/my-bucket/o/dir%2Findec.duckdb.gz"
    )
    assert patch["auth"] == "Bearer secret-tok"
    assert json.loads(patch["body"]) == {"cacheControl": "public, max-age=300"}


def test_seed_existing_db_success_and_404(tmp_path):
    src = build(tmp_path / "src.duckdb")
    gz_bytes = gzip.compress(src.read_bytes())

    ok_client = httpx.Client(transport=httpx.MockTransport(
        lambda req: httpx.Response(200, content=gz_bytes, headers={"etag": '"abc"'})
    ))
    dst = tmp_path / "dst.duckdb"
    assert seed_existing_db(dst, "https://example.test/indec.duckdb.gz", client=ok_client) is True
    assert validate(dst) == 6

    missing_client = httpx.Client(transport=httpx.MockTransport(
        lambda req: httpx.Response(404)
    ))
    dst2 = tmp_path / "dst2.duckdb"
    assert seed_existing_db(dst2, "https://example.test/missing.gz", client=missing_client) is False
    assert not dst2.exists()


def test_compress_and_validate(tmp_path):
    db = build(tmp_path / "indec.duckdb")
    gz = tmp_path / "out" / "indec.duckdb.gz"
    n = compress_and_validate(db, gz)
    assert n == 6
    assert gz.exists()
    assert gzip.decompress(gz.read_bytes()) == db.read_bytes()

"""Cloud Run Job entrypoint: sync INDEC API -> DuckDB -> gzip -> Google Cloud Storage.

Uses `httpx` (already a core dependency) directly against the Compute metadata server and the
GCS JSON API so the package gains no extra dependencies.
"""

from __future__ import annotations

import argparse
import gzip
import logging
import os
import shutil
import sys
import tempfile
import urllib.parse
from pathlib import Path

import httpx

from . import snapshot
from .catalog import load_snapshot
from .client import AuthError, IndecClient
from .snapshot import SnapshotUpdater
from .sync import _load_dotenv, sync

log = logging.getLogger("indec_mcp.gcs_sync")

METADATA_TOKEN_URL = (
    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
)


def fetch_metadata_token(client: httpx.Client | None = None) -> str:
    """Return an OAuth2 access token from GCS_ACCESS_TOKEN or the GCP metadata server."""
    env_token = os.environ.get("GCS_ACCESS_TOKEN")
    if env_token:
        return env_token
    c = client or httpx.Client(timeout=20)
    try:
        resp = c.get(METADATA_TOKEN_URL, headers={"Metadata-Flavor": "Google"})
        resp.raise_for_status()
        return resp.json()["access_token"]
    finally:
        if client is None:
            c.close()


def upload_to_gcs(
    path: Path,
    bucket: str,
    object_name: str,
    *,
    token: str,
    cache_control: str = "public, max-age=300",
    client: httpx.Client | None = None,
) -> None:
    """Upload a gzip file to GCS and set its Cache-Control metadata."""
    encoded = urllib.parse.quote(object_name, safe="")
    upload_url = (
        f"https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o"
        f"?uploadType=media&name={encoded}"
    )
    meta_url = f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{encoded}"
    headers = {"Authorization": f"Bearer {token}"}
    c = client or httpx.Client(timeout=httpx.Timeout(30, read=180, write=180))
    try:
        resp = c.post(
            upload_url,
            headers={**headers, "Content-Type": "application/gzip"},
            content=path.read_bytes(),
        )
        resp.raise_for_status()
        patch = c.patch(meta_url, headers=headers, json={"cacheControl": cache_control})
        patch.raise_for_status()
    finally:
        if client is None:
            c.close()


def seed_existing_db(db_path: Path, seed_url: str, client: httpx.Client | None = None) -> bool:
    """Download the previous snapshot so transiently failing datasets carry over as stale."""
    try:
        result = SnapshotUpdater(db_path, seed_url, client=client).check()
        log.info("seeded previous mirror from %s (%s)", seed_url, result)
        return True
    except Exception as e:  # noqa: BLE001 - first run (404) or transient error starts fresh
        log.warning("could not seed previous mirror from %s: %s", seed_url, e)
        return False


def compress_and_validate(db_path: Path, gz_path: Path) -> int:
    """Validate `db_path` as a non-empty DuckDB mirror, then gzip it to `gz_path`."""
    n = snapshot.validate(db_path)
    gz_path.parent.mkdir(parents=True, exist_ok=True)
    with open(db_path, "rb") as src, gzip.open(gz_path, "wb", compresslevel=6) as dst:
        shutil.copyfileobj(src, dst, 1 << 20)
    return n


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Sync the INDEC API and upload a gzipped DuckDB snapshot to GCS.")
    p.add_argument("--bucket", default=os.environ.get("GCS_BUCKET"), help="GCS bucket name (env: GCS_BUCKET)")
    p.add_argument("--object", dest="object_name", default=os.environ.get("GCS_OBJECT", "indec.duckdb.gz"),
                   help="GCS object name (env: GCS_OBJECT, default: indec.duckdb.gz)")
    p.add_argument("--seed-url", default=os.environ.get("GCS_SEED_URL"),
                   help="URL to seed previous mirror from (default: public GCS URL)")
    p.add_argument("--delay", type=float, default=0.2, help="seconds between INDEC API requests (default 0.2)")
    p.add_argument("--work-dir", type=Path, default=Path(os.environ.get("SYNC_WORK_DIR", "/tmp/indec-sync-job")),
                   help="temporary directory for DuckDB and staging files")
    p.add_argument("--cache-control", default=os.environ.get("GCS_CACHE_CONTROL", "public, max-age=300"),
                   help="Cache-Control header for the uploaded GCS object")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

    if not args.bucket:
        print("GCS_BUCKET (or --bucket) is required.", file=sys.stderr)
        return 2

    _load_dotenv()
    token = os.environ.get("INDEC_TOKEN")
    if not token:
        print("INDEC_TOKEN is not set (env or .env).", file=sys.stderr)
        return 2

    seed_url = args.seed_url or f"https://storage.googleapis.com/{args.bucket}/{args.object_name}"
    args.work_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="run-", dir=args.work_dir) as tmp:
        work = Path(tmp)
        db_path = work / "indec.duckdb"
        gz_path = work / "indec.duckdb.gz"
        stage_dir = work / "stage"
        stage_dir.mkdir(parents=True, exist_ok=True)

        seed_existing_db(db_path, seed_url)

        with IndecClient(token, delay=args.delay) as client:
            spec = None
            try:
                spec = client.spec()
                if spec.get("paths", {}).keys() != load_snapshot().get("paths", {}).keys():
                    log.warning("live spec has different datasets than spec/ snapshot")
            except Exception as e:  # noqa: BLE001
                log.warning("could not fetch live spec (%s); using snapshot", e)
            spec = spec or load_snapshot()
            try:
                report = sync(db_path, client, spec, work_dir=stage_dir)
            except AuthError as e:
                log.error("Auth failed, GCS object left untouched. Token expired or revoked? %s", e)
                return 3

        total = len(report.outcomes)
        failed = sum(1 for o in report.outcomes if o.status not in ("ok", "carried", "stale", "empty"))
        log.info("sync completed: %d datasets, %d failed, %d requests", total, failed, report.requests)
        for o in report.outcomes:
            log.info("%-56s %-8s %9d %6.1fs %s", o.table, o.status, o.rows, o.seconds, o.warning or "")

        if total == 0 or failed > total / 2:
            log.error("too many failures (%d/%d); refusing to upload to GCS", failed, total)
            return 1

        n_datasets = compress_and_validate(db_path, gz_path)
        size = gz_path.stat().st_size
        gcs_token = fetch_metadata_token()
        upload_to_gcs(
            gz_path,
            args.bucket,
            args.object_name,
            token=gcs_token,
            cache_control=args.cache_control,
        )
        log.info(
            "uploaded gs://%s/%s (%d bytes, %d datasets)",
            args.bucket,
            args.object_name,
            size,
            n_datasets,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())

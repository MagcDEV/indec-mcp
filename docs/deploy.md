# Deploying and operating the hosted MCP

Production: **https://indec-mcp-214653042568.us-central1.run.app/mcp** (Streamable HTTP, no auth)

Hosted on **Google Cloud Platform** (`indec-mcp-gcp`, project number `214653042568`, region `us-central1`):

- **Cloud Run Service `indec-mcp`**: stateless HTTP server built from `Dockerfile`, scales `0 → 3`, `1 vCPU / 1 GiB`, request-based CPU throttling, SA `indec-mcp-sa@indec-mcp-gcp.iam.gserviceaccount.com`. Downloads `indec.duckdb.gz` into `/tmp/indec.duckdb` on cold start (~1 s inside `us-central1`) and checks for updates every 30 min on incoming requests.
- **Cloud Run Job `indec-sync`**: runs `gosu indec indec-sync-gcs` (`1 vCPU / 2 GiB`, 30 min timeout, 1 retry, SA `indec-sync-sa@indec-mcp-gcp.iam.gserviceaccount.com`). Seeds the previous snapshot from GCS (so transiently failing datasets carry over as `stale`), runs a full INDEC API sync (~12 min), validates & gzips, and uploads to GCS.
- **Cloud Storage `gs://indec-mcp-data-214653042568`**: public-read bucket holding `indec.duckdb.gz` (~12 MB, `cache-control: public, max-age=300`). Serves both Cloud Run cold starts and local `uvx indec-mcp` installs (`https://storage.googleapis.com/indec-mcp-data-214653042568/indec.duckdb.gz`).
- **Cloud Scheduler `indec-sync-daily`**: triggers the `indec-sync` job daily at `0 22 * * *` UTC (19:00 ART), using OAuth via `indec-scheduler-sa@indec-mcp-gcp.iam.gserviceaccount.com` (`roles/run.invoker` on the job).
- **Secret Manager `indec-token`**: stores `INDEC_TOKEN` (replicated in `us-central1`), mounted only on the `indec-sync` job. Expires ~6 months after generation (current one: `2027-05-06`).
- **Artifact Registry**: `us-central1-docker.pkg.dev/indec-mcp-gcp/indec-mcp/server:latest` (shared by both the service and the job).
- **Endpoints**: `/mcp` (MCP Streamable HTTP), `/health` (status JSON, always 200), `/` (info and limits), `/snapshot/indec.duckdb.gz` (302 redirect to the public GCS URL).

> **Why `/health` instead of `/healthz`?** Google Frontend (GFE) reserves `/healthz` on `*.run.app` and returns a Google 404 HTML page before requests reach the container. The server exposes both `/health` (for Cloud Run) and `/healthz` (for self-hosters on other platforms).

## Configuration

### Cloud Run Service (`indec-mcp`)

| Variable | Value on GCP | Default | Notes |
|---|---|---|---|
| `INDEC_DB` | `/tmp/indec.duckdb` | `/data/indec.duckdb` | Ephemeral RAM-backed tmpfs on Cloud Run |
| `SYNC_ENABLED` | `0` | `1` | Sync runs in the `indec-sync` Cloud Run Job instead |
| `USAGE_ENABLED` | `0` | `1` | SQLite WAL analytics disabled on stateless Cloud Run |
| `CLIENT_IP_HEADER` | `""` | `x-real-ip` | Empty falls back to `X-Forwarded-For` + `TRUSTED_PROXY_HOPS` |
| `TRUSTED_PROXY_HOPS` | `1` | `1` | Rightmost entry appended by Google Frontend |
| `DUCKDB_MEMORY_LIMIT` | `512MB` | `1GB` | Keeps DuckDB well inside the 1 GiB container limit |
| `MIRROR_SNAPSHOT_URL` | `https://storage.googleapis.com/indec-mcp-data-214653042568/indec.duckdb.gz` | — | Downloaded on cold start and refreshed in background |
| `MIRROR_REFRESH_SECONDS` | `1800` | `1800` | Re-checks GCS (`If-None-Match` → 304) every 30 min |
| `SNAPSHOT_REDIRECT_URL` | `https://storage.googleapis.com/indec-mcp-data-214653042568/indec.duckdb.gz` | — | 302 redirect target for `/snapshot/indec.duckdb.gz` |
| `RATE_PER_IP_PER_MINUTE` / `RATE_PER_IP_BURST` / `RATE_PER_IP_PER_DAY` | default | 30 / 20 / 2000 | Per-client limits |
| `RATE_GLOBAL_PER_SECOND` / `RATE_GLOBAL_BURST` | default | 20 / 100 | Total per instance |
| `RATE_PROVIDER_BURST` / `RATE_PROVIDER_PER_MINUTE` / `RATE_PROVIDER_PER_DAY` | default | 200 / 600 / 100000 | Shared bucket per hosted AI provider (Claude.ai, ChatGPT) |
| `MAX_CONNECTIONS` | default | `64` | uvicorn returns 503 beyond this |

### Cloud Run Job (`indec-sync`)

| Variable | Value | Notes |
|---|---|---|
| `INDEC_TOKEN` | Secret `indec-token:latest` | INDEC JWT. Expires ~6 months after generation (current: 2027-05-06). |
| `GCS_BUCKET` | `indec-mcp-data-214653042568` | Target bucket |
| `GCS_OBJECT` | `indec.duckdb.gz` | Target object name |

## Abuse protection

Requests pass through these layers in order:

1. **Google Frontend (Cloud Run edge).** TLS termination, and appends the real client IP to `X-Forwarded-For`.
2. **uvicorn.** At most `MAX_CONNECTIONS` concurrent connections (503 beyond that). Keep-alive is 5 s.
3. **`RateLimitMiddleware`.** Token buckets per client IP for bursts and for the day, plus one global bucket. Over the limit, the response is `429` with `Retry-After` and a JSON-RPC error body. Rate-limit events are logged with a hashed IP. There are no access logs.
4. **Request size.** Bodies over 64 KB get `413`.
5. **`Mirror`.**
   - The database is read-only, with file and network access disabled and the configuration locked.
   - Queries are SELECT only, with a 5 s timeout and at most 500 rows.
   - At most 4 queries run at once. Callers beyond that wait up to 3 s, then get "servidor ocupado" (server busy).

The INDEC API is never called on behalf of users. Only the daily `indec-sync` job calls it (~2,000 requests/day regardless of traffic). No LLM runs on the server, so each request costs CPU time only.

### Client IP on Cloud Run (verified in production, 2026-12-29)

With `CLIENT_IP_HEADER=""` and `TRUSTED_PROXY_HOPS=1`, rate limits key on the rightmost entry of `X-Forwarded-For`.

| Test | Result |
|---|---|
| 25 back-to-back `POST /mcp` requests, each with a *different forged* `X-Forwarded-For` (`198.51.100.1`–`25`) | 21×200 (burst of 20 plus 1 refill), then 4×429. Forged headers do not create new buckets. |
| 429 response | `Retry-After: 2` and JSON-RPC error `-32000` |
| `GET /` while rate limited | 200. Landing and health endpoints aren't limited. |

### Hosted AI clients (Claude.ai, ChatGPT)

These clients call MCP servers from their providers' servers, not from the user's device. `providers.py` recognizes them by **source IP** against published egress ranges (Anthropic static CIDRs + OpenAI `chatgpt-connectors.json`, refreshed daily in memory with a bundled fallback). Client names and User-Agents are ignored for classification because anyone can fake them. Each provider gets one shared bucket (`RATE_PROVIDER_*`).

## Snapshot for local installs

`uvx indec-mcp` (the PyPI package, over stdio) downloads the mirror directly from Cloud Storage:

- **URL:** `https://storage.googleapis.com/indec-mcp-data-214653042568/indec.duckdb.gz` (~12 MB gzipped).
- **Client:** On first start, the local server downloads it to the user data dir (`~/.local/share/indec-mcp/` on Linux, `~/Library/Application Support/indec-mcp/` on macOS, `%LOCALAPPDATA%\indec-mcp\` on Windows) and checks every 6 hours with `If-None-Match` (`304` when unchanged). A download must open as a valid DuckDB database with datasets before replacing the local file.
- **Compatibility redirect:** `GET /snapshot/indec.duckdb.gz` on the Cloud Run service redirects (`302`) to the GCS URL so older clients continue working.
- **Opting out:** Locally, `INDEC_SNAPSHOT_URL=""` turns the download off. Setting `INDEC_DB` also turns it off.

## Result cache

Every tool result is cached in memory per Cloud Run instance, keyed by tool and arguments (SQL with whitespace normalized), for as long as the mirror file stays the same. When `SnapshotUpdater` downloads a new mirror and atomically replaces `/tmp/indec.duckdb`, the cache empties automatically. Capped at 64 MB, entries over 4 MB aren't stored, and errors are never cached. Hits and misses are shown in `/health` under `cache`.

## Routine operations

```bash
# Check status and latest sync timestamp
curl -s https://indec-mcp-214653042568.us-central1.run.app/health

# Read service or sync job logs
gcloud logging read "resource.labels.service_name=indec-mcp" --project=indec-mcp-gcp --limit=50
gcloud logging read "resource.labels.job_name=indec-sync" --project=indec-mcp-gcp --limit=50

# Trigger a manual sync now
gcloud run jobs execute indec-sync --region=us-central1 --project=indec-mcp-gcp --wait

# Rebuild and redeploy image to both service and job
gcloud builds submit . --project=indec-mcp-gcp --region=us-central1 \
  --tag=us-central1-docker.pkg.dev/indec-mcp-gcp/indec-mcp/server:latest
gcloud run deploy indec-mcp --image=us-central1-docker.pkg.dev/indec-mcp-gcp/indec-mcp/server:latest \
  --region=us-central1 --project=indec-mcp-gcp
gcloud run jobs deploy indec-sync --image=us-central1-docker.pkg.dev/indec-mcp-gcp/indec-mcp/server:latest \
  --region=us-central1 --project=indec-mcp-gcp
```

- **Token rotation** (before `2027-05-06`): generate a new JWT at api.indec.gob.ar, then add a new Secret Manager version (the job mounts `indec-token:latest`):
  ```bash
  printf '%s' "$NEW_TOKEN" | gcloud secrets versions add indec-token --data-file=- --project=indec-mcp-gcp
  ```
- **A dataset shows as `stale` in `/health`**: its last sync failed and the previous data was carried over from the GCS seed. Check the `indec-sync` logs; the next daily run retries it.
- **Usage analytics**: disabled on the stateless Cloud Run deployment (`USAGE_ENABLED=0`). Self-hosters with a persistent volume can set `USAGE_ENABLED=1` and `STATS_TOKEN=...` to enable `GET /stats` and `indec-stats`.

# AI Evaluation Hub

AI Evaluation Hub helps teams evaluate model answers, RAG pipelines, and live API endpoints with repeatable datasets, metrics, reports, and provider connections.

For product workflows—creating a workspace, connecting a provider, uploading a dataset, launching a run, and reading reports—see the [User Guide](docs/user-guide/user-guide.md).

## Demo

![AI Evaluation Hub in 47 seconds](docs/assets/promo.gif)

The core loop in 47 seconds: turn your docs into a test set, pick from 50 explained metrics, test a live endpoint, and see exactly where answers fail. The preview above has no sound. Download [`docs/assets/promo.mp4`](https://github.com/eav-solution/ai-evaluation-hub/raw/main/docs/assets/promo.mp4) for the version with music, or watch the full product walkthrough in [`docs/assets/demo.mp4`](https://github.com/eav-solution/ai-evaluation-hub/raw/main/docs/assets/demo.mp4). The video is built from [`docs/promo-video`](docs/promo-video).

## What is inside

- **50 evaluation metrics** across RAG (14), agentic (14), and general text, safety, structured-output, conversational, and multimodal quality (22). Nine of them—Exact Match, Pattern Match, String Presence, JSON Correctness, Tool Call F1, Tool Correctness, Conversation Tool Correctness, Tool Permission, and Agent Loop Detection—are deterministic and need no judge model.
- **Datasets** from CSV, JSON, and JSONL, or generated from your own PDF, DOCX, TXT, Markdown, and HTML documents.
- **Two answer sources**: answers already in the dataset, or a live endpoint the run calls per input.
- **Reports** with per-metric summaries, score distributions, per-row evidence, and HTML, CSV, and JSON exports.
- **Public benchmarks**: a curated catalog of provider-published scores, every entry linked to its first-party source.
- **Private benchmarks**: a catalog of benchmark results produced outside the hub and checked into this repository, shown to every signed-in user beside the published scores. It is not your run history.

## API note

`GET /api/workspaces/{workspace_id}/runs/{run_id}/results` is paginated. It returns `{results, total, limit, offset, score_buckets}` instead of a bare list, takes `limit` (1–500, default 100), `offset`, `failures_only`, and `sort` (a metric key), and leaves out each row's heavy `details`; fetch them from `.../results/{result_id}`. Scripts that need every row in one response should use the `results.json` or `results.csv` export.

## Run locally

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Docker Compose.
- The ports `3000` (or `WEB_PORT`), `5432`, `6379`, `8000`, `9000`, and `9001` available on your machine.

### 1. Create local configuration

Copy the example configuration. The resulting `.env` file is ignored by Git and must not be committed.

```sh
cp .env.example .env
```

Set `JWT_SECRET` in `.env` to a private random value of at least 32 characters. Docker Compose refuses to run until it is set:

```sh
openssl rand -hex 32
```

Set `FERNET_KEY` in `.env` too. It encrypts provider API keys and live-endpoint headers before they are stored, and Docker Compose refuses to run until it is set. Generate one with:

```sh
openssl rand -base64 32 | tr '+/' '-_'
```

Keep the same key afterwards: keys saved with one `FERNET_KEY` cannot be read with another.

PostgreSQL, Redis and MinIO listen on `127.0.0.1` only. To change their passwords, set `POSTGRES_PASSWORD`, `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` in `.env` before the first start.

Other optional settings, with their defaults, are listed in `.env.example`. Two need a note:

- `ALLOW_PRIVATE_ENDPOINTS` (default `false`) refuses OpenAI-compatible base URLs and live endpoints that resolve to private, loopback or LAN addresses. Set it to `true` only on a trusted machine, for example to use a local Ollama or LM Studio server (from the containers, a service on your computer is `http://host.docker.internal:<port>`, not `localhost`).
- `MAX_UPLOAD_BYTES` and `MAX_DATASET_ROWS` (50 MiB and 5,000 rows) are also checked by the web app before upload. To raise them, change `frontend/lib/dataset-staging.ts` and `proxyClientMaxBodySize` in `frontend/next.config.ts` as well, then rebuild the `web` image.

### 2. Start the application

```sh
docker compose up --build -d
```

The first start builds the frontend and backend images, runs database migrations, then starts the web app, API, worker, scheduler, PostgreSQL, Redis, and MinIO.

Open [http://localhost:3000](http://localhost:3000), create an account, and follow the [Quick Start](docs/user-guide/user-guide.md#quick-start).

Useful local addresses:

| Service | Address |
| --- | --- |
| Web app | [http://localhost:3000](http://localhost:3000) |
| API health check | [http://localhost:8000/api/health](http://localhost:8000/api/health) |
| MinIO console | [http://localhost:9001](http://localhost:9001) |

To stop the local stack, run:

```sh
docker compose down
```

Use `docker compose down -v` only when you also want to remove local database and object-storage data.

## Verification

Backend tests need a separate `evalhub_test` database; every test run drops and recreates its tables. With the local stack running, create it once:

```sh
docker compose exec postgres psql -U postgres -c "CREATE DATABASE evalhub_test"
```

Then run the backend tests in a temporary `api` container. The test URL is derived from the container's own `DATABASE_URL`, so a changed `POSTGRES_PASSWORD` carries over:

```sh
docker compose run --rm --no-deps api \
  sh -c 'TEST_DATABASE_URL="${DATABASE_URL%/*}/evalhub_test" python -m pytest'
```

The `web` service runs a production build, so it has no test tools. `docker compose build web` runs the production build; run the frontend tests and type check in a throwaway Node container (the anonymous volumes keep its Linux `node_modules` and `.next` apart from your checkout):

```sh
docker run --rm -v "$PWD/frontend:/app" -v /app/node_modules -v /app/.next -w /app node:24-alpine \
  sh -c "npm ci && npm test && npx tsc --noEmit"
```

With Node.js 24 installed locally, the same checks are `cd frontend && npm ci && npm test && npx tsc --noEmit && npm run build`.

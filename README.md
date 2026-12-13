# AI Evaluation Hub

AI Evaluation Hub helps teams evaluate model answers, RAG pipelines, and live API endpoints with repeatable datasets, metrics, reports, and provider connections.

For product workflows—creating a workspace, connecting a provider, uploading a dataset, launching a run, and reading reports—see the [User Guide](docs/user-guide/user-guide.md).

## Demo

![AI Evaluation Hub demo](docs/assets/demo.gif)

The core loop: upload a dataset, map its columns, pick metrics, launch an evaluation run, and read the scored report. This preview runs at 1.6× speed and without sound — for the full-resolution recording, download [`docs/assets/demo.mp4`](https://github.com/eav-solution/ai-evaluation-hub/raw/main/docs/assets/demo.mp4) or get it from the [latest release](https://github.com/eav-solution/ai-evaluation-hub/releases/latest).

## What is inside

- **50 evaluation metrics** across RAG (14), agentic (14), and general text, safety, structured-output, conversational, and multimodal quality (22). Eight of them—Exact Match, Pattern Match, String Presence, Tool Call F1, Tool Correctness, Conversation Tool Correctness, Tool Permission, and Agent Loop Detection—are deterministic and need no judge model.
- **Datasets** from CSV, JSON, and JSONL, or generated from your own PDF, DOCX, TXT, Markdown, and HTML documents.
- **Two answer sources**: answers already in the dataset, or a live endpoint the run calls per input.
- **Reports** with per-metric summaries, score distributions, per-row evidence, and HTML, CSV, and JSON exports.
- **Public Benchmarks**: a curated catalog of provider-published scores, every entry linked to its first-party source.
- **Private Benchmarks**: a catalog of benchmark results produced outside the hub and checked into this repository, shown to every signed-in user beside the published scores. It is not your run history.

## API note

`GET /api/workspaces/{workspace_id}/runs/{run_id}/results` is paginated. It returns `{results, total, limit, offset, score_buckets}` instead of a bare list, takes `limit` (1–500, default 100), `offset`, `failures_only`, and `sort` (a metric key), and leaves out each row's heavy `details`; fetch them from `.../results/{result_id}`. Scripts that need every row in one response should use the `results.json` or `results.csv` export.

## Run locally

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Docker Compose.
- The ports `3000`, `5432`, `6379`, `8000`, `9000`, and `9001` available on your machine.

### 1. Create local configuration

Copy the example configuration. The resulting `.env` file is ignored by Git and must not be committed.

```sh
cp .env.example .env
```

Set `JWT_SECRET` in `.env` to a private random value of at least 32 characters. Docker Compose refuses to run until it is set:

```sh
openssl rand -hex 32
```

Create a Fernet key. This encrypts provider API keys and live-endpoint headers before they are stored.

```sh
docker compose build api
docker compose run --rm --no-deps api python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Copy the printed value into `.env` as `FERNET_KEY=<printed-value>`.

PostgreSQL, Redis and MinIO listen on `127.0.0.1` only. To change their passwords, set `POSTGRES_PASSWORD`, `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` in `.env` before the first start.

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

To stop the local stack, press `Ctrl+C`, or run:

```sh
docker compose down
```

Use `docker compose down -v` only when you also want to remove local database and object-storage data.

## Verification

Backend tests need a separate `evalhub_test` database. With the local stack running, create it once:

```sh
docker compose exec postgres psql -U postgres -c "CREATE DATABASE evalhub_test"
```

Then run the checks in temporary containers:

```sh
docker compose run --rm --no-deps \
  -e TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/evalhub_test \
  api python -m pytest
docker compose run --rm --no-deps web npm test
docker compose run --rm --no-deps -v /app/.next web npm run build
```

The anonymous `/app/.next` volume keeps the production build output separate from the active development server's cache.

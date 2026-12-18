# Document Portal

A document intelligence web app built while following a course. It is based on
[sunnysavita10/document_portal](https://github.com/sunnysavita10/document_portal). You upload PDFs to analyse a
document, compare two versions, or chat with a set of documents through retrieval-augmented generation.

**Status: course project, work in progress.** See [Limitations](#limitations).

## Features

| Feature | Endpoint | Code |
| --- | --- | --- |
| Document analysis: structured summary and metadata from a PDF | `POST /analyze` | `src/document_analyzer/` |
| Document comparison: page-by-page changes between two PDFs | `POST /compare` | `src/document_compare/` |
| Document chat: build a FAISS index from your PDFs, then ask questions | `POST /chat/index`, `POST /chat/query` | `src/document_chat/`, `src/document_ingestion/` |
| Sign-up and login with hashed passwords and JWT tokens | `POST /auth/signup`, `POST /auth/login`, `GET /auth/me` | `api/main.py` |
| Web UI | `GET /` | `templates/`, `static/` |

The model provider is chosen with `LLM_PROVIDER` and configured in `config/config.yaml`.

## Run it

```bash
pip install -r requirements.txt
pip install -e .
uvicorn api.main:app --port 8080
```

Copy `.env.example` to `.env` and fill it in. It lists every setting the app reads: `JWT_SECRET_KEY`, the
Groq and Google API keys (individually or as the `API_KEYS` JSON object), `LLM_PROVIDER`, `ENV` and the optional
storage paths. Locally, if `JWT_SECRET_KEY` is not set, the server generates a random key at startup, so login
tokens stop working after a restart.

No documents are included. Upload your own PDFs through the UI or the API: `POST /chat/index` builds the FAISS
index under `faiss_index/` (or `FAISS_BASE`), and uploads are stored under `data/` (or `UPLOAD_BASE`). To try
it with a public paper, download one from arXiv, for example
[Llama 2: Open Foundation and Fine-Tuned Chat Models](https://arxiv.org/abs/2307.09288), and upload the PDF.

## Tests

```bash
pytest tests/
```

`tests/test_routes.py` covers sign-up, login, token checks, the production `JWT_SECRET_KEY` requirement and the
authentication and input checks on the document endpoints. It uses a temporary database and makes no LLM calls.

## Deployment configuration

`Dockerfile` serves the API on port 8080 with four Uvicorn workers. Every worker and container must sign tokens
with the same key, so with `ENV=production` the app refuses to start unless `JWT_SECRET_KEY` is set.

| Setting | How it is supplied |
| --- | --- |
| `ENV=production` | Plain environment variable |
| `JWT_SECRET_KEY` | A long random string from AWS Secrets Manager, never in the image or the repository |
| `API_KEYS` (or `GROQ_API_KEY`, `GOOGLE_API_KEY`) | AWS Secrets Manager |

Two deployment definitions exist, and both now pass `JWT_SECRET_KEY` as an ECS secret:

- `.github/workflows/task_definition.json` (used by `.github/workflows/aws.yaml`, region `ap-southeast-2`) reads the
  `JWT_SECRET_KEY` key of the existing `api_keys` secret. Add that key to the secret's JSON before deploying:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(48))"   # generate the value
  ```
  then add `"JWT_SECRET_KEY": "<value>"` to the `api_keys` secret in the AWS console (Secrets Manager → `api_keys`
  → Retrieve secret value → Edit).
- `infrastructure/document-portal-cf.yaml` (region `us-east-1`) sets `ENV=production` and reads a separate
  `JWT_SECRET_KEY` secret, like its other keys. Create it with
  `aws secretsmanager create-secret --name JWT_SECRET_KEY --secret-string "<value>" --region us-east-1`.

The ECS task execution role needs `secretsmanager:GetSecretValue` on these secrets. If the key is missing, the task
fails to start instead of running with an unshared key.

`.github/workflows/ci.yaml` runs `pytest tests/` on every push and pull request; a successful run triggers `aws.yaml`.

Known issues in the deploy workflow, left unchanged so that no deployment starts by accident:

- `aws.yaml` deploys only after CI succeeds on a branch named `main`. This repository's branch is `master`, so pushes
  do not deploy.
- `aws.yaml` sets `CONTAINER_NAME: document-portal-container`, but the container in `task_definition.json` is named
  `my-doc-portal`. The render step fails until the two names match.

## Limitations

- `api/main2.py` is an earlier Flask version of the API (with `api/templates/` and `api/static/`). It is not used by
  the FastAPI app or the Dockerfile.
- `test.py` and `test_auth_flow.py` are manual scripts, not part of the test suite. They expect a PDF at a local path
  and a running server.
- Document analysis, comparison and chat call an LLM, so they need API keys and are not covered by automated tests.

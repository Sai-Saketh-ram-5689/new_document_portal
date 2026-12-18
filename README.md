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
| Document chat: build a FAISS index, then ask questions with conversation history | `POST /chat/index`, chat routes | `src/document_chat/`, `src/document_ingestion/` |
| Sign-up and login with hashed passwords and JWT tokens | `POST /auth/signup`, `POST /auth/login`, `GET /auth/me` | `api/main.py` |
| Web UI | `GET /` | `api/templates/`, `api/static/` |

The model provider is chosen with `LLM_PROVIDER` and configured in `config/config.yaml`.

## Run it

```bash
pip install -r requirements.txt
pip install -e .
uvicorn api.main:app --port 8080
```

Copy `.env.example` to `.env` and fill it in. It lists every setting the app reads:
`JWT_SECRET_KEY` (required in production), the Groq and Google API keys (individually or as the
`API_KEYS` JSON object), `LLM_PROVIDER`, and the optional storage paths. If `JWT_SECRET_KEY` is not
set, the server generates a random key at startup, so login tokens stop working after a restart.

Docker and AWS:

- `Dockerfile` serves the API on port 8080.
- `.github/workflows/ci.yaml` runs the tests on every push and pull request.
- `.github/workflows/aws.yaml` deploys to Amazon ECS after a successful CI run on `main`.
- `infrastructure/document-portal-cf.yaml` is a CloudFormation template for the ECS setup.

## Tests

```bash
pytest tests/
```

## Limitations

- `api/main.py` contains two copies of the application, one after the other. The second copy is the one that runs.
- The repository includes generated and local files: a full Python environment (`env/`), `__pycache__` folders,
  `.egg-info`, a FAISS index and an empty local user database.

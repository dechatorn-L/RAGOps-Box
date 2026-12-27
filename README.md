# RAGOps Box

Answers questions about Thai law from a fixed set of PDFs and cites the page behind each answer. Work in progress: today only the API, its health check and the database run. Reading documents and search come next.

## Start

You need [Docker](https://docs.docker.com/get-started/get-docker/) with Compose.

```
docker compose up --build --wait
```

This builds the API, starts it with PostgreSQL and pgvector, and returns once both are healthy. Then open <http://localhost:8100/health>:

| Database | Status | Body |
|---|---|---|
| Running | 200 | `{"database":"up"}` |
| Stopped | 503 | `{"database":"down"}` |

`docker compose down` stops everything and keeps the data.

## Check a change

Every pull request runs these on GitHub's Arm runners. The tests use a real PostgreSQL.

```
docker compose build test
docker compose run --rm test
docker compose run --rm --no-deps test ruff check .
docker compose run --rm --no-deps test ruff format --check .
```

## Decisions

The reasons behind the main choices are in [docs/adr](docs/adr), and the terms are in [GLOSSARY.md](GLOSSARY.md).

## License

[MIT](LICENSE)

# RAGOps Box

Answers questions about Thai law from a fixed set of PDFs and cites the page behind each answer. Work in progress: today it splits the Labour Protection Act into sections with their page numbers, and the API has a health check. Search comes next.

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

## Print a section of the law

```
docker compose build test
docker compose run --rm --no-deps test python -m app.passages corpus/labour-protection-act.pdf 41
```

This prints section 41 (maternity leave) with the PDF pages it is on. The PDFs and where they came from are listed in [corpus](corpus/README.md).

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

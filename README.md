# RAGOps Box

Answers questions about Thai law from a fixed set of PDFs and cites the page behind each answer. Work in progress: today you can ask about the Labour Protection Act and get the 5 closest sections with their page numbers. Written answers come next.

## Start

You need [Docker](https://docs.docker.com/get-started/get-docker/) with Compose.

```
docker compose up --build --wait
```

This builds the API, starts it with PostgreSQL and pgvector, loads the law into the database, and returns once both are healthy. The first build downloads the embedding model (118 MB) into the image. Later starts download nothing. Then open <http://localhost:8100/health>:

| Database | Status | Body |
|---|---|---|
| Running | 200 | `{"database":"up"}` |
| Stopped | 503 | `{"database":"down"}` |

`docker compose down` stops everything and keeps the data.

## Search the law

Open <http://localhost:8100/docs>, choose `POST /search`, then "Try it out", and send:

```json
{"question": "ลาคลอดได้กี่วัน"}
```

This asks how many days of maternity leave you can take. The first of the 5 results is section 41, on page 11 of the PDF:

```json
{
  "document": "พระราชบัญญัติคุ้มครองแรงงาน พ.ศ. ๒๕๔๑",
  "section": "41",
  "text": "ให้ลูกจ้างซึ่งเป็นหญิงมีครรภ์มีสิทธิลาเพื่อคลอดบุตรครรภ์หนึ่งไม่เกินหนึ่งร้อยยี่สิบวัน ...",
  "first_page": 11,
  "last_page": 11
}
```

The question goes in the body of a `POST`, so it never reaches the log, and it is not stored.

Search compares the question with every section by meaning, using [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) on the CPU. Measured on 2026-12-27 on a laptop (Ryzen 7 5800H, Docker Desktop), with the stack running:

| What | Result | Command |
|---|---|---|
| One search, average of 100 | 25 to 27 ms in 3 runs | `docker compose exec api python -m timeit -n 100 -r 1 -s "from app.search import search" "search('ลาคลอดได้กี่วัน')"` |
| RAM of the API | 577 MiB | `docker stats --no-stream` |
| RAM of PostgreSQL | 72 MiB | same |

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

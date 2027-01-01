# RAGOps Box

Answers questions about Thai law from a fixed set of PDFs and cites the page behind each answer. Work in progress: today it covers the Labour Protection Act. You can search it, or get a written answer with your own Gemini key.

## Start

You need [Docker](https://docs.docker.com/get-started/get-docker/) with Compose.

```
git clone https://github.com/dechatorn-L/RAGOps-Box.git
cd RAGOps-Box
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

## Ask a question

A written answer needs your own Gemini key, which you can create for free in [Google AI Studio](https://aistudio.google.com/apikey). The model is fixed for now: `gemini-3.5-flash-lite`.

Open <http://localhost:8100/docs>, choose "Authorize" and paste the key. Then send the same question to `POST /ask`. The reply has this shape. The answer in it is an example, not a recorded reply:

```json
{
  "answer": "ลาได้ไม่เกิน 120 วันต่อครรภ์",
  "not_found": false,
  "citations": [
    {"document": "พระราชบัญญัติคุ้มครองแรงงาน พ.ศ. ๒๕๔๑", "section": "41", "first_page": 11, "last_page": 11}
  ],
  "passages": ["the 5 closest sections, the same as from /search"],
  "error": null
}
```

- Gemini never sees a page number. It says which of the 5 passages it used, and our search supplies the page. A citation that matches none of them is dropped.
- If no citation is left, or the answer itself contains something like "page 99", `answer` is `null` and you still get the closest sections with their pages.
- If the 5 passages do not answer the question, `answer` is `null` and `not_found` is `true`.
- The key is used for that one request. Neither the key nor the question is stored or logged here, and we tell Google not to store the request. On the free tier, Google may still [use what you send to improve its products](https://aistudio.google.com/docs/terms#data-use-unpaid), so do not type anything private.

When Gemini fails, you still get the 5 closest sections with their pages. `answer` is `null`, and `error` has a `message` that says what to do and one of these codes:

| `error.code` | What happened | What to do |
|---|---|---|
| `key_rejected` | The key is wrong, deleted or blocked | Check the key in Google AI Studio |
| `quota_used_up` | The key sent too many requests, or its daily quota or credit is used up | Wait a minute, or until midnight Pacific time. On a paid key, check the credit |
| `provider_down` | Gemini has a problem, is overloaded or cannot be reached | Try again in a few minutes |
| `too_slow` | Gemini sent nothing for 30 seconds, so we stopped waiting | Try again |
| `no_usable_answer` | Gemini replied with something we cannot use | Try again |

The status is still 200, because the search worked. A 5xx means a problem on our side.

## Print a section of the law

```
docker compose build test
docker compose run --rm --no-deps test python -m app.passages corpus/labour-protection-act.pdf 41
```

This prints section 41 (maternity leave) with the PDF pages it is on. The PDFs and where they came from are listed in [corpus](corpus/README.md).

## Check a change

Every pull request runs these on GitHub's Arm runners. The tests use a real PostgreSQL and a fake Gemini ([tests/fake_llm.py](tests/fake_llm.py)), so they need no key.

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

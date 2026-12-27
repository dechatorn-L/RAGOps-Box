# BM25 runs in Python, not in PostgreSQL

Vectors live in PostgreSQL, but keyword search runs in the app with PyThaiNLP and `bm25s`. PostgreSQL's built-in ranking is not BM25, and the extensions that add it are AGPL or need extra setup on the server. Details are in [the search model note](../research/thai-search-models.md).

## Consequences

- The keyword index lives in the app's memory, and each app process holds its own copy. With a few hundred pages this is cheap.
- Keywords and vectors must always come from the same version of the index. The worker builds a new version in the background, and the app switches both at once when it is ready. This also covers a change of embedding model, which makes every old vector useless.
- The same tokenizer version and dictionary must be used for documents and questions.

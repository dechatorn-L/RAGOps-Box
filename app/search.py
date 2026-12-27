import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import onnxruntime
import psycopg
from psycopg.rows import dict_row
from tokenizers import Tokenizer

from app.passages import read_passages

CORPUS = {"พระราชบัญญัติคุ้มครองแรงงาน พ.ศ. ๒๕๔๑": "corpus/labour-protection-act.pdf"}

MODEL = "models/multilingual-e5-small"
MAX_TOKENS = 512

TOKENIZER = Tokenizer.from_file(f"{MODEL}/tokenizer.json").compile()

options = onnxruntime.SessionOptions()
# One core per text, several texts at once: 4 times faster to load than one text on all cores
options.intra_op_num_threads = 1
# Without this, int8 overflows on x86 chips that have no VNNI and the ranking changes.
# Arm, which CI and production use, is not affected
options.add_session_config_entry("session.x64quantprecision", "1")
SESSION = onnxruntime.InferenceSession(f"{MODEL}/model.onnx", options)


# The model was trained with these two prefixes and needs them
def as_passage(text):
    return f"passage: {text}"


def as_query(text):
    return f"query: {text}"


def fits(text):
    return len(TOKENIZER.encode(as_passage(text)).ids) <= MAX_TOKENS


def embed(text):
    ids = np.array([TOKENIZER.encode(text).ids])
    if ids.size > MAX_TOKENS:
        raise ValueError(f"The text has {ids.size} tokens, the limit is {MAX_TOKENS}")
    [[tokens]] = SESSION.run(
        None,
        {
            "input_ids": ids,
            "attention_mask": np.ones_like(ids),
            "token_type_ids": np.zeros_like(ids),
        },
    )
    return tokens.mean(axis=0).tolist()


def load_corpus():
    """Replace everything in the database with the Passages of the PDFs in the repo."""
    # shortcut: every start embeds the whole Corpus again, 5 s for one law. The index
    # version planned for phase 4 replaces this
    rows = [
        (document, part.section, part.text, part.first_page, part.last_page)
        for document, pdf in CORPUS.items()
        for section in read_passages(pdf)
        if not section.repealed
        for part in section.split(fits)
    ]
    with ThreadPoolExecutor(4) as pool:
        vectors = list(pool.map(embed, [as_passage(text) for _, _, text, _, _ in rows]))
    # One transaction: a search sees all of the old rows or all of the new ones
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute("CREATE EXTENSION IF NOT EXISTS vector")
        db.execute("DROP TABLE IF EXISTS passages")
        db.execute(
            """CREATE TABLE passages (
                document text NOT NULL,
                section text NOT NULL,
                text text NOT NULL,
                first_page int NOT NULL,
                last_page int NOT NULL,
                embedding vector(384) NOT NULL
            )"""
        )
        db.cursor().executemany(
            "INSERT INTO passages VALUES (%s, %s, %s, %s, %s, %s)",
            [(*row, vector) for row, vector in zip(rows, vectors, strict=True)],
        )


def search(question):
    """Return the 5 Passages closest to the question, closest first."""
    vector = embed(as_query(question))
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as db:
        # No index on purpose: comparing every row is exact, and there are only hundreds
        return db.execute(
            """SELECT document, section, text, first_page, last_page
            FROM passages ORDER BY embedding <=> %s::vector LIMIT 5""",
            [vector],
        ).fetchall()

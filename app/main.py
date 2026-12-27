import logging
import os
from contextlib import asynccontextmanager
from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, StringConstraints

from app import search

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app):
    search.load_corpus()
    yield


app = FastAPI(title="RAGOps Box", lifespan=lifespan)


@app.get("/health")
def health(response: Response):
    try:
        psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=2).close()
    except psycopg.OperationalError as error:
        # The cause goes to the log only: it names hosts, and this endpoint is public
        logger.warning("Database is down: %s", error)
        response.status_code = 503
        return {"database": "down"}
    return {"database": "up"}


class Question(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


# POST, because the server and every proxy in front of it log the address of a GET
@app.post("/search")
def search_passages(body: Question):
    try:
        return {"passages": search.search(body.question)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

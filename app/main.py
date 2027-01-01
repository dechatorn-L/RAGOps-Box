import logging
import os
from contextlib import asynccontextmanager
from typing import Annotated

import httpx2
import psycopg
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, StringConstraints

from app import search
from app.answer import answer

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app):
    search.load_corpus()
    yield


app = FastAPI(title="RAGOps Box", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
def refuse(request, error):
    # The default reply repeats the input. When that cannot be encoded, the question ends
    # up in the log
    problems = [{"loc": e["loc"], "msg": e["msg"]} for e in error.errors()]
    return JSONResponse({"detail": problems}, 422)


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
    # The model has its own limit in tokens, but counting them takes time on a huge text
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


# POST, because the server and every proxy in front of it log the address of a GET
@app.post("/search")
def search_passages(body: Question):
    try:
        return {"passages": search.search(body.question)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


# Only in this header, because Caddy hides it in its access log (ADR 0003)
VisitorKey = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


@app.post("/ask")
def ask(body: Question, key: VisitorKey):
    passages = search_passages(body)["passages"]
    try:
        return answer(body.question, passages, key.credentials)
    except (httpx2.HTTPError, ValueError) as error:
        # Only the status or the kind of error: the message can repeat the answer or the key
        has_status = isinstance(error, httpx2.HTTPStatusError)
        cause = error.response.status_code if has_status else type(error).__name__
        logger.warning("Gemini failed: %s", cause)
        raise HTTPException(502, "Gemini did not return a usable answer") from error

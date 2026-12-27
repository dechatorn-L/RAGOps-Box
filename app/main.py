import logging
import os

import psycopg
from fastapi import FastAPI, Response

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="RAGOps Box")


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

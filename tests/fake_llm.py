"""A fake Gemini, for the tests and the load test.

Start it with `uvicorn tests.fake_llm:app --port 8002` and set GEMINI_URL to its address.
The Visitor Key picks how it misbehaves. Any other key gets a good answer.
"""

import json
import re
import time
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI()

# The statuses and codes in docs/research/gemini-api.md
ERRORS = {
    "is-an-expired-key": (401, "authentication"),
    "is-a-blocked-key": (403, "permission_denied"),
    "has-no-credit-left": (402, "payment_required"),
    "has-no-quota-left": (429, "quota_exceeded"),
    "finds-gemini-broken": (500, "api_error"),
    "finds-gemini-overloaded": (503, "service_unavailable"),
    "sends-a-bad-request": (400, "invalid_request"),
}

# Changes to the good answer. Search finds 5 passages, so 0 and 6 are not among them
MISBEHAVIOUR = {
    "also-cites-a-wrong-page": lambda good: {"citations": [0, *good["citations"], 6]},
    "cites-only-wrong-pages": lambda good: {"citations": [0, 6]},
    "answers-from-its-own-knowledge": lambda good: {
        "answer": "ต้มน้ำให้เดือด",
        "citations": [1],
    },
    "breaks-the-schema": lambda good: {"citations": "marker-7f3a"},
    "writes-nothing": lambda good: {"answer": " "},
    "writes-a-page-number": lambda good: {"answer": "ลาได้ 120 วัน (หน้า 99)"},
    "writes-a-thai-page-number": lambda good: {"answer": "ดูที่หน้า ๙๙"},
    "writes-an-ordinal-page-number": lambda good: {"answer": "อยู่ในหน้าที่ 99"},
    "writes-an-english-page-number": lambda good: {"answer": "120 days, see Page 99"},
    "writes-an-abbreviated-page-number": lambda good: {"answer": "120 days (p. 99)"},
    "writes-a-page-number-after-a-colon": lambda good: {"answer": "120 วัน (หน้า: 99)"},
    "writes-pg": lambda good: {"answer": "120 days (pg. 99)"},
    "writes-a-page-number-after-years": lambda good: {"answer": "ทำงาน 3 ปีหน้า 99"},
    "writes-days-in-advance": lambda good: {"answer": "ต้องแจ้งล่วงหน้า 30 วัน"},
    "writes-a-number-of-supervisors": lambda good: {"answer": "มีหัวหน้า 3 คน"},
    "writes-a-number-of-duties": lambda good: {"answer": "นายจ้างมีหน้าที่ 3 ข้อ"},
    "writes-a-number-of-officials": lambda good: {"answer": "ต้องมีเจ้าหน้าที่ 2 คน"},
    "writes-days-next-year": lambda good: {"answer": "ใช้ในปีหน้า 6 วัน"},
    "writes-days-next-month": lambda good: {"answer": "ลาเดือนหน้า 2 วัน"},
    "writes-days-next-week": lambda good: {"answer": "ลาสัปดาห์หน้า 1 วัน"},
    "writes-steps-of-progress": lambda good: {"answer": "ก้าวหน้า 2 ขั้น"},
    "writes-hours-of-duty": lambda good: {"answer": "ปฏิบัติหน้าที่ 8 ชั่วโมง"},
}


def answer(prompt):
    """Answer like a good model, one that only knows about maternity leave.

    Like the real one, it copies the Thai of the passages unless the last line forbids it.
    """
    english = "not Thai" in prompt.splitlines()[-1]
    for number, passage in re.findall(
        r"^\[(\d+)\] (.*?)(?=^\[|\Z)", prompt, re.MULTILINE | re.DOTALL
    ):
        if "หนึ่งร้อยยี่สิบวัน" in passage:
            return {
                "not_found": False,
                "answer": "You can take 120 days" if english else "ลาได้ 120 วัน",
                "citations": [int(number)],
            }
    return {"not_found": True, "answer": "", "citations": []}


@app.post("/v1/interactions")
def interactions(body: dict, x_goog_api_key: Annotated[str, Header()]):
    if body.get("store", True):
        # Gemini would accept this and keep the question for up to 55 days
        raise HTTPException(400, "Send store: false")
    if x_goog_api_key == "waits-too-long":
        time.sleep(5)
    # A real message may repeat the key, so these always do
    message = f"Request with {x_goog_api_key} failed"
    if x_goog_api_key == "is-a-wrong-key":
        # Not the documented 401, but what Gemini really sent
        details = [{"reason": "API_KEY_INVALID"}]
        error = {"code": 400, "message": message, "details": details}
        return JSONResponse([{"error": error}], 400)
    if x_goog_api_key in ERRORS:
        status, code = ERRORS[x_goog_api_key]
        return JSONResponse({"error": {"code": code, "message": message}}, status)
    if x_goog_api_key == "sends-no-steps":
        return {"status": "completed", "steps": None}
    good = answer(body["input"])
    change = MISBEHAVIOUR.get(x_goog_api_key, lambda good: {})
    reply = json.dumps(good | change(good))
    return {
        "status": "completed",
        "steps": [
            {"type": "thought", "signature": "fake"},
            {"type": "model_output", "content": [{"type": "text", "text": reply}]},
        ],
    }

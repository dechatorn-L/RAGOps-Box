import json
import subprocess
from urllib.request import Request, urlopen

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    # Starting the app loads the law into the database
    with TestClient(app) as client:
        yield client


def ask(client, question):
    response = client.post("/search", json={"question": question})
    assert response.status_code == 200
    return response.json()["passages"]


def test_asking_about_maternity_leave_finds_section_41_on_page_11(client):
    passages = ask(client, "ลาคลอดได้กี่วัน")

    assert len(passages) == 5
    section_41 = next(p for p in passages if p["section"] == "41")
    assert "หนึ่งร้อยยี่สิบวัน" in section_41.pop("text")
    assert section_41 == {
        "document": "พระราชบัญญัติคุ้มครองแรงงาน พ.ศ. ๒๕๔๑",
        "section": "41",
        "first_page": 11,
        "last_page": 11,
    }


def test_repealed_sections_are_never_found(client):
    # Word for word what the 10 repealed sections say, so they would fill the top 5
    passages = ask(client, "(ยกเลิก)")

    assert "(ยกเลิก)" not in [p["text"] for p in passages]


def test_a_section_too_long_for_the_model_is_found_by_its_last_part(client):
    # Section 5 has 893 tokens on pages 2 to 3. This definition is near its end
    passages = ask(client, "เงินสมทบ หมายความว่าอะไร")

    part = next(p for p in passages if "“เงินสมทบ” หมายความว่า" in p["text"])
    assert (part["section"], part["first_page"], part["last_page"]) == ("5", 3, 3)


def test_loading_the_law_again_creates_no_duplicates(client):
    before = ask(client, "ลาคลอดได้กี่วัน")

    with TestClient(app) as restarted:
        assert ask(restarted, "ลาคลอดได้กี่วัน") == before


@pytest.mark.parametrize("question", ["", "  ", "ลาคลอดได้กี่วัน " * 100])
def test_a_question_that_is_empty_or_too_long_is_refused(client, question):
    response = client.post("/search", json={"question": question})

    assert response.status_code == 422


def test_the_question_never_reaches_the_log():
    server = subprocess.Popen(
        ["uvicorn", "app.main:app", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        for line in server.stdout:
            if "Application startup complete" in line:
                break
        body = json.dumps({"question": "marker-7f3a ลาคลอดได้กี่วัน"}).encode()
        headers = {"Content-Type": "application/json"}
        urlopen(Request("http://localhost:8001/search", body, headers)).close()
    finally:
        server.terminate()
    log = server.communicate()[0]

    assert "/search" in log
    assert "marker-7f3a" not in log

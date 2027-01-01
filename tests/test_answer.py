import json
import os
from urllib.request import Request, urlopen

import psycopg
import pytest

from tests.conftest import serve


def ask(client, question, key="any-key"):
    headers = {"Authorization": f"Bearer {key}".encode("latin-1")}
    response = client.post("/ask", json={"question": question}, headers=headers)
    assert response.status_code == 200
    return response.json()


def test_an_answer_cites_the_page_of_the_passage_it_came_from(client):
    reply = ask(client, "ลาคลอดได้กี่วัน")

    assert reply["answer"] == "ลาได้ 120 วัน"
    assert reply["citations"] == [
        {
            "document": "พระราชบัญญัติคุ้มครองแรงงาน พ.ศ. ๒๕๔๑",
            "section": "41",
            "first_page": 11,
            "last_page": 11,
        }
    ]
    assert len(reply["passages"]) == 5


@pytest.mark.parametrize(
    ("question", "answer"),
    [
        ("How many days of maternity leave can I take?", "You can take 120 days"),
        ("maternity leave ลาคลอดได้กี่วัน", "ลาได้ 120 วัน"),
    ],
)
def test_the_answer_is_in_the_language_of_the_question(client, question, answer):
    assert ask(client, question)["answer"] == answer


def test_a_cited_page_that_search_did_not_find_is_not_shown(client):
    good = ask(client, "ลาคลอดได้กี่วัน")
    reply = ask(client, "ลาคลอดได้กี่วัน", key="also-cites-a-wrong-page")

    assert reply == good


def test_without_a_valid_citation_the_closest_pages_replace_the_answer(client):
    reply = ask(client, "ลาคลอดได้กี่วัน", key="cites-only-wrong-pages")

    assert reply["answer"] is None
    assert reply["citations"] == []
    assert 11 in [passage["first_page"] for passage in reply["passages"]]


@pytest.mark.parametrize("key", ["any-key", "answers-from-its-own-knowledge"])
def test_a_question_the_law_does_not_cover_is_not_found(client, key):
    reply = ask(client, "ต้มยำกุ้งทำยังไง", key)

    assert reply["not_found"] is True
    assert reply["answer"] is None
    assert reply["citations"] == []
    assert len(reply["passages"]) == 5


def test_a_wrong_citation_is_not_reported_as_not_found(client):
    # The law may well cover the question. It is the model that failed
    assert (
        ask(client, "ลาคลอดได้กี่วัน", key="cites-only-wrong-pages")["not_found"] is False
    )


@pytest.mark.parametrize(
    "key",
    [
        "writes-nothing",
        "writes-a-page-number",
        "writes-a-thai-page-number",
        "writes-an-ordinal-page-number",
        "writes-an-english-page-number",
        "writes-an-abbreviated-page-number",
        "writes-a-page-number-after-a-colon",
        "writes-pg",
        "writes-a-page-number-after-years",
    ],
)
def test_an_answer_that_names_a_page_itself_or_is_empty_is_not_shown(client, key):
    reply = ask(client, "ลาคลอดได้กี่วัน", key)

    assert reply["answer"] is None
    assert reply["citations"] == []


@pytest.mark.parametrize(
    ("key", "answer"),
    [
        ("writes-days-in-advance", "ต้องแจ้งล่วงหน้า 30 วัน"),
        ("writes-a-number-of-supervisors", "มีหัวหน้า 3 คน"),
        ("writes-a-number-of-duties", "นายจ้างมีหน้าที่ 3 ข้อ"),
        ("writes-a-number-of-officials", "ต้องมีเจ้าหน้าที่ 2 คน"),
        ("writes-days-next-year", "ใช้ในปีหน้า 6 วัน"),
        ("writes-days-next-month", "ลาเดือนหน้า 2 วัน"),
        ("writes-days-next-week", "ลาสัปดาห์หน้า 1 วัน"),
        ("writes-steps-of-progress", "ก้าวหน้า 2 ขั้น"),
        ("writes-hours-of-duty", "ปฏิบัติหน้าที่ 8 ชั่วโมง"),
    ],
)
def test_words_that_only_contain_the_thai_word_for_page_are_fine(client, key, answer):
    assert ask(client, "ลาคลอดได้กี่วัน", key)["answer"] == answer


@pytest.mark.parametrize(
    "wrong_place",
    [
        {},
        {"params": {"key": "any-key"}},
        {"headers": {"x-goog-api-key": "any-key"}},
        {"headers": {"Authorization": "any-key"}},
        {"headers": {"Cookie": "Authorization=Bearer any-key"}},
        {"json": {"question": "ลาคลอดได้กี่วัน", "key": "any-key"}},
    ],
)
def test_the_key_is_accepted_only_in_the_authorization_header(client, wrong_place):
    response = client.post(
        "/ask", **{"json": {"question": "ลาคลอดได้กี่วัน"}, **wrong_place}
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("key", "code", "advice"),
    [
        ("is-a-wrong-key", "key_rejected", "Check the key"),
        ("is-an-expired-key", "key_rejected", "Check the key"),
        ("is-a-blocked-key", "key_rejected", "Check the key"),
        ("not-ascii-é", "key_rejected", "Check the key"),
        ("has-no-quota-left", "quota_used_up", "quota of this key is used up"),
        ("has-no-credit-left", "quota_used_up", "quota of this key is used up"),
        ("finds-gemini-broken", "provider_down", "Gemini has a problem"),
        ("finds-gemini-overloaded", "provider_down", "Gemini has a problem"),
        ("waits-too-long", "too_slow", "Try again"),
        ("breaks-the-schema", "no_usable_answer", "Try again"),
        ("sends-no-steps", "no_usable_answer", "Try again"),
        # Our own mistake, so it must not send the Visitor off to check the key
        ("sends-a-bad-request", "no_usable_answer", "Try again"),
    ],
)
def test_when_the_llm_fails_the_search_results_stay_and_the_cause_is_named(
    client, key, code, advice
):
    found = client.post("/search", json={"question": "ลาคลอดได้กี่วัน"}).json()
    reply = ask(client, "ลาคลอดได้กี่วัน", key)

    assert reply["passages"] == found["passages"]
    assert len(reply["passages"]) == 5
    assert reply["answer"] is None
    assert reply["citations"] == []
    # The law may well cover the question
    assert reply["not_found"] is False
    assert reply["error"]["code"] == code
    assert advice in reply["error"]["message"]


def test_an_unreachable_llm_is_a_problem_of_the_provider(client, monkeypatch):
    # Nothing listens on port 1, so the connection is really refused
    monkeypatch.setenv("GEMINI_URL", "http://localhost:1")
    reply = ask(client, "ลาคลอดได้กี่วัน")

    assert reply["error"]["code"] == "provider_down"
    assert len(reply["passages"]) == 5


def test_an_answer_comes_without_an_error(client):
    assert ask(client, "ลาคลอดได้กี่วัน")["error"] is None


def test_the_key_and_the_question_reach_neither_the_log_nor_the_database(
    own_database, fake_llm
):
    failing = [
        "is-a-wrong-key",
        "has-no-quota-left",
        "finds-gemini-overloaded",
        "waits-too-long",
        "breaks-the-schema",
        "marker-7f3a-é",
    ]
    with serve("app.main:app", 8001) as server:

        def send(key):
            body = json.dumps({"question": "marker-7f3a ลาคลอดได้กี่วัน"}).encode()
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            }
            with urlopen(
                Request("http://localhost:8001/ask", body, headers)
            ) as response:
                return response.read().decode()

        assert "120 วัน" in send("marker-7f3a")
        # Errors like to repeat what caused them
        for key in failing:
            reply = send(key)
            assert '"error":{"code":' in reply
            assert key not in reply
            assert "marker-7f3a" not in reply
    log = server.communicate()[0]

    assert log.count("POST /ask") == 1 + len(failing)
    assert log.count("Gemini failed: ") == len(failing)
    assert "Gemini failed: ValidationError" in log
    assert "marker-7f3a" not in log
    assert not [key for key in failing if key in log]
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        tables = db.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"
        )
        rows = [
            str(row)
            for (t,) in tables.fetchall()
            for row in db.execute(f"SELECT * FROM {t}")
        ]
    assert len(rows) > 100
    assert "marker-7f3a" not in "".join(rows)

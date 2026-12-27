import pytest

from app.passages import read_passages

LABOUR_ACT = "corpus/labour-protection-act.pdf"


@pytest.fixture(scope="module")
def act():
    return {passage.section: passage for passage in read_passages(LABOUR_ACT)}


def test_maternity_leave_is_section_41_on_page_11(act):
    assert act["41"].first_page == 11
    assert "หนึ่งร้อยยี่สิบวัน" in act["41"].text


def test_every_section_of_the_act_comes_out_once():
    sections = [passage.section for passage in read_passages(LABOUR_ACT)]

    # Sections 1 to 166, plus the 21 that amending acts added between them
    assert [s for s in sections if "/" not in s] == [str(n) for n in range(1, 167)]
    assert [s for s in sections if "/" in s] == [
        "4/1",
        "11/1",
        "14/1",
        "17/1",
        "23/1",
        "39/1",
        "41/1",
        "57/1",
        "59/1",
        "59/2",
        "84/1",
        "115/1",
        "118/1",
        "120/1",
        "120/2",
        "124/1",
        "125/1",
        "144/1",
        "148/1",
        "148/2",
        "155/1",
    ]


def test_a_section_that_crosses_pages_reports_the_first_and_last_page(act):
    assert (act["5"].first_page, act["5"].last_page) == (2, 3)


def test_a_chapter_heading_is_not_part_of_the_section_before_it(act):
    # Section 125/1 ends on page 31. The heading of chapter 13 follows it and runs onto page 32
    assert (act["125/1"].first_page, act["125/1"].last_page) == (31, 31)
    assert "บทเฉพาะกาล" not in act["159"].text
    assert act["43"].text == "ห้ามมิให้นายจ้างเลิกจ้างลูกจ้างซึ่งเป็นหญิงเพราะเหตุมีครรภ์"


def test_wrapped_lines_are_joined_into_paragraphs_without_footnote_marks(act):
    first_paragraph = act["41"].text.split("\n")[0]
    assert first_paragraph == (
        "ให้ลูกจ้างซึ่งเป็นหญิงมีครรภ์มีสิทธิลาเพื่อคลอดบุตรครรภ์หนึ่งไม่เกินหนึ่งร้อยยี่สิบวัน "
        "หรือตามจำนวนวันที่กำหนดในพระราชกฤษฎีกา"
    )


def test_a_line_that_starts_with_a_reference_stays_in_its_section(act):
    # On page 32 this reference to section 136 wraps to the start of a line
    paragraphs = act["127"].text.split("\n")
    assert "(๒) เงินที่ตกเป็นของกองทุนสงเคราะห์ลูกจ้างตามมาตรา ๑๓๓ และมาตรา ๑๓๖" in paragraphs


def test_a_list_of_references_keeps_its_spaces_when_it_wraps(act):
    assert act["94"].text == (
        "ให้นำมาตรา ๗๘ วรรคสอง มาตรา ๘๐ มาตรา ๘๑ มาตรา ๘๒ วรรคหนึ่ง มาตรา ๘๓ มาตรา ๘๔ มาตรา ๘๕ "
        "และมาตรา ๘๖ มาใช้บังคับกับคณะกรรมการสวัสดิการแรงงานโดยอนุโลม"
    )


def test_nothing_printed_around_the_page_gets_into_the_text(act):
    everything = "\n".join(passage.text for passage in act.values())
    for printed in ("11/12/68", "about:blank", "/52", "สำนักงานคณะกรรมการกฤษฎีกา"):
        assert printed not in everything
    # Pages 1 to 2. Page 1 also shows slivers of the first line of page 2 at the bottom
    assert "และหน่วยงานดังกล่าวเป็นผู้ควบคุม กำกับ ดูแลการทำงาน" in act["4/1"].text


def test_the_last_section_stops_before_the_signature_and_the_amending_acts(act):
    assert act["166"].last_page == 41
    assert act["166"].text.endswith("ที่ออกตามพระราชบัญญัตินี้ใช้บังคับ")


def test_repealed_sections_are_known(act):
    repealed = [passage.section for passage in act.values() if passage.repealed]
    assert repealed == [
        "100",
        "101",
        "102",
        "103",
        "104",
        "105",
        "106",
        "107",
        "154",
        "155",
    ]


def test_a_long_section_is_split_between_paragraphs_and_each_part_knows_its_pages(act):
    parts = act["5"].split(lambda text: len(text) <= 1500)

    assert "\n".join(part.text for part in parts) == act["5"].text
    assert all(len(part.text) <= 1500 for part in parts)
    assert {part.section for part in parts} == {"5"}
    # The definitions run from "นายจ้าง" on page 2 to "รัฐมนตรี" at the bottom of page 3
    assert (parts[0].first_page, parts[0].last_page) == (2, 2)
    assert (parts[-1].first_page, parts[-1].last_page) == (3, 3)


def test_a_section_that_fits_stays_whole(act):
    assert act["41"].split(lambda text: True) == [act["41"]]


def write_pdf(path, *pages):
    """Write a PDF with one line of text per page. None makes a page without text, like a scan."""
    kids = " ".join(f"{3 + 2 * n} 0 R" for n in range(len(pages)))
    objects = [
        "<</Type /Catalog /Pages 2 0 R>>",
        f"<</Type /Pages /Kids [{kids}] /Count {len(pages)}>>",
    ]
    font = "<</Font <</F <</Type /Font /Subtype /Type1 /BaseFont /Helvetica>>>>>>"
    for n, text in enumerate(pages):
        content = f"BT /F 12 Tf 100 400 Td ({text}) Tj ET" if text else ""
        links = f"/Parent 2 0 R /Resources {font} /Contents {4 + 2 * n} 0 R"
        objects += [
            f"<</Type /Page /MediaBox [0 0 595 842] {links}>>",
            f"<</Length {len(content)}>> stream\n{content}\nendstream",
        ]
    body = "\n".join(f"{n} 0 obj {o} endobj" for n, o in enumerate(objects, start=1))
    path.write_text(f"%PDF-1.4\n{body}\ntrailer <</Root 1 0 R>>\n")
    return path


def test_a_pdf_without_text_is_refused_with_a_reason(tmp_path):
    scan = write_pdf(tmp_path / "scan.pdf", None)

    with pytest.raises(ValueError, match=r"scan.pdf has no text on page 1\."):
        read_passages(scan)


def test_a_scanned_page_among_normal_ones_is_refused_too(tmp_path):
    mixed = write_pdf(tmp_path / "mixed.pdf", "text", None, "text")

    with pytest.raises(ValueError, match=r"mixed.pdf has no text on page 2\."):
        read_passages(mixed)


def test_a_pdf_without_any_section_is_refused(tmp_path):
    letter = write_pdf(tmp_path / "letter.pdf", "Dear reader")

    with pytest.raises(ValueError, match="letter.pdf has no section"):
        read_passages(letter)

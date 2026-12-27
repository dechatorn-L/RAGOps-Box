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


def test_a_pdf_without_text_is_refused_with_a_reason(tmp_path):
    scan = tmp_path / "scan.pdf"
    # One empty page. A scan looks the same to us: a page with a picture and no text
    scan.write_bytes(
        b"%PDF-1.4\n"
        b"1 0 obj <</Type /Catalog /Pages 2 0 R>> endobj\n"
        b"2 0 obj <</Type /Pages /Kids [3 0 R] /Count 1>> endobj\n"
        b"3 0 obj <</Type /Page /Parent 2 0 R /MediaBox [0 0 595 842]>> endobj\n"
        b"trailer <</Root 1 0 R>>\n"
    )

    with pytest.raises(ValueError, match="scan.pdf has no text"):
        read_passages(scan)

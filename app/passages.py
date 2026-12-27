import argparse
import re
import subprocess
import sys
from dataclasses import dataclass

# Only the text area of the page, in points: outside it are the print date, the page number
# and slivers of the next page's first line.
# shortcut: measured on the Labour Protection Act, check it again for each new Document
TEXT_AREA = ["-x", "0", "-y", "60", "-W", "595", "-H", "710"]

# A new paragraph is indented. A line at the margin continues the one above, so มาตรา there
# only refers to another section
SECTION = re.compile(r"\s+มาตรา (\d+(?:/\d+)?)\s*(.*)")

# A chapter heading and its title sit between two sections and belong to neither
CHAPTER = re.compile(r"\s+(หมวด \d+|บทเฉพาะกาล)$")

# Signed below the last section. After it come the amending acts, which reuse section numbers
END_OF_ACT = "ผู้รับสนองพระบรมราชโองการ"

FOOTNOTE_MARK = re.compile(r"\[\d+\]")

# Thai has no spaces between words. Digits, ฯ and ๆ are left out because a space follows them
THAI_LETTER = re.compile("[ก-ฮะ-ฺเ-ๅ็-๎]")


@dataclass
class Paragraph:
    text: str
    first_page: int
    last_page: int


@dataclass
class Passage:
    section: str
    paragraphs: list[Paragraph]

    @property
    def text(self):
        return "\n".join(paragraph.text for paragraph in self.paragraphs)

    @property
    def first_page(self):
        return self.paragraphs[0].first_page

    @property
    def last_page(self):
        return self.paragraphs[-1].last_page

    @property
    def repealed(self):
        return self.text == "(ยกเลิก)"

    def split(self, fits):
        """Cut between paragraphs into parts whose text fits. One paragraph is never cut."""
        parts = [Passage(self.section, self.paragraphs[:1])]
        for paragraph in self.paragraphs[1:]:
            longer = Passage(self.section, [*parts[-1].paragraphs, paragraph])
            if fits(longer.text):
                parts[-1] = longer
            else:
                parts.append(Passage(self.section, [paragraph]))
        return parts


def read_passages(pdf):
    output = subprocess.run(
        ["pdftotext", "-layout", *TEXT_AREA, "-enc", "UTF-8", pdf, "-"],
        check=True,
        stdout=subprocess.PIPE,
        encoding="utf-8",
    ).stdout
    # Every page ends with a form feed, so nothing follows the last one
    pages = output.split("\f")[:-1]
    scanned = [str(n) for n, text in enumerate(pages, start=1) if not text.strip()]
    if scanned:
        raise ValueError(
            f"{pdf} has no text on page {', '.join(scanned)}. "
            "It is probably a scan, and there is no OCR"
        )
    act, _, _ = FOOTNOTE_MARK.sub("", output).partition(END_OF_ACT)
    passages = []
    between_sections = True
    for page, page_text in enumerate(act.split("\f"), start=1):
        for line in filter(str.strip, page_text.splitlines()):
            if heading := SECTION.match(line):
                number = "/".join(str(int(part)) for part in heading[1].split("/"))
                passages.append(Passage(number, [Paragraph(heading[2], page, page)]))
                between_sections = False
            elif CHAPTER.match(line):
                between_sections = True
            elif not between_sections:
                paragraphs = passages[-1].paragraphs
                text = " ".join(line.split())
                if line[0].isspace():
                    paragraphs.append(Paragraph(text, page, page))
                else:
                    last = paragraphs[-1]
                    is_thai = THAI_LETTER.match
                    glue = "" if is_thai(last.text[-1:]) and is_thai(text) else " "
                    last.text += glue + text
                    last.last_page = page
    if not passages:
        raise ValueError(f"{pdf} has no section that starts with มาตรา")
    return passages


def main():
    parser = argparse.ArgumentParser(description="Print one section of a Document")
    parser.add_argument("pdf")
    parser.add_argument("section", help="in Arabic digits, such as 41 or 41/1")
    args = parser.parse_args()
    try:
        passages = read_passages(args.pdf)
    except ValueError as error:
        sys.exit(str(error))
    for passage in passages:
        if passage.section == args.section:
            pages = f"{passage.first_page}-{passage.last_page}"
            print(f"Section {passage.section}, pages {pages}\n{passage.text}")
            return
    sys.exit(f"{args.pdf} has no section {args.section}")


if __name__ == "__main__":
    main()

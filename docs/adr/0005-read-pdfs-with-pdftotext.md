# Read PDFs with the pdftotext program

We extract text by running Poppler's `pdftotext` as a separate program, not with a Python library. On the consolidated Labour Protection Act (52 pages) it was the only reader we tried that kept Thai text intact without putting our own code under the AGPL.

Occurrences found in the same file, measured on 2026-12-27:

| Reader | ลูกจ้าง | ทำงาน | License |
|---|---|---|---|
| `pdftotext` (Poppler 25.03) | 515 | 298 | GPL, separate program |
| PyMuPDF | 515 | 298 | AGPL or commercial |
| `pypdfium2` | 259 | 0 | BSD-3-Clause, Apache-2.0 |
| `pypdf` | 515 | 0 | BSD-3-Clause |
| `pdfplumber` | 118 | 0 | MIT |

Counted with `pdftotext -enc UTF-8 labour.pdf out.txt`, then `grep -o <word> out.txt | wc -l`. For the Python libraries, the same words were counted in the text each one returned.

## Consequences

- Our code can be MIT licensed.
- The program has to be installed, so it runs in Docker. On Windows, development goes through the container.
- Only one file has been tested. Each new document needs a check that its text comes out clean, and scanned PDFs are refused because we do no OCR.

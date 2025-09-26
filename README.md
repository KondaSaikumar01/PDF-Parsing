# PDF to JSON Parser

Parses a PDF into hierarchical JSON: pages -> content items with type ∈ {paragraph, table, chart}, carrying section/sub_section where detectable.

## Setup
- Python 3.10+
- pip install -r requirements.txt
- For best tables:
  - Java for Tabula (tabula-py)
  - Ghostscript for Camelot lattice
- Optional OCR: Tesseract if needed

## Run
python -m pip install -r requirements.txt
python src/main.py --input "Fund-Factsheet-May-360ONE-MF-May-2025.pdf.pdf" --output out.json --table-mode auto --ocr false

Modes:
- --table-mode auto | camelot | tabula | plumber
- --ocr true to OCR scanned pages

## Output
{
  "pages": [
    {
      "page_number": 1,
      "content": [
        {"type":"paragraph","section":"...","sub_section":null,"text":"..."},
        {"type":"table","section":"...","sub_section":null,"table_data":[["..."]]},
        {"type":"chart","description":"Figure 1: ..."}
      ]
    }
  ]
}

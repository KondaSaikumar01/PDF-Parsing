import argparse
import json
import os
from utils.serialization import DocumentJSONEncoder
from extractors.text_extractor import extract_page_paragraph_items
from extractors.table_extractor import extract_page_tables
from extractors.chart_detector import detect_page_charts
from utils.hierarchy import SectionContext
import fitz
import pdfplumber

def extract_document(pdf_path: str, table_mode: str = "auto", ocr: bool = False):
    pages = []
    with fitz.open(pdf_path) as doc, pdfplumber.open(pdf_path) as plumber:
        for i in range(doc.page_count):
            page_no = i + 1
            ctx = SectionContext()
            # paragraphs with inferred section/sub-section
            para_items, ctx_after = extract_page_paragraph_items(doc, plumber, i, ocr=ocr, context=ctx)
            # charts from captions
            chart_items = detect_page_charts([p["text"] for p in para_items if p["type"] == "paragraph"])
            # tables using selected engine(s)
            table_items = extract_page_tables(pdf_path, plumber.pages[i], page_no, table_mode, context=ctx_after)
            content = []
            content.extend([ctx_after.to_content_item(p) for p in para_items if p["type"] == "paragraph"])
            content.extend(chart_items)
            content.extend(table_items)
            pages.append({"page_number": page_no, "content": content})
    return {"pages": pages}

def main():
    ap = argparse.ArgumentParser(description="Parse PDF into hierarchical JSON with paragraphs, tables, charts.")
    ap.add_argument("--input", "-i", required=True, help="Path to input PDF")
    ap.add_argument("--output", "-o", required=True, help="Path to output JSON")
    ap.add_argument("--table-mode", choices=["auto", "camelot", "tabula", "plumber"], default="auto",
                    help="auto tries camelot->tabula->pdfplumber")
    ap.add_argument("--ocr", type=lambda x: str(x).lower() in ("1","true","yes"), default=False, help="Enable OCR fallback")
    args = ap.parse_args()

    if not os.path.exists(args.input):
        raise FileNotFoundError(f"Input PDF not found: {args.input}")

    doc_json = extract_document(args.input, table_mode=args.table_mode, ocr=args.ocr)

    # cleanup: drop empty blocks
    for pg in doc_json["pages"]:
        cleaned = []
        for c in pg["content"]:
            if c["type"] == "paragraph" and c.get("text"):
                cleaned.append(c)
            elif c["type"] == "table" and c.get("table_data"):
                cleaned.append(c)
            elif c["type"] == "chart" and (c.get("description") or c.get("table_data")):
                cleaned.append(c)
        pg["content"] = cleaned

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(doc_json, f, ensure_ascii=False, indent=2, cls=DocumentJSONEncoder)
    print(f"Wrote JSON to: {args.output}")

if __name__ == "__main__":
    main()

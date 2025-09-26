import re
from typing import Any, Dict, List, Tuple
import fitz
from utils.clean import clean_text
from utils.hierarchy import SectionContext

HEADER_REGEX = re.compile(r"^\s*(\d+(\.\d+)*\s+)?[A-Z][A-Za-z0-9&/():+,\-\s]{0,80}$")
SUBHEADER_REGEX = re.compile(r"^\s*(\d+\.\d+(\.\d+)*\s+)?[A-Z][A-Za-z0-9&/():+,\-\s]{0,80}$")

def extract_page_text_lines(doc: fitz.Document, page_index: int) -> List[Dict[str, Any]]:
    page = doc.load_page(page_index)
    blocks = page.get_text("dict")["blocks"]
    lines_collected = []
    for b in blocks:
        if b.get("type", 0) == 0:
            for line in b.get("lines", []):
                text = " ".join([s.get("text", "") for s in line.get("spans", [])])
                span0 = line.get("spans", [])[0] if line.get("spans", []) else {}
                lines_collected.append({
                    "text": text,
                    "size": span0.get("size", 10.0),
                    "flags": span0.get("flags", 0),
                    "x0": line.get("bbox", [0,0,0,0])[0],
                    "y0": line.get("bbox", [0,0,0,0])[1],
                    "x1": line.get("bbox", [0,0,0,0])[2],
                    "y1": line.get("bbox", [0,0,0,0])[3],
                })
    return lines_collected

def merge_lines_to_paragraphs(lines: List[Dict[str, Any]]) -> List[str]:
    if not lines:
        return []
    lines_sorted = sorted(lines, key=lambda l: (round(l["y0"], 1), round(l["x0"], 1)))
    paras, buf = [], []
    prev_y, prev_x0 = None, None
    for ln in lines_sorted:
        txt = clean_text(ln["text"])
        if not txt:
            continue
        y, x0 = ln["y0"], ln["x0"]
        if prev_y is not None and ((y - prev_y) > 8.0 or (prev_x0 is not None and abs(x0 - prev_x0) > 20.0)):
            if buf:
                paras.append(" ".join(buf).strip())
                buf = []
        buf.append(txt)
        prev_y, prev_x0 = y, x0
    if buf:
        paras.append(" ".join(buf).strip())
    return paras

def infer_headers(paragraphs: List[str]) -> List[Dict[str, Any]]:
    annotated = []
    current_section, current_sub = None, None
    for p in paragraphs:
        p_single = " ".join(p.split())
        is_header = bool(HEADER_REGEX.match(p_single)) and len(p_single.split()) <= 12
        is_sub = bool(SUBHEADER_REGEX.match(p_single)) and len(p_single.split()) <= 16
        if is_header:
            current_section = p_single
            current_sub = None
            annotated.append({"kind": "header", "text": p_single})
        elif is_sub and current_section and p_single != current_section:
            current_sub = p_single
            annotated.append({"kind": "subheader", "text": p_single})
        else:
            annotated.append({"kind": "para", "text": p, "section": current_section, "sub": current_sub})
    return annotated

def ocr_page_if_needed(pl_page, want_ocr: bool) -> List[str]:
    if not want_ocr:
        return []
    try:
        im = pl_page.to_image(resolution=200).original
        import pytesseract
        txt = pytesseract.image_to_string(im)
        chunks = [t.strip() for t in re.split(r"\n{2,}", txt) if t.strip()]
        return chunks
    except Exception:
        return []

def extract_page_paragraph_items(doc, plumber, page_index: int, ocr: bool, context: SectionContext):
    lines = extract_page_text_lines(doc, page_index)
    paras = merge_lines_to_paragraphs(lines)
    if ocr and not paras:
        paras = ocr_page_if_needed(plumber.pages[page_index], want_ocr=True)
    annotated = infer_headers(paras)

    items = []
    for a in annotated:
        if a["kind"] == "header":
            context.update_section(a["text"])
        elif a["kind"] == "subheader":
            context.update_subsection(a["text"])
        elif a["kind"] == "para":
            items.append({
                "type": "paragraph",
                "text": clean_text(a["text"]),
                "section": a.get("section"),
                "sub_section": a.get("sub")
            })
    return items, context.clone()

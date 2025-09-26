from typing import List, Any
import pandas as pd

try:
    import camelot
    HAS_CAMELOT = True
except Exception:
    HAS_CAMELOT = False

try:
    import tabula
    HAS_TABULA = True
except Exception:
    HAS_TABULA = False

def _camelot_tables(pdf_path: str, page_no: int) -> List[List[List[str]]]:
    if not HAS_CAMELOT:
        return []
    out = []
    for flavor in ["lattice", "stream"]:
        try:
            tables = camelot.read_pdf(pdf_path, pages=str(page_no), flavor=flavor, strip_text="\n")
            for t in tables:
                df = t.df.fillna("").astype(str)
                out.append(df.values.tolist())
            if out:
                return out
        except Exception:
            continue
    return out

def _tabula_tables(pdf_path: str, page_no: int) -> List[List[List[str]]]:
    if not HAS_TABULA:
        return []
    try:
        dfs = tabula.read_pdf(pdf_path, pages=page_no, multiple_tables=True, pandas_options={"dtype": str})
        out = []
        if dfs:
            for df in dfs:
                df = df.fillna("").astype(str)
                out.append(df.values.tolist())
        return out
    except Exception:
        return []

def _plumber_tables(pl_page) -> List[List[List[str]]]:
    out = []
    try:
        tables = pl_page.extract_tables()
        for tb in tables or []:
            norm = [[(cell or "").strip() for cell in row] for row in tb]
            out.append(norm)
    except Exception:
        pass
    return out

def extract_page_tables(pdf_path: str, pl_page, page_no: int, mode: str, context) -> List[dict]:
    data = []
    if mode in ("camelot", "auto"):
        data = _camelot_tables(pdf_path, page_no)
    if not data and mode in ("tabula", "auto"):
        data = _tabula_tables(pdf_path, page_no)
    if not data or mode == "plumber":
        pl_data = _plumber_tables(pl_page)
        if pl_data:
            data = pl_data if not data else data
    items = []
    for t in data:
        items.append({
            "type": "table",
            "section": context.section,
            "sub_section": context.sub_section,
            "table_data": t
        })
    return items

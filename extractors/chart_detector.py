import re
from typing import List

FIGURE_REGEX = re.compile(r"^\s*(Figure|Fig\.|Chart|Graph)\s*\d*[:.\-]?\s*", re.IGNORECASE)

def detect_page_charts(paragraph_texts: List[str]) -> List[dict]:
    items = []
    for p in paragraph_texts:
        if FIGURE_REGEX.match(p.strip()):
            items.append({
                "type": "chart",
                "section": None,
                "sub_section": None,
                "description": p.strip(),
                "table_data": None
            })
    return items

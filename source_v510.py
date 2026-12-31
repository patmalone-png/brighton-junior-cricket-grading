"""Extract source candidates conservatively; do not infer player IDs from names."""
import re
from urllib.parse import urlparse
MATCH_ID=re.compile(r'/match/([0-9a-f-]{36})(?:/|$)',re.I)
def match_id(url):
    m=MATCH_ID.search(urlparse(url).path)
    return m.group(1) if m else None

def extract_summary(text):
    # Require explicit, labelled values. Otherwise report missing source evidence.
    total=re.search(r'\b(?:innings\s+)?total\s*[:\-]\s*(\d+)\s*(?:/|for\s+)(\d+)\b',text,re.I)
    return {'published_total':int(total.group(1)) if total else None,'published_wickets':int(total.group(2)) if total else None}

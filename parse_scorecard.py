"""Conservative scorecard candidate extraction, not a verified parser."""
from bs4 import BeautifulSoup

def parse_scorecard(text, html):
    soup = BeautifulSoup(html, 'html.parser')
    rows = []
    for table in soup.select('table'):
        for tr in table.select('tr'):
            cells = [c.get_text(' ', strip=True) for c in tr.select('th,td')]
            if cells:
                rows.append(cells)
    # Candidate only: row shape differs between pages; never infer identities
    # from ambiguous flattened text.
    players = [{'name': row[0], 'cells': row} for row in rows if len(row) >= 5 and row[0] and not row[0].isdigit()]
    return {'table_row_count': len(rows), 'players': players, 'table_rows': rows,
            'has_batting_label': 'batting' in text.lower(), 'has_bowling_label': 'bowling' in text.lower(),
            'extraction_complete': False}

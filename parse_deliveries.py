"""Parse conservative, explicitly labelled delivery lines from rendered text.

This intentionally leaves ambiguous events unparsed rather than guessing.
"""
import re

BALL = re.compile(r'^\s*(\d{1,3})\.(\d{1,2})\s*$')
OVER = re.compile(r'^\s*Over\s+\d+\s*$', re.I)
PAIR = re.compile(r'^(.+?)\s+to\s+(.+)$', re.I)

def parse_deliveries(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    events = []
    for i, line in enumerate(lines):
        m = BALL.match(line)
        if not m or i + 2 >= len(lines):
            continue
        pair = PAIR.match(lines[i + 1])
        if not pair:
            continue
        desc = lines[i + 2]
        low = desc.lower()
        kind = 'dot' if 'dot ball' in low else ('wide' if 'wide' in low else ('no_ball' if 'no ball' in low else ('wicket' if any(x in low for x in ['bowled', 'caught', 'run out', 'lbw', 'stumped']) else 'other')))
        run_match = re.search(r'\b(\d+)\s+runs?\b', low)
        events.append({'over': int(m.group(1)), 'ball': int(m.group(2)),
                       'bowler': pair.group(1).strip(), 'batter': pair.group(2).strip(),
                       'description': desc, 'type': kind,
                       'runs_mentioned': int(run_match.group(1)) if run_match else (0 if kind == 'dot' else None),
                       'verified': False})
    return {'events': events, 'over_headings': sum(bool(OVER.match(x)) for x in lines),
            'extraction_complete': False}

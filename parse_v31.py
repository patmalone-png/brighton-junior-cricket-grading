"""Conservative cricket delivery parsing and honest partial reconciliation.

The data is not treated as validated until every delivery and scorecard metric agrees.
"""
import re
from collections import Counter, defaultdict
from bs4 import BeautifulSoup

BALL = re.compile(r'^\s*(\d{1,3})\.(\d{1,2})\s*$')
OVER = re.compile(r'^\s*Over\s+(\d+)\s*$', re.I)
PAIR = re.compile(r'^(.+?)\s+to\s+(.+)$', re.I)
RUNS = re.compile(r'\b(\d+)\s+runs?\b', re.I)

def parse_events(text):
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    events = []
    heading_count = 0
    rejected = Counter()
    for i, line in enumerate(lines):
        if OVER.fullmatch(line):
            heading_count += 1
        m = BALL.fullmatch(line)
        if not m:
            continue
        if i + 2 >= len(lines):
            rejected['incomplete_event'] += 1
            continue
        pair = PAIR.fullmatch(lines[i + 1])
        if not pair:
            rejected['unmatched_player_pair'] += 1
            continue
        desc = lines[i + 2]
        low = desc.lower()
        flags = {
            'wide': bool(re.search(r'\bwide(?:s)?\b', low)),
            'no_ball': bool(re.search(r'\bno[ -]?ball\b', low)),
            'bye': bool(re.search(r'\bbye(?:s)?\b', low)) and 'leg bye' not in low,
            'leg_bye': 'leg bye' in low,
            'wicket': any(x in low for x in ('bowled', 'caught', 'run out', 'lbw', 'stumped', 'hit wicket')),
            'dot': 'dot ball' in low,
            'retirement': 'retired' in low,
        }
        r = RUNS.search(desc)
        runs = int(r.group(1)) if r else (0 if flags['dot'] else None)
        events.append({'over': int(m.group(1)), 'ball': int(m.group(2)),
                       'bowler': pair.group(1).strip(), 'batter': pair.group(2).strip(),
                       'description': desc, 'flags': flags, 'runs_mentioned': runs})
    by_over = Counter(e['over'] for e in events)
    duplicates = sum(n - 1 for n in Counter((e['over'], e['ball']) for e in events).values() if n > 1)
    types = Counter(key for e in events for key, value in e['flags'].items() if value)
    unknown_runs = sum(e['runs_mentioned'] is None for e in events)
    summary = {'event_count': len(events), 'over_headings': heading_count,
               'unique_over_numbers': len(by_over), 'events_by_over': dict(sorted(by_over.items())),
               'duplicate_over_ball_keys': duplicates, 'unparsed_ball_markers': dict(rejected),
               'classified_event_counts': dict(types), 'events_with_unknown_runs': unknown_runs,
               'potentially_multiple_innings': duplicates > 0,
               'warning': 'Over/ball keys may repeat between innings; innings IDs are not yet proven.'}
    return events, summary

def parse_scorecard_tables(html):
    soup = BeautifulSoup(html, 'html.parser')
    result = []
    for table in soup.select('table'):
        rows = []
        for tr in table.select('tr'):
            cells = [c.get_text(' ', strip=True) for c in tr.select('th,td')]
            if cells:
                rows.append(cells)
        result.append({'headers': rows[0] if rows else [], 'rows': rows})
    return result

def reconcile(events, tables):
    # Without a verified innings key and unambiguous run/extras columns, totals
    # would be misleading. Report independent structural checks, never claim pass.
    duplicate_keys = sum(n > 1 for n in Counter((e['over'], e['ball']) for e in events).values())
    return {'status': 'PARTIAL_STRUCTURAL_CHECKS_ONLY', 'passed': False,
            'checks': {
                'delivery_records_present': len(events) > 0,
                'scorecard_tables_present': bool(tables),
                'unambiguous_innings_assignment': False,
                'unique_over_ball_without_innings': duplicate_keys == 0,
                'batting_runs_reconciled': None,
                'bowling_runs_reconciled': None,
                'wickets_reconciled': None,
                'wides_reconciled': None,
                'no_balls_reconciled': None,
                'legal_balls_reconciled': None,
            },
            'blocking_gaps': ['Need explicit innings segmentation',
                              'Need verified scorecard column mapping',
                              'Need robust extras and dismissal event parsing',
                              'Need scorecard totals before numerical reconciliation'],
            'interpretation': 'None means not tested, not a successful reconciliation.'}

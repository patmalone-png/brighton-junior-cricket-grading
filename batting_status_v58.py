"""Conservative batting participation states for scorecard rows."""
from duck_verifier_v58 import confirmed_duck

def classify(cells, delivery_seen=False):
    cells = cells or []
    if len(cells) < 4:
        return 'UNRESOLVED'
    name = str(cells[0]).strip().lower()
    runs = str(cells[2]).strip().lower()
    balls = str(cells[3]).strip()
    if name in ('total', 'extras', 'did not bat', 'dnb'):
        return 'DID_NOT_BAT' if name in ('did not bat', 'dnb') else 'UNRESOLVED'
    if confirmed_duck(cells):
        return 'DUCK'
    if runs.rstrip('*').strip().isdigit():
        return 'DUCK' if int(runs.rstrip('*').strip()) == 0 and (delivery_seen or balls.isdigit()) else 'BATTED'
    if 'did not bat' in ' '.join(map(str,cells)).lower() or runs == 'dnb':
        return 'DID_NOT_BAT'
    return 'UNRESOLVED'

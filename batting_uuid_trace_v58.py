"""Read-only, privacy-safe bridge from batting player_key to scorecard UUID reference."""
from batting_v58 import batting_compare
from bowling_v57 import key
from genuine_match_v58 import match

def trace(rows, sections, match_id, innings):
    evidence=match(rows,sections,match_id,innings)
    tables=[]
    for ti in sorted({r.get('table') for r in rows}):
        group=[r for r in rows if r.get('table')==ti]
        tables.append([[]]+[r.get('cells',[]) for r in group])
    comparisons=batting_compare(sections,tables)['comparisons']
    lookup={tuple(c['player_key']):c for c in comparisons if c.get('player_key')}
    group=[r for r in rows if r.get('table')==0]
    output=[]
    for e in evidence['rows_detail']:
        if e['role']!='batter' or e['row']>=len(group):continue
        k=key((group[e['row']].get('cells') or [''])[0])
        c=lookup.get(tuple(k)) if k else None
        output.append({'row':e['row'],'reference':e['reference'],'name_uuid_match':e['name_uuid_match'],
          'calculated_runs':c.get('calculated_runs') if c else None,'published_runs':c.get('published_runs') if c else None,
          'calculated_balls':c.get('calculated_balls') if c else None,'published_balls':c.get('published_balls') if c else None,
          'unknown':c.get('unknown') if c else None,'trace_found':c is not None})
    return {'innings':innings,'batting_trace':output}

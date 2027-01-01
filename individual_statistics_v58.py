"""Fail-closed individual batting/bowling verifier with explicit duck evidence."""
from genuine_match_v58 import match
from bowling_v57 import key, compare as bowling_compare
from batting_v58 import batting_compare
from duck_verifier_v58 import published_runs
from duck_evidence_bridge_v58 import resolve
from batting_status_v58 import classify

def _overs_balls(value):
    try:
        parts = str(value).strip().split('.')
        if len(parts) > 2 or not parts[0].isdigit() or (len(parts)==2 and not parts[1].isdigit()): return None
        whole = int(parts[0]); partial = int(parts[1]) if len(parts)==2 else 0
        return whole*6+partial if 0 <= partial < 6 else None
    except (ValueError, TypeError): return None

def verify(rows, sections, match_id, innings, calculated=None):
    evidence = match(rows, sections, match_id, innings)
    groups = {ti:[r for r in rows if r.get('table')==ti] for ti in (0,1,2)}
    tables = [[[]]+[r.get('cells',[]) for r in groups[ti]] for ti in (0,1,2)]
    bat = batting_compare(sections,tables)
    bowl = bowling_compare(sections,tables)
    batmap = {tuple(x['player_key']):x for x in bat['comparisons'] if x.get('player_key')}
    bowlmap = {tuple(x['player_key']):x for x in bowl['comparisons'] if x.get('player_key')}
    for entry in evidence['rows_detail']:
        role=entry['role']; idx=entry['row']; group=groups.get({'batter':0,'bowler':1}.get(role,-1),[])
        cells=group[idx].get('cells',[]) if idx < len(group) else []
        rec=None
        if cells and role in ('batter','bowler'):
            player_key=key(cells[0]); rec=(batmap if role=='batter' else bowlmap).get(tuple(player_key)) if player_key else None
        valid=False
        if role=='batter':
            entry['batting_status']=classify(cells,delivery_seen=rec is not None)
            if rec:
                calc_runs=rec['calculated_runs']; calc_balls=rec['calculated_balls']
                pub_runs=resolve(cells,rec)['published_runs']
                pub_balls=rec['published_balls']
                # A duck is accepted only when the source explicitly identifies it.
                valid=(entry['name_uuid_match']=='UNIQUE' and entry['batting_status'] in ('DUCK','BATTED')
                       and rec.get('unknown')==0 and calc_runs==pub_runs and calc_balls==pub_balls
                       and pub_runs is not None and pub_balls is not None)
                if not valid and entry['name_uuid_match']=='UNIQUE':
                    entry['diagnostic']={'calculated':{'runs':calc_runs,'balls':calc_balls},
                                         'published':{'runs':pub_runs,'balls':pub_balls},
                                         'reason':'unverified_batting_values_or_duck_evidence'}
        elif role=='bowler' and rec:
            c=rec['calculated']; p=rec['published']
            co=_overs_balls(c.get('overs')); po=_overs_balls(p.get('overs'))
            fields=(('runs_conceded','runs_conceded'),('wickets','wickets'),('wides','wides'),('no_balls','no_balls'))
            try:
                valid=(entry['name_uuid_match']=='UNIQUE' and co is not None and co==po
                       and all(int(c[a])==int(p[b]) for a,b in fields))
            except (ValueError,TypeError,KeyError): valid=False
        entry['statistics_verified']=bool(valid)
        entry['season_aggregation_eligible']=bool(valid)
    verified=[e for e in evidence['rows_detail'] if e['role'] in ('batter','bowler') and e['name_uuid_match']=='UNIQUE']
    evidence['fully_verified']=sum(e['statistics_verified'] for e in evidence['rows_detail'])
    evidence['attribution_verified']=bool(verified) and all(e['statistics_verified'] for e in verified)
    evidence['fielding_separately_pending']=True
    return evidence

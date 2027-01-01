"""Fail-closed per-player statistical verifier, independent of row ordering."""
from genuine_match_v58 import match
from duck_verifier_v58 import published_runs
from batting_status_v58 import classify

def verify(rows, sections, match_id, innings, calculated=None):
    evidence=match(rows,sections,match_id,innings)
    from bowling_v57 import key
    from batting_v58 import batting_compare
    from bowling_v57 import compare as bowling_compare
    from genuine_match_v58 import norm
    tables=[]
    for ti in sorted({r.get('table') for r in rows}):
        group=[r for r in rows if r.get('table')==ti]
        tables.append([[]]+[r.get('cells',[]) for r in group])
    bat=batting_compare(sections,tables)
    bowl=bowling_compare(sections,tables)
    batmap={tuple(x['player_key']):x for x in bat['comparisons'] if x.get('player_key')}
    bowlmap={tuple(x['player_key']):x for x in bowl['comparisons'] if x.get('player_key')}
    calculated={}
    for entry in evidence['rows_detail']:
        role=entry['role']
        # Names are used only internally; row indices identify the published scorecard row.
        group=[r for r in rows if r.get('table')==({'batter':0,'bowler':1}.get(role,-1))]
        if entry['row']>=len(group):continue
        name=(group[entry['row']].get('cells') or [''])[0]
        k=key(name)
        if not k:continue
        rec=(batmap if role=='batter' else bowlmap).get(tuple(k))
        if not rec:continue
        if role=='batter':
            calc={'runs':rec['calculated_runs'],'balls':rec['calculated_balls']}
            pub={'runs':published_runs(rec['published_runs'],group[entry['row']].get('cells') or []),'balls':rec['published_balls']}
        else:
            c=rec['calculated']; p=rec['published']
            calc={'overs':c['overs'],'runs':c['runs_conceded'],'wickets':c['wickets'],'wides':c['wides'],'no_balls':c['no_balls']}
            pub={'overs':p['overs'],'runs':p['runs_conceded'],'wickets':p['wickets'],'wides':p['wides'],'no_balls':p['no_balls']}
        calculated[(role,entry['reference'])]={'calculated':calc,'published':pub}

    for entry in evidence['rows_detail']:
        role=entry['role']; key=(role,entry['reference'])
        observed=calculated.get(key)
        if role=='batter':
            group=[r for r in rows if r.get('table')==0]
            cells=(group[entry['row']].get('cells') or []) if entry['row']<len(group) else []
            entry['batting_status']=classify(cells, delivery_seen=isinstance(observed,dict))
        # Require explicitly named, UUID-linked, per-player computed AND published fields.
        required=('runs','balls') if role=='batter' else ('overs','runs','wickets','wides','no_balls') if role=='bowler' else ()
        if role=='bowler' and isinstance(observed,dict):
            def balls(v):
                try:
                    a=str(v).split('.'); return int(a[0])*6+(int(a[1]) if len(a)>1 else 0)
                except (ValueError,TypeError): return None
            c=observed.get('calculated',{}); pub=observed.get('published',{})
            if balls(c.get('overs')) is not None and balls(pub.get('overs')) is not None:
                c['overs']=balls(c['overs']); pub['overs']=balls(pub['overs'])
        valid=(entry['name_uuid_match']=='UNIQUE' and bool(required) and isinstance(observed,dict)
               and all(k in observed.get('calculated',{}) and k in observed.get('published',{})
                       and str(observed['calculated'][k])==str(observed['published'][k]) for k in required))
        if role=='batter' and entry.get('batting_status') in ('DID_NOT_BAT','UNRESOLVED'):
            valid=False
        entry['statistics_verified']=bool(valid)
        if role=='batter' and entry['name_uuid_match']=='UNIQUE' and not valid:
            entry['diagnostic']={'reason':'missing_or_mismatched_individual_values','calculated':observed.get('calculated') if isinstance(observed,dict) else None,'published':observed.get('published') if isinstance(observed,dict) else None}
        entry['season_aggregation_eligible']=bool(valid)
    evidence['fully_verified']=sum(x['statistics_verified'] for x in evidence['rows_detail'])
    evidence['attribution_verified']=False if not evidence['rows_detail'] else all(x['statistics_verified'] for x in evidence['rows_detail'] if x['role'] in ('batter','bowler') and x['name_uuid_match']=='UNIQUE') and evidence['fully_verified']>0
    evidence['fielding_separately_pending']=True
    return evidence

"""Audit-preserving split-innings continuation; never overwrite source records."""
from collections import defaultdict

def reconcile(report):
    assoc=report.get('team_innings_association',{})
    perf=report.get('player_performance_matching',{}).get('innings',[])
    traces=report.get('batting_uuid_trace',{}).get('innings',[])
    exc=report.get('source_scoring_exception',{})
    output={'verified':False,'season_aggregation_eligible':False,'status':'REVIEW_REQUIRED','teams':[],'player_batting':[],'issues':[]}
    if not exc.get('source_evidence_consistent') or not assoc.get('verified') or len(perf)!=4 or len(traces)!=4:
        output['issues'].append('Missing verified source periods or scoring exception');return output
    periods=assoc['innings']; groups=defaultdict(list)
    for i,p in enumerate(periods):groups[p['team']].append(i)
    for team,indices in groups.items():
        if len(indices)!=2:output['issues'].append('Team period count invalid');continue
        output['teams'].append({'team':team,'source_period_indices':indices,'runs':sum(periods[i]['runs'] for i in indices),'wickets':sum(periods[i]['wickets'] for i in indices)})
        players=defaultdict(list)
        for i in indices:
            details={x['reference']:x for x in perf[i]['rows_detail'] if x['role']=='batter'}
            for row in traces[i]['batting_trace']:
                ref=row['reference']; state=details.get(ref,{})
                if state.get('statistics_verified') and row.get('trace_found') and row.get('unknown')==0:
                    players[ref].append((i,row,state))
        for ref,records in players.items():
            runs=sum(x[1]['calculated_runs'] for x in records);balls=sum(x[1]['calculated_balls'] for x in records)
            # Dismissal continuity is not independently proven by these records.
            output['player_batting'].append({'team':team,'reference':ref,'source_periods':[x[0] for x in records], 'runs':runs,'balls':balls,'single_continuous_innings_candidate':True,'dismissal_status':'PENDING','season_innings_count':None})
    output['issues'].append('Day 1 to Day 2 striker, dismissal and retirement continuity requires independent evidence')
    output['issues'].append('2026/27 competition result rule and corrected wicket margin not independently certified')
    return output

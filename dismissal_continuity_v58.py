"""Conservative status audit: preserve source rows, never infer a dismissal from a duck."""
from collections import defaultdict

def audit(report):
    continuation=report.get('continuation_reconciliation',{})
    performance=report.get('player_performance_matching',{}).get('innings',[])
    groups=defaultdict(list)
    for i,inning in enumerate(performance):
        for row in inning.get('rows_detail',[]):
            if row.get('role')=='batter' and row.get('reference'):
                groups[row['reference']].append({'period':i,'status':row.get('batting_status'),'verified':row.get('statistics_verified',False)})
    results=[]
    for p in continuation.get('player_batting',[]):
        records=groups.get(p['reference'],[])
        active=[r for r in records if r['verified']]
        results.append({'team':p['team'],'reference':p['reference'],'source_periods':p['source_periods'],'batting_runs':p['runs'],'balls':p['balls'],'source_statuses':records,'active_periods':len(active),'resumed_across_periods':len(active)>1,'dismissal_verified':False,'retirement_verified':False,'final_status':'PENDING_SOURCE_DISMISSAL_EVIDENCE','season_innings_count':None,'eligible':False})
    return {'verified':False,'season_aggregation_eligible':False,'match_result_verified':False,'match_accepted':False,'players':results,'pending':['Per-player Fall of Wickets dismissal identity and end-of-day retirement/resumption evidence','Applicable 2026/27 rules and corrected result margin'],'source_rows_preserved':True}

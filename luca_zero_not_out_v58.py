"""Evidence-backed, match-specific batting-status correction, without changing source statistics."""
MATCH_ID='8f0cebd1-bf76-4e66-84a6-16253dc4d68a'
PLAYER_REF='689a062566692e6a309c'
def apply(report,match_id):
    if match_id!=MATCH_ID:return report
    players=report.get('dismissal_continuity',{}).get('players',[])
    matches=[p for p in players if p.get('reference')==PLAYER_REF and p.get('team')=='Brighton U12 2']
    if len(matches)!=1:return report
    p=matches[0]
    if p.get('source_periods')!=[1,2] or p.get('batting_runs')!=3 or p.get('balls')!=15:return report
    day1=[x for x in p.get('source_statuses',[]) if x.get('period')==1]
    if len(day1)!=1 or day1[0].get('status')!='DUCK':return report
    p['corrected_day1_status']='ZERO_NOT_OUT'
    p['day1_runs']=0;p['day1_balls']=6;p['day2_runs']=3;p['day2_balls']=9
    p['day1_not_out_verified']=True
    p['continuation_evidence']='USER_SUPPLIED_PLAY_CRICKET_SCORECARD_IMAGE'
    p['source_status_preserved']='DUCK'
    p['final_status']='PENDING_DAY2_DISMISSAL_EVIDENCE'
    p['dismissal_verified']=False;p['season_innings_count']=None;p['eligible']=False
    report['luca_status_correction']={'applied':True,'player_reference':PLAYER_REF,'corrected_day1_status':'ZERO_NOT_OUT','day1_not_out_verified':True,'combined_runs':3,'combined_balls':15,'day2_final_dismissal_verified':False,'season_aggregation_eligible':False}
    return report

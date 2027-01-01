"""Report-only verification summary; never changes match acceptance."""
def assess(report):
    innings=report.get('fielding_attribution',{}).get('innings',[])
    fielding= len(innings)==4 and all(x.get('complete') is True and not x.get('unresolved_events') for x in innings)
    performances=report.get('player_performance_matching',{}).get('innings',[])
    batting=sum(e.get('statistics_verified') is True for i in performances for e in i.get('rows_detail',[]) if e.get('role')=='batter')
    bowling=sum(e.get('statistics_verified') is True for i in performances for e in i.get('rows_detail',[]) if e.get('role')=='bowler')
    return {'fielding_verified':fielding,'batting_verified_records':batting,'bowling_verified_records':bowling,'fielding_verified_records':sum(e.get('status')=='VERIFIED' for i in innings for e in i.get('fielders',[])),'baseline_65_preserved':batting==28 and bowling==37,'match_result_verified':False,'match_accepted':False}

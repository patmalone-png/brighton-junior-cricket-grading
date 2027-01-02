"""Match-specific, non-mutating scoring error audit."""
MATCH_ID='8f0cebd1-bf76-4e66-84a6-16253dc4d68a'
def apply(report, match_id):
    if match_id != MATCH_ID:
        return report
    association=report.get('team_innings_association',{})
    periods=association.get('innings',[])
    totals={}
    wickets={}
    for row in periods:
        team=row['team'];totals[team]=totals.get(team,0)+row['runs'];wickets[team]=wickets.get(team,0)+row['wickets']
    valid=association.get('verified') is True and len(periods)==4 and totals=={'McKinnon U12 1':173,'Brighton U12 2':165} and wickets.get('McKinnon U12 1')==8
    report['source_scoring_exception']={'code':'SOURCE_SCORING_ERROR','cause':'END_INNINGS_SELECTED_INSTEAD_OF_SPLIT_INNINGS','timing':'END_OF_DAY_1','source_match_id':match_id,'intended_format':'TWO_DAY_SPLIT_INNINGS','recorded_periods':4,'resumed_day_1_positions':True,'team_runs':totals,'team_wickets':wickets,'published_margin':'5 wickets','reported_corrected_margin':'2 wickets','corrected_margin_independently_verified':False,'source_evidence_consistent':valid,'status':'REVIEW_REQUIRED','automatic_match_acceptance':False,'season_innings_aggregation':'PENDING_CONTINUATION_RECONCILIATION'}
    return report

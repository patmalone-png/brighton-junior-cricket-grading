"""Read-only, privacy-safe innings selector metadata."""
def summarise(controls):
    return {'candidate_count':len(controls),'candidates':[{'tag':x.get('tag'),'role':x.get('role'),'selected':x.get('selected'),'expanded':x.get('expanded'),'controls':x.get('controls'),'has_innings_word':x.get('has_innings_word',False),'score_pattern':x.get('score_pattern',False)} for x in controls[:60]],'innings_identity_verified':False,'published_wickets_verified':False,'player_identity_verified':False}

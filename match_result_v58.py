"""Conservative published-result verification. Never infer winner from aggregate innings alone."""
import re

def verify(published_text, innings, team_mapping=None):
    text=' '.join(str(published_text or '').split())
    result={'published_result_present':False,'result_type':None,'winner':None,'verified':False,'reason':'Published result not independently identified'}
    patterns=[('WIN',r'\b(.{2,90}?)\s+won\s+by\s+(\d+\s+(?:runs?|wickets?))\b'),('DRAW',r'\bmatch\s+drawn\b'),('TIE',r'\bmatch\s+tied\b'),('NO_RESULT',r'\bno\s+result\b')]
    hits=[(kind,m) for kind,pat in patterns if (m:=re.search(pat,text,re.I))]
    if len(hits)!=1:return result
    kind,m=hits[0];result.update(published_result_present=True,result_type=kind,reason='Team and innings association pending')
    if kind=='WIN':
        winner=m.group(1).strip(' :-');result['winner']=winner
        if not team_mapping or winner.casefold() not in {str(t).casefold() for t in team_mapping}:return result
    # Four innings are necessary but not sufficient to establish a split-innings result.
    if len(innings)!=4 or not all(x.get('total_matches') is True for x in innings):return result
    result['reason']='Published result captured; independent match-format and result reconciliation required'
    return result

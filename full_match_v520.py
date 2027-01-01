"""Full-match scorecard inventory, safe keys and fail-closed reconciliation readiness."""
import re
from hashlib import sha256

def inventory(rows, match_uuid, season=None, competition=None, round_number=None):
    items=[]; seen=set()
    for n,row in enumerate(rows,1):
        team=row.get('team'); score=row.get('score'); wickets=row.get('wickets'); overs=row.get('overs')
        key=f'{match_uuid}:{n}'
        if key in seen:raise ValueError('duplicate occurrence key')
        seen.add(key)
        items.append({'occurrence':n,'internal_key':key,'team_present':bool(team),'score':score,'wickets':wickets,'overs':overs,'verified':False})
    return {'match_uuid':match_uuid,'season':season,'competition':competition,'round':round_number,'occurrences':items,'observed_count':len(items),'full_match_accepted':False,'status':'REVIEW_REQUIRED','blocking_reasons':['Each occurrence requires independently associated batting/bowling and delivery data','Match result and player attribution not yet independently reconciled']}

def candidates(text):
    return [{'wickets':int(w),'runs':int(r)} for w,r in re.findall(r'(?<!\d)(\d{1,2})\s*[-/]\s*(\d{1,3})(?!\d)',text)]

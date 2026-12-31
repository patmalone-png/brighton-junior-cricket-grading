"""Delivery-event parser preserving repeated labels for illegal deliveries."""
import re
from collections import Counter

LABEL = re.compile(r'\b(\d{1,3}\.\d{1,2})\b')

def classify(text):
    """Classify a single LI's text, never a neighbouring LI or whole over."""
    s=' '.join(text.split()).lower()
    # Match compact Play Cricket codes, e.g. 1wd and 1nb.
    wide=re.search(r'(?<!\w)(\d+)\s*(?:wd|wide|wides)\b',s)
    noball=re.search(r'(?<!\w)(\d+)\s*(?:nb|no[ -]?ball)\b',s)
    if wide:
        return {'type':'WIDE','runs':int(wide.group(1)),'legal':False,'confident':True}
    if noball:
        return {'type':'NO_BALL','runs':int(noball.group(1)),'legal':False,'confident':True}
    if re.search(r'\b(?:no run|dot ball)\b',s):
        return {'type':'DOT','runs':0,'legal':True,'confident':True}
    m=re.search(r'(?<!\w)(\d+)\s+runs?\b',s)
    if m:
        return {'type':'BAT_RUNS','runs':int(m.group(1)),'legal':True,'confident':True}
    if re.search(r'\b(?:bowled|caught|lbw|stumped|run out)\b',s):
        return {'type':'WICKET','runs':None,'legal':None,'confident':False}
    return {'type':'UNKNOWN','runs':None,'legal':None,'confident':False}

def build(rows,over=19):
    events=[]
    for row in reversed(rows):  # page displays newest first
        label=row.get('label','')
        if not re.fullmatch(rf'{over}[.]\d{{1,2}}',label):
            continue
        result=classify(row.get('text',''))
        events.append({'sequence':len(events)+1,'label':label,**result})
    counts=Counter(e['type'] for e in events)
    known=all(e['confident'] for e in events)
    total=sum(e['runs'] or 0 for e in events)
    legal=sum(e['legal'] is True for e in events)
    return {'events':events,'counts':dict(counts),'total_runs':total,'legal_deliveries':legal,
            'actual_deliveries':len(events),'all_classified':known,
            'pass_expected_over':known and len(events)==8 and legal==6 and total==4 and counts['WIDE']==1 and counts['NO_BALL']==1,
            'reference':'Expected values are from the user-provided Over 20 screenshot; not a full match reconciliation.'}

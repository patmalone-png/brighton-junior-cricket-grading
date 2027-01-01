"""Read-only occurrence evidence, without guessing unobserved innings."""
import re

def parse(labels):
    out=[]; seen=set()
    for label in labels:
        m=re.search(r'\b(1st|2nd|3rd|4th)\s+(.+?)\s+(\d{1,2})[-/](\d{1,3})\b',label,re.I)
        if not m:continue
        key=(m.group(1).lower(),m.group(2).strip().lower(),int(m.group(3)),int(m.group(4)))
        if key in seen:continue
        seen.add(key)
        out.append({'occurrence':len(out)+1,'batting_order_label':m.group(1),'team_label_present':True,'wickets':key[2],'runs':key[3],'reconciled':False})
    return {'occurrences':out,'count':len(out),'full_match_accepted':False,'status':'REVIEW_REQUIRED'}

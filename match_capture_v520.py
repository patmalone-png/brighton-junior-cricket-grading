"""Read-only candidate extraction for all displayed innings, no assumed completion."""
import re

def summarise(labels):
    result=[]
    for n,label in enumerate(labels,1):
        m=re.search(r'(?<!\d)(\d{1,2})\s*[-/]\s*(\d{1,3})(?!\d)',label)
        result.append({'occurrence':n,'score_found':bool(m),'wickets':int(m.group(1)) if m else None,'runs':int(m.group(2)) if m else None,'reconciled':False})
    return {'candidate_occurrences':result,'all_occurrences_reconciled':False,'player_attribution_verified':False,'result_verified':False}

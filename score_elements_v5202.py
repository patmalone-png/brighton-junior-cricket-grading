"""Privacy-safe score-bearing DOM element inventory, not proof of reconciliation."""
import re

def summarise(elements):
    result=[]; seen=set()
    for e in elements:
        text=e.get('text','')
        m=re.search(r'(?<!\d)(\d{1,2})\s*[-/]\s*(\d{1,3})(?!\d)',text)
        if not m:continue
        key=(int(m.group(1)),int(m.group(2)))
        if key in seen:continue
        seen.add(key)
        result.append({'wickets':key[0],'runs':key[1],'tag':e.get('tag'),'parent_tag':e.get('parent_tag'),'has_team_context':bool(e.get('team_context')),'reconciled':False})
    return {'score_elements':result,'count':len(result),'all_innings_reconciled':False,'player_uuids_verified':False,'match_result_verified':False,'status':'REVIEW_REQUIRED'}

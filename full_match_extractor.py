"""Extract score containers with neighbouring table and player-link evidence, fail closed."""
import re
from urllib.parse import urlparse

def summarise(items):
    out=[]; seen=set()
    for item in items:
        score=item.get('score','')
        m=re.fullmatch(r'\s*(\d{1,2})[-/](\d{1,3})\s*',score)
        if not m:continue
        key=(int(m.group(1)),int(m.group(2)))
        if key in seen:continue
        seen.add(key)
        out.append({'wickets':key[0],'runs':key[1],'ancestor_tags':item.get('ancestor_tags',[]),'nearby_tables':item.get('nearby_tables',0),'player_link_count':item.get('player_link_count',0),'scorecard_association_verified':False})
    return {'score_containers':out,'count':len(out),'all_occurrences_reconciled':False,'status':'REVIEW_REQUIRED'}

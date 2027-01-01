import re

def inspect(items):
    out=[];seen=set()
    for x in items:
        m=re.fullmatch(r'\s*(\d{1,2})[-/](\d{1,3})\s*',x.get('score',''))
        if not m:continue
        k=(int(m.group(1)),int(m.group(2)))
        if k in seen:continue
        seen.add(k)
        out.append({'wickets':k[0],'runs':k[1],'element_tag':x.get('tag'),'parent_tag':x.get('parent'),'team_context_found':bool(x.get('team')),'occurrence_verified':False})
    return {'candidates':out,'count':len(out),'full_match_accepted':False,'reason':'Score context does not independently establish scorecard, deliveries or player attribution.'}

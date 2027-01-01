import re
from urllib.parse import urlparse
W=re.compile(r"Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.",re.I)

def verify(rows,sections,expected_match):
    players=[]; extras=None; total=None; retirement=0; did_not_bat=0
    for row in rows:
        cells=row.get('cells',[]); links=[x for x in row.get('links',[]) if '/player/' in urlparse(x).path]
        text=' '.join(cells).lower()
        if links:
            tokens={urlparse(x).path.split('/player/')[1].split('/')[0] for x in links}
            players.append({'table':row.get('table'),'unique_link':len(tokens)==1,'uuid_format':all(bool(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',t,re.I)) for t in tokens)})
        if 'retired not out' in text:retirement+=1
        if 'did not bat' in text:did_not_bat+=1
        nums=[int(n) for c in cells for n in re.findall(r'(?<!\d)\d+(?!\d)',c)]
        if not links and 'extras' in text and nums:extras=nums[-1]
        if not links and 'total' in text and nums:total=nums[-1]
    outs={'bowler_credited':0,'run_out':0,'unparsed':0}
    for sec in sections:
        for ball in sec:
            if 'Out!' not in ball['text']:continue
            m=W.search(ball['text'])
            if not m:outs['unparsed']+=1
            elif m.group(1).lower()=='run out':outs['run_out']+=1
            else:outs['bowler_credited']+=1
    outs['total']=outs['bowler_credited']+outs['run_out']
    return {'source_total':total,'source_extras':extras,'dismissals':outs,'retired_not_out_rows':retirement,'did_not_bat_rows':did_not_bat,'linked_rows':len(players),'unique_link_rows':sum(p['unique_link'] for p in players),'uuid_link_rows':sum(p['uuid_format'] for p in players),'match_uuid':expected_match,'innings_number_verified':False,'teams_verified':False,'player_ids_verified':False,'published_wickets_verified':False}

"""Conservative player-to-performance evidence; no positional identity guesses."""
import re,hashlib
from player_identity_v58 import UUID

def audit(rows,sections,match_id,innings):
    players=[]; skipped=0
    for table_idx in sorted({r.get('table',-1) for r in rows}):
        for row_idx,row in enumerate(r for r in rows if r.get('table',-1)==table_idx):
            cells=row.get('cells') or []
            if not cells: continue
            label=cells[0].strip().lower()
            if label in ('total','extras','fall of wickets','batting','bowling') or label.startswith(('total ','extras ','fall of wickets')):skipped+=1;continue
            if not row.get('links') and len(cells)<4:skipped+=1;continue
            tokens={m.group(0).lower() for link in row.get('links',[]) for m in UUID.finditer(link)}
            identity='linked' if len(tokens)==1 else ('conflict' if len(tokens)>1 else 'provisional')
            token=next(iter(tokens)) if len(tokens)==1 else f'{innings}:{table_idx}:{row_idx}'
            players.append({'table':table_idx,'row':row_idx,'identity':identity,'reference':hashlib.sha256(f'{match_id}:{token}'.encode()).hexdigest()[:20], 'performance_attribution':'UNVERIFIED','season_aggregation_eligible':False})
    return {'innings':innings,'player_rows':len(players),'summary_rows_excluded':skipped,'linked':sum(p['identity']=='linked' for p in players),'provisional':sum(p['identity']=='provisional' for p in players),'conflicts':sum(p['identity']=='conflict' for p in players),'delivery_attempts':sum(map(len,sections)),'verified_performance_attributions':0,'attribution_verified':False,'privacy_nonblocking':True,'rows':players}

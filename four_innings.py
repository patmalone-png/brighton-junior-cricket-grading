"""Four selectable scorecard snapshots; conservative reconciliation status."""
import re,hashlib

def summarise(samples):
 out=[]
 for s in samples:
  m=re.search(r'(\d{1,2})[-/](\d{1,3})',s['label'])
  out.append({'index':s['index'],'published_wickets':int(m.group(1)) if m else None,'published_runs':int(m.group(2)) if m else None,'tables':s['tables'],'linked_player_rows':s['linked_rows'],'fingerprint':hashlib.sha256(s['signature'].encode()).hexdigest()[:16],'reconciled':False})
 return {'occurrences':out,'count':len(out),'all_reconciled':False,'status':'REVIEW_REQUIRED'}

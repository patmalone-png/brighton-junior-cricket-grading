"""Independent scorecard arithmetic per selected innings, fail closed."""
import re

def reconcile(items):
 out=[]
 for x in items:
  rows=x.get('rows',[]) or [row for table in x.get('tables',[]) for row in table]; total=None; extras=None
  for row in rows:
   cells=[str(c).strip() for c in row]
   if not cells:continue
   label=cells[0].lower()
   nums=[int(v) for v in cells[1:] if re.fullmatch(r'\d+',v)]
   if label.startswith('total') and nums:total=nums[-1]
   if label.startswith('extras') and nums:extras=nums[-1]
  out.append({'index':x['index'],'published_runs':x.get('published_runs'),'scorecard_total':total,'scorecard_extras':extras,'total_matches':total==x.get('published_runs') if total is not None else False,'ball_by_ball_reconciled':False,'player_identity_verified':False})
 return {'innings':out,'count':len(out),'all_reconciled':False,'status':'REVIEW_REQUIRED'}

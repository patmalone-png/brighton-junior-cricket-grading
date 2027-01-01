"""Evidence-based delivery selection audit, never infer successful reconciliation."""
import hashlib

def summarise(samples):
 out=[]
 for x in samples:
  out.append({'index':x['index'],'delivery_items':x['count'],'fingerprint':hashlib.sha256(x['text'].encode()).hexdigest()[:16], 'scorecard_link_verified':False,'batting_reconciled':False,'bowling_reconciled':False,'extras_reconciled':False,'wickets_reconciled':False})
 return {'occurrences':out,'count':len(out),'all_reconciled':False,'status':'REVIEW_REQUIRED'}

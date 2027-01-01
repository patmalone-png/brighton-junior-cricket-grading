"""Privacy-safe read-only fieldset inventory."""
def summarise(items):
    return {'fieldsets':len(items),'controls':[{'inputs':x.get('inputs',0),'checked':x.get('checked',0),'labels':x.get('labels',0),'score_labels':x.get('score_labels',0)} for x in items],'switching_tested':False,'scorecard_changed':None,'status':'REVIEW_REQUIRED'}

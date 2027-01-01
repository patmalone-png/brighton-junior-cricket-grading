from per_innings_reconcile import reconcile
x=reconcile([{'index':0,'published_runs':96,'rows':[['Extras','34'],['Total','20','4','80','96']]}])
assert x['innings'][0]['total_matches'] and x['innings'][0]['scorecard_extras']==34
assert not x['all_reconciled']
print('Per-innings arithmetic test passed')

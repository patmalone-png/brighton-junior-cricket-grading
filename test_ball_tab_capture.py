from ball_tab_capture import summarise
r=summarise([{'index':0,'count':2,'text':'a'},{'index':1,'count':3,'text':'b'}])
assert r['distinct_content'] and r['all_have_deliveries'] and not r['numerically_reconciled']
print('Ball tab capture test passed')

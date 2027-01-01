from delivery_level import summarise
x=summarise([{'index':0,'count':142,'text':'sample'}])
assert x['occurrences'][0]['delivery_items']==142 and not x['all_reconciled']
print('Delivery-level evidence test passed')

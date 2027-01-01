from switch_probe import report
x=report([{'index':0,'score':'3/96','table':'a'},{'index':1,'score':'5/82','table':'b'}],0)
assert x['options'][1]['changed_from_original'] and not x['options'][0]['changed_from_original']
print('Switch probe passed')

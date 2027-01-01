from score_elements_v5202 import summarise
r=summarise([{'text':'3-96','tag':'span'},{'text':'5-82','tag':'div'},{'text':'3-96','tag':'p'}])
assert r['count']==2 and not r['all_innings_reconciled']
print('V5.20.2 tests passed')

from four_innings import summarise
x=summarise([{'index':0,'label':'1st MCK 3-96','tables':3,'linked_rows':23,'signature':'a'}])
assert x['count']==1 and x['occurrences'][0]['published_runs']==96 and not x['all_reconciled']
print('Four innings snapshot test passed')

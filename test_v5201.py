from occurrences_v5201 import parse
x=parse(['1st MCK 3-96','1st BRI 5-82','2nd BRI 5-83','2nd MCK 5-77'])
assert x['count']==4 and not x['full_match_accepted']
assert parse(['1st MCK 3-96','1st MCK 3-96'])['count']==1
print('V5.20.1 passed')

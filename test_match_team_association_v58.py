from match_team_association_v58 import associate
labels=['1st MCK\n3-96','1st BRI\n5-82','2nd BRI\n5-83','2nd MCK\n5-77']
r=associate(labels)
assert r['verified'] and [x['runs'] for x in r['innings']]==[96,82,83,77]
assert not associate(labels[:3])['verified']
assert not associate([labels[0]]*4)['verified']
print('Team association tests passed')

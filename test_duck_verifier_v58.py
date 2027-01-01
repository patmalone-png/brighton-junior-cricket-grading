from duck_verifier_v58 import published_runs
assert published_runs(None,['Isaac','run out','🦆','9'])==0
assert published_runs(None,['Montgomery','run out','duck','2'])==0
assert published_runs(None,['Unknown','','','2']) is None
assert published_runs(5,['Known','','🦆','2'])==5
print('Duck verifier regression tests passed')

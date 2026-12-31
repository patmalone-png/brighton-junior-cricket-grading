from reconcile_v48 import parse,score_value,compare
assert score_value('🦆')==0
assert score_value('4')==4
assert parse('Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed')[1]==0
assert parse('Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed')[1]==1
balls=['J Taylor to L Liyanage : 4 runs','Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed','F Skurrie to I Azar : No Run']
table=[['Name','How out','R','B'],['Laken Liyanage','run out','4','5'],['Isaac Azar','run out','🦆','9']]
r=compare(balls,table)
assert r['exact']==2,r
print('V4.8 synthetic duck/run-out reconciliation passed')

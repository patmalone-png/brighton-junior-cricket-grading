from reconcile_v46 import parse
assert parse({'text':'F Skurrie to F Wilson : 1 run'})['runs']==1
assert parse({'text':'Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed'})['runs']==1
assert parse({'text':'Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed\nR 4 B 5'})['runs'] is None
print('V4.6 synthetic regression passed')

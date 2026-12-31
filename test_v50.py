from reconcile_v50 import score,compare
assert score('',True,True)==0
assert score('',True,False) is None
assert score('',False,True) is None
assert score('7*')==7
balls=['J Taylor to L Liyanage : 4 runs','Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed','F Skurrie to I Azar : No Run']
rows=[{'name':'Laken Liyanage','runs_text':'4','has_svg':False,'did_bat':True},{'name':'Isaac Azar','runs_text':'','has_svg':True,'did_bat':True}]
assert compare(balls,rows)['exact']==2
print('V5.0 synthetic reconciliation passed')

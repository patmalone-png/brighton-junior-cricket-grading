from fielding_attribution_v2 import audit
rows=[{'table':2,'cells':['William Riewoldt','0','1','0'],'links':[]},{'table':2,'cells':['Darcy Judd','1','0','0'],'links':[]},{'table':2,'cells':['William Borthwick','0','1','0'],'links':[]}]
fow=['Laken Liyanage (run out (W Riewoldt))','Harrison Parkin (c: D Judd b: W Riewoldt)','Isaac Azar (run out (W Borthwick))']
r=audit(rows,fow,'match',0)
assert [x['scorecard_fow_agree'] for x in r['fielders']]==[True,True,True]
assert not r['complete'] # no linked UUIDs
print('Fielding scorecard and fall-of-wickets fixture passed')

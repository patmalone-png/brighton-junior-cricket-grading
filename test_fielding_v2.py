from fielding_attribution_v2 import audit
rows=[{'table':2,'cells':['William Riewoldt','0','1','0'],'links':[]},{'table':2,'cells':['Darcy Judd','1','0','0'],'links':[]},{'table':2,'cells':['William Borthwick','0','1','0'],'links':[]}]
fow=['Laken Liyanage (run out (W Riewoldt))','Harrison Parkin (c: D Judd b: W Riewoldt)','Isaac Azar (run out (W Borthwick))']
r=audit(rows,fow,'match',0)
assert [x['scorecard_fow_agree'] for x in r['fielders']]==[True,True,True]
assert not r['complete'] # no linked UUIDs
print('Fielding scorecard and fall-of-wickets fixture passed')

rows2=[{'table':2,'cells':['Fletcher Wilson','0','1','0'],'links':[]},{'table':2,'cells':['Oscar Reed','0','1','0'],'links':[]}]
r2=audit(rows2,['Thomas Legudi (run out (F Wilson, O Reed))'],'match',1)
assert [x['scorecard_fow_agree'] for x in r2['fielders']]==[True,True]
assert not r2['unresolved_events']

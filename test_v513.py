from row_links_v513 import summarise
r=summarise([{'links':['/player/a']},{'links':['/player/a','/player/b']},{'links':[]}])
assert r['scorecard_rows']==3 and r['rows_with_player_links']==2 and r['rows_with_multiple_distinct_links']==1
print('V5.13 row association tests passed')

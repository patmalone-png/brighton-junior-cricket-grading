from tab_mapping_v5193 import analyse
r=analyse([{'tab_content':'first','id':'panel1','aria_labelledby':'tab1','tables':3}])
assert r['panel_count']==1 and r['table_counts']==[3] and not r['innings_identity_verified']
print('V5.19.3 tab mapping passed')

from fieldset_probe import summarise
r=summarise([{'inputs':2,'checked':1,'labels':2,'score_labels':2}])
assert r['fieldsets']==1 and not r['switching_tested']
print('Fieldset probe test passed')

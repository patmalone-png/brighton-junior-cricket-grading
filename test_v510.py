from rules_v510 import Rules,assess_end,retirement_due
from source_v510 import match_id,extract_summary
assert assess_end(87,3,97,96,True)['valid_end_reason']=='TARGET_REACHED'
assert assess_end(87,3,97,96,True,True)['valid_end_reason'] is None
assert assess_end(87,10,50)['valid_end_reason']=='ALL_OUT'
assert assess_end(120,3,50)['valid_end_reason']=='OVERS_COMPLETE'
assert assess_end(87,3,50)['overs_recorded']=='14.3'
assert retirement_due(29,4,30)
assert not retirement_due(33,1,30)
assert extract_summary('Total: 96/2')['published_total']==96
assert match_id('https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/example')
print('V5.10 rules and source tests passed')

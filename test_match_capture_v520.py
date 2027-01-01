from match_capture_v520 import summarise
r=summarise(['1st MCK 3-96','1st BRI 5-82','2nd BRI 5-83','2nd MCK 5-77'])
assert len(r['candidate_occurrences'])==4
assert not r['all_occurrences_reconciled']
print('Match capture tests passed')

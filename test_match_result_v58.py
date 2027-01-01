from match_result_v58 import verify
assert not verify('',[])['verified']
assert not verify('Brighton won by 4 runs',[{'total_matches':True}]*4,['Brighton','McKinnon'])['verified']
assert verify('Match drawn',[])['result_type']=='DRAW'
print('Result gate tests passed')

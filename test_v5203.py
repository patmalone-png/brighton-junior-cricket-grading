from score_context_v5203 import inspect
x=inspect([{'score':'3-96','tag':'div','parent':'header'},{'score':'5-82','tag':'div','parent':'div'},{'score':'3-96'}])
assert x['count']==2 and not x['full_match_accepted']
print('V5.20.3 passed')

from verify_v518 import inspect
r=inspect([{'links':['/player/2ccc443e-3d7e-45af-bb4e-e435d7fad17a/oscar-reed']}], 'McKinnon 3/96')
assert r['published_wickets_verified'] and not r['player_identity_verified']
print('V5.18 tests passed')

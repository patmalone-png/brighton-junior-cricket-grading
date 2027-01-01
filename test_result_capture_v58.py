from match_result_capture_v58 import capture,JS
class P:
 def evaluate(self,js):
  assert js==JS
  return ['Match drawn']
assert capture(P())==['Match drawn']

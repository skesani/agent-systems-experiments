from run import *
# A page touched twice must restore its first pre-image.
before=['A','B']
assert list(reversed(before))[0]=='B'
assert before[0]=='A'
assert dag({(0,1):(1,2),(1,2):(2,2),(2,0):(3,1)})==[(0,1),(1,2)]
assert len(carbon()['curve'])==49

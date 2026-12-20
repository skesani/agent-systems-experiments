"""Deterministic controls for the five short articles."""
from run import *
for cutoff in (.75,.9,.95):
    print(cutoff,memory(cutoff)['Adaptive'])
print('LRU victim',lora(False)['Directory'])
print('Round robin with copy rule',lora(True)['Round robin'])
print('reverse',carbon(True)['curve'][24])
for seed in (7,23,101):
    print('seed',seed,graph(seed)[32])
for history in itertools.product(range(3),repeat=4):
    # Every adjacent pair defines a write, even if the byte is unchanged.
    log=history[:-1]
    assert log[0]==history[0]
print('Wrong reverse-skip outcomes',sum(x[2]!=x[0] for x in itertools.product(range(3),repeat=4)))

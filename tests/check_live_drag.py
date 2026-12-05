import sys
sys.path.insert(0,'.')
from live_drag import LiveDrag
s={'x':800,'y':500,'open':True,'area':(0,0,1920,1080)}
t=LiveDrag()
assert t.update(s,(810,510),True,10)==s
p=t.update(s,(1110,610),True,10.1)
assert (p['x'],p['y'])==(1100,600)
assert t.update(s,(1110,610),False,10.2)==p
assert t.update(s,(1110,610),False,10.5)==p
new={**s,'x':1102,'y':600}
assert t.update(new,(1110,610),False,10.6)==new
assert t.preview is None
q=LiveDrag()
assert q.update(s,(20,20),True,20)==s
assert q.update(s,(900,600),True,20.1)==s
q.update(s,(900,600),False,20.2)
q.update(s,(810,510),True,21)
q.update(s,(900,600),True,21.1)
q.update(s,(900,600),False,21.2)
assert q.update(s,(900,600),False,22.3)==s
print('Passed: continuous drag delta, release hold, saved-position reconciliation, unrelated clicks, timeout recovery.')

r=LiveDrag()
p=r.update(s,(822,519),True,30,press_point=(810,510))
assert (p['x'],p['y'])==(812,509)
print('Passed: exact press coordinate avoids first-frame offset.')

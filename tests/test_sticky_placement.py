import unittest
from pet_position import sticky_placement,chat_shell,placement_obstacles

class StickyTests(unittest.TestCase):
    def test_moves_exactly_with_pet_while_space_is_clear(self):
        state=dict(x=1900,y=600,area=(0,0,3840,1600),placement='bottom-start')
        p,anchor=sticky_placement(state,(350,300),(-401,-232))
        for delta in range(1,151):
            moved={**state,'x':state['x']+delta,'y':state['y']+delta}
            q,anchor=sticky_placement(moved,(350,300),(-401,-232),anchor)
            self.assertEqual(q,(p[0]+delta,p[1]+delta))

    def test_edge_reposition_does_not_snap_back_on_release(self):
        state=dict(x=100,y=300,area=(0,0,3840,1600),placement='bottom-start')
        p,anchor=sticky_placement(state,(350,300),(-401,-232))
        for x in range(100,950,10):
            moved={**state,'x':x}
            q,anchor=sticky_placement(moved,(350,300),(-401,-232),anchor)
            self.assertEqual(q[0]-x,p[0]-100)
        released,_=sticky_placement(moved,(350,300),(-401,-232),anchor)
        self.assertEqual(released,q)

    def test_midpoint_flip_rechecks_native_pill_collision(self):
        state=dict(x=4300,y=700,area=(3840,-214,4920,1706),placement='bottom-start')
        p,anchor=sticky_placement(state,(350,300),(52,-248))
        state={**state,'y':800,'placement':'top-start'}
        p,anchor=sticky_placement(state,(350,300),(52,-248),anchor)
        l,t,r,b=chat_shell(p,(350,300),state['x']+56)
        for ol,ot,orr,ob in placement_obstacles(state):
            self.assertTrue(r+8<=ol or l>=orr+8 or b+8<=ot or t>=ob+8)

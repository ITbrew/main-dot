import unittest
from live_drag import drag_layout
from pet_position import placement,placement_obstacles,chat_shell

class DragLayoutTests(unittest.TestCase):
    def test_drag_changes_activity_direction_before_release(self):
        area=(3840,-214,4920,1706)
        origin=dict(x=4200,y=0,area=area,placement='bottom-start',open=True)
        for y in range(-174,1500,25):
            state=drag_layout({**origin,'y':y},area,area)
            expected='bottom' if y+60.5<746 else 'top'
            self.assertTrue(state['placement'].startswith(expected))
            pos=placement(state,(350,300),(52,-248))
            l,t,r,b=chat_shell(pos,(350,300),state['x']+56)
            for ol,ot,orr,ob in placement_obstacles(state):
                self.assertTrue(r+8<=ol or l>=orr+8 or b+8<=ot or t>=ob+8)

    def test_cross_monitor_uses_new_monitor_midpoint(self):
        origin=dict(x=4200,y=700,area=(0,0,3840,1600),placement='top-end')
        state=drag_layout(origin,(3840,-214,4920,1706),(3840,-214,4920,1706))
        self.assertEqual(state['placement'],'top-start')
        self.assertEqual(state['area'],(3840,-214,4920,1706))

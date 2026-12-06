import unittest
from pet_position import placement
from window_link import dialogue_position


class NearestPlacementTests(unittest.TestCase):
    def test_portrait_edge_switches_to_roomier_side(self):
        state = dict(x=4138, y=1160, area=(3840,-214,4920,1706),
                     placement='top-start')
        self.assertEqual(placement(state,(350,300),(-401,-232)),(4278,1154))

    def test_monitor_zones(self):
        for area,offset in (((0,0,3840,1600),(-401,-232)),
                            ((3840,-214,4920,1706),(52,-248))):
            for fx in (0,.5,1):
                for fy in (0,.5,1):
                    x=round(area[0]+fx*(area[2]-area[0]-112))
                    y=round(area[1]+fy*(area[3]-area[1]-166))
                    for direction in ('top-start','bottom-start'):
                        for h in (300,328,334,362,460):
                            with self.subTest(area=area,zone=(fx,fy),height=h,direction=direction):
                                state=dict(x=x,y=y,area=area,placement=direction)
                                px,py=placement(state,(350,h),(offset[0],offset[1]-(h-300)))
                                self.assertTrue(area[0]+12<=px<=area[2]-350-12)
                                self.assertTrue(area[1]+12<=py<=area[3]-h-12)
                                li,ri=(2,24) if px+175<x+56 else (24,2)
                                shell=(px+li,py+2,px+350-ri,py+h-2)
                                lane_left=max(area[0],min(x-129,area[2]-370))
                                lane=(lane_left,y+150,lane_left+370,area[3]) if direction.startswith('bottom') else (lane_left,area[1],lane_left+370,y-12)
                                boxes=[(x,y,x+112,y+121),(x-44,y+126,x+156,y+166)]
                                if lane[3]>lane[1]:
                                    boxes.append(lane)
                                for l,t,r,b in boxes:
                                    self.assertTrue(shell[2]+8<=l or shell[0]>=r+8 or
                                                    shell[3]+8<=t or shell[1]>=b+8)

    def test_edge_flip_restores_preferred_side_when_space_returns(self):
        for area in ((0,0,3840,1600),(3840,-214,4920,1706)):
            state=dict(x=area[0]+100,y=area[1]+500,area=area,placement='bottom-start')
            pos=placement(state,(350,300),(-401,-232))
            self.assertGreater(pos[0]+175,state['x']+56)
            state['x']=area[0]+600
            pos=placement(state,(350,300),(-401,-232))
            self.assertLess(pos[0]+175,state['x']+56)
            state['x']=area[2]-200
            pos=placement(state,(350,300),(52,-248))
            self.assertLess(pos[0]+175,state['x']+56)

    def test_activity_shifted_inward_at_portrait_edge(self):
        state=dict(x=3888,y=1393,area=(3840,-214,4920,1706),placement='top-start')
        x,y=placement(state,(350,300),(52,-248))
        # The native pill is clamped against the monitor's left edge.
        # Chat must clear its entire inward-shifted width, including shadow.
        self.assertTrue(x+24>=3840+370+8 or y+2>=1393-12+8)

    def test_top_edge_puts_face_near_top_of_chat(self):
        for h in (300,334,460):
            state=dict(x=1900,y=8,area=(0,0,3840,1600),placement='bottom-start')
            x,y=placement(state,(350,h))
            self.assertLessEqual(abs(y-(state['y']+20)),12)
            self.assertLess(x+175,state['x']+56)

    def test_bottom_edge_keeps_composer_above_taskbar(self):
        for h in (300,334,460):
            state=dict(x=1900,y=1400,area=(0,0,3840,1600),
                       work_area=(0,0,3840,1536),placement='top-start')
            x,y=placement(state,(350,h),(-401,100))
            self.assertLessEqual(y+h,1524)
            self.assertGreaterEqual(y,12)
            self.assertLessEqual(abs(y+h-(state['y']+121)),12)

    def test_far_saved_offset_does_not_leave_chat_detached(self):
        state=dict(x=1900,y=600,area=(0,0,3840,1600),placement='bottom-start')
        x,y=placement(state,(350,300),(-800,-232))
        self.assertEqual(x+350-24,state['x']-8)
        self.assertLess(abs(y+300-65-(state['y']+60)),12)

    def test_clear_preference_is_preserved(self):
        self.assertEqual(dialogue_position((300,200),(350,300),
                         (0,0,1920,1080),(800,100,1170,700)),(300,200))

    def test_all_fitting_lanes_are_considered(self):
        for area in ((0,0,3840,1600),(3840,-214,4920,1706)):
            for height in (300,328,334,362,460):
                for dx in range(0,area[2]-area[0]-350,90):
                    for dy in range(0,area[3]-area[1]-height,110):
                        x,y=area[0]+dx,area[1]+dy
                        lane=(area[0]+360,area[1],area[0]+730,area[1]+700)
                        result=dialogue_position((x,y),(350,height),area,lane)
                        rx,ry=result
                        self.assertTrue(area[0]<=rx<=area[2]-350)
                        self.assertTrue(area[1]<=ry<=area[3]-height)
                        self.assertTrue(rx+350+10<=lane[0] or rx>=lane[2]+10
                                        or ry+height+10<=lane[1] or ry>=lane[3]+10)


if __name__ == '__main__':
    unittest.main()

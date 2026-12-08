import unittest
from live_drag import LiveDrag


class DragOriginTests(unittest.TestCase):
    def test_covering_window_click_cannot_become_pet_drag(self):
        state={'x':100,'y':100,'open':True}
        drag=LiveDrag()
        drag.update(state,(150,150),True,now=1,allow_start=False)
        result=drag.update(state,(180,190),True,now=2,allow_start=True)
        self.assertEqual(result,state)
        self.assertIsNone(drag.preview)

    def test_native_press_after_release_can_drag(self):
        state={'x':100,'y':100,'open':True}
        drag=LiveDrag()
        drag.update(state,(150,150),True,now=1,allow_start=False)
        drag.update(state,(150,150),False,now=2)
        drag.update(state,(150,150),True,now=3,allow_start=True)
        result=drag.update(state,(180,190),True,now=4)
        self.assertEqual((result['x'],result['y']),(130,140))

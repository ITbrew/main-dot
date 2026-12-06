import unittest
from speech_tail import tail_points

class SpeechTailTests(unittest.TestCase):
    def test_screenshot_gap_points_at_face(self):
        pet=dict(x=4699,y=-77,area=(3840,-214,4920,1706),placement='bottom-end')
        points=tail_points((4216,-57),(350,300),pet)
        self.assertIsNotNone(points)
        self.assertEqual(points[1],(4707,-17))
        self.assertEqual(points[0][0],4541)

    def test_close_bubble_uses_existing_small_tail(self):
        pet=dict(x=800,y=500,area=(0,0,3840,1600),placement='bottom-start')
        self.assertIsNone(tail_points((480,300),(350,300),pet))

    def test_actual_tk_tail_survives_fractional_placement_and_drag(self):
        import tkinter as tk
        from speech_tail import SpeechTail
        root=tk.Tk()
        root.geometry('1x1')
        tail=SpeechTail(root)
        try:
            pet=dict(x=4699,y=-77,area=(3840,-214,4920,1706),placement='bottom-end',open=True)
            for dx in (0,.5,1,45,0):
                moving={**pet,'x':pet['x']+dx}
                tail.update((4216.0+dx,-57.0),(350,300),moving)
                root.update_idletasks()
                self.assertEqual(tail.window.state(),'normal')
                self.assertIsNotNone(tail.signature)
                self.assertTrue(all(isinstance(v,int) for point in tail.signature for v in point))
            root.withdraw()
            tail.update((4216,-57),(350,300),pet)
            self.assertEqual(tail.window.state(),'withdrawn')
        finally:
            root.destroy()

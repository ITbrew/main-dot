import unittest
from drag_gesture import intentional_drag


class DragGestureTests(unittest.TestCase):
    def test_click_and_small_pointer_jitter_do_not_drag(self):
        self.assertFalse(intentional_drag((100, 200), (100, 200)))
        self.assertFalse(intentional_drag((100, 200), (103, 197)))

    def test_drag_works_in_each_direction_and_negative_coordinates(self):
        for point in [(-195, -100), (-205, -100), (-200, -95), (-200, -105)]:
            self.assertTrue(intentional_drag((-200, -100), point))

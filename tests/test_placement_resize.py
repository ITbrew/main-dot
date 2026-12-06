import unittest
from pet_position import display_key, placement, saved_offset


class ResizePlacementTests(unittest.TestCase):
    def test_menu_and_attachments_do_not_push_chat_sideways(self):
        state = {'x': 4500, 'y': 100, 'area': (3840, -214, 4920, 1706),
                 'placement': 'bottom-end'}
        link = {'monitor_offsets': {display_key(state): [-416, -235]}}
        baseline = placement(state, (350, 300), saved_offset(state, link, 300))
        for height in (328, 334, 362):
            pos = placement(state, (350, height), saved_offset(state, link, height))
            self.assertEqual(pos[0], baseline[0])
            self.assertEqual(pos[1] + height, baseline[1] + 300)

    def test_offset_saved_while_expanded_uses_its_original_height(self):
        state = {'area': (0, 0, 3840, 1600)}
        link = {'monitor_offsets': {display_key(state): [-400, -395]},
                'monitor_offset_heights': {display_key(state): 460}}
        self.assertEqual(saved_offset(state, link, 300), (-400, -235))
        self.assertEqual(saved_offset(state, link, 460), (-400, -395))


if __name__ == '__main__':
    unittest.main()

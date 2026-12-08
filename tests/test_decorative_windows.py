import tkinter as tk
import unittest
import window_link
from speech_tail import SpeechTail
from chat_toggle import ChatToggle

class DecorationTests(unittest.TestCase):
    def test_tail_and_tooltip_ignore_mouse_without_disabling_message_button(self):
        root=tk.Tk();root.geometry('1x1');root.update_idletasks()
        tail=SpeechTail(root)
        toggle=ChatToggle(root,lambda:None)
        try:
            state=dict(x=4699,y=-77,area=(3840,-214,4920,1706),placement='bottom-end',open=True)
            tail.update((4216,-57),(350,300),state)
            toggle.enter()
            for window in (tail.window,toggle.tip):
                handle=window_link.root_window(window.winfo_id())
                flags=window_link.u.GetWindowLongPtrW(handle,-20)
                self.assertEqual(flags&(0x08000000|0x20|0x80000),0x08000000|0x20|0x80000)
            handle=window_link.root_window(toggle.window.winfo_id())
            self.assertFalse(window_link.u.GetWindowLongPtrW(handle,-20)&0x20)
        finally:
            root.destroy()

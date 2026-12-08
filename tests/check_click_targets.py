import sys,tkinter as tk
from pathlib import Path
sys.path.insert(0,str(Path('.').resolve()))
from chat_toggle import ChatToggle
from live_drag import LiveDrag
root=tk.Tk();root.withdraw();hits=[]
button=ChatToggle(root,lambda:hits.append('message'))
button.window.deiconify();root.update()
try:
    for left in (True,False):
        button.draw(left);root.update_idletasks()
        icon=20 if left else 40
        join=50 if left else 10
        before=len(hits)
        button.canvas.event_generate('<Button-1>',x=join,y=20)
        root.update()
        assert len(hits)==before,'Joining strip activated message'
        button.canvas.event_generate('<Button-3>',x=icon,y=20)
        root.update()
        assert len(hits)==before,'Right-click activated message'
        button.canvas.event_generate('<Button-1>',x=icon,y=20)
        root.update()
        assert len(hits)==before+1,'Message icon failed'
    state=dict(x=800,y=500,area=(0,0,1920,1080),open=True)
    for offset in (121,125,126,145,166):
        drag=LiveDrag()
        drag.update(state,(856,500+offset),True,1)
        moved=drag.update(state,(876,520+offset),True,1.1)
        assert moved==state and drag.preview is None,'Feet/toolbar click became pet drag'
    drag=LiveDrag()
    drag.update(state,(856,560),True,2)
    moved=drag.update(state,(876,580),True,2.1)
    assert (moved['x'],moved['y'])==(820,520)
finally:
    root.destroy()
print('PASS: both message-button sides, decorative joins, right-clicks, five feet/toolbar positions, and pet-face drag. Native Codex clicks were not automated.')

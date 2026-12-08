import runpy
import tempfile
import pathlib
import json
import time
import sys
import sqlite3
sys.path.insert(0, str(pathlib.Path('.').resolve()))

m = runpy.run_path('./companion.pyw', run_name='check')
cls = m['Companion']
g = cls.__init__.__globals__
with tempfile.TemporaryDirectory() as tmp:
    base = pathlib.Path(tmp)
    rollout = base / 'log.jsonl'
    rollout.write_text('')
    g['BASE'] = base
    state_db=base/'pet-state.sqlite'
    g['CONFIG'] = {'rollout': str(rollout),'pet_state_db':str(state_db)}
    pos = g['pet_placement']({'x':917,'y':495,'area':(0,0,3840,1600),
                             'placement':'bottom-start'},(350,300))
    assert pos == (583,315), pos
    assert pos[0]+350-24 == 917-8
    assert abs(pos[1]+300-65-(495+60)) <= 8
    assert pos[1]+300 < 495+150  # Clears the activity pills below.
    # Portrait monitor: activity above, dialogue close beside the face and below pills.
    portrait={'x':4302,'y':1001,'area':(3840,-214,4920,1706),'placement':'top-start'}
    portrait_pos=g['pet_placement'](portrait,(350,300))
    assert portrait_pos == (3924,995),portrait_pos
    assert portrait_pos[0]+350-24+8 <= portrait['x']
    assert portrait_pos[1]+2 >= portrait['y']-12+8
    assert 3840 <= portrait_pos[0] and portrait_pos[0]+350 <= 4920
    old_override={'kind':'pet-position','dx':-402,'dy':-226}
    assert g['saved_offset'](portrait,old_override) is None
    display_override={'monitor_offsets':{g['display_key'](portrait):[-400,-80]}}
    assert g['saved_offset'](portrait,display_override)==(-400,-80)
    assert g['saved_offset']({'area':(0,0,3840,1600)},display_override) is None
    # Composer grows for attachments, but the tail must stay at the same face height.
    large=g['pet_placement']({'x':917,'y':495,'area':(0,0,3840,1600),
                              'placement':'bottom-start'},(350,328))
    assert abs(large[1]+328-65-555) <= 8
    g['queue_message'] = lambda text: 'queued for test'
    root = m['tk'].Tk()
    app = cls(root)
    root.update()
    root.update_idletasks()
    assert not hasattr(app,'send')
    assert app.entry.winfo_width() >= 200, app.entry.winfo_width()
    assert not app.tools_bar.winfo_manager()
    app.toggle_tools()
    root.update_idletasks()
    assert app.tools_bar.winfo_manager() == 'pack'
    assert app.entry.winfo_height() >= 30
    app.toggle_tools()
    root.update_idletasks()
    assert not app.tools_bar.winfo_manager()
    # Follow the app's actual saved pet coordinates, not the overlay HWND.
    with sqlite3.connect(state_db) as db:
        db.execute('CREATE TABLE settings(scope TEXT,key TEXT,value TEXT)')
        pet_data={'x':800,'y':500,'displayBounds':{'x':0,'y':0,'width':1920,'height':1080}}
        db.executemany('INSERT INTO settings VALUES (?,?,?)',[
            ('global','electron-avatar-overlay-bounds',json.dumps(pet_data)),
            ('global','electron-avatar-overlay-open','true')])
    db.close()
    assert app.attach_saved_pet()
    app.message_toggle.update_position(app.pet_tracker.read())
    toggle_rect=m['window_link'].rectangle(m['window_link'].root_window(app.message_toggle.window.winfo_id()))
    assert toggle_rect[1]==pet_data['y']+121+4+1, toggle_rect
    app.message_toggle.compact=False
    # End cap fills exactly the exterior of the native 20px-radius end.
    import math
    for on_left in (True,False):
        app.message_toggle.draw(on_left)
        rows=app.message_toggle.canvas.find_withtag('base')
        assert len(rows)==40
        for y,item in enumerate(rows):
            x1,y1,x2,y2=app.message_toggle.canvas.coords(item)
            arc=math.sqrt(400-(y+0.5-20)**2)
            end=60 if y<10 or y>=30 else 50
            expected=(math.floor(20-arc),end) if on_left else (60-end,math.ceil(40+arc))
            assert abs(x1-expected[0])<0.001 and abs(x2-expected[1])<0.001
            assert y1==y and y2==y+1
        before=[app.message_toggle.canvas.itemcget(item,'fill') for item in rows]
        app.message_toggle.enter()
        assert before==[app.message_toggle.canvas.itemcget(item,'fill') for item in rows]
        app.message_toggle.leave()
    app.entry.insert('1.0','keep this draft')
    app.hide_button.invoke()
    root.update_idletasks()
    assert root.state()=='withdrawn'
    assert app.message_toggle.window.state()=='normal'
    app.toggle_chat()
    root.update_idletasks()
    assert root.state()=='normal'
    assert app.entry.get('1.0','end-1c')=='keep this draft', repr(app.entry.get('1.0','end-1c'))
    app.entry.delete('1.0','end')
    first_position=app.pinned_position
    with sqlite3.connect(state_db) as db:
        pet_data['x']+=100
        pet_data['y']+=60
        db.execute('UPDATE settings SET value=? WHERE key=?',
                   (json.dumps(pet_data),'electron-avatar-overlay-bounds'))
    db.close()
    app.pet_tracker.read(force=True)
    app.follow_saved_pet()
    assert app.pinned_position == (first_position[0]+100,first_position[1]+60)
    assert json.loads((base/'pet-link.json').read_text())['kind']=='pet-position'
    app.pick_pet()  # Deliberately unlink for the independent-position tests.
    # A native move must survive Tk resizing; preserve signed multi-monitor coords.
    app.show()
    window_api = g['window_link']
    # Geometric selection must find a click-through pet instead of its large parent.
    assert window_api.select_pet_candidate((700,250),[
        (1,(0,0,1920,1080)), (2,(650,190,750,310)), (3,(500,80,900,170))]) == 2
    assert window_api.select_pet_candidate((700,250),[(1,(0,0,1920,1080))]) is None
    assert window_api.select_pet_candidate((-700,250),[(4,(-750,190,-650,310))]) == 4
    own_handle = window_api.root_window(root.winfo_id())
    original_pos = window_api.rectangle(own_handle)[:2]
    app.move_to(-500, 80)
    app.toggle_size()
    root.update_idletasks()
    assert window_api.rectangle(own_handle)[:2] == (-500,80)
    # Simulate focus/OS drift: it must not become the new saved position.
    window_api.move_companion(own_handle,100,100)
    app.enforce_position()
    app.save_position()
    assert window_api.rectangle(own_handle)[:2] == (-500,80)
    assert json.loads((base/'window.json').read_text()) == {'x':-500,'y':80}
    app.entry.insert('1.0','typing should not move me')
    root.update()
    app.poll()
    root.update_idletasks()
    assert window_api.rectangle(own_handle)[:2] == (-500,80)
    app.entry.delete('1.0','end')
    app.save_position()
    assert json.loads((base/'window.json').read_text()) == {'x':-500,'y':80}
    app.toggle_size()
    assert window_api.rectangle(own_handle)[:2] == (-500,80)
    app.move_to(*original_pos)
    root.withdraw()
    app.entry.insert('1.0', 'delivery test')
    app.submit()
    time.sleep(.05)
    app.poll()
    assert app.waiting
    assert app.entry.get('1.0', 'end-1c') == ''
    rows = [
        {'type':'response_item', 'payload':{'role':'user','type':'message','content':[{'type':'input_text','text':'delivery test'}]}},
        {'type':'response_item', 'payload':{'role':'assistant','type':'message','phase':'final_answer','content':[{'type':'output_text','text':'Received your message.'}]}},
        {'type':'event_msg', 'payload':{'type':'task_complete'}}
    ]
    rollout.write_text('\n'.join(map(json.dumps, rows))+'\n')
    app.poll()
    assert not app.waiting
    transcript = app.history.transcript()
    assert 'You\ndelivery test' in transcript
    assert 'Dot\nReceived your message.' in transcript
    assert transcript.count('delivery test') == 1, transcript
    app.history.render()
    own_bubble = next(item for item,msg in app.history.item_messages.items()
                      if msg['who']=='You' and app.history.type(item)=='polygon')
    reply_bubble = next(item for item,msg in app.history.item_messages.items()
                        if msg['who']=='Dot' and app.history.type(item)=='polygon')
    assert app.history.bbox(own_bubble)[2] > app.history.bbox(reply_bubble)[2]
    assert app.history.itemcget(own_bubble,'fill') == '#3b3b3b'
    assert app.history.itemcget(reply_bubble,'fill') == '#292929'
    assert app.history.cget('bg') == '#181818'
    assert app.status.get() == 'Reply below · Enter to send'
    root.deiconify()
    app.append('Codex', '\n'.join(f'Conversation line {i}' for i in range(60)))
    root.update()
    root.update_idletasks()
    assert app.history.yview()[1] > .995, app.history.yview()
    app.history.yview_moveto(0)
    app.record_scroll()
    assert not app.follow_bottom
    old_top = app.history.canvasy(0)
    app.append('Codex', 'A new reply while reading earlier messages.')
    root.update_idletasks()
    assert app.history.canvasy(0) == old_top
    assert app.latest_button.winfo_manager() == 'pack'
    app.jump_latest()
    root.update_idletasks()
    assert app.history.yview()[1] > .995
    assert 'delivery test' in app.history.transcript()
    assert 'A new reply while reading' in app.history.transcript()
    root.withdraw()
    # Exercise image paste without reading the user's actual clipboard.
    clipboard_original = g['ImageGrab'].grabclipboard
    g['ImageGrab'].grabclipboard = lambda: g['Image'].new('RGB', (24,16), '#c7dadb')
    assert app.paste() == 'break'
    g['ImageGrab'].grabclipboard = clipboard_original
    assert len(app.attachments) == 1
    original_picker = g['window_link'].under_pointer
    def broken_picker():
        raise ValueError('Test: no compact pet window')
    g['window_link'].under_pointer = broken_picker
    app.pick_countdown(0)
    app.status.set('Reply below · Enter to send')
    assert 'Attachment failed' in app.link_status.get()
    assert json.loads((base/'attachment-diagnostic.json').read_text())['result'] == 'failed'
    g['window_link'].under_pointer = original_picker
    # Follow behavior is checked against simulated target coordinates, not other apps.
    link = g['window_link']
    originals = {key: getattr(link, key) for key in
                 ('available','visible','rectangle','root_window','work_area','move_companion','activity_bounds')}
    moves = []
    original_toggle_update=app.message_toggle.update_position
    app.message_toggle.update_position=lambda state,**kwargs: None
    link.available = lambda handle,pid: True
    link.visible = lambda handle: True
    link.rectangle = lambda handle: (-1000,200,-900,300) if handle == 123 else (0,0,350,206)
    link.root_window = lambda handle: 456
    link.work_area = lambda handle: (-1920,0,0,1080)
    link.move_companion = lambda handle,x,y: moves.append((handle,x,y))
    link.activity_bounds = lambda handle: None
    app.linked = {'handle':123,'pid':1,'dx':112,'dy':0}
    app.follow_pet()
    assert moves[-1] == (456,-888,200), moves
    # Growing activity upward must not shift a bottom-anchored dialogue.
    link.rectangle = lambda handle: (-1000,-100,-900,300) if handle == 123 else (0,0,350,206)
    app.follow_pet()
    assert moves[-1] == (456,-888,200), moves
    # A preferred position overlapping the activity column moves to its left lane.
    assert link.dialogue_position((700,350),(350,240),(0,0,1920,1080),
                                  (800,100,1200,700)) == (438,350)
    # Near the left edge, use the right lane instead of overlapping pills.
    assert link.dialogue_position((0,350),(350,240),(0,0,1920,1080),
                                  (100,100,500,700)) == (0,712)
    app.dragging = True
    before = len(moves)
    app.follow_pet()
    assert len(moves) == before
    app.dragging = False
    link.available = lambda handle,pid: False
    app.follow_pet()
    assert app.linked is None
    assert link.fit_position(-10,1000,350,206,(-1920,0,0,1080)) == (-350,874)
    for key,value in originals.items():
        setattr(link,key,value)
    app.message_toggle.update_position=original_toggle_update
    attached_path = app.attachments[0]
    assert pathlib.Path(attached_path).is_file()
    sent = []
    g['queue_message'] = lambda text: sent.append(text) or 'queued'
    app.submit()
    time.sleep(.05)
    app.poll()
    assert attached_path.replace('\\','\\\\') in sent[0]
    assert 'view_image' in sent[0]
    assert not app.attachments
    app.add_image(attached_path)
    app.entry.insert('1.0','next draft')
    def fail(text):
        raise RuntimeError('connection unavailable')
    g['queue_message'] = fail
    app.submit()
    time.sleep(.05)
    app.poll()
    assert app.entry.get('1.0','end-1c') == 'next draft'
    assert 'failed' in app.status.get()
    assert len(app.attachments) == 1
    app.close()
print('Passed: typing preserves position; activity-stack growth does not move pet anchor; dialogue avoids activity column; resizing, scrolling, messaging, attachments and following.')

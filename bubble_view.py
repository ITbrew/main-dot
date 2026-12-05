"""Text-message transcript with independently sized, directional bubbles."""
import tkinter as tk
import math
from message_time import timestamp_label
from tkinter import font as tkfont


def rounded(canvas, x1,y1,x2,y2,r, **kwargs):
    r=min(r,(x2-x1)/2,(y2-y1)/2)
    points=[]
    for cx,cy,start in ((x2-r,y1+r,-90),(x2-r,y2-r,0),
                        (x1+r,y2-r,90),(x1+r,y1+r,180)):
        for step in range(13):
            angle=math.radians(start+step*7.5)
            points.extend((cx+r*math.cos(angle),cy+r*math.sin(angle)))
    return canvas.create_polygon(*points,**kwargs)



class BubbleView(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg='#181818', highlightthickness=0, bd=0,
                         height=1, width=1, yscrollincrement=1, **kwargs)
        self.messages = []
        self.font = tkfont.Font(family='Segoe UI',size=-13)
        self.small = tkfont.Font(family='Segoe UI',size=-11,weight='bold')
        self.time_font = tkfont.Font(family='Segoe UI',size=-10)
        self.layout_pending = None
        self.content_height = 1
        self.on_layout = None
        self.bind('<Configure>', self.schedule_layout)
        self.bind('<MouseWheel>', self.wheel)
        self.bind('<Button-3>', self.copy_message)
        self.item_messages = {}

    def append_message(self, who, text, pending=False, timestamp=None):
        record = {'who':who,'text':text,'pending':pending,'timestamp':timestamp}
        self.messages.append(record)
        self.schedule_layout()
        return record

    def schedule_layout(self, event=None):
        if self.layout_pending is None:
            self.layout_pending = self.after_idle(self.render)

    def render(self):
        self.layout_pending = None
        old_top = self.canvasy(0)
        self.delete('all')
        self.item_messages.clear()
        width = max(180,self.winfo_width())
        maximum = int(width*.84)
        y=8
        for message in self.messages:
            text=message['text']
            own=message['who']=='You'
            natural=max((self.font.measure(line) for line in text.splitlines()),default=25)
            bubble_width=min(maximum,max(48,natural+24))
            x=width-bubble_width-6 if own else 5
            if not own:
                label=self.create_text(x+12,y,text=message['who'],font=self.small,
                                       anchor='nw',fill='#aaaaaa',tags='sender')
                self.item_messages[label]=message
                y+=17
            text_id=self.create_text(x+12,y+9,text=text,font=self.font,
                width=bubble_width-24,anchor='nw',fill='#ededed' if own else '#ededed')
            box=self.bbox(text_id)
            bottom=max(y+35,box[3]+10)
            bubble_id=rounded(self,x,y,x+bubble_width,bottom,16,
                fill='#3b3b3b' if own else '#292929',outline='')
            self.tag_lower(bubble_id,text_id)
            self.item_messages[text_id]=message
            self.item_messages[bubble_id]=message
            stamp=timestamp_label(message.get('timestamp'))
            if stamp:
                stamp_id=self.create_text(x+bubble_width-10 if own else x+10,bottom+4,
                    text=stamp,font=self.time_font,anchor='ne' if own else 'nw',
                    fill='#999999',tags='timestamp')
                self.item_messages[stamp_id]=message
                y=bottom+23
            else:
                y=bottom+9
        self.content_height=max(y,self.winfo_height())
        self.configure(scrollregion=(0,0,width,self.content_height))
        self.yview_moveto(old_top/max(1,self.content_height))
        if self.on_layout:
            self.on_layout()

    def wheel(self,event):
        self.yview_scroll(-int(event.delta/120)*35,'units')

    def see(self,index):
        if index=='end':
            self.yview_moveto(1)

    def transcript(self):
        return '\n\n'.join(m['who']+'\n'+m['text'] for m in self.messages)

    def copy_message(self,event):
        item=self.find_closest(self.canvasx(event.x),self.canvasy(event.y))
        message=self.item_messages.get(item[0]) if item else None
        if message:
            self.clipboard_clear()
            self.clipboard_append(message['text'])

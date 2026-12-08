"""A companion-owned message button beside the native pet toolbar."""
import tkinter as tk
import math
import time
from PIL import Image, ImageDraw, ImageTk
import window_link

TOOLBAR_BLACK = '#181818'  # Sampled from the native toolbar screenshot.


class ChatToggle:
    def __init__(self,root,command):
        self.command=command
        self.active=True
        self.chat_center_x=None
        self.bar_width=120
        self.compact=False
        self.drawn_compact=None
        self.last_raise=0
        self.window=tk.Toplevel(root)
        self.window.title('Dot — Message toggle')
        self.window.overrideredirect(True)
        self.window.configure(bg='#010101')
        self.window.attributes('-transparentcolor','#010101')
        self.window.attributes('-topmost',True)
        self.window.geometry('60x40')
        self.window.withdraw()
        self.canvas=tk.Canvas(self.window,width=60,height=40,bg='#010101',
                              highlightthickness=0,bd=0,cursor='hand2')
        self.canvas.pack()
        self.on_left = None
        self.draw(False)
        self.canvas.bind('<Button-1>',self.click)
        self.canvas.bind('<Enter>',self.enter)
        self.canvas.bind('<Leave>',self.leave)
        self.tip=None

    def click(self,event):
        if self.compact:
            if (event.x-12)**2+(event.y-12)**2 <= 12**2:
                self.command()
                return 'break'
            return
        # The 20px joining strip is decoration, not another message target.
        # Keep clicks there from unexpectedly hiding/showing the chat.
        start=0 if self.on_left else 20
        if start<=event.x<start+40 and 0<=event.y<40:
            self.command()
            return 'break'

    def draw(self,on_left):
        self.on_left=on_left
        self.drawn_compact=self.compact
        self.canvas.delete('all')
        if self.compact:
            self.window.geometry('24x24')
            self.canvas.configure(width=24,height=24)
            self.canvas.create_oval(1,1,23,23,fill=TOOLBAR_BLACK,
                                    outline='#444444',width=1,tags='hover')
            self.icon_images={}
            mask=Image.new('L',(96,96),0)
            draw=ImageDraw.Draw(mask)
            draw.rounded_rectangle((20,24,76,64),radius=9,outline=255,width=5)
            draw.line((31,64,31,78,45,64),fill=255,width=5)
            draw.line((32,38,64,38),fill=255,width=4)
            draw.line((32,49,58,49),fill=255,width=4)
            icon=Image.new('RGBA',(96,96),'#ededed')
            icon.putalpha(mask)
            photo=ImageTk.PhotoImage(icon.resize((24,24),Image.Resampling.LANCZOS))
            self.icon_images={'normal':photo,'hover':photo}
            self.canvas.create_image(12,12,image=photo,tags='icon')
            return
        self.window.geometry('60x40')
        self.canvas.configure(width=60,height=40)
        # Fill the space OUTSIDE the native circular end, never its controls.
        # Native bar: 120 x 40, 20px radius, 4px layout gap plus 1px visible-surface inset below the 121px mascot.
        # Paint over the native end-cap shading above/below its icon and
        # through the empty inner margin. Leave the icon hit area uncovered.
        for y in range(40):
            arc=math.sqrt(max(0,20**2-(y+0.5-20)**2))
            start=20-arc
            end=60 if y<10 or y>=30 else 50
            if not on_left:
                start,end=60-end,60-start
            self.canvas.create_rectangle(math.floor(start),y,math.ceil(end),y+1,
                                         fill=TOOLBAR_BLACK,outline='',tags='base')
        cx=20 if on_left else 40
        self.canvas.create_oval(cx-15,5,cx+15,35,fill=TOOLBAR_BLACK,outline='',tags='hover')
        # Render one continuous, thin outline at 4x for clean curves and tail.
        self.icon_images={}
        for state,bg in [('normal',TOOLBAR_BLACK),('hover',TOOLBAR_BLACK)]:
            image=Image.new('RGB',(24,24),TOOLBAR_BLACK)
            ImageDraw.Draw(image).ellipse((-3,-3,27,27),fill=bg)
            mask=Image.new('L',(96,96),0)
            draw=ImageDraw.Draw(mask)
            points=[(7,4),(17,4),(19,5),(20,7),(20,13),(19,15),
                    (17,16),(11,16),(6,20),(6,16),(4,15),(4,7),(5,5),(7,4)]
            draw.line([(x*4,y*4) for x,y in points],fill=255,width=4,joint='curve')
            draw.line((8*4,8*4,16*4,8*4),fill=255,width=4)
            draw.line((8*4,12*4,14*4,12*4),fill=255,width=4)
            mask=mask.resize((24,24),Image.Resampling.LANCZOS)
            image.paste('#ededed',(0,0,24,24),mask)
            self.icon_images[state]=ImageTk.PhotoImage(image)
        self.canvas.create_image(cx,20,image=self.icon_images['normal'],tags='icon')
        seam=40 if on_left else 20
        self.canvas.create_line(seam,12,seam,28,fill='#333333',width=1)

    def enter(self,event=None):
        self.canvas.itemconfigure('hover',fill=TOOLBAR_BLACK)
        self.canvas.itemconfigure('icon',image=self.icon_images['hover'])
        if self.tip is None:
            self.tip=tk.Toplevel(self.window)
            self.tip.withdraw()
            self.tip.overrideredirect(True)
            self.tip.attributes('-topmost',True)
            tk.Label(self.tip,text='Hide chat' if self.active else 'Show chat',
                     bg=TOOLBAR_BLACK,fg='#ededed',font=('Segoe UI',-12),padx=7,pady=3).pack()
            self.tip.geometry(f'+{self.window.winfo_x()-10}+{self.window.winfo_y()-30}')
            self.tip.update_idletasks()
            window_link.decorative_window(window_link.root_window(self.tip.winfo_id()))
            self.tip.deiconify()

    def leave(self,event=None):
        self.canvas.itemconfigure('hover',fill=TOOLBAR_BLACK)
        self.canvas.itemconfigure('icon',image=self.icon_images['normal'])
        if self.tip is not None:
            self.tip.destroy()
            self.tip=None

    def set_active(self,active):
        self.active=active
        self.leave()

    def update_position(self,state,clamp=True):
        if not state or not state['open']:
            self.window.withdraw()
            self.leave()
            return
        # Default pet is 112x121; its native controls sit centered below it.
        pet_center=state['x']+56
        on_left=self.chat_center_x is not None and self.chat_center_x < pet_center
        if on_left != self.on_left or self.drawn_compact != self.compact:
            self.draw(on_left)
        button_x=pet_center-self.bar_width//2-40 if on_left else pet_center+self.bar_width//2-20
        if self.compact:
            # Native compact controls are two 24px circles with an 8px gap.
            # Match their row instead of painting a join onto a nonexistent bar.
            button_x=pet_center-60 if on_left else pet_center+36
        x,y=(button_x,state['y']+126)
        if clamp:
            width,height=(24,24) if self.compact else (60,40)
            x,y=window_link.fit_position(x,y,width,height,state.get('work_area',state['area']))
        if self.window.state()=='withdrawn':
            self.window.deiconify()
            self.window.update_idletasks()
        handle=window_link.root_window(self.window.winfo_id())
        if time.monotonic()-self.last_raise > .25:
            # Raise only this no-activate overlay so native drop shadows cannot
            # shade its flat joining surface. Do not move or focus the native app.
            window_link.u.SetWindowPos(handle,-1,0,0,0,0,0x0013)
            self.last_raise=time.monotonic()
        rect=window_link.rectangle(handle)
        if rect and rect[:2] != (x,y):
            window_link.move_companion(handle,x,y)

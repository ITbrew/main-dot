"""A tapered speech tail joining the floating chat to its pet."""
import tkinter as tk
import window_link


def tail_points(position,size,pet):
    x,y=position
    width,height=size
    left=x+width/2<pet['x']+56
    base=x+width-25 if left else x+25
    tip=pet['x']+8 if left else pet['x']+104
    if (tip-base)*(1 if left else -1)<24:
        return None
    center=y+max(24,min(height-24,pet['y']+60-y))
    points=((base,center-9),(tip,pet['y']+60),(base,center+9))
    # A connector must not obscure native pills or toolbar when a corner
    # forces the dialogue above or below the face.
    from pet_position import placement_obstacles
    l,r=min(p[0] for p in points),max(p[0] for p in points)
    t,b=min(p[1] for p in points),max(p[1] for p in points)
    for ol,ot,orr,ob in placement_obstacles(pet)[1:]:
        if l<orr and r>ol and t<ob and b>ot:
            return None
    return tuple((round(x),round(y)) for x,y in points)


class SpeechTail:
    def __init__(self,root):
        self.root=root
        self.window=tk.Toplevel(root)
        self.window.title('Dot speech tail')
        self.window.overrideredirect(True)
        self.window.configure(bg='#010101')
        self.window.attributes('-transparentcolor','#010101')
        self.window.attributes('-topmost',True)
        self.window.withdraw()
        self.canvas=tk.Canvas(self.window,bg='#010101',highlightthickness=0,bd=0)
        self.canvas.pack(fill='both',expand=True)
        self.signature=None

    def update(self,position,size,pet):
        points=tail_points(position,size,pet) if pet and pet.get('open') and self.root.state()!='withdrawn' else None
        if points is None:
            self.window.withdraw()
            self.signature=None
            return
        if points==self.signature:
            return
        l=min(p[0] for p in points)-1
        t=min(p[1] for p in points)-1
        w=max(p[0] for p in points)-l+2
        h=max(p[1] for p in points)-t+2
        self.window.geometry(f'{w}x{h}')
        self.canvas.delete('all')
        self.canvas.create_polygon(*[v for x,y in points for v in (x-l,y-t)],
                                   fill='#181818',outline='#3b3b3b',width=1)
        self.window.update_idletasks()
        handle=window_link.root_window(self.window.winfo_id())
        window_link.decorative_window(handle)
        if self.window.state()=='withdrawn':
            self.window.deiconify()
        window_link.move_companion(handle,l,t)
        self.signature=points

    def hide(self):
        self.window.withdraw()
        self.signature=None

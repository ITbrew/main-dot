"""Read only the native pet's saved position; never change app settings."""
import json
import math
from pathlib import Path
import sqlite3
import time
from contextlib import closing

BOUNDS_KEY='electron-avatar-overlay-bounds'
OPEN_KEY='electron-avatar-overlay-open'

class PetPosition:
    def __init__(self,path):
        self.path=Path(path)
        self.last_read=0
        self.cached=None

    def read(self,force=False):
        now=time.monotonic()
        if not force and now-self.last_read < .2:
            return self.cached
        self.last_read=now
        try:
            with closing(sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True,timeout=.15)) as db:
                rows=db.execute('SELECT key,value FROM settings WHERE key IN (?,?)',
                                (BOUNDS_KEY,OPEN_KEY)).fetchall()
            values={key:json.loads(value) for key,value in rows}
            b=values.get(BOUNDS_KEY)
            if not isinstance(b,dict):
                return None
            display=b.get('displayBounds',{})
            coords=[b['x'],b['y'],display['x'],display['y'],display['width'],display['height']]
            if not all(isinstance(n,(int,float)) and not isinstance(n,bool) and math.isfinite(n) for n in coords):
                return None
            if display['width']<=0 or display['height']<=0:
                return None
            self.cached={'x':round(b['x']),'y':round(b['y']),
                'area':(round(display['x']),round(display['y']),
                        round(display['x']+display['width']),round(display['y']+display['height'])),
                'open':values.get(OPEN_KEY,True) is True,
                'placement':b.get('placement','bottom-start')}
            return self.cached
        except (OSError,sqlite3.Error,ValueError,KeyError,TypeError):
            return None

def chat_shell(position,size,center_x):
    x,y=position
    width,height=size
    # These are the rounded canvas shell bounds, excluding the speech tail.
    left,right=(2,24) if x+width/2<center_x else (24,2)
    return (x+left,y+2,x+width-right,y+height-2)


def placement_obstacles(state):
    x,y=state['x'],state['y']
    cx=x+56
    area=state['area']
    # Native activity shifts inward at monitor edges. Reserve its shifted
    # footprint, not the part of a centered lane left outside the screen.
    lane_width=min(370,area[2]-area[0])
    lane_left=max(area[0],min(cx-lane_width/2,area[2]-lane_width))
    lane=(lane_left,y+150,lane_left+lane_width,area[3]) if str(state.get(
        'placement','bottom-start')).startswith('bottom') else (
        lane_left,area[1],lane_left+lane_width,y-12)
    # Reserve the full toolbar including the message extension on either side.
    obstacles=[(x,y,x+112,y+121),(cx-100,y+126,cx+100,y+166)]
    if lane[3]>lane[1]:
        obstacles.append(lane)
    return obstacles


def placement(state,size,offset=None):
    from window_link import fit_position
    width,height=size
    cx,cy=state['x']+56,state['y']+60
    # Display identity stays separate from the usable area, so taskbars do
    # not invalidate the user's per-monitor preference.
    bounds=state.get('work_area',state['area'])
    area=(bounds[0]+12,bounds[1]+12,bounds[2]-12,bounds[3]-12)
    preferred=(state['x']-width-10,cy-height+65) if offset is None else (
        cx+offset[0],cy+offset[1])
    # Keep the saved side and height, but use a short face-adjacent gap.
    on_left=preferred[0]+width/2<cx
    preferred=(state['x']-width+16 if on_left else state['x']+96,preferred[1])
    # Left/right edges: open inward. Top: face beside the top of the chat.
    # Bottom: composer beside the pet's lower edge. In the middle retain
    # the user's exact preference. Corners combine horizontal and vertical.
    edge_margin=24
    reflected=(2*cx-preferred[0]-width,preferred[1])
    crowded=preferred[0]<area[0]+edge_margin or preferred[0]+width>area[2]-edge_margin
    if crowded and area[0]<=reflected[0]<=area[2]-width:
        preferred=reflected
    if preferred[1]<area[1]:
        preferred=(preferred[0],cy-40)
    elif preferred[1]+height>area[3]:
        preferred=(preferred[0],state['y']+121-height)
    preferred=fit_position(*preferred,width,height,area)
    obstacles=placement_obstacles(state)
    gap=8

    def clear(pos):
        l,t,r,b=chat_shell(pos,size,cx)
        return all(r+gap<=ol or l>=orr+gap or b+gap<=ot or t>=ob+gap
                   for ol,ot,orr,ob in obstacles)

    if clear(preferred):
        return preferred
    # A closest valid rectangle touches the preferred point, a screen edge,
    # or an obstacle edge. Search those combinations using both tail sides.
    xs={preferred[0],area[0],area[2]-width}
    ys={preferred[1],area[1],area[3]-height}
    for l,t,r,b in obstacles:
        for inset in (2,24):
            xs.update((l-width+inset-gap,r-inset+gap))
        ys.update((t-height+2-gap,b-2+gap))
    candidates=[(x,y) for x in xs for y in ys
                if area[0]<=x<=area[2]-width and area[1]<=y<=area[3]-height
                and clear((x,y))]
    if not candidates:
        return preferred  # Only possible when the monitor cannot fit a clear chat.
    def score(pos):
        l,t,r,b=chat_shell(pos,size,cx)
        edge=r if pos[0]+width/2<cx else l
        mouth_side=state['x']+8 if pos[0]+width/2<cx else state['x']+104
        tail_y=max(pos[1]+24,min(pos[1]+height-24,cy))
        distance=(edge-mouth_side)**2+(tail_y-cy)**2
        # Prefer a short connection to the face, then preserve chosen position.
        return (distance,(pos[0]-preferred[0])**2+(pos[1]-preferred[1])**2,pos)
    return min(candidates,key=score)


def display_key(state):
    return ','.join(str(n) for n in state['area'])

def saved_offset(state,link,height=300):
    value=link.get('monitor_offsets',{}).get(display_key(state))
    if isinstance(value,list) and len(value)==2 and all(isinstance(n,(int,float)) for n in value):
        reference=link.get('monitor_offset_heights',{}).get(display_key(state),300)
        if not isinstance(reference,(int,float)) or reference<=0:
            reference=300
        return (value[0],value[1]-(height-reference))
    return None


def sticky_placement(state,size,offset,previous=None):
    """Reuse the relative attachment until it would clip or overlap controls."""
    area=state.get('work_area',state['area'])
    key=(tuple(state['area']),tuple(area),tuple(size),None if offset is None else tuple(offset))
    pos=None
    if previous and previous['key']==key:
        dx,dy=previous['relative']
        candidate=(state['x']+dx,state['y']+dy)
        x,y=candidate
        width,height=size
        l,t,r,b=chat_shell(candidate,size,state['x']+56)
        inside=area[0]+12<=x<=area[2]-width-12 and area[1]+12<=y<=area[3]-height-12
        clear=all(r+8<=ol or l>=orr+8 or b+8<=ot or t>=ob+8
                  for ol,ot,orr,ob in placement_obstacles(state))
        if inside and clear:
            pos=candidate
    if pos is None:
        pos=placement(state,size,offset)
    return pos,dict(key=key,relative=(pos[0]-state['x'],pos[1]-state['y']))

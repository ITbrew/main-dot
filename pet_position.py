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

def placement(state,size,offset=None):
    from window_link import dialogue_position
    width,height=size
    cx,cy=state['x']+56,state['y']+60
    # Keep the face-adjacent area usable: the tray occupies only the region
    # above or below the pet, not a full-height column through its face.
    if str(state.get('placement','bottom-start')).startswith('bottom'):
        lane=(cx-185,state['y']+150,cx+185,state['area'][3])
        preferred_y=cy-height+65
    else:
        lane=(cx-185,state['area'][1],cx+185,state['y']-12)
        preferred_y=cy-height+65
    # The speech-tail tip is 65 pixels above the dialogue's bottom edge.
    preferred=(state['x']-width-10,preferred_y) if offset is None else (cx+offset[0],cy+offset[1])
    return dialogue_position(preferred,size,state['area'],lane)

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

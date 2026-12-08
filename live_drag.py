"""Predict pet motion from a drag beginning within its saved face rectangle."""
import time

class LiveDrag:
    def __init__(self):
        self.was_down=False
        self.origin=None
        self.pointer=None
        self.preview=None
        self.released_at=None

    def update(self,state,point,down,now=None,press_point=None,allow_start=True):
        now=time.monotonic() if now is None else now
        if not state or not state.get('open'):
            self.origin=self.preview=None
            self.was_down=down
            return state
        if down and not self.was_down:
            self.origin=self.preview=None
            self.released_at=None
            start=press_point or point
            if allow_start and state['x'] <= start[0] < state['x']+112 and state['y'] <= start[1] < state['y']+121:
                self.origin=dict(state)
                self.pointer=start
        if down and self.origin:
            dx,dy=point[0]-self.pointer[0],point[1]-self.pointer[1]
            if self.preview or abs(dx)+abs(dy)>=4:
                self.preview={**self.origin,'x':self.origin['x']+dx,'y':self.origin['y']+dy}
        if not down and self.was_down and self.preview:
            self.released_at=now
        if self.preview and not down:
            changed=(state['x'],state['y']) != (self.origin['x'],self.origin['y'])
            if changed or now-(self.released_at or now)>=1:
                self.origin=self.preview=None
        self.was_down=down
        return self.preview or state


def drag_layout(state,display_area,work_area):
    """Match the native overlay's midpoint rule while its saved state lags."""
    area=work_area or display_area or state['area']
    vertical='bottom' if state['y']+121/2<(area[1]+area[3])/2 else 'top'
    horizontal='start' if state['x']+56<(area[0]+area[2])/2 else 'end'
    return {**state,'area':display_area or state['area'],'work_area':area,
            'placement':vertical+'-'+horizontal}

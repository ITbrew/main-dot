"""Local-time labels without inventing timestamps for old log entries."""
from datetime import datetime


def timestamp_label(value, now=None):
    if not value:
        return ''
    try:
        moment=value if isinstance(value,datetime) else datetime.fromisoformat(str(value).replace('Z','+00:00'))
        moment=moment.astimezone()
    except (ValueError,TypeError,OverflowError,OSError):
        return ''
    now=(now or datetime.now().astimezone()).astimezone()
    clock=moment.strftime('%I:%M %p').lstrip('0')
    if moment.date()==now.date():
        return clock
    date=moment.strftime('%b ')+str(moment.day)
    if moment.year!=now.year:
        date+=', '+str(moment.year)
    return date+' · '+clock

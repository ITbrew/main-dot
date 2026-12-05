import runpy,sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path('.').resolve()))
m=runpy.run_path('./companion.pyw',run_name='check');c=m['Companion']
f=SimpleNamespace(task_active=False,sending=False,waiting=False,message_toggle=SimpleNamespace(bar_width=0))
for event,width in [('task_started',120),('task_complete',120),('task_started',120),('turn_aborted',120)]:
 c.observe_activity(f,{'type':'event_msg','payload':{'type':event}})
 c.sync_bar_width(f)
 assert f.message_toggle.bar_width==width
print('Passed: task completion and abort do not shrink the three-control toolbar.')

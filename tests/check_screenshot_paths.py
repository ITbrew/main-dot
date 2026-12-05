import runpy,sys,tempfile
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path('.').resolve()))
cls=runpy.run_path('./companion.pyw',run_name='check')['Companion']
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'screenshot with spaces.png';p.write_bytes(b'test')
 q=Path(tmp)/'second.jpg';q.write_bytes(b'test')
 added=[]
 fake=SimpleNamespace(add_image=lambda path: added.append(path) or True)
 remaining,attached=cls.attach_paths_in_text(fake,f'"{p}" = monitor 1 and monitor 2 {q}')
 assert attached and added==[str(p),str(q)],(remaining,added)
 assert remaining==' = monitor 1 and monitor 2 '
 added.clear()
 text=f'{p}.txt'
 assert cls.attach_paths_in_text(fake,text)==(text,False)
 fake.add_image=lambda path: False
 assert cls.attach_paths_in_text(fake,str(p))==(str(p),False)
 print('Passed: quoted/spaced paths, multiple screenshots, retained labels, non-image text, attachment-limit preservation.')

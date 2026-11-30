"""Resumable ranged download of the official Windows/Python 3.12 Torch wheel."""
import hashlib,re,time,html
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import requests
NAME='torch-2.8.0+cu128-cp312-cp312-win_amd64.whl'
URL='https://download.pytorch.org/whl/cu128/'+NAME.replace('+','%2B')
root=Path('ml/wheels');root.mkdir(parents=True,exist_ok=True)
index=requests.get('https://download.pytorch.org/whl/cu128/torch/',timeout=30);index.raise_for_status()
links=re.findall(r'href="([^"]+)"',index.text)
matched=[html.unescape(s) for s in links if NAME.replace('+','%2B') in s or NAME in s]
assert matched and '#sha256=' in matched[0], 'Official hash missing'
expected=matched[0].split('#sha256=')[1].split('&')[0]
existing=root/NAME
if existing.exists():
 with existing.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
 if actual==expected:
  print('VERIFIED existing',existing,actual,flush=True)
  raise SystemExit(0)
r=requests.get(URL,headers={'Range':'bytes=0-0'},timeout=30);r.raise_for_status()
assert r.status_code==206 and r.headers['Content-Range'].startswith('bytes 0-0/')
total=int(r.headers['Content-Range'].split('/')[1]);size=8*1024*1024
parts=root/(NAME+'.parts');parts.mkdir(exist_ok=True)
def fetch(start):
 end=min(start+size,total)-1;p=parts/str(start)
 if p.exists() and p.stat().st_size==end-start+1:return
 for attempt in range(5):
  try:
   response=requests.get(URL,headers={'Range':f'bytes={start}-{end}'},timeout=(20,40))
   assert response.status_code==206 and response.headers.get('Content-Range')==f'bytes {start}-{end}/{total}'
   assert len(response.content)==end-start+1
   p.write_bytes(response.content);return
  except Exception:
   if attempt==4:raise
   time.sleep(2)
starts=list(range(0,total,size))
with ThreadPoolExecutor(max_workers=12) as pool:
 for i,f in enumerate(as_completed([pool.submit(fetch,s) for s in starts]),1):
  f.result()
  if i%20==0:print(f'Chunks {i}/{len(starts)}',flush=True)
path=root/NAME;digest=hashlib.sha256()
with path.open('wb') as out:
 for start in starts:
  data=(parts/str(start)).read_bytes();out.write(data);digest.update(data)
assert digest.hexdigest()==expected,'Wheel SHA256 mismatch; do not install'
print('VERIFIED',path,digest.hexdigest(),flush=True)


from pathlib import Path
import hashlib,re,requests,json
R=Path(__file__).resolve().parents[1];items=json.loads((R/'manifests/runtime-downloads.json').read_text());verified=[]
for item in items:
 if item['file'].endswith('.jar'):
  expected=requests.get(item['url']+'.sha256',timeout=25);expected.raise_for_status();value=expected.text.strip().split()[0];assert value==item['sha256'];verified.append({'file':item['file'],'sha256_verified':True})
 else:
  resp=requests.get(item['url']+'.sha512',timeout=25);resp.raise_for_status();expected=''.join(resp.text.split()).lower();h=hashlib.sha512()
  with (R/'data/downloads'/item['file']).open('rb') as f:
   for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
  assert h.hexdigest() in expected,item['file'];verified.append({'file':item['file'],'sha512_verified':True})
print(verified);(R/'manifests/runtime-checksums.json').write_text(json.dumps(verified,indent=2))

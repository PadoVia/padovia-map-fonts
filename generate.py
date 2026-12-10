import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'las-padovias-v1'
ROOT.mkdir(parents=True,exist_ok=True)
NOTO='601ae60796ceceda2cbd2ed3d2ea92d17a84be4b'
DEMO='2417ec6b5d01353998cd2da1e7efbb9340623eb1'

def get(url):
 for attempt in range(3):
  try:
   with urllib.request.urlopen(url,timeout=60) as r:return r.read()
  except Exception:
   if attempt==2:raise

def varint(b,i=0):
 n=s=0
 while True:
  x=b[i];i+=1;n|=(x&127)<<s;s+=7
  if x<128:return n,i

def fields(b):
 i=0
 while i<len(b):
  tag,i=varint(b,i);f,w=tag>>3,tag&7
  if w==0:v,i=varint(b,i)
  elif w==2:n,i=varint(b,i);v=b[i:i+n];i+=n
  else:raise ValueError(w)
  yield f,v

def uint(n):
 out=bytearray()
 while n>127:out.append((n&127)|128);n>>=7
 out.append(n);return bytes(out)

def message(f,b):return uint((f<<3)|2)+uint(len(b))+b

def glyphs(b):
 stack=next(v for k,v in fields(b) if k==1)
 return {dict(fields(v))[1]:v for k,v in fields(stack) if k==3}

fonts={'LasPadoviasDisplay':'BarlowCondensedBold','LasPadoviasText':'InterMedium'}
original={}
for alias,name in fonts.items():
 original[alias]={}
 for r in ['0-255','256-511','8192-8447']:
  b=get(f'https://raw.githubusercontent.com/TheAlgo7/overworld-maps/{DEMO}/android/app/src/main/assets/glyphs/{name}/{r}.pbf')
  original[alias][r]=glyphs(b)
 (ROOT/alias).mkdir(exist_ok=True)

def generate(start):
 r=f'{start}-{start+255}'
 base=glyphs(get(f'https://raw.githubusercontent.com/maplibre/demotiles/{NOTO}/font/Noto%20Sans%20Regular/{r}.pbf'))
 for alias in fonts:
  merged={**base,**original[alias].get(r,{})}
  stack=message(1,alias.encode())+message(2,r.encode())+b''.join(message(3,g) for _,g in sorted(merged.items()))
  (ROOT/alias/(r+'.pbf')).write_bytes(message(1,stack))
 return start
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 for i,_ in enumerate(pool.map(generate,range(0,65536,256)),1):
  if i%64==0:print(f'Prepared {i}/256 Unicode ranges for both fonts',flush=True)
licenses={
 'Barlow-OFL.txt':'https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/OFL.txt',
 'Inter-OFL.txt':'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/OFL.txt',
 'Noto-LICENSE.md':'https://raw.githubusercontent.com/openmaptiles/fonts/d48c5fce2fc58b55c98d353558d807cac45e7262/noto-sans/LICENSE',
}
for filename,url in licenses.items():(ROOT/filename).write_bytes(get(url))
provenance={'demoSource':f'https://github.com/TheAlgo7/overworld-maps/tree/{DEMO}/android/app/src/main/assets/glyphs','fallbackSource':f'https://github.com/maplibre/demotiles/tree/{NOTO}/font/Noto%20Sans%20Regular','fonts':fonts,'range':'U+0000–U+FFFF','license':'OFL-1.1','note':'Original demo glyph messages take precedence. Missing glyphs use Noto Sans Regular. Composite font banks are renamed to preserve reserved font names. Each source glyph is retained byte-for-byte.'}
(ROOT/'sources.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('Prepared font bank:',sum(p.stat().st_size for p in ROOT.rglob('*.pbf')),'bytes',flush=True)

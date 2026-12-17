"""Package only the offline project and approved deliverables, never the working directory."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import json,os,sys,hashlib,struct,re

ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT)
OUT=Path('outputs')
W=Path('.work')
W.mkdir(exist_ok=True)
KIT=OUT/'Cheoldanggan-Kit.zip'
# Maintain an explicit manifest so local drafts never enter a shared ZIP.
manifest = """
.gitattributes
.gitignore
.nojekyll
README.md
THREE-LICENSE.txt
assets/bounce.bin
assets/city.bin
assets/city.json
assets/light.json
assets/sunpath.bin
assets/surfaces.bin
assets/surfaces.json
assets/walk.json
docs/MAKING.md
docs/SOURCES.md
docs/WEB.md
docs/checks.json
docs/day.json
docs/plaza-night.jpg
docs/plaza.jpg
docs/weather.json
index.html
media/day.mp4
package-lock.json
package.json
source/arrival-day.webp
source/arrival-night.webp
source/cloud.hdr
source/epigraph.png
source/guide.png
source/joints.json
source/lamps.json
source/pines.json
source/title.svg
source/views.json
src/arrival.css
src/arrival.js
src/autumn.js
src/camera.glsl
src/day.js
src/engine.js
src/glow.js
src/lamps.glsl
src/lamps.js
src/main.js
src/read.js
src/shell.html
src/sky.glsl
src/style.css
src/surface.glsl
src/time-panel.js
src/walk.js
src/wind.glsl
tools/atelier.py
tools/bake.mjs
tools/bake_input.py
tools/bounce.cpp
tools/bundle.mjs
tools/check-pages.mjs
tools/check_study.py
tools/courtyard.py
tools/craft.py
tools/cycle.py
tools/daylight.py
tools/edition.py
tools/extract.py
tools/film.mjs
tools/fixture_check.py
tools/fixtures.py
tools/inspect.mjs
tools/kit.py
tools/leaf_shapes.py
tools/lettering.mjs
tools/maps.mjs
tools/master.py
tools/orchard.py
tools/pack_geo.py
tools/photos.py
tools/planting.py
tools/png.mjs
tools/recreate.mjs
tools/shop-art.mjs
tools/sky-check.mjs
tools/sunpath.mjs
tools/surfaces.py
tools/treeline.py
tools/verify.mjs
tools/weather-check.mjs
"""
items=[Path(f) for f in manifest.splitlines() if f]
items += [OUT/n for n in ('Cheoldanggan.html','Cheoldanggan.blend','Cheoldanggan-4K.png')]
names={p.as_posix() for p in items}
assert len(names)==len(items)
assert json.loads(Path('docs/day.json').read_text(encoding='utf8'))['count']==1440
if (OUT/'Cheoldanggan-Day.mp4').exists():
 assert Path('media/day.mp4').read_bytes()==(OUT/'Cheoldanggan-Day.mp4').read_bytes()
def digest(src):
 h=hashlib.sha256()
 while True:
  block=src.read(1024*1024)
  if not block:break
  h.update(block)
 return h.hexdigest()
def size(p):
 with p.open("rb") as src:b=src.read(24)
 assert b[:8]==b'\x89PNG\r\n\x1a\n'
 return struct.unpack('>II',b[16:24])
for f in items:
 assert f.resolve().is_relative_to(ROOT) and f.is_file() and (f.stat().st_size>0 or f.name=='.nojekyll') and not f.is_symlink(),f
 if f.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
   if link.startswith(('https://','http://','#')):continue
   dest=(f.parent/link.split('#')[0]).resolve().relative_to(ROOT).as_posix()
   assert dest in names,(f,link)
 if f.suffix=='.json':json.loads(f.read_text(encoding='utf8'))
assert size(OUT/'Cheoldanggan-4K.png')==(3840,2160)
def check(archive):
 with ZipFile(archive) as z:
  assert len(z.namelist())==len(names)
  assert set(z.namelist())=={'Cheoldanggan/'+n for n in names}
  for f in items:
   with z.open('Cheoldanggan/'+f.as_posix()) as archived,f.open('rb') as src:
    assert digest(archived)==digest(src),f
 print('Verified',len(names),'files,',round(archive.stat().st_size/1e6,2),'MB including the editable scene.')
if __name__=='__main__':
 if 'check' in sys.argv:
  check(KIT)
 else:
  temp=W/'kit.zip'
  with ZipFile(temp,'w',allowZip64=True) as z:
   for f in items:
    level=ZIP_STORED if f.suffix in {'.jpg','.webp','.png','.mp4','.zip','.blend','.bin'} else ZIP_DEFLATED
    z.write(f,'Cheoldanggan/'+f.as_posix(),compress_type=level,compresslevel=4 if level==ZIP_DEFLATED else None)
  check(temp)
  temp.replace(KIT)

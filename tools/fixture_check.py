"""Check each floodlight cone against its own glass, in the exported coordinates."""
from pathlib import Path
import json, numpy as np

def check(root):
 raw=root/'.work/raw'
 objects=json.loads((raw/'manifest.json').read_text(encoding='utf8'))['objects']
 lamps=json.loads((root/'source/lamps.json').read_text(encoding='utf8'))
 assert len(lamps)==24
 def geometry(name):
  obj=next(o for o in objects if o['name']==name)
  z=np.load(raw/('%04d.npz'%obj['id']))
  p=z['p'].astype(np.float64)
  glass=z['m']==obj['mats'].index('S_glasslt')
  return p,p[z['ix'][z['t'][glass]]]
 def glass_center(tri,expected,aim):
  # Select the outer cap, not the sidewall or back face of the lens.
  n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  size=np.linalg.norm(n,axis=1)
  n/=np.maximum(size,.000000001)[:,None]
  normal=(aim-expected)/np.linalg.norm(aim-expected)
  flat=(n@normal>.9999)&(np.linalg.norm(tri.mean(1)-expected,axis=1)<.078)
  assert flat.sum()>=10,(expected,flat.sum())
  c=np.average(tri[flat].mean(1),axis=0,weights=size[flat])
  direction=np.average(n[flat],axis=0,weights=size[flat]);direction/=np.linalg.norm(direction)
  offset=aim-c
  error=np.linalg.norm(c-expected)
  miss=np.linalg.norm(np.cross(offset,direction))
  assert error<.0001 and miss<.002,(expected,error,miss)
  return dict(positionErrorMM=round(float(error*1000),3),axisErrorMM=round(float(miss*1000),3))
 report={}
 for name,indices in [('SM_Floodlights',range(4,8)),('SM_Floodlights.Front',range(20,24))]+[('TreeLamps.%d'%j,[8+j]) for j in range(4)]:
  positions,glass=geometry(name)
  for i in indices:
   label,location,target,*_=lamps[i]
   report[label]=glass_center(glass,np.array(location),np.array(target))
  if name.endswith('Front'):
   assert np.min(positions[:,2])>1.5
   board=next(o for o in objects if o['name']=='SM_InfoBoard')
   bottom=np.load(raw/('%04d.npz'%board['id']))['p'][:,1].min()
   assert bottom-positions[:,1].max()>.2
 assert len(report)==12
 print('Verified',len(report),'lamp lenses. Maximum position error',max(r['positionErrorMM'] for r in report.values()),'mm')
 return report
if __name__=='__main__':check(Path(__file__).resolve().parents[1])

"""Trace the sun and diffuse sky through nearby faces. Store collision clearance independently."""
import json,os,math
from pathlib import Path
import numpy as np, cv2
D=Path(__file__).resolve().parent.parent; W=D/'.work'; A=D/'assets';T=W/'raw'
manifest=json.loads((T/'manifest.json').read_text(encoding='utf8'))
az,el=map(math.radians,(121.,32.5))
fields={'grid':[61,27,57],'origin':[-15.,-.75,-17.0],'cell':.5,'sun':[math.sin(az)*math.cos(el),math.sin(el),-math.cos(az)*math.cos(el)],'key':[8.25,5.43,3.16]}
nav={'origin':[-12.,-8.5],'step':.05,'size':[481,466]}
def pix(xy):return np.rint((xy-nav['origin'])/nav['step']).astype(np.int32)
mask=np.zeros(nav['size'][::-1],np.uint8)
def quad(q):cv2.fillConvexPoly(mask,pix(np.asarray(q)),255)
def circle(x,y,r):cv2.circle(mask,tuple(pix(np.array([x,y]))),int(round(r/nav['step'])),255,-1)
u=.1388741857548054;c=math.cos(u);s=math.sin(u)
quad([(x*c-y*s,x*s+y*c)for x,y in ((-3.44,-2.96),(3.51,-2.96),(3.51,2.99),(-3.44,2.99))])
# Build tree clearances from the final geometry below. Low metal grates are walkable.
# Guard the complete standing bicycle including its handlebar and front wheel.
u=.866;c=math.cos(u);s=math.sin(u)
quad([(-6.722+x*c-y*s,-.379+x*s+y*c) for x,y in ((-.88,-.235),(.89,-.235),(.89,.175),(-.88,.175))])
cv2.rectangle(mask,(0,0),(nav['size'][0]-1,nav['size'][1]-1),255,5)
means={}
for name,m in manifest['materials'].items():
 key=m['maps'].get('d')
 if key:
  # Approximate diffuse reflectance in linear RGB. Raw image pixels are not used by the BVH.
  px=cv2.imdecode(np.fromfile(manifest['textures'][key],np.uint8),cv2.IMREAD_REDUCED_COLOR_8)
  rgb=np.power(cv2.mean(px)[:3][::-1],2.2)/(255**2.2) if px is not None else np.array([.31]*3)
 else:rgb=np.asarray(m['rgb'])
 means[name]=np.concatenate([rgb.clip(.012,.75)*(1.-m['metal']*.68),rgb*min(m['power'],2.7)])
faces=0
with (W/'reflectors.bin').open('wb') as out:
 for ob in manifest['objects']:
  k=ob['layer'];name=ob['name']
  if k in ['paving','inside'] or name.startswith(('SM_ShopGlass','SM_Ctx','Windrows','SM_Apartments')):continue
  z=np.load(T/('%04d.npz'%ob['id']))
  pts=z['p'];f=z['ix'][z['t']];mi=z['m']
  if name.startswith('Seat.'):
   lo,hi=pts.min(0),pts.max(0)
   x,h,z=(lo+hi)*.5
   radius=(hi[0]-lo[0])*.5+.008 if hi[1]>.1 else .33
   circle(float(x),-float(z),float(radius))
  # The supporting stone boxes already block movement. Fine blades above them
  # should not add invisible obstacles beyond the rim of the container.
  nursery=name.startswith('Nursery.')
  if k in ['block','detail','green'] and name!='City bicycle' and not nursery:
   keep=((pts[:,1]>.07)&(pts[:,1]<1.92)&(abs(pts[:,0])<12.8)&(pts[:,2]<9)&(pts[:,2]>-15.2))
   if np.any(keep):
    for tr in pix(pts[f[keep[f].any(1)]][:,:,[0,2]]*[1,-1]):cv2.fillConvexPoly(mask,tr,255)
  P=pts[f];e=P[:,1:]-P[:,:1];area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
  a={'center':.0006,'city':.59,'block':.078,'street':.13,'detail':.008,'green':.034,'autumn':.0017}.get(k,.03)
  take=(area>a)
  if nursery:
   # Trace the larger leaf surfaces and a subset of overlapping fine sprays.
   take=(area>.00032)&(np.arange(len(area))%3==0)
  if name.startswith('Ginkgo.Fans'):take=area>.0013
  if name.startswith(('SM_Maple_', 'SM_RedPine_', 'SM_Tree_Autumn_')):
   # Keep structural timber and a distributed sample of the folded foliage.
   # The full crown remains in the moving sun and moon shadow pass.
   take=(area>.011)|((area>.00045)&(np.arange(len(area))%5==0))
  if not take.any():continue
  col=np.array([means.get(m,np.zeros(6)) for m in ob['mats']])[mi[take]]
  rows=np.column_stack((P[take,0],e[take,0],e[take,1],col)).astype('<f4')
  out.write(rows.tobytes());faces+=len(rows)
clear=cv2.distanceTransform(255-mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)*nav['step']
# Walking uses a 0.25 m radius. Encode the bit field as contiguous free intervals for each row.
rows=[]
cnt,labels=cv2.connectedComponents((clear>=.25).astype('uint8'),connectivity=4)
island=labels[round((-6.0+8.5)/.05),round((0+12.)/.05)]
assert island!=0
clear[labels!=island]=0
for row in clear:
 edges=np.flatnonzero(np.diff(np.r_[0,row>=.25,0])).tolist()
 rows.append(edges)
nav['rows']=rows
for title,frm,to in json.loads((D/'source/views.json').read_text(encoding='utf8')):
 pos=np.linspace(frm[:2],to[:2],90);p=pix(pos)
 lo=clear[p[:,1],p[:,0]].min()
 print(title,'min. clearance',round(float(lo),3))
(A/'walk.json').write_text(json.dumps(nav,separators=(',',':')))
fields['triangles']=faces
(A/'light.json').write_text(json.dumps(fields,indent=2))
print('Diffuse BVH',faces,'triangles')

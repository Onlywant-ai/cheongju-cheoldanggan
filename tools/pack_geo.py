"""Group compatible surfaces, index identical corners, delta-code and compress column streams."""
import numpy as np,json,zlib,math,os
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent.parent; W=D/'.work'; A=D/'assets';T=W/'raw'
doc=json.loads((T/'manifest.json').read_text(encoding='utf8'))
groups=defaultdict(list);spec={}
# Position is stored in quarter-millimetres, normal in signed, octahedral form.
def animation(obj,mat,style,lowest):
 n=obj['name']
 # Classification happens before merging. A fallen fan and a live one share
 # their paint, but only one of them is allowed to sway.
 if n.startswith(('Ginkgo.','SM_Maple','SM_RedPine','SM_Tree_Autumn')):
  root=0. if n.startswith('Ginkgo.') else 11.1 if lowest>9 else .57 if n.startswith('SM_RedPine') else 1.055 if n.startswith('SM_Tree_Autumn') else .215 if lowest>.06 else 0.
  return (2 if style in ('leaf','broadleaf','frond') else 1,root)
 if n.startswith(('Border.West.Conifer.','Border.East.Conifer.','Border.West.Juniper.')):
  return (5 if style=='frond' else 3,round(lowest+.055,2))
 if (n.startswith('Nursery.') or n.startswith('Border.')) and mat.startswith(('S_bot_','S_shoot')):
  root=.53 if n.startswith('Nursery.Bed') else .345 if n.startswith('Nursery.Pot') else 11.08 if lowest>9 else 1.05 if lowest>.94 else .74 if lowest>.55 else .55 if n.startswith('Border.West.HedgeTall') else .32 if lowest>.22 else .21
  return ({'broadleaf':4,'frond':5,'blade':6}.get(style,3),root)
 return (0,0.)
def fixture(o,name):
 if name=='S_glasslt' and o['name'].startswith('SM_Floodlights'):return 1
 if name=='S_glasslt' and o['name'].startswith('TreeLamps'):return 5
 if name=='S_letter':return 2
 if name in ('S_blackgl','S_aptw'):return 3
 if name in ('S_sconce','S_lampw','S_bulb'):return 4
 return 0

# Only use instancing when the whole group still matches its authored
# template, including UVs. Otherwise export the edited Blender geometry.
from leaf_shapes import TEMPLATES
instances=defaultdict(list)
def fold_leaves(o,name,p,v,mask,uv,normals,mat,meta,key):
 if not name.startswith('S_canopy_') or meta['maps']:return False
 kind='needle' if name.startswith('S_canopy_pine') else 'oval' if name.startswith('S_canopy_honey') else 'palm'
 shape,faces,st=map(lambda seq:np.asarray(seq),TEMPLATES[kind])
 if len(mask)%len(faces):return False
 tri=v[mask].reshape(-1,len(faces),3)
 base=tri[:,0,0]-faces[0,0]
 if np.any(tri-base[:,None,None]!=faces):return False
 if np.max(np.abs(uv[mask].reshape(-1,len(faces),3,2)-st[faces]))>1.e-5:return False
 points=p[base[:,None]+np.arange(len(shape))]
 coords=points-points[:,:1]
 basis=np.linalg.pinv(shape[:,:3])@coords
 A,B=basis[:,0],basis[:,1]
 def lengths(x):return np.linalg.norm(x,axis=1,keepdims=True)
 def unit(x):return x/np.maximum(1.e-10,lengths(x))
 C=unit(np.cross(B,A))
 if np.any(lengths(C)<.95):return False
 basis[:,2]=C*lengths(A)
 if np.max(np.abs(shape@basis-coords))>.00006 or np.max(np.abs(basis))>.49:return False
 # Average smooth corner normals in the local frame, retaining the ridge.
 frame=np.stack((unit(A),unit(B),C),axis=1)
 vi=np.unique(faces.ravel(),return_index=True)[1]
 loop=mask.reshape(len(points),-1)[:,vi]
 local=normals[loop]@np.swapaxes(frame,1,2)
 normals_sum=local.sum(0)
 finish=np.rint(np.clip([mat['rough'],mat['metal']],0,1)*255).astype('u1')
 tint=np.rint(np.sqrt(np.clip(mat['rgb'],0,1))*255).astype('u1')
 k=key+(kind,tuple(finish.tolist()))
 instances[k].append((points[:,0],basis[:,:2],tint,normals_sum))
 spec[k]=meta
 return True

def encode_leaves(k):
 kind,finish=k[-2:]
 parts=instances[k]
 geom,indices,st=TEMPLATES[kind]
 roots=np.concatenate([a[0] for a in parts])
 basis=np.concatenate([a[1] for a in parts])
 tint=np.concatenate([np.broadcast_to(a[2],(len(a[0]),3)) for a in parts])
 normal=sum(a[3] for a in parts)
 normal/=np.maximum(1.e-10,np.linalg.norm(normal,axis=1,keepdims=True))
 lo,hi=roots.min(0),roots.max(0)
 centre=np.round((lo+hi)*.5*4000)/4000
 scale=4000
 while np.max(np.abs(roots-centre))*scale>=32767:scale//=2
 fmt=np.dtype([('root','<i2',3),('axes','<i2',6),('paint','u1',3)])
 rows=np.empty(len(roots),fmt)
 rows['root']=np.rint((roots-centre)*scale)
 rows['axes']=np.rint(basis.reshape(-1,6)*65536)
 rows['paint']=tint
 blob=zlib.compress(columns(rows),6)
 meta=dict(**spec[k],vertices=len(roots)*len(geom),triangles=len(roots)*len(indices),bytes=len(blob))
 meta['leaves']=dict(outline=geom,faces=indices,st=st,normals=normal.round(5).tolist(),finish=list(finish),
   count=len(roots),centre=centre.tolist(),scale=scale,radius=round(float(np.linalg.norm(roots-centre,axis=1).max()+np.linalg.norm(basis,axis=2).max()*1.6+.03),4))
 return meta,blob


def oct8(n):
 v=n/np.maximum(1.e-6,np.abs(n).sum(axis=1,keepdims=True))
 a=v[:,:2];b=(1.-np.abs(a[:,::-1]))*np.where(a<0,-1,1)
 return (np.where(v[:,2:]>=0,a,b)*127).round().astype('i1')
fmt=np.dtype([('p','<i4',3),('n','i1',2),('uv','<i2',2),('c','u1',3),('rm','u1',2)])
for o in doc['objects']:
 z=np.load(T/('%04d.npz'%o['id'])); t=z['t'];p=z['p'];v=z['ix'];mi=z['m'];uv=z['uv']
 smooth=z['n'];normals=oct8(smooth);c=o['layer'];lowest=float(p[:,1].min())
 for idx in np.unique(mi):
  name=o['mats'][idx];m=doc['materials'][name];tex=m['maps']
  c=o['layer']
  # The planter is load-bearing. Hide the seat and slats in the props pass, keep soil under the tree.
  if o['name'].startswith('Seat.') and name in ('P_granw','P_grand','S_soil','S_slate'):c='street'
  style='flat'
  if name=='P_leaf' or name.startswith('S_fan'):style='leaf'
  if name=='P_iron':style='iron'
  if name=='P_ironins':style='type'
  if name=='P_pave':style='wet'
  if name in ('P_post','P_granl','P_granw','P_pitfloor','P_grand'):style='stone'
  if name in ('S_bronze','S_patina','S_aludk'):style='bronze'
  if name=='S_glasspane':style='clear'
  if name in ('P_panels','P_arcadeS','P_arcadeW','M_windows'):style='window'
  if name=='P_Guide':style='guide'
  if name.startswith('S_bot_'):style='frond' if name.startswith('S_bot_cedar') else 'blade' if name.startswith('S_bot_sedge') else 'broadleaf'
  if name.startswith('S_canopy_'):style='frond' if name.startswith('S_canopy_pine') else 'broadleaf'
  if name.startswith('S_mulch'):style='mulch'
  mask=t[mi==idx];ix=mask.ravel()
  a=np.zeros(len(ix),fmt)
  a['p']=np.rint(p[v[ix]]*4000).astype('i4')
  a['n']=normals[ix]
  if tex or name.startswith(('S_bot_','S_canopy_')):
   coords=uv[mask]
   coords=coords-np.floor(np.mean(coords,axis=1,keepdims=True))
   peak=np.max(abs(coords));scale=8192
   while scale*peak>=32767:scale//=2
   # UV scale is kept per batch; different repeats never share an integer range.
   a['uv']=np.rint(coords.reshape(-1,2)*scale).astype('i2')
  elif o['name'].startswith('Ginkgo.Fans'):
   scale=1000
   a['uv'][:,1]=np.array([0,660,920,995,690,978,900,650],np.int16)[v[ix]%8]
  else:scale=1
  a['c']=np.rint(np.sqrt(np.clip(m['rgb'],0,1))*255).astype('u1')
  a['rm']=np.rint(np.clip([m['rough'],m['metal']],0,1)*255).astype('u1')
  # Independent container batches allow frustum rejection when walking through the square.
  section=o['name'] if o['name'].startswith('Nursery.Bed') else 'nursery' if o['name'].startswith('Nursery.Pot') else o['name'].split('.')[1] if o['name'].startswith('Border.') else ''
  if o['name'].startswith(('SM_Maple_','SM_RedPine_','SM_Tree_Autumn_')):
   # Keep each side of the square independently frustum-culled.
   section='roof' if lowest>9 else 'pines' if o['name'].startswith('SM_RedPine_') else 'row' if p[0,0]<-18 else 'east' if p[0,0]>23 else o['name']
  flex=animation(o,name,style,lowest)
  lamp=fixture(o,name)
  key=(c,style,tex.get('d',''),round(m['power'],3),scale,section,flex,lamp)
  meta=dict(layer=c,style=style,maps=tex,power=m['power'],strength=m['strength'],scale=scale,flex=flex,lamp=lamp)
  if fold_leaves(o,name,p,v,mask,uv,smooth,m,meta,key):continue
  groups[key].append(a);spec[key]=meta
def columns(a):
 b=a.view('u1').reshape(len(a),-1)
 return np.diff(b,axis=0,prepend=np.zeros((1,b.shape[1]),np.uint8)).T.tobytes()
out=[];sumtri=0;sumv=0
with (A/'city.bin').open('wb') as target:
 for key in sorted(groups):
  arr=np.concatenate(groups[key]);groups[key]=None
  # Re-index in first-use rather than spatial order to improve sequential locality.
  _,uniq,back=np.unique(arr.view('V%d'%fmt.itemsize),return_index=True,return_inverse=True)
  order=np.argsort(uniq);indices=np.empty(len(order),np.uint32);indices[order]=np.arange(len(order),dtype=np.uint32)
  indices=indices[back.ravel()];data=arr[uniq[order]]
  if len(data)<65536:indices=indices.astype('<u2')
  blob=zlib.compress(columns(data)+columns(indices),5)
  out.append(dict(**spec[key],vertices=len(data),triangles=len(arr)//3,bytes=len(blob)))
  target.write(blob);sumtri+=len(arr)//3;sumv+=len(data)
 for key in sorted(instances):
  item,blob=encode_leaves(key)
  out.append(item);target.write(blob)
  sumtri+=item['triangles'];sumv+=item['vertices']
print(len(instances),'foliage batches',sum(g.get('leaves',{}).get('count',0) for g in out),'individual leaves')
(A/'city.json').write_text(json.dumps(out,separators=(',',':')))
print(len(out),'draw groups',sumv,'vertices',sumtri,'triangles',round((A/'city.bin').stat().st_size/1.e6,2),'MB')

"""Read the editable scene, preserving UV seams, split normals and survey axes."""
from atelier import *
import numpy as np
from collections import Counter

original_groups()
T=W/'raw';T.mkdir(exist_ok=True)
maps_dir=T/'maps';maps_dir.mkdir(exist_ok=True)
def image_path(image):
 if image.packed_file:
  # Reading packed bytes works without the machine used to author the scene.
  target=maps_dir/Path(image.name).name
  if not target.suffix or target.suffix[1:].isnumeric():
   target=target.with_suffix('.'+image.file_format.lower())
  target.write_bytes(image.packed_file.data)
  return target
 original=Path(bpy.path.abspath(image.filepath))
 if not original.is_file():raise FileNotFoundError(original)
 return original

X=np.array([[1,0,0],[0,0,1],[0,-1,0]],np.float32)
textures={};mats={};entries=[];totals=Counter()
def read_mat(m):
 name=m.name
 if name in mats:return
 ns=m.node_tree.nodes;b=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
 def value(k):return b.inputs[k].default_value
 rgb=list(value('Base Color')[:3])
 rough=value('Roughness');metal=value('Metallic');emission=tuple(value('Emission Color')[:3])
 power=value('Emission Strength') if max(emission)>.00001 or b.inputs['Emission Color'].is_linked else 0.
 maps={};strength=1.
 for n in ns:
  if n.type=='NORMAL_MAP':strength=n.inputs[0].default_value
  if n.type!='TEX_IMAGE' or not n.image:continue
  f=image_path(n.image);k=f.name
  if k=='epigraph.png': role='type'
  elif n.image.colorspace_settings.name=='sRGB':role='d'
  elif '_n.' in k:role='n'
  else:role='r'
  if name.startswith('M_') and role!='d':continue
  if role!='d' and name not in ('P_iron','P_ironins','P_guide','P_post','P_granl','P_granw','P_grand','P_bark','P_bark2','P_pave','P_pitfloor','P_oak'):continue
  if k in textures and textures[k]!=str(f):k=f.parent.name+'_'+k
  textures[k]=str(f);maps[role]=k
 if 'd' in maps:rgb=[1.,1.,1.]
 if name in ('P_iron','P_ironins'):metal=.49;rough=.51
 if name=='P_pave':rough=.65
 mats[name]=dict(rgb=rgb,rough=rough,metal=metal,power=power,maps=maps,strength=strength)
def layer(o):
 n=o.name;c=o.users_collection[0].name
 if n.startswith(('Nursery.','SM_Floodlights','TreeLamps')):return 'detail'
 if n=='SM_Setts':return 'paving'
 if n in ['SM_InfoBoard','SM_Floodlights','SM_Dangan_RailAndStonework','SM_LooseStone','SM_MarkerStone','City bicycle','Windrows'] or n.startswith(('Seat.','SM_Plaza_Insets')) or c=='PROPS':return 'detail'
 if c=='PLAZA':return 'center'
 if c=='GARDEN':return 'autumn'
 if c=='GREEN':return 'green'
 if c=='STREET':return 'street'
 if n.startswith('SM_Room'):return 'inside'
 if c=='HERO_BUILDINGS':return 'block'
 return 'city'
def array(bag,attr,count,kind=np.float32):
 out=np.empty((len(bag),count),dtype=kind);bag.foreach_get(attr,out.ravel());return out
def geometry(o):
 me=o.data;name=o.name
 if not len(me.polygons) or not me.materials:return
 group=layer(o); me.calc_loop_triangles()
 tri=array(me.loop_triangles,'loops',3,np.int32)
 ix=array(me.loops,'vertex_index',1,np.int32).ravel()
 mi=array(me.loop_triangles,'material_index',1,np.int32).ravel()
 pos=array(me.vertices,'co',3)
 v=np.asarray(o.matrix_world,dtype=np.float32);lin=X@v[:3,:3]
 if np.linalg.det(lin)<0:tri=tri[:,::-1].copy()
 pos=pos@lin.T+(X@v[:3,3])
 norm=array(me.corner_normals,'vector',3)@np.linalg.inv(lin)
 norm/=np.maximum(.000001,np.linalg.norm(norm,axis=1)[:,None])
 uv=array(me.uv_layers.active.data,'uv',2) if me.uv_layers.active else np.zeros((len(ix),2),dtype=np.float32)
 keep=np.ones(len(tri),dtype=bool)
 mnames=[m.name if m else 'S_grey' for m in me.materials]
 # Preserve every closed stroke on the indoor bookshop sign at close range.
 if group in ('inside','city') and name!='SM_Room01_Sign':
  p=pos[ix[tri]];area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
  keep&=area>(.0045 if group=='inside' else .035)
 if not keep.any():return
 for k in np.unique(mi[keep]):read_mat(bpy.data.materials[mnames[k]])
 id=len(entries);np.savez(T/('%04d.npz'%id),p=pos,n=norm,uv=uv,ix=ix,t=tri[keep],m=mi[keep])
 entries.append(dict(id=id,name=name,layer=group,mats=mnames))
 totals[group]+=int(keep.sum())
for i,ob in enumerate(S.objects):
 if ob.type=='MESH' and not ob.hide_render and not ob.name.startswith('공기층'):geometry(ob)
(T/'manifest.json').write_text(json.dumps(dict(objects=entries,textures=textures,materials=mats),ensure_ascii=False),encoding='utf8')
note('geometry',dict(totals),sum(totals.values()),len(entries),len(mats),len(textures))

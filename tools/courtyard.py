"""A second editable 120 s scene in the same .blend. No drivers or add-ons.
Its meshes, UVs and packed photos are shared with the original study.
"""
from atelier import *
from fixtures import from_web
import numpy as np
import math

def clamp01(x):return max(0.,min(1.,x))
def smooth(x,a,b):
 f=clamp01((x-a)/(b-a));return f*f*(3.-2.*f)
def animate(prop,field,value,frame):
 setattr(prop,field,value);prop.keyframe_insert(data_path=field,frame=frame)
def linear(thing):
 if not thing.animation_data or not thing.animation_data.action:return
 for curve in thing.animation_data.action.fcurves:
  for key in curve.keyframe_points:key.interpolation='LINEAR'

class Graph:
 def __init__(self,tree):
  self.t=tree;self.n=tree.nodes
 def node(self,kind,x,y,label=''):
  node=self.n.new(kind);node.location=(x,y);node.label=label;return node
 def plug(self,sock,val):
  if isinstance(val,bpy.types.NodeSocket):self.t.links.new(val,sock)
  else:sock.default_value=val
 def vec(self,op,a,b,x,y,label=''):
  node=self.node('ShaderNodeVectorMath',x,y,label);node.operation=op
  self.plug(node.inputs[0],a)
  if b is not None:self.plug(node.inputs['Scale'] if op=='SCALE' else node.inputs[1],b)
  return node.outputs['Value' if op in ('DISTANCE','DOT_PRODUCT','LENGTH') else 'Vector']
 def scalar(self,op,a,b,x,y,label=''):
  n=self.node('ShaderNodeMath',x,y,label);n.operation=op;self.plug(n.inputs[0],a)
  if b is not None:self.plug(n.inputs[1],b)
  return n.outputs[0]
 def ease(self,a,lo,hi,x,y,label=''):
  n=self.node('ShaderNodeMapRange',x,y,label);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for i,b in enumerate([a,lo,hi]):self.plug(n.inputs[i],b)
  return n.outputs[0]

def wind_group():
 tree=bpy.data.node_groups.new('가을바람 · 가지와 잎','GeometryNodeTree')
 tree.is_modifier=True
 params={}
 for name,kind in [('Geometry','Geometry'),('Wind','Vector'),('Field','Vector'),('Phase','Float'),('Start','Float'),('Reach','Float'),('Tip','Vector')]:
  p=tree.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind);params[name]=p.identifier
 tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 g=Graph(tree);calc=g.scalar;vec=g.vec
 ip=g.node('NodeGroupInput',-1750,580,'식물별 기준').outputs
 pos=g.node('GeometryNodeInputPosition',-1750,140).outputs[0]
 time=g.node('GeometryNodeInputSceneTime',-1750,-180).outputs['Seconds']
 xyz=g.node('ShaderNodeSeparateXYZ',-1430,310,'뿌리 기준 높이');g.plug(xyz.inputs[0],pos)
 weight=g.ease(xyz.outputs['Z'],ip['Start'],ip['Reach'],-1160,440,'줄기 아래 고정')
 phase=vec('DOT_PRODUCT',pos,ip['Field'],-1450,60,'가지 위상')
 phase=calc('ADD',phase,ip['Phase'],-1240,50)
 def wave(freq,k,x,y,label):
  a=calc('MULTIPLY',phase,k,x,y)
  b=calc('MULTIPLY',time,math.tau*freq/24,x,y-192)
  c=calc('ADD',a,b,x+184,y)
  return calc('SINE',c,None,x+369,y,label)
 a=wave(6,1,-990,264,'가지')
 b=wave(9,1.71,-990,-140,'잔가지')
 w=wave(30,6.4,-990,-550,'잎과 풀잎 끝')
 secondary=calc('MULTIPLY',b,.38,-440,0)
 bend=calc('ADD',a,secondary,-244,175)
 bend=calc('ADD',bend,.17,-50,175)
 pull=calc('MULTIPLY',bend,weight,140,182)
 stem=vec('SCALE',ip['Wind'],pull,340,186,'줄기 이동')
 tip=g.node('GeometryNodeInputNamedAttribute',-440,-430,'잎자루 고정')
 tip.data_type='FLOAT';tip.inputs['Name'].default_value='plaza_tip'
 flutter=calc('MULTIPLY',w,tip.outputs['Attribute'],-244,-320)
 leaf=vec('SCALE',ip['Tip'],flutter,140,-290,'잎끝의 잔떨림')
 off=vec('ADD',stem,leaf,540,-25)
 deform=g.node('GeometryNodeSetPosition',753,460,'바람에 따른 변위')
 g.plug(deform.inputs['Geometry'],ip['Geometry']);g.plug(deform.inputs['Offset'],off)
 dest=g.node('NodeGroupOutput',990,460);g.plug(dest.inputs[0],deform.outputs[0])
 return tree,params

def add_wind(original,copy,wind):
 tree,params=wind
 name=original.name
 woody=name.startswith(('Ginkgo.','SM_Maple','SM_RedPine','SM_Tree_Autumn'))
 if not woody and not name.startswith(('Nursery.','Border.')):return False
 me=original.data;attr='plaza_tip'
 if not me.attributes.get(attr):
  n=len(me.vertices);ends=np.zeros(n,np.float32)
  if name.startswith('Ginkgo.Fans'):
   ends[:]=np.resize([0,.66,.92,.995,.69,.978,.9,.65],n)
  elif me.uv_layers.active:
   # Average the very small jitter at woody twigs. Large grass tips use the UV
   # distance from the root. The soil, wood chips and benches have no weights.
   indices=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',indices)
   uv=np.empty((len(me.loops),2),np.float32);me.uv_layers.active.data.foreach_get('uv',uv.ravel())
   mats=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mats)
   sizes=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',sizes)
   gains=np.array([1. if m.name.startswith('S_bot_sedge') else .22 if m.name.startswith('S_bot_') else .48 if m.name.startswith('S_canopy_pine') else .85 if m.name.startswith('S_canopy_') else .46 if m.name=='P_leaf' else 0. for m in me.materials])
   wt=np.repeat(gains[mats],sizes)
   np.maximum.at(ends,indices,np.clip(uv[:,1],0.,1.)*wt)
  me.attributes.new(attr,'FLOAT','POINT').data.foreach_set('value',ends)
 m=original.matrix_world.to_3x3();inv=m.inverted()
 norm=original.scale.z
 mod=copy.modifiers.new('가을바람','NODES');mod.node_group=tree
 spread=.066 if woody else .023
 mod[params['Wind']]=list(inv@Vector((-.976*spread,.217*spread,.003 if woody else -.0015)))
 mod[params['Tip']]=list(inv@Vector((-.009,.006,.008) if woody else (-.021,.009,.002)))
 phase=Vector((.42,-.095,-.18)) if woody else Vector((1.23,-.268,-.46))
 mod[params['Field']]=list(m.transposed()@phase)
 mod[params['Phase']]=float(original.location.dot(phase))
 mod[params['Start']]=(.53 if woody else .017)/norm
 mod[params['Reach']]=(7.85 if woody else .51 if name.startswith('Nursery.') else 1.06)/norm
 return True


def sky_of_day(scene):
 # Two overlapping samples of the same packed HDRI. Mask its photographic
 # hotspot before positioning the variable sun and moon with unit directions.
 world=S.world.copy();world.name='광장의 하루 · 하늘';scene.world=world
 nt=world.node_tree;nt.animation_data_clear()
 move=nt.nodes['Cloud Motion'].node_tree
 original=nt.nodes['Orientation']
 scale=tuple(original.inputs['Scale'].default_value)
 rotate=tuple(original.inputs['Rotation'].default_value)
 offset=tuple(original.inputs['Location'].default_value)
 hdr=nt.nodes['Sky'].image
 nt.nodes.clear()
 g=Graph(nt);v=g.vec;s=g.scalar
 def input_node(kind,title,xy):
  n=g.node(kind,xy[0],xy[1],title);n.name=title
  return n.outputs[0]
 d=g.node('ShaderNodeTexCoord',-1780,200).outputs['Generated']
 def advected(y):
  cloud=g.node('ShaderNodeGroup',-1560,y);cloud.node_tree=move
  g.plug(cloud.inputs['Direction'],d)
  direction=cloud.outputs[0]
  transform=g.node('ShaderNodeMapping',-1310,y)
  transform.inputs['Scale'].default_value=scale
  transform.inputs['Rotation'].default_value=rotate
  transform.inputs['Location'].default_value=offset
  g.plug(transform.inputs[0],direction)
  img=g.node('ShaderNodeTexEnvironment',-1080,y);img.image=hdr;g.plug(img.inputs[0],transform.outputs[0])
  gap=v('DISTANCE',direction,(.72292757,-.43437871,.53729961),-1305,y-440)
  patch=g.ease(gap,.098,.288,-1050,y-437,'사진의 태양 제거')
  clamp=v('MINIMUM',img.outputs[0],(1.92,2.11,2.36),-765,y)
  mix=g.node('ShaderNodeMixRGB',-536,y,'구름');g.plug(mix.inputs[0],patch)
  mix.inputs[1].default_value=(.311,.442,.728,1.)
  g.plug(mix.inputs[2],clamp)
  return cloud.inputs['Seconds'],mix.outputs[0]
 timeA,a=advected(1120);timeB,b=advected(285)
 blend=g.node('ShaderNodeMixRGB',-254,814,'구름 전환')
 g.plug(blend.inputs[1],a);g.plug(blend.inputs[2],b)
 ambient=input_node('ShaderNodeRGB','하늘의 빛',(-264,516))
 sky=v('MULTIPLY',blend.outputs[0],ambient,0,840)
 xyz=g.node('ShaderNodeSeparateXYZ',-1290,-650);g.plug(xyz.inputs[0],d)
 rim=g.ease(xyz.outputs['Z'],0.,.87,-963,-650)
 haze=s('SUBTRACT',1.,rim,-719,-650)
 haze=s('POWER',haze,2.61,-520,-650)
 horizon=input_node('ShaderNodeRGB','지평선',(-276,138))
 mist=v('SCALE',horizon,haze,0,217)
 sky=v('ADD',sky,mist,236,684)
 # Solar and lunar disc. Keep the intensities of the distant light sources
 # independent from sky radiance sampled for ambient occlusion.
 aim=g.node('ShaderNodeCombineXYZ',-1340,-1020,'해와 달의 방향')
 direction=v('NORMALIZE',aim.outputs[0],None,-1120,-1040)
 dist=v('DISTANCE',d,direction,-902,-1050)
 width=input_node('ShaderNodeValue','원반 크기',(-917,-1280))
 unit=s('DIVIDE',dist,width,-677,-1010)
 outer=g.ease(unit,.85,1.05,-467,-953)
 disk=s('SUBTRACT',1.,outer,-231,-944)
 pow2=s('MULTIPLY',dist,dist,-663,-1295)
 ease=s('MULTIPLY',pow2,185.,-447,-1296)
 add=s('ADD',ease,1.,-220,-1285)
 halo=s('DIVIDE',.137,add,16,-1194)
 amount=s('ADD',disk,halo,219,-933)
 color=input_node('ShaderNodeRGB','해와 달',(-28,-479))
 orb=v('SCALE',color,amount,477,-316)
 lit=v('ADD',sky,orb,701,507)
 bg=g.node('ShaderNodeBackground',910,510,'하늘');out=g.node('ShaderNodeOutputWorld',1140,510)
 g.plug(bg.inputs[0],lit);g.plug(out.inputs[0],bg.outputs[0])
 return (timeA,timeB,blend.inputs[0],ambient,horizon,aim,width,color)

def add_light(collection,kind,name,location):
 lamp=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,lamp);o.location=location
 collection.objects.link(o)
 return o

def create_day():
 S.name='01 · 철당간 산책'
 day=S.copy();day.name='02 · 바람과 하루'
 for c in list(day.collection.children):day.collection.children.unlink(c)
 for o in list(day.collection.objects):day.collection.objects.unlink(o)
 day.timeline_markers.clear()
 day.frame_start=1;day.frame_end=3600;day.frame_set(1);day.render.fps=30
 day.render.filepath='//renders/Day_';day.render.use_persistent_data=False
 day.cycles.device='CPU';day.cycles.denoiser='OPENIMAGEDENOISE';day.cycles.samples=64
 def collection(label):
  c=bpy.data.collections.new('하루 · '+label);day.collection.children.link(c);return c
 rig=collection('조명과 카메라');lampGroup=collection('야간 조명')
 root={};wind=wind_group();animated=0;special={}
 # The main .blend geometry and its UVs stay shared. Only slots which need
 # their own emission curves in this scene get an object material override.
 for src in list(S.objects):
  if src.type=='LIGHT':continue
  if src.type=='CAMERA':
   if src.name[:2] not in ('01','08'):continue
   obj=src.copy();rig.objects.link(obj)
   if src.name.startswith('01'):day.camera=obj
   continue
  group=src.users_collection[0].name
  if group not in root:root[group]=collection(GROUPS.get(group,group))
  obj=src.copy();root[group].objects.link(obj)
  if obj.type!='MESH':continue
  animated+=add_wind(src,obj,wind)
  for slot in obj.material_slots:
   m=slot.material
   if not m:continue
   n=m.name;fixture=src.name.startswith(('SM_Floodlights','TreeLamps'))
   if n=='S_glasslt' and not fixture:continue
   if n not in ('S_glasslt','S_bulb','S_sconce','S_lampw','S_r_strip','S_r_cool','S_letter','M_shops','M_signs'):continue
   if n not in special:
    copy=m.copy();copy.name='하루 · '+n
    base=next(x for x in copy.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    if n in ('S_glasslt','S_letter'):
     base.inputs['Emission Color'].default_value=(1.,.561,.228,1.) if fixture else (1.,.812,.637,1.)
    power=base.inputs['Emission Strength']
    high={'S_glasslt':12.,'S_sconce':8.,'S_bulb':11.,'S_lampw':9.,'S_letter':1.08,'M_shops':1.4,'M_signs':1.65}.get(n,10.)
    special[n]=(copy,power,min(.12,power.default_value),high)
   slot.link='OBJECT';slot.material=special[n][0]
 # The southern sky over the roofline. This is also the real-time 0 shortcut.
 cam=bpy.data.objects.new('해와 달 · 남쪽 하늘',bpy.data.cameras.new('구름 사이'))
 rig.objects.link(cam);cam.location=(-2.62,10.7,1.18)
 cam.rotation_euler=(Vector((-.25,-.5,6.24))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=12/math.tan(radians(73*.5));cam.data.clip_end=480
 day.camera=cam
 sky=sky_of_day(day)
 sun=add_light(rig,'SUN','해 · 동쪽에서 서쪽으로',(0,0,16));sun.data.angle=radians(.86)
 moon=add_light(rig,'SUN','달 · 밤하늘',(0,0,15));moon.data.angle=radians(2.65);moon.data.color=(.315,.519,1.)
 bulbs=[]
 for i,(name,pos,end,rgb,radius,fov) in enumerate(json.loads((D/'source/lamps.json').read_text(encoding='utf8'))):
  o=add_light(lampGroup,'SPOT',name,from_web(pos))
  o.rotation_euler=(from_web(end)-o.location).to_track_quat('-Z','Y').to_euler()
  watts=max(rgb);o.data.color=tuple(c/watts for c in rgb)
  o.data.spot_size=radians(fov);o.data.spot_blend=.76
  o.data.shadow_soft_size=.043 if 4<=i<12 or i>=20 else .135
  o.data.use_custom_distance=True;o.data.cutoff_distance=radius
  # The emitter sits directly on the lens. Half of a spherical source
  # lies behind the glass, so account for that in the beam power.
  factor=83. if i in (4,6,20,22) else 129. if i in (5,7,21,23) else 42. if 8<=i<=11 else 30.
  bulbs.append((o.data,watts*factor))
 animate_cycle(day,sky,sun,moon,bulbs,special)
 day.frame_set(1);S.frame_set(1)
 note('animated study',animated,'wind modifiers,',len(bulbs),'spotlights,',len(day.objects),'objects')
 return day


def animate_cycle(day,sky,sun,moon,bulbs,special):
 timeA,timeB,fade,ambient,horizon,aim,width,disc=sky
 def key(obj,val,f):animate(obj,'default_value',val,f)
 for label,h in [('아침',9),('한낮',12),('긴 그림자',15),('노을',17.7),('불이 켜지는 광장',18.34),('달빛',23.25),('새벽',5.4),('일출',6.15)]:
  day.timeline_markers.new(label,frame=1+round(((h-9)%24)*150))
 for f in range(1,3602,15):
  t=(f-1)/30
  hour=9+t/5
  angle=(hour-6)*pi/12;az=pi*.5+angle-radians(14)*sin(2*angle)
  h=math.sqrt(2)*sin(radians(32.5))*sin(angle)
  alt=math.asin(h);r=cos(alt)
  daylight=smooth(h,-.169,.36);dusk=smooth(h,-.21,.012)*(1-smooth(h,.03,.414))
  night=1-smooth(h,-.22,0.);practicals=1-smooth(h,-.099,.116)
  high=smooth(h,0.,.5373);noon=smooth(h,.5373,.76)
  energy=smooth(h,.007,.207)*(.61+.39*high)
  red=8.25+.61*noon
  animate(sun,'rotation_euler',(pi*.5-alt,0,pi-az),f)
  animate(sun.data,'energy',red*energy,f)
  animate(sun.data,'color',(1.,(1.83+3.6*high+noon*2.42)/red,(.51+2.65*high+noon*3.65)/red),f)
  animate(moon,'rotation_euler',(pi*.5+alt,0,-az),f)
  animate(moon.data,'energy',.253*smooth(-h,.03,.35),f)
  for n,power in bulbs:
   if f in (1,3601) or -.29<h<.26:animate(n,'energy',power*practicals,f)
  for _,strength,low,light in special.values():
   if f in (1,3601) or -.29<h<.26:key(strength,low+(light-low)*practicals,f)
  a=t*.8
  key(timeA,a,f);key(timeB,a-96.,f);key(fade,smooth(a,22,74),f)
  key(ambient,(.024+.881*daylight+.33*dusk,.043+.961*daylight+.144*dusk,.102+1.013*daylight+.182*dusk,1),f)
  key(horizon,(.076+.061*daylight+.881*dusk,.073+.101*daylight+.275*dusk,.131+.128*daylight+.135*dusk,1),f)
  direction=Vector((r*sin(az),r*cos(az),h))
  if h<0:direction.negate()
  for i,x in enumerate(direction):key(aim.inputs[i],x,f)
  key(width,.011 if h>=0 else .018,f)
  if h>=0:
   scale=23*smooth(h,.005,.068)
   rgb=(scale,scale*(.26+.49*high),scale*(.079+.41*high))
  else:rgb=(2.7*night,3.25*night,4.*night)
  key(disc,(*rgb,1.),f)
 for thing in [sun,moon,sun.data,moon.data,day.world.node_tree]+[n for n,_ in bulbs]+[m.node_tree for m,*_ in special.values()]:linear(thing)

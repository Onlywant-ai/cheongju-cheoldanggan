from atelier import *
from craft import Mesh,Fr,solid,MAT
import numpy as np
C=cos(.1388741857548054);T=sin(.1388741857548054)
def local(x,y):return (x*C-y*T,x*T+y*C)
def inv(x,y):return (x*C+y*T,-x*T+y*C)
def base(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mat(name):return bpy.data.materials[name]
def lin(c):return tuple((x/255/12.92 if x<=10 else ((x/255+.055)/1.055)**2.4) for x in c)
def new_texture(name,filename,rough=.54,metal=.12):
 m=solid('temp'+name,(222,218,202),rough,metal);m.name=name
 setmap(m,filename);MAT[name]=(m,1.)
 return m
def setmap(m,filename):
 n=m.node_tree.nodes.new('ShaderNodeTexImage');n.location=(-500,220)
 n.image=bpy.data.images.load(str(D/'source'/filename),check_existing=True)
 m.node_tree.links.new(n.outputs[0],base(m).inputs['Base Color']);return n
def studio():
 for m in bpy.data.materials:
  if m.name[:2] in ('S_','M_','P_'):MAT[m.name[2:]]=(m,1.)
 for name,size in dict(oak=1.64,bark2=.93,bark=1.18,granw=1.6,granl=1.2,grand=1.2,planks=1.5,post=2.1).items():
  if 'P_'+name in bpy.data.materials:MAT[name]=(mat('P_'+name),size)
 for k,c,r,met in [('slate',(52,59,57),.48,.67),('brass',(174,129,65),.39,.72),('wood',(148,82,38),.41,0),('leather',(92,49,27),.68,0),('chrome',(173,170,167),.23,.94),('tyre',(34,30,25),.84,0),('ivory',(230,209,162),.76,.08),('enamel',(18,85,82),.22,.36),('oxblood',(129,39,20),.3,.45),('reflector',(209,70,21),.32,.3),('carbon',(42,44,41),.48,.61),('hardware',(103,110,104),.37,.67),('lampgold',(255,197,124),.4,0)]:
  solid(k,c,r,met,3.5 if k=='lampgold' else 0)
def source(s):
 return s.links[0].from_socket if s.is_linked else tuple(s.default_value) if s.type in ('RGBA','VECTOR') else s.default_value
def put(m,x,i):
 if isinstance(x,bpy.types.NodeSocket):m.node_tree.links.new(x,i)
 else:
  if i.is_linked:m.node_tree.links.remove(i.links[0])
  i.default_value=x
def node(m,kind,x,y):
 n=m.node_tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def noise(m,pos,scale,x,y,detail=4,rough=.62):
 n=node(m,'TexNoise',x,y);put(m,pos,n.inputs[0])
 n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
 return n.outputs[0]
def vary(m,val,a,b,lo,hi,x,y):
 n=node(m,'MapRange',x,y);n.clamp=True
 for i,j in enumerate([val,a,b,lo,hi]):put(m,j,n.inputs[i])
 return n.outputs[0]
def mix(m,k,a,b,x,y,mode='MIX'):
 n=node(m,'MixRGB',x,y);n.blend_type=mode
 for i,j in enumerate([k,a,b]):put(m,j,n.inputs[i])
 return n.outputs[0]
def mathnode(m,op,a,b,x,y):
 n=node(m,'Math',x,y);n.operation=op;put(m,a,n.inputs[0]);put(m,b,n.inputs[1]);return n.outputs[0]
def adjust(m):
 bs=base(m);bs.location=(620,300)
 for j,n in enumerate(m.node_tree.nodes):
  if n.type=='OUTPUT_MATERIAL':n.location=(970,300)
  if n.type=='TEX_IMAGE':n.location=(-1330,420-(j-2)*268)
  if n.type=='NORMAL_MAP':n.location=(-800,-410)
 return bs,node(m,'NewGeometry',-1570,900).outputs['Position']
def grit(m,bs,f,scale,amount,distance):
 n=node(m,'Bump',358,-412);n.inputs['Strength'].default_value=amount;n.inputs['Distance'].default_value=distance
 put(m,noise(m,f,scale,-569,-607,3,.7),n.inputs['Height'])
 if bs.inputs['Normal'].is_linked:put(m,source(bs.inputs['Normal']),n.inputs['Normal'])
 put(m,n.outputs[0],bs.inputs['Normal'])
def weather():
 for name,metal,rough in [('S_patina',.67,.44),('S_bronze',.64,.34),('S_champagne',.69,.35),('S_alu',.75,.34),('S_aludk',.42,.32),('S_steel',.83,.33),('S_glasslt',.53,.18),('P_arcadeW',.26,.25),('P_arcadeS',.21,.235),('P_panels',.35,.159),('S_glass',.5,.16)]:
  if name in bpy.data.materials:
   b=base(mat(name));b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 for nm in ['P_iron','P_ironins','S_patina','S_bronze','P_post','P_granw','P_granl','P_grand','P_pitfloor','P_pave','P_oak','P_planks','S_aludk']:
  if nm not in bpy.data.materials:continue
  m=mat(nm);bs,pos=adjust(m)
  c=bs.inputs['Base Color'];rough=bs.inputs['Roughness'];metal=bs.inputs['Metallic']
  if nm=='P_pave':
   # Rain caught in shallow depressions. The coat is locally level, the dry slab retains grain.
   patch=noise(m,pos,.44,-1210,900,7,.63)
   damp=vary(m,patch,.368,.58,.842,.274,-955,990)
   wet=vary(m,patch,.497,.595,0,1,-730,720)
   tint=mix(m,1.,source(c),damp,-470,527,'MULTIPLY')
   put(m,mix(m,.7,tint,(.92,.98,1,1),-210,531,'MULTIPLY'),c)
   put(m,mix(m,wet,source(rough),(.135,.135,.135,1),-75,41),rough)
   put(m,wet,bs.inputs['Coat Weight']);bs.inputs['Coat Roughness'].default_value=.119
   bs.inputs['Coat IOR'].default_value=1.335
   grit(m,bs,pos,210,.36,.00155)
  elif nm.startswith('P_iron'):
   # Rolled lip, cast surface and anisotropic streaks beneath each coupling.
   bs.inputs['IOR'].default_value=1.61
   dr=node(m,'VectorMath',-1340,922);dr.operation='MULTIPLY';put(m,pos,dr.inputs[0]);dr.inputs[1].default_value=(1.,1.,.138)
   mott=noise(m,dr.outputs[0],12,-1060,945,5)
   wet=vary(m,mott,.36,.676,.12,.9,-823,914)
   if nm=='P_ironins':
    t=node(m,'TexImage',-1220,110);t.image=bpy.data.images.load(str(D/'source/epigraph.png'),check_existing=True);t.image.colorspace_settings.name='Non-Color';t.name='Relief'
    # Sample the same cast surface as the adjoining drums. Replace the previous placeholder strokes.
    ref=base(mat('P_iron'));n=node(m,'TexImage',-1220,-205)
    n.image=next(x.image for x in mat('P_iron').node_tree.nodes if x.type=='TEX_IMAGE' and '_d.' in x.image.name)
    color=n.outputs[0]
    refnorm=next(x.image for x in mat('P_iron').node_tree.nodes if x.type=='TEX_IMAGE' and '_n.' in x.image.name)
    for old in list(m.node_tree.nodes):
     if old.type=='TEX_IMAGE' and old.image and 'ironins_n' in old.image.name:old.image=refnorm
    for old in list(m.node_tree.nodes):
     if old.type=='TEX_IMAGE' and 'ironins_' in old.image.name:m.node_tree.nodes.remove(old)
    color=mix(m,t.outputs[0],color,(.547,.345,.167,1),-836,210)
   else:color=source(c)
   tint=mix(m,wet,(.268,.335,.391,1),(.757,.873,.961,1),-571,783)
   put(m,mix(m,1.,color,tint,52,691,'MULTIPLY'),c)
   put(m,vary(m,mott,.36,.685,.56,.24,-340,50),metal)
   put(m,vary(m,mott,.36,.685,.441,.675,48,68),rough)
   grit(m,bs,pos,249,.32,.0013)
   if nm=='P_ironins':
    emboss=node(m,'Bump',340,-805);emboss.inputs['Distance'].default_value=.0022;emboss.inputs['Strength'].default_value=.82
    put(m,source(bs.inputs['Normal']),emboss.inputs['Normal']);put(m,t.outputs[0],emboss.inputs['Height']);put(m,emboss.outputs[0],bs.inputs['Normal'])
  elif nm in ('S_bronze','S_patina','S_aludk'):
   a=noise(m,pos,8.5,-1210,922)
   b=vary(m,a,.41,.74,.0,.69,-941,802)
   put(m,mix(m,b,source(c),(*lin((67,89,78)),1),-308,528),c)
   put(m,vary(m,a,.375,.68,.283,.62,32,-74),rough)
   grit(m,bs,pos,198,.15,.00093)
  else:
   n=noise(m,pos,1.95,-1250,930,6)
   sep=node(m,'SeparateXYZ',-967,1150);put(m,pos,sep.inputs[0]);h=sep.outputs[2]
   h1=vary(m,h,-.25,.55,.52,1.,-660,1105)
   b=vary(m,n,.31,.69,.72,1.09,-662,762)
   ao=mathnode(m,'MULTIPLY',h1,b,-436,878)
   t=mix(m,1.,source(c),ao,-179,626,'MULTIPLY')
   put(m,t,c);grit(m,bs,pos,190,.48 if nm=='P_post' else .31,.0022)
 # Real shop windows in front of the original room meshes. A single thin sheet, no double refraction.
 if 'S_glasspane' in bpy.data.materials:
  m=mat('S_glasspane');ns=m.node_tree.nodes
  b=base(m);b.inputs['Base Color'].default_value=(.3,.4,.455,1);b.inputs['Roughness'].default_value=.065;b.inputs['Metallic'].default_value=.62
  tr=node(m,'BsdfTransparent',-58,-230);tr.inputs[0].default_value=(.856,.952,.987,1.)
  fr=node(m,'Fresnel',-367,425);fr.inputs[0].default_value=1.52
  w=vary(m,fr.outputs[0],0,1,.145,.98,-122,428)
  blend=node(m,'MixShader',415,250);put(m,w,blend.inputs[0]);put(m,tr.outputs[0],blend.inputs[1]);put(m,b.outputs[0],blend.inputs[2])
  ns.get('Material Output').location=(678,297);put(m,blend.outputs[0],ns.get('Material Output').inputs[0])
 # fine diffusion through foliage
 for nm in ['P_leaf']:
  if nm not in bpy.data.materials:continue
  m=mat(nm); b=base(m);b.inputs['Roughness'].default_value=.7
  tr=node(m,'BsdfTranslucent',100,-226);put(m,source(b.inputs['Base Color']),tr.inputs[0])
  blend=node(m,'MixShader',420,220);blend.inputs[0].default_value=.3
  put(m,b.outputs[0],blend.inputs[1]);put(m,tr.outputs[0],blend.inputs[2])
  m.node_tree.nodes.get('Material Output').location=(646,230)
  put(m,blend.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
def board():
 m=new_texture('P_Guide','guide.png',.51,.09);bs=base(m);bs.inputs['Specular IOR Level'].default_value=.24
 ob=bpy.data.objects['SM_InfoBoard'];me=ob.data;me.materials[1]=m
 for p in me.polygons:
  if p.material_index==1:
   for j,t in zip(p.loop_indices,[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]):me.uv_layers.active.data[j].uv=t
 o=bpy.data.objects['SM_Cheoldanggan_Iron'];o['note']='용두사철당기 표제와 날짜 발췌를 세 번째 철통에 조판. 전체 탁본 복원 아님.'
def paving():
 # Physically bevel individual granite slabs. Segments of contiguous paving follow the old UV survey.
 rnd=random.Random(118);joined=json.loads((D/'source/joints.json').read_text());o=bpy.data.objects['SM_Plaza_Paving']
 o.location.z-=.008
 V=[];F=[];U=[];cuts=0
 for i in range(-51,61):
  x=-1.5275+i*.275;j=-44
  while j<52:
   y=1.0875+j*.275
   end=j+1
   while end<52 and joined[-end%32][i%32] and end-j<3:end+=1
   y1=1.0875+end*.275
   j=end
   if -3.15<x and x+.275<3.20 and -2.75<y and y1<2.77:continue
   gap=rnd.uniform(.00165,.00314);a=rnd.uniform(.0013,.0034)
   h=rnd.uniform(-.0014,.0011)
   cuts+=1
   ix=len(V)
   for q,z in ((gap,-.00835),(gap,h-rnd.uniform(.0019,.0035)),(gap+a,h)):
    for X,Y in ((x+q,y+q),(x+.275-q,y+q),(x+.275-q,y1-q),(x+q,y1-q)):
     V.append((*local(X,Y),z));U.append(((X+1.5275)/8.8,(Y-1.0875)/8.8))
   for k in (ix,ix+4):
    for r in range(4):
     f=(r+1)%4;F.append((k+r,k+f,k+4+f,k+4+r))
   F.append((ix+8,ix+9,ix+10,ix+11))
 me=bpy.data.meshes.new('Setts');me.from_pydata(V,[],F)
 uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',np.asarray(U,np.float32)[np.asarray(F)].ravel());me.materials.append(mat('P_pave'));me.update()
 ob=make('SM_Setts',me,'STREET');ob['stone_count']=cuts
 note('slabs',cuts)

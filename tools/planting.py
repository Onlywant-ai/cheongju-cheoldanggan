"""Rooted container planting for the four stone beds and the six cafe pots.
Coordinates and sizes are derived from the existing street furniture, in metres.
The leaves, wood, earth and mulch are actual geometry in both renderers.
"""
import bmesh
from surfaces import Vector, S, bpy, math, random, cos, sin, make, coll, node, solid, MAT, base, lin, put, note, np

V=Vector
UP=V((0,0,1))
TAU=math.tau
GOLD=2.39996323
def unit(a):
 return V((cos(a),sin(a),0))
def sat(v):
 return min(1.,max(0.,v))
def norm(x):
 return x.normalized() if x.length_squared>1.e-12 else UP.copy()

# Each palette is ordered from shaded interior growth to young sunlit tips.
PALETTES={
 'russet':[(57,34,26),(89,35,30),(120,41,30),(144,47,34),(174,60,35),(199,76,37),(219,105,44),(214,131,54)],
 'box':[(26,46,31),(33,62,36),(45,79,41),(65,94,43),(78,112,46),(97,130,49),(122,147,58),(154,165,71)],
 'cedar':[(20,43,34),(24,58,38),(35,72,48),(42,86,52),(55,100,59),(76,116,63),(105,134,66),(139,151,78)],
 'sedge':[(48,66,28),(65,80,36),(81,105,42),(109,126,51),(130,147,56),(154,163,73),(183,175,85),(199,183,110)],
 'creep':[(29,51,29),(40,71,31),(50,81,36),(61,98,54),(78,118,55),(95,129,66),(125,142,60),(153,160,76)]
}
WOODY=[(58,40,28),(88,60,38),(107,74,43),(100,84,43),(85,88,41)]
BARK=[(46,34,27),(58,41,31),(63,47,36),(83,58,41),(99,71,46),(111,82,58),(73,61,45),(133,111,85)]
def materials():
 for name,pal in PALETTES.items():
  for i,c in enumerate(pal):
   m=solid('bot_'+name+str(i),c,.46 if name in ('box','russet') else .63)
   bs=base(m)
   bs.inputs['Specular IOR Level'].default_value=.27
   x=node(m,'BsdfTranslucent',115,-235)
   x.inputs[0].default_value=(*lin(c),1)
   mix=node(m,'MixShader',375,170);mix.inputs[0].default_value=.19 if name!='cedar' else .13
   put(m,bs.outputs[0],mix.inputs[1]);put(m,x.outputs[0],mix.inputs[2])
   out=m.node_tree.nodes.get('Material Output');out.location=(600,165);put(m,mix.outputs[0],out.inputs[0])
 for j,c in enumerate(WOODY):solid('shoot'+str(j),c,.86)
 for j,c in enumerate(BARK):solid('mulch'+str(j),c,.93)

class Plant:
 def __init__(self,seed,origin,rotation=0.):
  self.origin=V(origin);self.rotation=rotation
  self.r=random.Random(seed);self.U=self.r.uniform
  self.v=[];self.uv=[];self.f=[];self.mat=[];self.keys={};self.counts={}
 def verts(self,pts,coords=None):
  n=len(self.v);self.v.extend(pts);self.uv.extend(coords if coords is not None else [(0.,0.)]*len(pts))
  return n
 def face(self,key,*ix):
  self.f.append(ix);self.mat.append(self.keys.setdefault(key,len(self.keys)))
 def end(self,name):
  mesh=bpy.data.meshes.new(name)
  mesh.from_pydata(self.v,[],self.f)
  for k in self.keys:mesh.materials.append(MAT[k][0])
  mesh.polygons.foreach_set('material_index',np.asarray(self.mat,np.int32))
  mesh.polygons.foreach_set('use_smooth',np.ones(len(self.f),bool))
  tex=mesh.uv_layers.new(name='UVMap')
  idx=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',idx)
  tex.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32)[idx].ravel())
  mesh.update()
  obj=make(name,mesh,'GREEN');obj.location=self.origin;obj.rotation_euler.z=self.rotation
  for k,n in self.counts.items():obj[k]=n
  obj['root_height']=self.origin.z
  return obj
 def stem(self,pts,ra,rb,shade=1,n=4):
  key='shoot'+str(shade)
  prev=None
  for i,p in enumerate(pts):
   d=norm(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)])
   x=norm(prev-d*prev.dot(d)) if prev is not None else norm(d.cross(UP if abs(d.z)<.95 else V((1,0,0))))
   y=d.cross(x);prev=x;rad=ra+(rb-ra)*i/(len(pts)-1)
   k=self.verts([p+rad*(x*cos(j*TAU/n)+y*sin(j*TAU/n)) for j in range(n)])
   if i:
    for j in range(n):
     b=(j+1)%n
     self.face(key,k-n+j,k-n+b,k+b,k+j)
 def blade(self,at,d,L,width,pal,shade,roll=.0,droop=.19,small=False):
  # The pointed base follows the stem. A raised central rib, cupped flanks and
  # a drooping tip keep the outline and light response different on every leaf.
  a=norm(d)
  right=norm(a.cross(UP if abs(a.z)<.995 else V((1.,0.,0.))))
  across=right*cos(roll)+a.cross(right)*sin(roll)
  up=norm(across.cross(a))
  def P(t,w,h):
   return at+a*(L*t)+across*(width*w*.5)+up*(h*width)-UP*(L*droop*t*t)
  key='bot_'+pal+str(min(7,max(0,int(shade))))
  self.counts[pal]=self.counts.get(pal,0)+1
  if small:
   k=self.verts([at,P(.54,-1,.07),P(.53,0,-.085),P(.54,1,.1),P(1,0,.018)],[(.5,0),(0,.54),(.5,.53),(1.,.54),(.5,1)])
   for a1,b,c in [(0,2,1),(0,3,2),(1,2,4),(2,3,4)]:self.face(key,k+a1,k+b,k+c)
   return
  oval=pal in ('box','creep')
  left,right=(.41,.80) if oval else (.31,.63)
  w1,w2=(.94,.87) if oval else (.866,.927)
  bend=self.U(-.132,.132)
  k=self.verts([at,P(left,-w1,.086),P(left,0,-.086),P(left,w1,.072),P(right,-w2+bend,.10),P(right,bend,-.041),P(right,w2+bend,.11),P(1,bend*2,0)],[(.5,0),(0,left),(.5,left),(1,left),(0,right),(.5,right),(1,right),(.5,1)])
  for poly in ((0,2,1),(0,3,2),(1,2,5,4),(2,3,6,5),(4,5,7),(5,6,7)):
   self.face(key,*(k+j for j in poly))
 def bush(self,root,radius,height,pal,scale=1.,variant=0):
  # Irregular leaders rise out of the soil. Alternating lateral shoots carry
  # opposite pairs of leaves all the way from the interior to the crown.
  u=self.U;red=pal=='russet'
  N=20 if red else 24
  baseheight=root.z
  phase=u(0,TAU)
  top=root+V((u(-.12,.12)*radius,u(-.12,.12)*radius,height*.29))
  self.stem([root-.026*UP,root+.07*height*UP,top],.014*scale,.006*scale,0,6)
  for j in range(N):
   t=(j+.5)/N
   a=phase+GOLD*j+u(-.24,.24);out=unit(a);side=unit(a+1.5708)
   r=radius*(1-t**1.65)**.57*u(.66,.96)
   z=height*(.26+.65*t+u(-.064,.06))
   rootDistance=u(.015,.095)*radius
   if j<8:start=root+out*rootDistance-UP*.015
   else:
    # Anchor the taller shoots on the actual two-segment trunk.
    collar=root+UP*(height*.07)
    start=collar.lerp(top,(t-.295)*1.25)
   bend=u(-.25,.25)*radius
   end=root+out*r+UP*z+side*bend
   m=start.lerp(end,.49)-out*r*.147+UP*(height*.048)+side*bend*.36
   self.stem([start,m,end],.0054*scale,.00145*scale,1 if j%3 else 2,5)
   # Smaller stems under the top stop the lower foliage becoming a flat skirt.
   forks=5 if red else 6
   for k in range(forks):
    s=.21+.77*(k+u(.08,.61))/forks
    p=start.lerp(m,s*2) if s<=.5 else m.lerp(end,s*2-1.)
    sign=1 if (k+j)%2 else -1
    ax=unit(a+sign*u(.54,1.62))
    lean=u(.18,.95) if k<forks-1 else u(.71,1.7)
    if t<.22:lean-=.33
    run=norm(ax+out*.31+UP*lean)*u(.37,.63)*radius
    q=p+run+UP*height*.017
    mid=p.lerp(q,.52)-UP*(radius*.057)
    self.stem([p,mid,q],.00185*scale,.00058*scale,2 if red else 3,3)
    rot=u(-.41,.41)
    leafs=5 if red else 6
    for l in range(leafs):
     f=(l+.48)/leafs;node=p.lerp(mid,2*f) if f<.5 else mid.lerp(q,2*f-1)
     for sideSign in (-1,1):
      fan=unit(a+sign*.77+sideSign*(u(.89,1.34)-f*.23)+rot+(.52 if l%2 else 0))
      direction=norm(fan+norm(run)*(.15+.40*f)+UP*u(.08,.97))
      length=u(.047,.084)*scale if red else u(.039,.065)*scale
      width=length*(u(.33,.5) if red else u(.5,.69))
      bright=1.12+3.2*(node.z-baseheight)/height+1.56*f+u(-1.1,1.24)+.53*min(1,r/radius)
      if red and j%7==0:bright-=1.12
      self.blade(node,direction,length,width,pal,bright,u(-.88,.88),u(.105,.49))
    self.blade(q,norm(run)+.33*UP,.061*scale,.026*scale,pal,u(4.75,7.98),u(-.5,.5))
 def grass(self,root,radius,height,blades=105):
  # Arching variegated sedge. Length is spread unequally through the tussock.
  u=self.U;phase=u(0,TAU)
  for j in range(blades):
   t=(j+.5)/blades
   a=phase+j*GOLD+u(-.25,.25);axis=unit(a);tan=unit(a+1.5708)
   start=root+axis*t*radius*.31-UP*.014
   high=height*u(.69,1.2)*(1-.18*t);reach=radius*t**.67*u(.72,1.34)
   turn=u(-.21,.21)
   width=u(.007,.016)*min(1.,height/.23)
   shade=int(u(1.35,6.8))
   if j%13==0:shade=7
   for k in range(5):
    f=k*.25;side=norm(tan+axis*(f*.54+turn))
    p=start+axis*(reach*f*(.29+.74*f))+UP*high*(1.5*f-.5*f*f-.74*t*t*f**3)+tan*turn*radius*f*f
    wing=side*(width*.5*(1-.93*f*f))
    q=self.verts([p-wing,p+wing],[(0,f),(1,f)])
    if k:self.face('bot_sedge'+str(shade),q-2,q-1,q+1,q)
  self.counts['sedge']=self.counts.get('sedge',0)+blades

 def cedar(self,root,radius,height,street=False):
  # A central leader, bent woody boughs and flat, upward-facing sprays.
  # Stagger branch lengths and tips to keep the taper soft at every angle.
  u=self.U;lean=unit(u(0,TAU))*radius*.095
  def trunk(t):return root+UP*height*t+lean*(t*t)
  self.stem([trunk(t)for t in (-.018,.26,.57,.83,.993)],.054*radius,.006*radius,1,7)
  phi=u(0,TAU)
  n=96 if street else 144
  for j in range(n):
   t=(j+u(.11,.89))/n
   a=phi+GOLD*j+u(-.18,.18);ray=unit(a);cross=unit(a+1.57)
   r=radius*(.79+.18*sin(5.31*t+.13)+.066*cos(3*a+1.7))*max(.005,1-t**1.11)**.56*u(.76,1.21)
   z=.046+.907*t
   reach=min((1.-z)*(.48+.21*cos(phi+j*2.31)),u(.117,.215)*(.86+.22*t))
   start=trunk(z)
   shoulder=start+ray*r*.56+UP*height*(.11*reach-u(.0,.027)) + cross*u(-.056,.056)*radius
   tip=start+ray*r+UP*height*reach
   self.stem([start,shoulder,tip],radius*.013*(1-.47*t),radius*.0037,1,4)
   forks=8 if street else 10
   for l in range(forks):
    f=(l+u(.1,.92))/forks
    spot=start.lerp(shoulder,f*2) if f<.5 else shoulder.lerp(tip,f*2-1)
    side=(-1 if l%2 else 1)
    dr=norm(cross*side*u(.49,1.41)+ray*u(.44,1.19)+UP*u(.8,1.92))
    length=u(.21,.384)*radius*(1.02-.32*t)*(1.-.40*t**6)
    depth=side*u(-.14,.29)*radius
    level=1.3+f*2.82+1.24*t+u(-1.,.93)
    # Overlapping folded scale sprays, with short sidelets opening into light.
    shift=norm(cross*(.81+depth)-ray*(side*.54)+UP*u(-.31,.21))
    axis=spot+dr*length
    self.blade(spot,dr,length,.32*length,'cedar',level,u(-1.14,1.14),-.02,True)
    for b in range(5):
     w=.14+b*.152
     joint=spot.lerp(axis,w)
     sign=-1 if b%2 else 1
     tipdir=norm(dr+shift*sign*(1.0-.52*w)+UP*.12)
     L=length*(.59-w*.21)*u(.77,1.15)
     self.blade(joint,tipdir,L,L*u(.308,.52),'cedar',level+w*1.48+u(-.38,.29),u(-1.03,1.03),-.058,True)
  for i in range(19):
   q=trunk(u(.856,.969));d=unit(i*GOLD)*u(.18,.76)+UP
   self.blade(q,d,height*u(.048,.086),radius*.08,'cedar',u(3,6.8),u(-1.2,1.2),0)
 def chip(self,q,sz,col):
  u=self.U;a=u(0,TAU)
  ax=unit(a)*sz;bx=unit(a+1.57)*sz*u(.3,.83)
  p=[q+ax,q+bx,q-ax*.91,q-bx]
  k=self.verts(p+[q+ax*.11+UP*u(.23,.59)*sz])
  for i in range(4):self.face('mulch'+str(col),k+i,k+(i+1)%4,k+4)
 def dirt(self,root,radius):
  u=self.U;x=root
  rings=7;steps=34
  k=self.verts([x])
  for j in range(1,rings+1):
   kk=self.verts([x+unit(i*TAU/steps)*radius*j/rings+UP*u(-.002,.002) for i in range(steps)])
   for i in range(steps):
    m=(i+1)%steps;key='mulch'+str(self.r.randrange(3))
    if j==1:self.face(key,k,kk+i,kk+m)
    else:self.face(key,kk-steps+i,kk+i,kk+m,kk-steps+m)
  for i in range(97):
   self.chip(x+unit(u(0,TAU))*u(.09,.96)**.6*radius,u(.004,.021),self.r.randrange(1,7))
 def bed(self):
  u=self.U
  # The stone cap is .56 m above pavement. The earth rises a little towards
  # the middle. Wood chips, fallen leaves and seedlings break the flat surface.
  a=.491;b=.414
  def z(x,y):
   return .002+.011*(1-(x/.5)**2)*(1-(y/.416)**2)+.0016*sin(37*x+24*y)+.0012*cos(41*y-7*x)
  lx,ly=38,31
  for j in range(ly+1):
   for i in range(lx+1):
    x=(2*i/lx-1)*a;y=(2*j/ly-1)*b
    if i not in (0,lx):x+=u(-.006,.006)
    if j not in (0,ly):y+=u(-.006,.006)
    k=self.verts([V((x,y,z(x,y)+u(-.0019,.0019)))])
    if j and i:self.face('mulch'+str(self.r.choice((0,0,1,1,1,2))),k-lx-2,k-lx-1,k,k-1)
  # Rest the grit on both the dark soil and the low outer lip.
  for i in range(1093):
   x=u(-.476,.476);y=u(-.391,.391)
   self.chip(V((x,y,z(x,y))),u(.004,.018),self.r.choice((0,1,2,2,2,3,3,4,4,5,6,7)))
  for i in range(23):
   x=u(-.45,.45);y=u(-.37,.37)
   self.blade(V((x,y,z(x,y)+.004)),unit(u(0,TAU))+UP*.031,u(.026,.048),u(.012,.024),'russet',u(1,7.95),u(-.16,.16),.075,True)
  # Ground-hugging stems in small, separate tufts.
  for pos in [(-.345,-.205),(-.139,-.295),(.395,-.17),(.125,.26),(-.012,-.12)]:
   center=V((pos[0]+u(-.042,.042),pos[1]+u(-.03,.03),.000))
   for j in range(8):
    ray=unit(j*GOLD+u(-.2,.2))
    end=center+ray*u(.035,.105)+UP*u(.042,.138)
    self.stem([center,end],.0016,.00068,4,3)
    for k in range(6):
     s=(k+1)/6;d=ray+unit((k-2)*2.12+j)*.99+UP*u(.03,.93)
     self.blade(center.lerp(end,s),d,u(.023,.044),u(.012,.027),'creep',1.72+s*4+u(-.75,1.35),u(-.44,.44),.31)
  self.grass(V((-.35,-.263,0)),.122,.147,48)
  self.grass(V((.22,-.211,0)),.183,.265,129)
  self.grass(V((.341,.277,0)),.126,.166,45)
  self.bush(V((-.238,.012,.003)),.229,.52,'russet',1.0)
  self.bush(V((.197,.091,.003)),.239,.414,'box',.925)
 def pot(self,radius,pal,s):
  root=V((0,0,0));self.dirt(root,radius*.867)
  if pal=='cedar':
   self.cedar(root,s*1.115,s*4.14)
  else:
   self.bush(root,s*.553,s*(1.265 if pal=='russet' else 1.035),pal,.64+s*.82)

 def twig(self,start,end,size,palette,level,number=11):
  u=self.U;d=norm(end-start);a=u(0,TAU)
  self.stem([start,end],size*.052,size*.011,1,3)
  for i in range(number):
   f=(i+.4)/number
   b=unit(a+GOLD*i)
   vec=d*u(.45,1.48)+b+UP*u(.06,.48)
   self.blade(start.lerp(end,f),vec,size*u(.73,1.37),size*u(.46,.81),palette,level+f*2+u(-1.07,.97),u(-.97,.97),.19,True)
 def clipped(self,origin,r,z,pal,n=24):
  # Leafy branchlets at different radii, with visible stems behind the gaps.
  u=self.U;start=origin+.05*z*UP
  self.stem([origin-UP*.02,start],.066*r,.051*r,0,5)
  for i in range(n):
   a=GOLD*i+u(-.23,.23);t=(i+.35)/n
   ray=unit(a);side=unit(a+1.57)
   dx=r*(1.-(.16+1.23*(t-.29)**2))*u(.79,1.04)
   target=start+ray*dx+UP*z*(.176+.725*t+u(-.048,.048))
   fork=start.lerp(target,.53)+UP*z*.072
   self.stem([start,fork,target],.028*r,.011*r,1,3)
   for j in range(5):
    p=fork.lerp(target,(j+.07)/5)
    d=(ray*u(-.04,.22)+side*(1 if j%2 else -1)*u(.13,.35))*r
    self.twig(p,p+d+UP*u(.029,.248)*z,r*u(.225,.336),pal,1.28+t*2.44,8)
 def high_branch(self):
  u=self.U
  trunk=[V((0,0,-.04)),V((.023,.0,1.28)),V((-.014,.06,2.06)),V((0,0,2.79))]
  self.stem(trunk,.133,.059,0,11)
  limbs=[]
  # Split the trunk into offset scaffold limbs before adding the short sprays.
  for b in range(14):
   ray=unit(b*GOLD);height=(b+.5)/14.
   foot=trunk[1].lerp(trunk[2],.52+height*.45) if b<4 else trunk[2].lerp(trunk[3],.09+.9*height)
   elbow=foot+ray*u(.22,.44)+UP*u(.28,.44)
   fork=ray*u(.56,1.0)+UP*(2.41+1.66*height)+unit(b*GOLD+1.57)*.134
   self.stem([foot,elbow,fork],.065,.025,0,6)
   limbs.append(fork)
  for i in range(119):
   a=GOLD*i;z=2*(i+.54)/119-1
   normal=unit(a)*math.sqrt(max(.0,1.-z*z))+UP*z
   mid=V((0,0,3.51))+normal*u(1.35,1.644)
   start=min(limbs,key=lambda v:(mid-v).length_squared)
   part=start.lerp(mid,.49)+UP*u(-.094,.095)
   self.stem([start,part,mid],.023,.006,1,4)
   for j in range(8):
    p=part.lerp(mid,u(.22,.99))
    direction=norm(normal+unit(j*GOLD+a)*u(.29,.95)+UP*u(-.43,.48))
    q=p+direction*u(.27,.52)
    self.twig(p,q,u(.135,.210),'box',1.22+z*.93+u(.07,1.85),10)
 def hedgerow(self,w,d,h):
  u=self.U
  # Many shrubs sharing one trough, with broken edge growth over the lip.
  rows=2 if d>1.1 else 1
  cols=10 if rows==1 else 8
  if rows==1:
   # A real bed behind the narrow stone wall instead of empty air.
   k=self.verts([V((x,y,z)) for z in (-.59,.049) for x,y in [(-w*.5,-d*.52),(w*.5,-d*.52),(w*.5,d*.52),(-w*.5,d*.52)]])
   for b in range(4):self.face('mulch0',k+b,k+(b+1)%4,k+(b+1)%4+4,k+b+4)
   self.face('mulch2',k+4,k+5,k+6,k+7)
  for j in range(cols):
   for line in range(rows):
    start=V((((j+.5)/cols-.5)*w,((line+.5)/rows-.5)*d,-.012))
    height=h*u(.913,1.02)
    for i in range(17):
     t=(i+.15)/17;axis=unit(i*GOLD+j+line*2.86)
     target=start+V((axis.x*(w/cols)*.56,axis.y*(d/rows)*.48,height*(.062+.82*t)))
     start0=start+V((axis.x*u(.09,.20),axis.y*u(.12,.24),-.011))
     self.stem([start0,target],.014,.004,1,3)
     for k in range(4):
      p=start0.lerp(target,.68+.08*k)
      end=p+unit(GOLD*k+i)*u(.124,.213)+UP*(height*u(.11,.282))
      self.twig(p,end,u(.118,.177),'box',1.21+t*2.06,8)


def sink_bed(index,center):
 # Cut an actual recess into each cap. Keep the street furniture and its UVs.
 data=bpy.data.objects['SM_StreetFurniture_Rest%d'%index].data
 bm=bmesh.new();bm.from_mesh(data)
 try:
  cap,=[f for f in bm.faces if data.materials[f.material_index].name=='P_granl' and abs(f.calc_center_median().z-.56)<.001 and f.calc_area()>.8]
  assert (cap.calc_center_median()-center).length<.04
  old={v for f in bm.faces if data.materials[f.material_index].name=='S_soil' and f.calc_center_median().z>.55 for v in f.verts}
  for v in old:v.co.z-=.039
  for inset,depth in ((.045,0.),(.005,-.005),(.001,-.031)):
   bmesh.ops.inset_individual(bm,faces=[cap],thickness=inset,depth=depth,use_even_offset=True,use_interpolate=True)
   for e in cap.edges:e.smooth=False
  assert .752<cap.calc_area()<.82 and abs(cap.calc_center_median().z-.524)<.001
  bm.normal_update();bm.to_mesh(data);data.update()
 finally:bm.free()

def replant():
 materials()
 plants=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('SM_Shrub','SM_Conifer')) and '_Core' not in o.name]
 red=sorted([o for o in plants if o.name.startswith('SM_ShrubRed') and abs(o.location.z-.55)<.001],key=lambda o:o.name)
 pots=sorted([o for o in plants if 20<o.location.y<22 and .25<o.location.z<.34],key=lambda o:o.location.x)
 assert len(red)==4 and len(pots)==6,(len(red),len(pots))
 replaced=[];grown=[]
 for i,o in enumerate(red):
  ang=o.rotation_euler.z
  center=o.location+unit(ang)*.25-unit(ang-math.pi*.5)*.0465;center.z=.539
  sink_bed(i,center)
  anchors=[p for p in plants if (p.location-center).length<.75]
  assert len(anchors)==3
  replaced.extend(anchors)
  bed=Plant(3127+i*151,center,ang)
  bed.bed();grown.append(bed.end('Nursery.Bed.%d'%i))
 for i,o in enumerate(pots):
  stem=o.location.copy();stem.z=.359
  pot=Plant(90619+i*213,stem,o.rotation_euler.z)
  s=float(o.scale.x)
  pot.pot(.20 if s>.4 else .17,'cedar' if 'Conifer' in o.name else ('russet' if 'Red' in o.name else 'box'),s)
  ob=pot.end('Nursery.Pot.%d'%i);grown.append(ob)
  filler=[x for x in S.objects if x.name.startswith(('SM_Shrub_Core','SM_Conifer_Core')) and (x.location-o.location).length<.008]
  assert len(filler)==1
  replaced.extend([o,*filler])
 assert len(replaced)==24
 # Other instances of the same two source shapes occur outside the walking
 # bounds. Keep the skyline and the row lengths, with coarser shoots there.
 sides=[o for o in plants if o not in replaced]
 sides+=[o for o in S.objects if o.name.startswith(('SM_Juniper_Topiary','SM_Hedge')) and '_Core' not in o.name]
 sides=sorted(sides,key=lambda o:o.name)
 assert len(sides)==30,len(sides)
 for j,o in enumerate(sides):
  kind=o.name.split('_')[1]
  plant=Plant(5481+j*811,o.location,o.rotation_euler.z)
  s=float(o.scale.x);zero=V((0,0,0))
  if kind=='Conifer':plant.cedar(zero,1.14*s,4.35*s,True)
  elif kind=='Juniper':plant.high_branch()
  elif kind.startswith('Hedge'):
   if kind=='HedgeTall':plant.hedgerow(5.35*s,.85,1.285)
   else:plant.hedgerow(5.1*s,1.81,.542)
  else:
   autumn=kind=='ShrubRed'
   plant.clipped(zero,s*.583,s*(1.174 if autumn else .979),'russet' if autumn else 'box',17 if s<1 else 22)
  group='West' if o.location.x<-15 else 'East' if o.location.x>15 else 'Roof'
  plant.end('Border.%s.%s.%02d'%(group,kind,j))
 hidden=[o for o in S.objects if '_Core' in o.name and o.name.startswith(('SM_Hedge','SM_Conifer','SM_Juniper')) and o not in replaced]
 note('edge shrub replacements',len(sides),'removed internal shapes',len(hidden)+6)
 assert len(hidden)==9
 bpy.data.batch_remove(replaced+sides+hidden)
 bpy.context.view_layer.update()
 note('planting',len(grown),'containers',sum(len(o.data.polygons) for o in grown),'faces',sum(len(o.data.vertices)for o in grown),'verts')
 return grown

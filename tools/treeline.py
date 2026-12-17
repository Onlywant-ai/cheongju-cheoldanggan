"""Street maples, a red pine border, two raised beds and a roof terrace.
Generate the stems first, then grow short shoots and folded leaves from them.
Dimensions are in metres in the Blender XY plane. The pines and the corner
juniper are offset from the facade and the stone plinth, including wind clearance.
"""
from leaf_shapes import TEMPLATES
from planting import Plant,V,UP,unit,norm,sat,TAU,GOLD,lin,solid,base,node,put
from surfaces import D,Mesh,Fr,json,bpy,math,S,coll,note,MAT

PALETTES={
 'maple':[(68,23,20),(96,24,20),(125,30,22),(151,34,22),(169,39,19),
          (185,43,21),(199,56,24),(216,74,27),(224,91,30),(231,116,38),(238,145,48),(238,163,66)],
 'copper':[(64,34,19),(91,41,21),(118,50,20),(144,64,21),(166,73,21),(183,88,27),
           (201,100,31),(204,122,40),(218,144,46),(222,158,53),(233,180,64),(232,192,86)],
 'honey':[(53,49,25),(82,68,23),(101,81,24),(127,91,21),(150,108,29),(159,122,29),
          (181,139,37),(195,147,43),(206,156,50),(219,172,58),(229,186,78),(230,199,99)],
 'pine':[(17,36,29),(23,48,33),(28,54,37),(30,63,39),(36,72,43),(44,80,47),
         (54,87,50),(62,96,52),(75,108,55),(86,117,59),(106,129,63),(134,146,77)]
}
JUNIPER_SITE=(-18.61,-3.96,.238)
SPINES=json.loads((D/'source/pines.json').read_text())
PINES=[(0,44.311,.54,.90),(1,-57.872,.874,1.),(0,-6.578,1.037,1.08),
       (1,-6.533,.504,1.05),(2,-6.12,.912,.95)]
NAMES=('SM_Maple_','SM_RedPine_','SM_Tree_Autumn_')
def materials():
 for prefix in ('P_','S_'):
  for m in bpy.data.materials:
   if m.name.startswith(prefix):MAT[m.name[2:]]=(m,1.)
 for name,colors in PALETTES.items():
  for i,rgb in enumerate(colors):
   m=solid('canopy_'+name+str(i),rgb,.64 if name=='pine' else .57)
   bs=base(m);bs.inputs['Specular IOR Level'].default_value=.23
   back=node(m,'BsdfTranslucent',100,-210)
   back.inputs[0].default_value=(*lin(rgb),1.)
   mix=node(m,'MixShader',365,186);mix.inputs[0].default_value=.13 if name=='pine' else .29
   put(m,bs.outputs[0],mix.inputs[1]);put(m,back.outputs[0],mix.inputs[2])
   out=m.node_tree.nodes.get('Material Output');out.location=(603,186);put(m,mix.outputs[0],out.inputs[0])
 for i,rgb in enumerate([(56,36,27),(72,42,25),(89,53,31),(98,65,43),(112,71,39),(87,62,41)]):
  solid('twig'+str(i),rgb,.86)
 solid('treecord',(73,59,46),.93)
 solid('treestake',(131,97,66),.78)

def along(path,t):
 f=sat(t)*(len(path)-1);i=min(len(path)-2,int(f));return path[i].lerp(path[i+1],f-i)

class Tree(Plant):
 def __init__(self,seed,origin,h,r,kind,palette,shade):
  super().__init__(seed,origin)
  self.h=h;self.rmax=r;self.kind=kind;self.pal=palette;self.tint=shade
  self.pine=kind=='pine';self.hero=kind=='plaza';self.row=kind=='row'
  self.bark='bark' if self.pine else 'bark2'
  self.phase=self.U(.0,TAU);self.secondary=self.U(.0,TAU)
  self.lamps=[]
  if self.hero:
   for x,y,r,h in [(-17.,6.25,1.03,7.),(-14.61,6.36,.58,4.1),(13.98,10.25,.59,4.1),
                   (14.42,-4.58,.67,4.1),(-14.75,-8.8,.58,4.1)]:
    v=V((x-self.origin.x,y-self.origin.y,0.))
    if v.length<3.7:self.lamps.append((norm(v),v.length-r,h))
  self.branch_no=0
 def tube(self,path,radii,key=None,n=6):
  # Parallel-transport rings follow the bend without twisting the bark.
  key=key or self.bark;prev=None;distance=0.;rings=[]
  tile=1.14 if self.pine else .89
  wrap=max(.1,TAU*radii[0]/tile)
  for i,(p,r) in enumerate(zip(path,radii)):
   d=norm(path[min(i+1,len(path)-1)]-path[max(0,i-1)])
   x=norm(prev-d*d.dot(prev)) if prev is not None else norm(d.cross(UP if abs(d.z)<.95 else V((1,0,0))))
   y=d.cross(x);prev=x
   if i:distance+=(p-path[i-1]).length
   pts=[]
   for j in range(n+1):
    a=TAU*j/n
    noise=1.+(.03*math.sin(a*5+self.phase)+.021*math.sin(a*3+i*.44) if n>=7 else 0)
    pts.append(p+r*noise*(x*math.cos(a)+y*math.sin(a)))
   k=self.verts(pts,[(j*wrap/n,distance/tile) for j in range(n+1)])
   if i:
    for j in range(n):self.face(key,k-n-1+j,k-n+j,k+1+j,k+j)
   rings.append(k)
  self.face(key,*(rings[-1]+j for j in range(n)))
  self.branch_no+=1
 def twig(self,a,b,radius=.005,shade=2):
  # Closed under rotation: two crossed, tapered wood ribbons for the last
  # few millimetres of each shoot. The parent end is inside the branch.
  d=norm(b-a);ax=norm(d.cross(UP if abs(d.z)<.98 else V((1,0,0))))
  key='twig'+str(shade)
  for off in (ax*radius,d.cross(ax)*radius):
   k=self.verts([a-off,a+off,b+off*.32,b-off*.32])
   self.face(key,k,k+1,k+2,k+3)
 def leaf(self,p,d,length,width,roll,shade,shape='palm',palette=None):
  a=norm(d)
  axis=norm(a.cross(UP if abs(a.z)<.998 else V((0,1,0))))
  b=axis*math.cos(roll)+a.cross(axis)*math.sin(roll)
  normal=b.cross(a)
  profile,faces,uv=TEMPLATES[shape]
  pts=[p+a*(x*length)+b*(y*width)+normal*(z*length) for x,y,z in profile]
  k=self.verts(pts,uv);key='canopy_'+(palette or self.pal)+str(max(0,min(11,int(shade))))
  for x,y,z in faces:self.face(key,k+x,k+y,k+z)
  self.counts[shape]=self.counts.get(shape,0)+1
 def branch(self,start,mid,end,rad,tip,segments=5,steps=7,key=None):
  u=self.U;curve=[start];d=norm(end-start);a=norm(d.cross(UP if abs(d.z)<.985 else V((1,0,0))))
  for i in range(1,segments):
   t=i/segments;w=t*(1-t)*4
   x=start.lerp(mid,t).lerp(mid.lerp(end,t),t)+a*(w*u(-1.,1.)*rad*.81)
   x.z+=w*u(-.68,.68)*rad
   curve.append(x)
  curve.append(end)
  self.tube(curve,[tip+(rad-tip)*(1.-i/segments)**1.23 for i in range(segments+1)],key,steps)
  return curve
 def flare(self,start,r):
  u=self.U
  for i in range(5):
   a=unit(i*GOLD+self.phase)
   self.tube([start+UP*r*1.42+a*r*.22,start+UP*.065+a*r*.89,start+a*r*u(1.32,1.6)-UP*.036],[r*.55,r*.37,r*.14],n=6)
 def constrain(self,p,margin=.0):
  # Steer branches away from the shop walls. Keep the original root fixed.
  x,y,h=self.origin
  q=p.copy()
  # Train low limbs away from lamps. Apply an increasingly soft limit as
  # a shoot approaches the light, easing it out above the fixture.
  for d,clear,top in self.lamps:
   limit=clear+max(0.,q.z-top)*1.45-margin*.71
   excess=q.dot(d)-(limit-.31)
   if excess>0:q-=d*(excess-.31*(1.-math.exp(-excess/.31)))
  if x<-18:
   wall=-22.26-.106*(y+q.y)
   if 8.08<y+q.y<11.08:wall+=.47
   q.x=max(q.x,wall-x+.32+margin)
   q.y=min(q.y,20.53-y-margin)
  if x<-11 and y<-7.:
   q.y=max(q.y,-11.19-y+margin+.15*q.x)
  if x>23:
   q.x=min(q.x,28.63-x-.098*(q.y+y)-margin)
   q.y=max(q.y,1.92-y+margin)
  return q

 def deciduous(self):
  u=self.U;z=UP;H=self.h;R=self.rmax
  low=1.97+u(-.15,.19) if self.hero else (u(1.65,2.09) if self.row else H*u(.26,.36))
  trunkR=H*(.0218 if self.hero else .0156 if self.row else .021)
  scale=H/6.7
  tip=unit(self.phase)*R*u(.105,.27)
  if self.row:tip.x+=.17
  if self.origin.y<-7.:tip.y+=.36
  base=V((0.,0.,0.))
  foot=[base-z*.051,z*trunkR*.8,z*trunkR*2.4,z*low*.51,z*low*.82,z*low]
  lean=unit(self.secondary)*u(.04,.19)*scale
  for j in range(2,6):foot[j]+=lean*((j-1)/4)**1.5
  radius=[trunkR*a for a in (1.41,1.15,.99,.89,.82,.79)]
  self.tube(foot,radius,n=12 if self.hero else 9)
  self.foot=foot;self.radii=radius
  if self.kind!='roof':self.flare(base,trunkR)
  # A low fork and competing leaders shape the crown. Several shoots grow
  # near the stem rather than all being placed on a spherical outer shell.
  start=foot[-1];lift=H-low
  center=self.branch(start,start.lerp(tip,.4)+unit(self.phase+2.1)*.21*scale+z*lift*.55,tip+z*(H-.36*scale),trunkR*.80,.01*scale,9,10)
  leaders=[(center,self.phase,True)]
  count=5 if self.hero else 4 if self.kind=='bed' else 3
  for b in range(count):
   a=self.phase+(b+1)*GOLD+u(-.26,.26)
   stem=along(center,u(.012,.077)+b*.055)
   reach=R*u(.54,.79)
   q=tip*.76+unit(a)*reach
   q.z=low+lift*u(.54,.86)-.12*scale
   q=self.constrain(q,R*.19)
   mid=stem.lerp(q,.5)+unit(a+1.52)*u(-.25,.25)*scale+unit(a)*u(-.23,.27)*scale
   mid.z+=u(-.06,.27)*scale
   fork=self.branch(stem,mid,q,trunkR*u(.36,.53),.009*scale,6,8)
   leaders.append((fork,a,False))
  # Build broad, uneven pads of growth above each scaffold limb. Near
  # trees have more short shoots so gaps still reveal the secondary limbs.
  for path,a,central in leaders:
   count=(10 if central else 7) if self.hero else (8 if central else 5) if self.kind=='bed' else (7 if central else 5) if self.row else (6 if central else 4)
   shift=u(-.4,.4)
   for i in range(count):
    t=(i+u(.15,.89))/count;end=i==count-1
    at=along(path,1. if end else (.35 if central else .18)+(.65 if central else .82)*t)
    theta=a+(i*GOLD if central else ((-1 if i%2 else 1)*u(.29,1.38)+shift))+u(-.15,.15)
    heading=unit(theta)
    if central:
     span=R*u(.44,.83)*(1-.57*t)
     height=u(.19,.79)*scale
    else:
     span=R*u(.33,.61)*(1.-.28*t)
     height=u(.02,.79)*scale
    if end:
     span*=.4
     height=.025*scale
    q=at+heading*span+UP*height
    q=self.constrain(q,R*.155)
    q.z=min(H-.19*scale,q.z)
    k=at.lerp(q,.49)+UP*u(-.136,.16)*scale+unit(theta-1.51)*u(-.136,.136)*scale
    twig=self.branch(at,k,q,trunkR*u(.13,.218),.004*scale,4,5)
    # Colour follows exposure and age of the whole bough, not a new random
    # diffuse value on every triangle.
    level=(q.z-low)/lift
    shade=self.tint+1.94*level+.58*math.sin(theta+.8)+u(-1.48,1.4)
    if central and not end:shade-=.66
    pal=self.pal
    if pal=='maple' and u(0,1)<.12:pal='copper'
    if pal=='copper' and u(0,1)<.31:pal='maple'
    self.sprays(twig,theta,pal,shade,scale)
 def sprays(self,twig,angle,pal,shade,scale):
  u=self.U
  # At each alternating side shoot, fork into a terminal and two laterals.
  splits=5 if self.hero else 4 if self.kind in ('row','bed') else 3
  for j in range(splits):
   t=(j+u(.32,.94))/splits
   at=along(twig,1. if j==splits-1 else .14+.86*t)
   a=angle+((-1 if j%2==0 else 1)*u(.64,1.34) if j<splits-1 else u(-.46,.46))
   heading=unit(a)
   L=u(.26,.53)*scale
   q=at+heading*L+UP*u(-.21,.35)*scale
   q=self.constrain(q,.28*scale)
   middle=at.lerp(q,.53)+UP*u(.008,.112)*scale
   self.twig(at,middle,.007*scale,0)
   self.twig(middle,q,.0049*scale,1)
   for l in range(3):
    src=q if l==0 else along([at,middle,q],u(.31,.81))
    theta=a+(u(-.29,.36) if l==0 else (-1 if l==1 else 1)*u(.83,1.63))
    az=unit(theta)
    end=src+(az*u(.24,.43)+UP*u(-.16,.31))*scale
    end=self.constrain(end,.14*scale)
    tone=shade+u(-.92,.89)
    self.twig(src,end,.0035*scale,2)
    self.whorl(src,end,theta,tone,pal,scale)
 def whorl(self,source,end,a,shade,pal,scale):
  u=self.U
  pairs=5 if self.hero else (5 if self.kind=='bed' else 4)
  if u(0,1)<.33:pairs-=1
  axis=unit(a)
  base_angle=u(-.52,.52)
  size=(.147 if self.hero else .176 if self.row else .217 if self.kind=='bed' else .259)*scale
  maple=self.pal!='honey'
  for j in range(pairs):
   t=(j+u(.42,.96))/pairs
   for s in (-1,1):
    p=source.lerp(end,sat(t+s*u(.0,.078)))
    rot=a+base_angle+s*u(.61,1.93)+.27*math.sin(j*2.24)
    d=unit(rot)*u(.68,1.07)+UP*(u(-.74,.66)+.21*(t-.5))
    value=shade+u(-1.2,1.26)+1.35*t
    length=size*u(.67,1.17)*(1.05-.17*t)
    self.leaf(p,d,length,length*(u(.55,.74) if maple else u(.29,.45)),u(-.93,.93),value,'palm' if maple else 'oval',pal)
  self.leaf(end,axis+UP*u(-.66,.71),size*.91,size*(.57 if maple else .29),u(-.8,.8),shade+1.45,'palm' if maple else 'oval',pal)


 def pine_tree(self,site):
  # Control lines measured on three existing pine models, in millimetres.
  # A fresh mesh keeps the branching silhouette and can use our wind weights.
  which,yaw,width,height=site
  form=SPINES[which]
  u=self.U;rot=math.radians(-yaw)
  along_street=unit(rot)*width;across=unit(rot+TAU*.25)*width
  def place(p):
   x,y,z=p
   v=(along_street*x+across*y+UP*(z*height))*.001
   # Ease branches into the recessed planting strip instead of cropping.
   limit=self.constrain(v,.19)
   if v.x<-.1:
    edge=self.constrain(V((-10.,v.y,v.z)),.19).x
    if edge<-.23 and v.x<edge*.65:
     v.x=edge*(.65+.35*math.tanh((v.x/edge-.65)/.35))
    else:v.x=limit.x
   v.y=limit.y
   return v
  thick=math.sqrt(width)
  def trace(stem,n,key,leader=False):
   root,tip,path=stem
   line=[place(p) for p in path]
   sizes=[]
   for i,p in enumerate(line):
    t=i/(len(line)-1)
    size=(tip+(root-tip)*(1-t)**.84)
    if leader:size*=.702+.33*math.exp(-max(0.,p.z)*7)
    sizes.append(.001*size*thick)
   self.tube(line,sizes,key,n)
   return line
  lead=trace(form['leader'],16,self.bark,True)
  self.flare(V((0.,0.,0.)),.147*thick)
  for a in form['arms']:trace(a,8,self.bark)
  # Deliberately separate the pads. The underside of each horizontal arm
  # stays clear, leaving the fork of the branch visible against the facade.
  for i,arm in enumerate(form['forks']):
   sub=trace(arm,5,'twig1')
   p=sub[-1]
   a=math.atan2(p.y-sub[0].y,p.x-sub[0].x)
   span=u(.23,.46)*thick
   tone=self.tint+1.86*(p.z/self.h)+u(-1.29,1.17)
   count=self.r.randint(7,10)
   for j in range(count):
    t=(j+.38)/count;theta=a+GOLD*j
    tip=p+unit(theta)*(span*math.sqrt(t))+UP*(.24-.15*t+u(-.067,.092))*height
    tip=self.constrain(tip,.145)
    elbow=p.lerp(tip,.49)+unit(theta+1.57)*u(-.026,.026)-UP*.038
    self.twig(p,elbow,.0051,1);self.twig(elbow,tip,.0035,2)
    for k in (-1,0,1):
     angle=theta+k*.83
     end=self.constrain(tip+unit(angle)*u(.057,.166)*thick+UP*u(.064,.153),.09)
     self.twig(tip,end,.0025,1)
     tint=tone+u(-1.05,1.09)
     for n in range(12):
      w=u(.11,1.)
      axis=unit(angle+GOLD*n)+unit(angle)*.62+UP*u(.19,1.68)
      length=u(.089,.149)
      self.leaf(tip.lerp(end,w),axis,length,u(.0043,.0083),u(-1.14,1.17),
                tint+1.17*w+u(-.93,.93),'needle')


 def juniper(self):
  # Formative pruning on the shop side, an open, wider branch facing the
  # square. Elevations are local to the surface of the raised tree pit.
  u=self.U
  leader=[V(p) for p in [(0.,0.,-.06),(.012,0.,.05),(.026,.018,.19),(.06,.05,.49),
         (.088,.048,.86),(.093,-.02,1.18),(.093,-.13,1.49),(.138,-.21,1.73),
         (.206,-.203,1.99),(.22,-.095,2.31),(.15,.021,2.59),(.08,.09,2.83),(.13,.13,3.01)]]
  for p in leader:p.z*=.954
  self.tube(leader,[.184,.149,.122,.106,.099,.092,.081,.073,.064,.056,.044,.03,.008],n=14)
  self.flare(V((0,0,0)),.122)
  # Main stem index, X, Y, height of the tip, radius of each pad.
  tiers=[(4,-.16,.70,1.62,.53),(5,.23,-.91,1.76,.55),(5,.70,.32,1.93,.46),
         (6,-.48,-.49,2.04,.48),(6,.03,.76,2.27,.45),(7,.32,-.62,2.39,.50),
         (8,-.41,.17,2.62,.47),(8,.62,.30,2.68,.39),(9,.14,-.31,2.88,.40),
         (10,.09,.19,3.02,.42),(11,.20,.09,3.16,.30)]
  for num,(joint,x,y,h,extent) in enumerate(tiers):
   base=leader[joint]
   tip=V((x,y,h*.954));a=math.atan2(y-base.y,x-base.x)
   elbow=base.lerp(tip,.58);elbow.z-=u(.074,.21)
   arm=self.branch(base,elbow,tip,.046-.0023*num,.008,6,7)
   for j in range(12):
    theta=j*GOLD+a
    start=along(arm,.52+.48*(j+1)/12)
    t=math.sqrt((12-j)/12)
    q=tip+unit(theta)*extent*t+UP*(.23*(1-t)+u(-.053,.09))
    bend=start.lerp(q,.61)-UP*u(.04,.117)
    shoot=self.branch(start,bend,q,.012,.0023,3,4,'twig1')
    colour=2.68+.13*num+u(-.65,.78)
    for k in range(9):
     root=along(shoot,.34+.66*(k+1)/9)
     ang=theta+GOLD*k
     end=root+unit(ang)*u(.083,.22)+UP*u(.13,.286)
     self.twig(root,end,.0037,1)
     for l in range(4):
      p=root.lerp(end,(l+1)*.25)
      r=ang+GOLD*l
      point=p+unit(r)*u(.04,.115)+UP*u(.043,.115)
      self.twig(p,point,.002,2)
      for j2 in range(7):
       f=(j2+.54)/7
       d=unit(r+u(-1.18,1.18))+UP*u(.48,2.38)
       self.leaf(p.lerp(point,f),d,u(.068,.139),u(.012,.023),u(-1.05,1.05),
                 colour+.24*l+.42*f+u(-.86,.73),'needle')


 def spire(self):
  # Cypress sprays grow in flattened fans. A low, gently curved leader and
  # decreasing branch lengths give a taper without an opaque cone inside.
  h=self.h;r=self.rmax;u=self.U
  center=[V((0,0,-.055))]
  for i in range(13):
   t=(i+.18)/12.18
   center.append(UP*(t*h)+unit(self.phase+t*5.3)*(.073*math.sin(3.7*t)*r))
  width=.059
  self.tube(center,[width*(1.12-.997*i/13) for i in range(14)],n=12)
  self.flare(V((0.,0.,0.)),width)
  count=109
  for j in range(count):
   t=(j+.48)/count;a=self.phase+j*GOLD+u(-.21,.21)
   z=(.074+.866*t)
   start=along(center,(1+12*max(.02,z-.096))/13)
   envelope=1.-.94*t**.94
   reach=r*envelope*u(.76,1.1)
   p=start+unit(a)*reach;p.z=h*z+u(-.063,.076)
   mid=start.lerp(p,.61)-UP*u(.065,.19)
   self.tube([start,mid,p],[.012,.009,.0026],'twig1',4)
   tone=self.tint+u(-1.,.86)+.86*t
   ns=8
   for k in range(ns):
    source=along([start,mid,p],.29+.71*(k+1)/ns)
    theta=a+k*GOLD
    joint=source+unit(theta)*u(.073,.21)*.92+UP*u(.17,.36)
    self.twig(source,joint,.0031,2)
    # Smaller dark needles below, fine lighter fans on the sunlit tips.
    for f in range(4):
     origin=source.lerp(joint,.25+f*.25)
     angle=theta+GOLD*f
     tip=origin+unit(angle)*u(.05,.124)+UP*u(.079,.16)
     self.twig(origin,tip,.0019,2)
     for v in range(6):
      t0=(v+.65)/6
      d=UP*u(.76,2.34)+unit(angle+(-1 if v%2 else 1)*u(.16,1.44))
      length=u(.09,.195)
      self.leaf(origin.lerp(tip,t0),d,length,u(.009,.018),u(-.91,.91),
                tone+u(-.96,1.01)+.18*f+.72*t0,'needle')

def refine_evergreens():
 old=[o for o in S.objects if o.name.startswith(('Border.West.Conifer.','Border.East.Conifer.','Border.West.Juniper.'))]
 assert len(old)==5
 for ob in old:
  name=ob.name
  i=int(name[-2:])
  h,r,tint={0:(3.01,.531,2.7),1:(2.63,.477,3.12),2:(2.91,.51,2.82),
            3:(4.45,.91,3.05),8:(3.62,1.3,2.8)}[i]
  tree=Tree(5501+331*i,JUNIPER_SITE if i==8 else ob.location,h,r,'spire','pine',tint)
  if i==8:tree.juniper()
  else:tree.spire()
  bpy.data.objects.remove(ob,do_unlink=True)
  new=tree.end(name);new['site']='spire'
  note('evergreen',name,tree.counts)


def brace(tree,frame):
 # Only the youngest trees are staked. Both struts meet the bark just
 # below a binding, leaving the low branches and the bench view clear.
 h=tree.U(1.16,1.42)
 j=next(i for i,p in enumerate(tree.foot) if p.z>h)
 a,b=tree.foot[j-1:j+1]
 t=(h-a.z)/(b.z-a.z)
 ctr=tree.origin+a.lerp(b,t)
 rad=tree.radii[j-1]*(1.-t)+tree.radii[j]*t
 for side in (-1,1):
  d=unit(tree.U(-.12,.32))*side
  end=ctr+d*(rad+.014)
  start=tree.origin+d*tree.U(.34,.48)-UP*.072
  frame.tube([start,end+(end-start).normalized()*.065],[.027,.024],'treestake',7)
 for z in (-.028,.0,.028):
  loop=[ctr+unit(i*TAU/12)*(rad+.052)+UP*z for i in range(13)]
  frame.tube(loop,[.012]*13,'treecord',5)

def plant_beds():
 # Separate static soil and edging from the meshes with wind modifiers.
 # The west wall used to have topsoil only under its row of clipped hedges.
 beds=Mesh()
 def edge(a,b,bottom,top,w,mat):
  f=Fr(a,b);beds.box(f,0,f.L,bottom,top,-w*.5,w*.5,mat,.007)
 west=[(-21.45,9.22),(-19.59,20.54),(-24.03,20.54),(-22.62,9.22)]
 beds.flat(west,.574,'soil')
 for i in (1,2,3):
  a=west[i];b=west[(i+1)%4]
  edge(a,b,-.04,.577,.12,'granw');edge(a,b,.575,.634,.142,'granl')
 # Stone rims enclose the loose soil of the two round planters.
 x,y,z=JUNIPER_SITE
 beds.lathe(x,y,[(.712,-.028),(.714,.042),(.759,.066),(.756,.202),(.778,.218),
                 (.778,.267),(.767,.28),(.678,.28),(.66,.258),(.66,.203)],'granw',40,cap=False)
 beds.lathe(x,y,[(.675,.19),(.675,.237)],'soil',40)
 beds.lathe(-20.6,9.6,[(.406,-.022),(.42,.035),(.48,.392),(.501,.408),(.498,.483),
                       (.477,.501),(.422,.49),(.411,.465),(.41,.41)],'granl',32,cap=False)
 beds.lathe(-20.6,9.6,[(.418,.387),(.418,.449)],'soil',32)
 chips=Plant(15170,(0,0,0))
 for x,y,z,r in [(*JUNIPER_SITE,.648),(-20.60,9.60,.45,.403)]:
  for j in range(323):
   center=V((x,y,z))+unit(GOLD*j)*chips.U(.1,.99)**.5*r
   chips.chip(center,chips.U(.005,.027),chips.r.randrange(1,7))
 # Set the two existing stone containers down on their rims. The original
 # survey had the soil extending several centimetres higher than the stone.
 for a,b in [((-19.,9.4),(-18.6,12.4)),((-18.4,12.9),(-18.,15.6))]:
  f=Fr(a,b)
  for off in (-.758,-.042):
   beds.box(f,0,f.L,.472,.551,off-.055,off+.055,'granw',.009)
  for h in (.05,f.L-.05):
   beds.box(f,h-.055,h+.055,.472,.551,-.714,-.086,'granw',.009)
  for i in range(492):
   center=V(f.p(chips.U(.11,f.L-.11),.521,chips.U(-.68,-.12)))
   chips.chip(center,chips.U(.007,.034),chips.r.randrange(1,8))
 chips.end('SM_TreeMulch')

 # A continuous planter connects the trees to the roof decking. Its lip
 # stays safely below the front screen of the terrace.
 r=Fr((-3.23,22.37),(4.25,23.095))
 beds.box(r,0,r.L,10.71,11.08,-.574,.53,'doorwood',.016)
 beds.box(r,.075,r.L-.075,11.066,11.104,-.505,.457,'soil',.005)
 for d in (-.555,.508):beds.box(r,0,r.L,11.07,11.144,d-.047,d+.047,'doorwood',.007)
 beds.make('SM_TreeBeds',coll('GREEN'))
 for ob in S.objects:
  if ob.name.startswith('Border.West.Conifer.'):
   ob.location.z=.438 if ob.name.endswith('.02') else .514
   if ob.name.endswith('.00'):ob.location.x+=.011
  if ob.name.startswith('Border.West.Shrub'):ob.location.z=.215
  if ob.name.startswith('Border.West.HedgeTall.'):
   # Shelter beneath the pines. Keep the darker palette confined to these plants.
   for slot in ob.material_slots:
    src=slot.material
    if not src.name.startswith('S_bot_box'):continue
    k='S_bot_shaded'+src.name[-1]
    if k not in bpy.data.materials:
     m=src.copy();m.name=k
     b=base(m).inputs['Base Color']
     b.default_value=(*[v*.42 for v in b.default_value[:3]],1.)
     m.diffuse_color=b.default_value
    slot.material=bpy.data.materials[k]


def restore_trees():
 materials();plant_beds();refine_evergreens()
 original=[o for o in S.objects if o.name.startswith(NAMES)]
 rows={'plaza':[],'row':[],'pine':[],'bed':[],'roof':[]}
 for o in original:
  x,y,z=o.location
  kind=('roof' if z>9 else 'pine' if o.name.startswith('SM_RedPine_') else
        'bed' if x>23 else 'row' if x<-18 else 'plaza')
  rows[kind].append((o.name,o.location.copy()))
 # Height, crown radius, palette, average tone. Sorted by site, not by
 # Blender's numerical suffix (which depends on the order of import).
 sites={
  'plaza':[(6.71,2.36,'maple',4.3),(7.02,2.38,'copper',4.0),
           (6.57,2.29,'maple',3.23),(7.19,2.47,'maple',4.85)],
  'row':[(4.81,1.29,'copper',4.),(4.26,1.15,'maple',3.18),
         (5.56,1.55,'maple',4.46),(5.11,1.30,'copper',4.55),
         (4.60,1.27,'maple',3.45),(5.84,1.56,'maple',4.17),
         (4.39,1.19,'maple',3.24),(4.92,1.34,'copper',5.08),(5.36,1.4,'copper',3.64)],
  'pine':[(6.14,1.96,'pine',3.2),(7.16,2.31,'pine',3.61),(7.72,2.52,'pine',3.04),
          (6.65,2.09,'pine',2.72),(7.29,2.48,'pine',3.74)],
  'bed':[(4.24,1.84,'honey',4.66),(3.62,1.6,'honey',5.55)],
  'roof':[(2.48,1.07,'honey',4.07),(2.16,.97,'honey',4.56),
          (2.35,.99,'maple',4.07),(1.77,.8,'copper',4.58)]}
 assert all(len(rows[k])==len(sites[k]) for k in sites),rows
 bpy.data.batch_remove(ids=original+[S.objects['SM_TreeStakes']])
 stakes=Tree(37,(0,0,0),1.,1.,'frame',None,0)
 totals={}
 for n,(kind,trees) in enumerate(rows.items()):
  for i,(name,pos) in enumerate(sorted(trees,key=lambda x:x[1].y)):
   if kind=='pine' and pos.x<-23.:
    pos.x=-22.05 if pos.y<12 else -22.92
   pos.z={'plaza':.012,'row':.215,'bed':1.055,'roof':11.098,'pine':.57}[kind]
   t=Tree(1451+n*217+i*17,pos,*sites[kind][i][:2],kind,*sites[kind][i][2:])
   if t.pine:t.pine_tree(PINES[i])
   else:t.deciduous()
   if t.row and i in (1,4,6):brace(t,stakes)
   ob=t.end(name);ob['site']=kind;ob['branches']=t.branch_no
   for k,v in t.counts.items():totals[k]=totals.get(k,0)+v
   note('street tree',kind,name,t.branch_no,t.counts)
 stakes.end('SM_TreeStakes')
 bpy.context.view_layer.update()
 note('street trees',sum(map(len,rows.values())),totals)

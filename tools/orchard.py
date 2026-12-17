"""Late autumn. Folded fan leaves, radial slatted seats, cast grilles and windrows."""
from surfaces import *
from mathutils import noise as mn

# Deliberately arranged for this study. These are not surveyed tree positions.
TREES=[(8.03,-3.43,.92,1.4,0),(-7.94,.62,1.12,3.41,1),(6.80,8.44,.94,.4,1),(-3.95,14.9,.84,2.19,0)]
V=Vector
Z=Vector((0,0,1))
def angle(a):return V((cos(a),sin(a),0))
def leaf_mats():
 for i,(c,thick) in enumerate([((246,207,52),.34),((239,184,40),.35),((225,146,30),.29),((207,182,39),.32),((149,149,38),.34),((217,109,31),.26),((174,78,25),.22),((134,77,32),.16)]):
  m=solid('fan%d'%i,c,.63);b=base(m)
  tr=node(m,'BsdfTranslucent',100,-250);tr.inputs[0].default_value=(*lin(c),1)
  blend=node(m,'MixShader',420,230);blend.inputs[0].default_value=thick
  put(m,b.outputs[0],blend.inputs[1]);put(m,tr.outputs[0],blend.inputs[2])
  m.node_tree.nodes.get('Material Output').location=(653,231)
  put(m,blend.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
def fan(Vs,Fs,ids,o,ax,bx,up,kind,fold,drop=False):
 # Crown outline with bifid lobes and a folded midrib.
 k=len(Vs)
 P=[(0.,0.,0.),(.62,.66,.123),(.45,.92,.05),(.17,.995,0),(.0,.69,-.06),(-.14,.978,.01),(-.44,.9,.078),(-.63,.65,.18)]
 pts=[o+ax*x+bx*y+up*(h*fold) for x,y,h in P]
 if drop:
  z=min(p.z for p in pts)
  for p in pts:p.z+=.0021-z+max(0,o.z-.002)
  pts+= [o+ax*.015+Z*.002,o-ax*.013+Z*.002,o-bx*.37+Z*.006]
  Fs.append((k+8,k+9,k+10));ids.append(7)
 Vs.extend(pts)
 for f in range(1,7):Fs.append((k,k+f,k+f+1));ids.append(kind)
def leaf_geo(name,V,F,ids,col):
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(V,[],F)
 for i in range(8):mesh.materials.append(MAT['fan%d'%i][0])
 mesh.polygons.foreach_set('material_index',np.asarray(ids,np.int32))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(F),bool));mesh.update()
 return make(name,mesh,col)
def maidenhair(num):
 rng=random.Random(5247+num*151)
 u=rng.uniform
 trunk=Mesh();vs=[];fs=[];idx=[];H=u(7.18,7.85);phase=u(0,6.28)
 def stem(t):
  return V((.07*sin(t*7)+.29*t*t,.052*sin(t*11)-.165*t,t*H))
 time=[0.,.019,.07,.16,.23]+[.28+i*.04 for i in range(19)]
 trunk.tube([stem(t) for t in time],[.296,.215,.166,.149,.138]+[.14*(1.-i/18)**.85+.011 for i in range(19)],'bark2',18)
 for j in range(10):
  a=u(0,pi*2);p=angle(a)
  trunk.tube([stem(.086)+p*.092,stem(.041)+p*.15,p*.24+Z*.081,p*.38-Z*.02],[.044,.045,.061,.018],'bark2',6)
 def twigs(orig,dest,n,s):
  d=dest-orig;ad=d.normalized();side=ad.cross(Z).normalized()
  v=[orig]
  for i in range(1,n):
   p=i/n;v.append(orig+d*p+(side*u(-.084,.084)+Z*u(-.075,.014))*sin(p*pi)*s)
  v.append(dest)
  return v
 def spray(A,B,direction,hot,j):
  item=u(0.84,1.22)
  primary=rng.choice([0,1,1,3,3,4] if hot<.35 else [0,0,1,1,2,2,5] if hot>.65 else [0,1,1,2,3,3])
  for q in range(5):
   c=A.lerp(B,.16+.21*q)
   tint=rng.choice([primary,primary,(primary+1)%5])
   for m in range(rng.choice((4,5,6))):
    th=phase+j+q*1.64+m*2.39+u(-.19,.19)
    Y=angle(th)*u(.62,1.08)+Z*u(-.79,1.03)+direction*.54
    Y.normalize()
    X=Y.cross(Z).normalized();X=(X+Y.cross(X)*u(-.85,.85)).normalized()
    l=u(.070,.126)*item
    fan(vs,fs,idx,c+Y*.008,X*l*u(.8,1.15),Y*l,X.cross(Y)*l,tint if rng.random()>.19 else rng.choice((0,1,3,5)),u(.56,2.06))
 for i in range(21):
  loc=.284+(i+u(-.3,.3))*.0329;rad=phase+2.39996*i+u(-.39,.39)
  amp=max(.6,1-.66*max(0,(loc-.56)/.43))*u(2.32,3.22)
  dir=angle(rad);v0=stem(loc);y=dir.cross(Z)
  v1=v0+dir*(amp*.39)+Z*u(.26,.78)+y*u(-.2,.2)
  v2=v0+dir*amp+Z*u(.73,1.55)+y*u(-.61,.61)
  rod=twigs(v0,v1,4,1)[:-1]+twigs(v1,v2,6,1.42)
  trunk.tube(rod,[.060*(1.-j/10)**1.32+.008 for j in range(11)],'bark2',9,False)
  for j in range(7):
   theta=rad+(-1 if (j+i)%2 else 1)*u(.46,1.49)
   end=rod[4+j]+angle(theta)*u(.55,1.04)+Z*u(-.02,1.02)
   b=twigs(rod[4+j],end,4,.75)
   trunk.tube(b,[.018,.014,.011,.008,.005],'bark2',5,False)
   for k in range(1,5):
    q0=b[k];yaw=theta+(-1 if k%2 else 1)*u(.68,1.98)
    q1=q0+angle(yaw)*u(.21,.54)+Z*u(-.206,.479)
    trunk.tube([q0,(q1+q0)*.5+Z*.034,q1],[.006,.0045,.0028],'bark2',4,False)
    spray(q0,q1,(q1-q0).normalized(),.5+.49*sin(i*.81+j*.24+num*1.5),i*2+j)
   spray(b[2],b[4],dir,u(0,1),i)
 for i in range(15):
  o=stem(.88+i*.0075);d=angle(i*2.41)
  q1=o+d*.36+Z*u(.33,.74)
  trunk.tube([o,q1],[.008,.004],'bark2',5,False);spray(o,q1,d,0.72,i)
 bark=trunk.make('Ginkgo.Trunk.%d'%num,coll('GARDEN'),42)
 leaves=leaf_geo('Ginkgo.Fans.%d'%num,vs,fs,idx,'GARDEN')
 note('tree fans',num,len(vs)//8)
 return bark,leaves
def seat(x,y,k):
 g=Mesh();rnd=random.Random(898+k)
 small=(k==0 or k==3)
 r=.79 if small else 1.04
 def ring(ri,ro,lo,high,m):
  g.lathe(x,y,[(ri,lo),(ro-.012,lo),(ro,lo+.014),(ro,high-.01),(ro-.012,high),(ri,high),(ri,lo)],m,64,cap=False)
 def around(i):
  a=(i+.5)*math.tau/56;return Fr((x,y),(x+cos(a),y+sin(a)))
 if small:
  ring(.32,r,-.015,.031,'slate')
  for i in range(56):
   f=around(i)
   g.box(f,.335,.766,.027,.042,-.011,.011,'hardware',.003)
  for ri in (.326,.526,.746):
   ring(ri,ri+.025,.027,.048,'bronze')
  g.lathe(x,y,[(.32,.002),(.32,.017)],'soil',36)
 else:
  ring(.565,.925,-.016,.294,'granw');ring(.567,.932,.269,.34,'grand')
  ring(.568,1.,.332,.376,'slate')
  g.lathe(x,y,[(.573,.003),(.57,.279)],'soil',48)
  for i in range(56):
   f=around(i)
   g.box(f,.605,.976,.373,.408,-.013,.013,'slate',.002)
   a=i*math.tau/56;b=a+math.tau/56*.921
   for z0,z1,rr,rd,m in [(.407,.455,.592,1.027,'oak')]:
    # Radially sawn boards. Keep end grain and narrow open joints visible.
    U=[(.6,0),(.6,.54),(.73,.54),(.73,0)]
    q=[(x+rad*cos(ang),y+rad*sin(ang),z0) for ang,rad in [(a,rr),(a,rd),(b,rd),(b,rr)]]
    top=[(u,v,z1) for u,v,_ in q];off=rnd.random()
    g.poly(top,m,[(j+off,l+off) for j,l in U]);g.poly(q[::-1],m,U)
    for j in range(4):
     n=(j+1)%4;g.poly([q[j],q[n],top[n],top[j]],m,[(off,0),(off+.32,0),(off+.32,.05),(off,.05)])
    for rr1 in (.685,.913):
     g.lathe(*f.xy(rr1,0),[(.006,.453),(.007,.457),(.004,.459)],'hardware',6)
 ob=g.make('Seat.%d'%k,coll('GARDEN'),35)
 ob['center']=(x,y);ob['radius']=r
def trees():
 leaf_mats();src=[maidenhair(i) for i in range(2)]
 for j,(x,y,s,a,t) in enumerate(TREES):
  for obj in src[t]:
   o=obj if j<2 else make(obj.name+'b',obj.data,'GARDEN')
   o.location=(x,y,.014 if j in (0,3) else .255);o.scale=(s,s,s);o.rotation_euler.z=a
  seat(x,y,j)
def autumn():
 rnd=random.Random(96293);u=rnd.uniform;g=rnd.gauss;Vv=[];F=[];kind=[]
 def one(x,y):
  X,Y=inv(x,y)
  if -3.88<X<3.93 and -3.54<Y<3.57:return
  if not (-12<x<12 and -7.8<y<13):return
  if any((x-tx)**2+(y-ty)**2<1.14 for tx,ty,*_ in TREES):return
  h=.0022 if not (-10.35<x<-9.86 or -4.13<y<-3.65 and x<-9.8) else .017
  a=u(0,6.28);L=u(.038,.087);A=angle(a)*L;B=angle(a+pi/2)*L
  fan(Vv,F,kind,V((x,y,h)),A*u(.74,1.12),B,Z*L,rnd.choice([0,0,1,1,1,2,2,5,6,7]),u(.38,1.35),True)
 for j in range(330):one(u(-12,13),u(-8,12))
 for x,y,*_ in TREES:
  for i in range(190):
   a=u(0,2*pi);r=u(.7,4.3);one(x+cos(a)*r-.8,y+sin(a)*r)
 for x,y in [(-4,-3.87),(1.28,-3.61),(4.3,-2.5),(4.5,2.49),(-3.2,3.38),(-5.,-5.83),(5.84,-4.64),(-2.45,-4.42)]:
  for _ in range(rnd.randint(19,45)):one(g(x,.53),g(y,.167))
 o=leaf_geo('Windrows',Vv,F,kind,'GARDEN');o['count']=len(Vv)//11
 note('fallen leaves',o['count'])

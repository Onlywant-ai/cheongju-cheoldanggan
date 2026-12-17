"""Chamfer, extrusion, tube and lathe tools adapted from the local Cheongju plaza builder."""
import bpy,math
from mathutils import Vector
MAT={}
def solid(k,c,rough=.6,metal=0.,emit=0.):                   # c = sRGB 0-255
    lin=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); c=[lin(v/255) for v in c]; m=bpy.data.materials.new("S_"+k); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=emit
    m.diffuse_color=(*c,1); MAT[k]=(m,1.); return m
class Fr:                                                   # wall frame: u right, z up, d outward
    def __init__(s,a,b,z=0.): L=s.L=math.dist(a,b); s.a=a; s.t=((b[0]-a[0])/L,(b[1]-a[1])/L); s.n=(s.t[1],-s.t[0]); s.z=z
    def p(s,u,z,d=0.): return (s.a[0]+s.t[0]*u+s.n[0]*d,s.a[1]+s.t[1]*u+s.n[1]*d,z+s.z)
    def xy(s,u,d=0.): return s.p(u,0,d)[:2]
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.m=[];s.k=[]
    def poly(s,P,k,U=None):
        i=len(s.v); s.v+=[tuple(p) for p in P]; s.f.append(tuple(range(i,i+len(P)))); s.uv+=U or [(0.,0.)]*len(P)
        if k not in s.k: s.k.append(k)
        s.m.append(s.k.index(k))
    def q(s,F,u0,u1,z0,z1,d,k,uv=None,off=(0,0)):           # flat panel; uv=(a,b,c,e) stretches an image over it
        t=MAT[k][1]; a,b,c,e=uv or (u0/t+off[0],u1/t+off[0],z0/t+off[1],z1/t+off[1]); ds=d if isinstance(d,tuple) else (d,)*4
        s.poly([F.p(u0,z0,ds[0]),F.p(u1,z0,ds[1]),F.p(u1,z1,ds[2]),F.p(u0,z1,ds[3])],k,[(a,c),(b,c),(b,e),(a,e)])
    def flat(s,P,z,k,fn=None): t=MAT[k][1]; s.poly([(x,y,z) for x,y in P],k,[fn(x,y) if fn else (x/t,y/t) for x,y in P])
    def box(s,F,u0,u1,z0,z1,d0,d1,k,c=.008,off=None,rot=False):     # chamfered box
        lo,hi=(u0,z0,d0),(u1,z1,d1); c=min(c,(u1-u0)*.3,(z1-z0)*.3,(d1-d0)*.3); t=MAT[k][1]; o=off or (0,0); mid=[(a+b)/2 for a,b in zip(lo,hi)]
        def pt(ax,sg): return tuple((hi[i] if sg[i]>0 else lo[i]) if i==ax else (hi[i]-c if sg[i]>0 else lo[i]+c) for i in range(3))
        def add(L,ax):
            a,b,e=L[0],L[1],L[2]; n=[(b[1]-a[1])*(e[2]-a[2])-(b[2]-a[2])*(e[1]-a[1]),(b[2]-a[2])*(e[0]-a[0])-(b[0]-a[0])*(e[2]-a[2]),(b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0])]; m=[sum(q[i] for q in L)/len(L)-mid[i] for i in range(3)]
            if sum(x*y for x,y in zip(n,m))<0: L=L[::-1]
            i,j=((2,1),(0,2),(0,1))[ax]; uv=[((q[j],q[i]) if rot else (q[i],q[j])) for q in L]; s.poly([F.p(*q) for q in L],k,[(x/t+o[0],y/t+o[1]) for x,y in uv])
        for ax in range(3):
            i,j=[x for x in range(3) if x!=ax]
            for sg in(-1,1):
                def S(p,q): r=[0,0,0]; r[ax]=sg; r[i]=p; r[j]=q; return r
                add([pt(ax,S(-1,-1)),pt(ax,S(1,-1)),pt(ax,S(1,1)),pt(ax,S(-1,1))],ax)
        if c>0:
            for e in range(3):
                a,b=[x for x in range(3) if x!=e]
                for sa in(-1,1):
                    for sb in(-1,1):
                        def S(q): r=[0,0,0]; r[a]=sa; r[b]=sb; r[e]=q; return r
                        add([pt(a,S(-1)),pt(a,S(1)),pt(b,S(1)),pt(b,S(-1))],a)
            for x in(-1,1):
                for y in(-1,1):
                    for z in(-1,1): add([pt(0,(x,y,z)),pt(1,(x,y,z)),pt(2,(x,y,z))],0)
    def tube(s,pts,r,k,n=8,cap=True,uvr=1.):
        P=[Vector(p) for p in pts]; rs=r if isinstance(r,(list,tuple)) else [r]*len(P); ring=[]; up=Vector((0,0,1)); t=MAT[k][1]; l=0.
        prev=None
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x=(prev-d*prev.dot(d)) if prev else d.cross(up if abs(d.z)<.9 else Vector((1,0,0))); x.normalize(); prev=x; y=d.cross(x); l+=(p-P[i-1]).length if i else 0
            ring.append(([p+(x*math.cos(2*math.pi*j/n)+y*math.sin(2*math.pi*j/n))*rs[i] for j in range(n)],l))
        for (A,la),(B,lb) in zip(ring,ring[1:]):
            for j in range(n): m=(j+1)%n; w=2*math.pi*rs[0]/t; s.poly([A[j],A[m],B[m],B[j]],k,[(j/n*w,la/t),((j+1)/n*w,la/t),((j+1)/n*w,lb/t),(j/n*w,lb/t)])
        if cap: s.poly(ring[0][0][::-1],k); s.poly(ring[-1][0],k)
    def lathe(s,x,y,prof,k,n=24,uv=None,cap=True,wob=None):  # prof [(r,z)] bottom to top
        t=MAT[k][1]; w=wob or (lambda z:(0,0)); R=[[(x+w(z)[0]+r*math.cos(2*math.pi*j/n),y+w(z)[1]+r*math.sin(2*math.pi*j/n),z) for j in range(n)] for r,z in prof]
        for i in range(len(prof)-1):
            for j in range(n): m=(j+1)%n; v0,v1=prof[i][1],prof[i+1][1]; U=[(j/n,v0/t),((j+1)/n,v0/t),((j+1)/n,v1/t),(j/n,v1/t)]; s.poly([R[i][j],R[i][m],R[i+1][m],R[i+1][j]],k,[uv(*q) for q in U] if uv else U)
        if cap: s.poly(R[-1],k); s.poly(R[0][::-1],k)
    def make(s,name,coll,angle=32.,merge=True,loc=None,**pr):
        if not s.f: return None
        o0=loc or (0,0,0); me=bpy.data.meshes.new(name); me.from_pydata([(a-o0[0],b-o0[1],c-o0[2]) for a,b,c in s.v],[],s.f); l=me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv",[x for p in s.uv for x in p])
        for k in s.k: me.materials.append(MAT[k][0])
        me.polygons.foreach_set("material_index",s.m); me.update()
        if merge:
            import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-4); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle))
        o=bpy.data.objects.new(name,me); o.location=o0; coll.objects.link(o); [o.__setitem__(k,v) for k,v in pr.items()]; return o

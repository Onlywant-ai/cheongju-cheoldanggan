"""Reopen the packed project and verify references, geometry and animation."""
from atelier import *
from mathutils.bvhtree import BVHTree
from fixtures import from_web

study=bpy.data.scenes['01 · 철당간 산책']
day=bpy.data.scenes['02 · 바람과 하루']
assert S==study and S.frame_end==630 and len([o for o in S.objects if o.type=='CAMERA'])==10
assert S.world.node_tree.nodes.get('Cloud Motion') and day.world!=S.world
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert day.render.fps==30 and day.frame_end==3600
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@p.co for p in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
front=bvh(study.objects['SM_Floodlights.Front'])
for neighbor in ('SM_InfoBoard','SM_KeyFence','SM_MarkerStone','SM_LooseStone','SM_Dangan_StonePosts','SM_Cheoldanggan_Iron','SM_Floodlights'):
 assert not front.overlap(bvh(study.objects[neighbor])),neighbor
note('front lamp clearance verified')
bpy.context.window.scene=day
items=json.loads((D/'source/lamps.json').read_text(encoding='utf8'))
assert len([o for o in day.objects if o.type=='LIGHT' and o.data.type=='SPOT'])==len(items)
for name,loc,target,color,*_ in items:
 fixture=day.objects[name]
 assert (fixture.location-from_web(loc)).length<.00001
 optical=fixture.rotation_euler.to_matrix()@Vector((0,0,-1))
 assert optical.dot((from_web(target)-from_web(loc)).normalized())>.99999
animated=[o for o in day.objects if any(m.type=='NODES' and m.name=='가을바람' for m in o.modifiers)]
assert len(animated)>=72
test=[next(o for o in animated if o.data==study.objects[s].data) for s in ['Ginkgo.Fans.0','Ginkgo.Trunk.0','Nursery.Bed.1','Nursery.Pot.1',
 'SM_Maple_0_i','SM_RedPine_1_i','SM_Tree_Autumn_i','Border.West.Conifer.00','Border.West.Juniper.08']]
def offsets(f):
 day.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 data=[]
 for o in test:
  mesh=o.evaluated_get(dg).data
  n=len(o.data.vertices)
  assert n==len(mesh.vertices)
  data.append([mesh.vertices[i].co.copy() for i in range(0,n,max(1,n//500))])
 return data
a=offsets(1);b=offsets(55)
for o,pa,pb in zip(test,a,b):
 maximum=max((p-q).length for p,q in zip(pa,pb))
 note(o.name,'wind displacement',round(maximum,5));assert maximum>.001
assert day.objects[items[20][0]].data.energy==0
# Keep the actual wind-deformed tree away from the protruding concrete
# plinth as well as the upper shop facade. Compare both in world space.
wall=bvh(study.objects['SM_MoruFront'])
juniper=test[-1]
min_gap=float('inf')
for frame in [1,467,930,1123,2289,3254]:
 day.frame_set(frame)
 pose=juniper.evaluated_get(bpy.context.evaluated_depsgraph_get())
 assert not bvh(pose).overlap(wall)
 world=pose.matrix_world
 min_gap=min(min_gap,min(wall.find_nearest(world@v.co)[3] for v in pose.data.vertices))
note('juniper / shop minimum sampled clearance',round(min_gap,3),'m')
assert min_gap>.80
day.frame_set(2139)
assert all(day.objects[items[j][0]].data.energy>0 for j in (4,5,6,7,20,21,22,23))
assert day.objects['해 · 동쪽에서 서쪽으로'].data.energy==0
assert day.objects['달 · 밤하늘'].data.energy>0
day.frame_set(3511)
assert day.objects[items[20][0]].data.energy==0 and day.objects['해 · 동쪽에서 서쪽으로'].data.energy>0
note('clock, moon, lights, wind and sunrise OK')
if 'render' in flags():
 gpu()
 day.cycles.device=S.cycles.device;day.cycles.denoiser=S.cycles.denoiser
 day.render.threads_mode='FIXED';day.render.threads=5
 day.render.resolution_x=848;day.render.resolution_y=477;day.render.resolution_percentage=100
 day.cycles.samples=16;day.render.use_persistent_data=True
 folder=W/'seasons';folder.mkdir(exist_ok=True)
 def still(f,label):
  day.frame_set(f);day.render.filepath=str(folder/('blend-'+label+'.png'))
  bpy.ops.render.render(write_still=True,scene=day.name)
 for f,label in [(1,'am'),(451,'noon'),(1341,'dusk'),(2139,'night'),(3271,'dawn')]:still(f,label)
 cam=day.camera
 cam.location=(5.69,.63,1.565);cam.rotation_euler=(Vector((0,0,1.52))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=12/math.tan(radians(57*.5));day.render.resolution_x=1176
 still(2226,'lamps')

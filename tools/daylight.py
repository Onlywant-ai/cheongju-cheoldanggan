from atelier import *
SUN=(121.0,32.5,8.25,.974)
def daylight(skyfile='cloud.hdr'):
 sun=sky(skyfile); S.world.name='천공 · 얇은 구름'
 n=S.world.node_tree.nodes; link=S.world.node_tree.links.new
 tex=n['Sky']
 m=next(a for a in n if a.type=='MAPPING')
 m.name='Orientation'
 m.location.x=-980
 m.inputs['Scale'].default_value[2]=1.45
 m.inputs['Location'].default_value[2]=.123
 next(a for a in n if a.type=='TEX_COORD').location.x=-1210
 tex.location.x=-750
 soften=n.new('ShaderNodeVectorMath');soften.operation='MINIMUM';soften.location=(-480,0)
 soften.inputs[1].default_value=(5.3,5.3,5.3)
 grade=n.new('ShaderNodeVectorMath');grade.operation='MULTIPLY';grade.location=(-250,0)
 grade.inputs[1].default_value=(.926,1.04,1.138)
 link(tex.outputs[0],soften.inputs[0]);link(soften.outputs[0],grade.inputs[0]);link(grade.outputs[0],n['Skylight'].inputs[0])
 sun.data.color=(1,.658,.383);sun.data.angle=radians(.85)
 clock(*SUN)
 return sun
def clock(az,el,power,h):
 light(az,el,power,h)
 n=S.world.node_tree.nodes
 n['Orientation'].inputs['Rotation'].default_value[2]=radians(az-124)
 n['Orientation'].inputs['Scale'].default_value[2]=(math.tan(radians(48))*cos(radians(el))-.123)/sin(radians(el))
def mist(density=.00232):
 bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,30))
 ob=bpy.context.object;ob.name='공기층 · 광장'; ob.scale=(95,90,51); ob.display_type='WIRE'
 m=bpy.data.materials.new('Aerial');m.use_nodes=True
 nodes=m.node_tree.nodes; bs=nodes.get('Principled BSDF');nodes.remove(bs)
 scatter=nodes.new('ShaderNodeVolumeScatter');scatter.name='Haze'
 scatter.inputs['Color'].default_value=(.795,.871,.946,1)
 scatter.inputs['Density'].default_value=density;scatter.inputs['Anisotropy'].default_value=.55
 m.node_tree.links.new(scatter.outputs[0],nodes['Material Output'].inputs['Volume']);ob.data.materials.append(m)
 for cl in list(ob.users_collection):cl.objects.unlink(ob)
 coll(LIGHT).objects.link(ob)
 S.cycles.volume_bounces=1
 return ob

def drifting_sky():
 """Match sky.glsl over the 21 second dolly, in Blender's Z-up coordinates.
 Animate an ordinary node socket so the packed file needs no Python drivers.
 """
 nt=S.world.node_tree
 orient=nt.nodes['Orientation']
 source=orient.inputs[0].links[0].from_socket
 group=bpy.data.node_groups.new('철당간 · 구름의 흐름','ShaderNodeTree')
 group.interface.new_socket(name='Direction',in_out='INPUT',socket_type='NodeSocketVector')
 group.interface.new_socket(name='Seconds',in_out='INPUT',socket_type='NodeSocketFloat')
 group.interface.new_socket(name='Direction',in_out='OUTPUT',socket_type='NodeSocketVector')
 nodes=group.nodes
 link=group.links.new
 def node(kind,x,y,title):
  n=nodes.new(kind);n.location=(x,y);n.label=title
  return n
 def value(sock,v):
  if isinstance(v,bpy.types.NodeSocket):link(v,sock)
  else:sock.default_value=v
 def vec(op,a,b,x,y,title):
  n=node('ShaderNodeVectorMath',x,y,title);n.operation=op
  value(n.inputs[0],a)
  if b is not None:value(n.inputs['Scale'] if op=='SCALE' else n.inputs[1],b)
  return n.outputs['Value' if op=='DISTANCE' else 'Vector']
 def scalar(op,a,b,x,y,title):
  n=node('ShaderNodeMath',x,y,title);n.operation=op
  value(n.inputs[0],a);value(n.inputs[1],b);return n.outputs[0]
 def smooth(v,lo,hi,x,y,title):
  n=node('ShaderNodeMapRange',x,y,title);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  link(v,n.inputs[0]);n.inputs[1].default_value=lo;n.inputs[2].default_value=hi
  return n.outputs[0]
 raw=node('NodeGroupInput',-1130,200,'하늘의 방향과 시간')
 d=raw.outputs['Direction']
 az,el=map(radians,SUN[:2])
 sun=(sin(az)*cos(el),cos(az)*cos(el),sin(el))
 distance=vec('DISTANCE',d,sun,-920,280,'태양과의 거리')
 lock=smooth(distance,.139,.96,-705,270,'태양 고정')
 xyz=node('ShaderNodeSeparateXYZ',-920,-25,'고도');link(d,xyz.inputs[0])
 z=xyz.outputs['Z']
 horizon=smooth(z,.045,.32,-705,-25,'지평선 고정')
 weight=scalar('MULTIPLY',lock,horizon,-465,205,'구름 영역')
 weight=scalar('MULTIPLY',weight,z,-245,205,'높이에 따른 속도')
 rays=node('ShaderNodeLightPath',-700,-340,'간접광 고정')
 visible=scalar('MAXIMUM',rays.outputs['Is Camera Ray'],rays.outputs['Is Glossy Ray'],-465,-270,'배경과 반사')
 time=scalar('MULTIPLY',visible,raw.outputs['Seconds'],-245,-170,'경과 시간')
 amount=scalar('MULTIPLY',weight,time,-35,155,'이동량')
 wind=vec('SCALE',(.0172,-.0038,0),amount,180,155,'바람 방향과 속도')
 displaced=vec('ADD',d,wind,394,355,'구름 이동')
 out=vec('NORMALIZE',displaced,None,610,355,'환경 맵 방향')
 end=node('NodeGroupOutput',820,355,'');link(out,end.inputs[0])
 sky=nt.nodes.new('ShaderNodeGroup');sky.node_tree=group;sky.name='Cloud Motion';sky.label='구름 · 초';sky.width=205
 sky.location=(-1260,0);source.node.location=(-1510,0)
 nt.links.new(source,sky.inputs['Direction']);nt.links.new(sky.outputs[0],orient.inputs[0])
 seconds=sky.inputs['Seconds']
 for f in (S.frame_start,S.frame_end):
  seconds.default_value=(f-S.frame_start)*S.render.fps_base/S.render.fps
  seconds.keyframe_insert(data_path='default_value',frame=f)
 for curve in nt.animation_data.action.fcurves:
  if curve.data_path==seconds.path_from_id('default_value'):
   for point in curve.keyframe_points:point.interpolation='LINEAR'
 S.frame_set(S.frame_start)
 note('world clock',S.frame_start,S.frame_end,seconds.default_value)

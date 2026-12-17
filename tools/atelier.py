"""Cheongju · Yongdusa. Blender 4.5, metres, Z up. Run from the project root."""
import bpy, math, re, os, sys, time, json, random, gc
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi, cos, sin, radians
D=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(D/'tools'))
W=D/'.work'; W.mkdir(exist_ok=True); OUT=D/'outputs'; OUT.mkdir(exist_ok=True)
S=bpy.context.scene
R=random.Random(962)
def flags():
 return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def note(*a):print('FIELD',*a,flush=True)
def clean():
 S.render.engine='CYCLES'
 S.camera=None
 for c in list(S.collection.children):
  c.hide_render=False;c.hide_viewport=False
 objs=[]
 for o in list(S.objects):
  nm=o.name
  if o.type!='MESH' or nm in ['SM_Wires']:objs.append(o);continue
  if nm.startswith('SM_Room'):
   rn=int(re.match('SM_Room(\\d+)',nm)[1])
   if rn not in (0,1,2,3,24,25,26,27,28,29) or re.search('Books[0-9]|Merch|Hangers|Folded',nm):objs.append(o)
 bpy.data.batch_remove(objs)
 bpy.data.orphans_purge(do_recursive=True)
 bpy.ops.file.make_paths_absolute()
 S.unit_settings.system='METRIC'
 S.render.use_simplify=False
 S.render.film_transparent=False
 S.render.resolution_percentage=100
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
 S.render.use_stamp=False
 S.use_nodes=False
 S.world=bpy.data.worlds.new('01 · 늦가을 하늘')
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 S.render.fps=30;S.view_settings.exposure=0
 S.cycles.max_bounces=5; S.cycles.diffuse_bounces=3; S.cycles.glossy_bounces=2; S.cycles.transmission_bounces=4
 S.cycles.transparent_max_bounces=8
 S.cycles.sample_clamp_indirect=4;S.cycles.use_denoising=True
 S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.018
 S.render.threads_mode='FIXED';S.render.threads=6
 S.render.use_persistent_data=True
 S.cycles.samples=32
 note('retained',len(S.objects))
def gpu():
 try:
  a=bpy.context.preferences.addons['cycles'].preferences
  a.compute_device_type='OPTIX';a.refresh_devices()
  for dev in a.devices:dev.use=dev.type=='OPTIX'
  if any(dev.use for dev in a.devices):
   S.cycles.device='GPU';S.cycles.denoiser='OPTIX'
   note('OptiX enabled');return
 except Exception as exc:note('GPU fallback',exc)
 S.cycles.device='CPU';S.cycles.denoiser='OPENIMAGEDENOISE'
def coll(name):
 c=bpy.data.collections.get(name)
 if not c:c=bpy.data.collections.new(name);S.collection.children.link(c)
 return c
def make(name,data,col):
 o=bpy.data.objects.new(name,data);coll(col).objects.link(o);return o
LIGHT='00 · 빛과 카메라'
def sky(skyfile):
 world=S.world;world.use_nodes=True;tree=world.node_tree;tree.nodes.clear()
 nodes=tree.nodes; link=tree.links.new
 tc=nodes.new('ShaderNodeTexCoord');tc.location=(-860,0)
 mapping=nodes.new('ShaderNodeMapping');mapping.location=(-600,0)
 mapping.inputs['Rotation'].default_value[2]=radians(55)
 tex=nodes.new('ShaderNodeTexEnvironment');tex.name='Sky'; tex.location=(-360,0)
 tex.image=bpy.data.images.load(str(D/'source'/skyfile),check_existing=True)
 bg=nodes.new('ShaderNodeBackground');bg.name='Skylight';bg.location=(20,0)
 bg.inputs[1].default_value=.62
 out=nodes.new('ShaderNodeOutputWorld');out.location=(230,0)
 link(tc.outputs['Generated'],mapping.inputs[0]); link(mapping.outputs[0],tex.inputs[0])
 link(tex.outputs[0],bg.inputs[0]);link(bg.outputs[0],out.inputs[0])
 sun=bpy.data.lights.new('Sun','SUN');sun.energy=6.5;sun.color=(1,.718,.44);sun.angle=radians(1.2)
 o=make('Sun',sun,LIGHT);o.location=(0,0,16)
 return o
def light(az=254,el=27,p=6.5,sky_strength=.62):
 u,v=radians(az),radians(el)
 o=bpy.data.objects['Sun'];o.data.energy=p
 o.rotation_euler=Vector((cos(v)*sin(u),cos(v)*cos(u),sin(v))).to_track_quat('Z','Y').to_euler()
 S.world.node_tree.nodes['Skylight'].inputs['Strength'].default_value=sky_strength
def camera(name,loc,target,fovy):
 c=bpy.data.cameras.new(name); c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=12/math.tan(radians(fovy/2))
 c.clip_start=.032;c.clip_end=480
 o=make(name,c,LIGHT);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def render(name,cam,w=960,h=540,samples=7,folder=W):
 note('render',name,w,h,samples)
 S.camera=cam;S.render.resolution_x=w; S.render.resolution_y=h
 S.cycles.samples=samples;S.render.filepath=str(folder/(name+'.png'))
 bpy.ops.render.render(write_still=True); note('saved',name)

GROUPS={'PLAZA':'01 · 용두사지 철당간','STREET':'02 · 광장 바닥과 배수','GARDEN':'03 · 은행나무와 자전거','PROPS':'04 · 거리 시설','HERO_BUILDINGS':'05 · 상가와 실내','GREEN':'06 · 가로수와 화단','BUILDINGS':'07 · 성안길 배경','BUILDINGS_context':'08 · 먼 건물'}
def original_groups():
 # Restore the working names in memory only. The portable .blend stays intact.
 for k,v in GROUPS.items():
  item=bpy.data.collections.get(v)
  if item:item.name=k
 S.render.threads_mode='FIXED';S.render.threads=6;S.render.use_persistent_data=True

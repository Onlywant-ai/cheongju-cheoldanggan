"""Render the animated plaza at 14:00, matching the time and viewpoint at launch."""
from atelier import *

day=bpy.data.scenes['02 · 바람과 하루']
assert all(t.packed_file for t in bpy.data.images if t.source=='FILE')
gpu()
bpy.context.window.scene=day
day.frame_set(751)
day.camera=next(o for o in day.objects if o.type=='CAMERA' and o.name.startswith('01 ·'))
assert day.objects['해 · 동쪽에서 서쪽으로'].data.energy>0
preview='preview' in flags()
c=day.cycles
c.device=S.cycles.device
c.denoiser='OPENIMAGEDENOISE'
c.use_denoising=True
c.use_adaptive_sampling=True
c.adaptive_threshold=.023 if preview else .008
c.samples=24 if preview else 192
c.max_bounces=7
c.diffuse_bounces=4
c.glossy_bounces=3
c.transparent_max_bounces=10
r=day.render
r.engine='CYCLES'
r.threads_mode='FIXED'
r.threads=8
r.use_stamp=False
r.film_transparent=False
r.resolution_x,r.resolution_y=(1280,720) if preview else (3840,2160)
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.filepath=str((W/'plaza-preview.png') if preview else OUT/'Cheoldanggan-4K.png')
note(day.camera.name,day.frame_current,c.samples,c.device,r.filepath)
bpy.ops.render.render(write_still=True,scene=day.name)

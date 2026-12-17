"""Set bookmark cameras and a precise 21-second dolly timeline; pack original pixels."""
from master import *
from fixtures import install_fixtures
from courtyard import create_day
from treeline import restore_trees
VIEWS=json.loads((D/'source/views.json').read_text(encoding='utf8'))
def look(ob,q):
 loc=Vector(q[:3]);ob.location=loc;ob.rotation_euler=(Vector(q[3:6])-loc).to_track_quat('-Z','Y').to_euler()
 ob.data.lens=12/math.tan(radians(q[6]*.5))
def tracks():
 cameras=[]
 for i,(name,vals,end) in enumerate(VIEWS):
  c=camera('%02d · %s'%(i+1,name),vals[:3],vals[3:6],vals[6]);c.data.display_size=.48
  cameras.append(c)
 dolly=camera('10 · 산책 21초',VIEWS[0][1][:3],VIEWS[0][1][3:6],VIEWS[0][1][6])
 for j,n in enumerate([0,1,3,2,4,5,6]):
  name,a,b=VIEWS[n]
  S.timeline_markers.new('%02d · %s'%(j+1,name),frame=1+j*90)
  for frame in range(90):
   t=frame/89;t=.48*t+.52*(t*t*(3-2*t))
   q=[u+(v-u)*t for u,v in zip(a,b)]
   look(dolly,q);f=1+frame+90*j
   dolly.keyframe_insert(data_path='location',frame=f);dolly.keyframe_insert(data_path='rotation_euler',frame=f);dolly.data.keyframe_insert(data_path='lens',frame=f)
 S.frame_start=1;S.frame_end=630;S.frame_set(1);S.camera=cameras[0]
 for i,c in enumerate(cameras):
  if i==7:c['aspect']='9:16'
 S.render.resolution_x=1920;S.render.resolution_y=1080; S.cycles.samples=72
 S.render.filepath='//renders/Plaza_'
 return cameras
def setup():
 for c in bpy.data.collections:
  if c.name in GROUPS:c.name=GROUPS[c.name]
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12
    sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True
    sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True;sp.clip_end=490;sp.clip_start=.032
   if area.type=='FILE_BROWSER' and area.spaces.active.params:area.spaces.active.params.directory=b'//'
 t=bpy.data.texts.new('처음 읽기 · 청주')
 t.write("""청주 용두사지 철당간 앞에서
가을비가 그친 아침을 상상한 광장 연구. 빛과 재질의 변화를 살펴보는 3D 학습 장면입니다.

숫자패드 0으로 카메라 보기, F12로 렌더합니다. 카메라는 ‘00 · 빛과 카메라’에 있습니다.
원하는 카메라를 선택하고 3D 뷰에서 Ctrl + 숫자패드 0으로 바꿉니다.
01~07은 산책 동선의 고정 시점, 08은 1080×1920 세로 구도, 09는 높은 곳입니다.
10은 프레임 1~630의 산책 경로입니다. 30 fps, 샷마다 3초, 총 21초입니다.
렌더 미리보기에서 고정 카메라 01로 재생하면 구름이 흐릅니다. 월드의 ‘구름 · 초’ 노드에서 시간을 조절합니다.
오른쪽 위 장면 목록에서 ‘02 · 바람과 하루’를 고르면 120초에 걸친 일출, 일몰, 야간 조명과 바람을 확인할 수 있습니다.
밤은 2139프레임 부근입니다. 광장 안쪽의 앞뒤 투광등 네 대가 실제 렌즈 방향을 따라 철당간을 비춥니다.
기본 렌더는 Cycles입니다. 호환되는 장비에서 GPU Compute를 선택하면 빠릅니다.
철통의 명문은 국사편찬위원회 판독문 중 표제와 날짜를 발췌해 조판했습니다.
광장과 상가는 보유한 청주 작업 모델을 토대로 했고 은행나무 4그루, 의자와 자전거, 습윤 표현 등은 연출입니다.
바탕 자료 국토교통부 GIS건물통합정보(브이월드) · © OpenStreetMap contributors (openstreetmap.org/copyright)
조명과 사진 기반 재질 Poly Haven CC0. 출처 및 실행 방법은 프로젝트 README.md에 있습니다.""")
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  m.node_tree.nodes.active=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB'),base(m) if any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes) else None)
 S.cycles.device='CPU';S.cycles.denoiser='OPENIMAGEDENOISE';S.render.use_persistent_data=False
 S.render.threads_mode='AUTO'
 create_day()
 bpy.ops.file.pack_all()
 for image in bpy.data.images:
  if image.source!='FILE':continue
  if not image.packed_file:raise RuntimeError(image.name+' was not packed')
  path='//textures/'+image.name
  for file in image.packed_files:file.filepath=path
  image.filepath_raw=path
 note('packed',sum(1 for m in bpy.data.images if m.packed_file))
 if bpy.data.filepath:
  bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=S.camera
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Cheoldanggan.blend'),compress=True,relative_remap=False)
if __name__=='__main__':
 restore_trees();install_fixtures();tracks();drifting_sky();setup()

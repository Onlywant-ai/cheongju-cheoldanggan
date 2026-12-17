import mainViews from '../source/views.json'
import floor from '../assets/walk.json'
// The container studies are only on the view menu. Keep the existing tour route.
export const views=mainViews.concat([
 ['벤치 옆 화단',[9.9155,9.5883,1.565,10.5061,11.1077,.775,33.2]],
 ['카페 앞 화분',[1.93,14.28,1.565,.795,21,.61,31.3]],
 ['해와 달',[-2.62,10.7,1.18,-.25,-.5,6.24,73]],
 ['돌담 너머 소나무',[-10.75,7.05,1.62,-20.78,15.02,3.72,42]],
 ['단풍나무 벤치',[-6.35,-1.8,1.585,-19,3.3,3.45,43]],
 ['가게 앞 향나무',[-10.12,-6.85,1.55,-19.14,-3.4,2.65,43.3]],
 ['너희문고 앞',[-1.19,14.21,1.37,-3.68,20.5,2.36,56]]
])
export const tourShots=[0,1,3,2,4,5,6], tourDuration=21
export const lessons=[
 ['그림자','직사광 그림자 끔','난간과 나뭇잎이 바닥에 남기는 그림자를 보세요.',1],
 ['간접광','균일한 주변광','돌기둥 안쪽과 받침돌 아래를 비교해 보세요.',2],
 ['재질','표면 무늬 끔','같은 모양에 돌의 결, 녹, 젖은 면의 반사를 더했습니다.',1],
 ['소품','소품 숨김','자전거와 벤치가 나무 아래 공간의 크기를 알려 줍니다.',4],
 ['대기와 빛','중립 조명','구름과 옅은 안개가 먼 건물의 색을 어떻게 바꾸는지 보세요.',6],
 ['형태','무채색 모형','색을 덜어 내면 철통 이음매와 난간의 두께가 드러납니다.',0]
]
export const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
export function free(x,y){
 const row=floor.rows[Math.round((y-floor.origin[1])/floor.step)]
 if(!row)return false
 const i=Math.round((x-floor.origin[0])/floor.step)
 for(let j=0;j<row.length;j+=2)if(i>=row[j]&&i<row[j+1])return true
 return false
}
export function travel(elapsed){
 const cut=clamp(Math.floor(elapsed/3),0,tourShots.length-1),index=tourShots[cut]
 const [,a,b]=views[index],t=clamp((elapsed-cut*3)/3,0,1)
 const w=.48*t+.52*t*t*(3-2*t)
 return {index,pose:a.map((x,i)=>x+(b[i]-x)*w)}
}
export function controller(cam){
 const p={x:0,y:0,h:0,yaw:0,pitch:0,fov:0,zoom:1,walked:false,index:0}
 function pose(q,index){
  const [x,y,h,tx,ty,th,fov]=q
  Object.assign(p,{x,y,h,yaw:Math.atan2(tx-x,ty-y),pitch:Math.atan2(th-h,Math.hypot(tx-x,ty-y)),fov,zoom:1,walked:false,index})
 }
 function preset(i){
  // In portrait, frame the bookstore and doorway from the same spot.
  if(i===15&&cam.aspect<.86)pose([-1.19,14.21,1.37,-7.82,20.46,2.95,52],i)
  else pose(views[i][1],i)
 }
 function aim(){
  let angle=p.fov
  if(cam.aspect<1.25){
   // Retain the monument tip in portrait, and the full inscription/guide at tight stations.
   if(!p.walked&&p.index===0&&cam.aspect<.86)angle=92
   else angle=Math.min(103,Math.atan(Math.tan(angle*Math.PI/360)*Math.pow(1.25/cam.aspect,.72))*360/Math.PI)
  }
  if(p.index===15&&!p.walked){
   // Keep both fascias in the landscape frame on 16:9 and ultrawide displays.
   angle=cam.aspect<.86?clamp(2*Math.atan(.362/cam.aspect)*180/Math.PI,54,94):clamp(2*Math.atan(.96/cam.aspect)*180/Math.PI,36,98)
  }
  if(p.index===7&&!p.walked)angle=cam.aspect<1?91:71
  if((p.index===9||p.index===10)&&!p.walked&&cam.aspect<1.65){
   const extent=p.index===9?.465:.521
   angle=Math.min(104,Math.max(p.fov,Math.atan(extent/cam.aspect)*360/Math.PI))
  }
  cam.fov=clamp(angle*p.zoom,10,109);cam.updateProjectionMatrix()
  cam.position.set(p.x,p.h,-p.y);cam.rotation.set(p.pitch,-p.yaw,0,'YXZ')
  cam.updateMatrixWorld()
 }
 function move(dx,dy){
  const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.045))
  for(let i=0;i<n;i++){
   if(free(p.x+dx/n,p.y))p.x+=dx/n
   if(free(p.x,p.y+dy/n))p.y+=dy/n
  }
 }
 function step(right,forward,fast,crouch,dt){
  const norm=Math.max(1,Math.hypot(right,forward)),speed=(crouch?1.14:fast?4.12:2.13)*dt/norm
  if(forward||right||crouch){
   if(!p.walked){
    if(p.index===8){p.pitch=-.08;p.h=1.61}
    p.fov=57;p.zoom=1;p.walked=true
   }
   move((right*Math.cos(p.yaw)+forward*Math.sin(p.yaw))*speed,(-right*Math.sin(p.yaw)+forward*Math.cos(p.yaw))*speed)
  }
  if(p.walked){
   const to=crouch?.87:1.565
   if(Math.abs(to-p.h)>.0008){p.h+=(to-p.h)*(1-Math.exp(-dt*14));return true}
   p.h=to
  }
  return !!(right||forward)
 }
 function turn(dx,dy){
  const angle=cam.fov/Math.max(innerHeight,260)*Math.PI/180
  p.yaw-=dx*angle;p.pitch=clamp(p.pitch+dy*angle,-1.515,1.537)
 }
 return {p,pose,preset,aim,step,turn,move}
}

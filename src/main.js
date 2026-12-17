import {engine} from './engine.js'
import {timePanel} from './time-panel.js'
import {views,lessons,clamp,travel,controller,tourDuration,free} from './walk.js'

const el=id=>document.getElementById(id)
const canvas=el('view'), tray=el('inspect'), nav=el('chooser'), root=el('ui')
const two=x=>String(x).padStart(2,'0')
const load=el('load'),bar=el('line'),status=el('progressTitle')
let lastPercent=-1
function progress(value){
 const percent=Math.max(0,Math.min(100,Math.floor(100*value)))
 if(percent<=lastPercent||bar.hidden)return
 lastPercent=percent
 el('percent').textContent=percent+'%'
 bar.setAttribute('aria-valuenow',percent)
 el('loaded').style.width=percent+'%'
 const title=percent===100?'광장 준비 완료':percent>=94?'첫 장면을 그리는 중':
  percent>=80?'빛과 그림자를 계산하는 중':
  percent>=50||!el('files')?'광장과 나무를 배치하는 중':'광장을 불러오는 중'
 if(status.textContent!==title)status.textContent=title
 // The cube captures and first draw can compile shaders synchronously. Let the
 // browser present this update before each pass, even on a cold shader cache.
 if((percent===84||percent===94)&&!document.hidden)return new Promise(done=>requestAnimationFrame(()=>setTimeout(done,0)))
}
function failure(msg){
 load.hidden=false;load.inert=false;load.classList.add('failed')
 load.classList.remove('leaving')
 bar.hidden=el('percent').hidden=true
 el('retry').hidden=false;status.textContent=msg
}
function reveal(instant){
 if(bar.hidden)return
 load.inert=true
 if(instant||matchMedia('(prefers-reduced-motion: reduce)').matches){load.hidden=true;return}
 load.classList.add('leaving')
 // Input and the clock are live from the first frame, including during the dissolve.
 Promise.allSettled(load.getAnimations().map(a=>a.finished)).then(()=>{
  if(load.inert)load.hidden=true
 })
}
const waitPaint=()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
async function start(){
 progress(.02)
 const render=await engine(canvas,progress)
 const ctl=controller(render.cam),p=ctl.p
 const keys=new Set(),taps=new Set(),touches=new Map(),stick={x:0,y:0}
 const small=()=>innerWidth/innerHeight<.86
 let current=small()?7:0,playing=false,began=0,mode=0,split=50,dirty=true,previous=performance.now(),hideUI=true,rest=false
 // The initial reveal is one-shot. A deliberate H / clean still lets the
 // player move and film with no overlay.
 let awaitingInput=true,tipEnd=0,drag=false
 const points=el('points')
 const params=new URLSearchParams(location.search)
 let skyTime=0,skyMark=0,lastPaint=0
 const inspect=location.protocol==='file:'&&params.has('inspect')
 const still=inspect&&params.has('still')
 const times=timePanel(()=>{dirty=true},toast,()=>chooser(false))
 const weather=times.state
 if(still)weather.windTime=-1
 function setSky(t){skyTime=t;render.clouds(t)}
 function toast(msg,ms=1650){
  if(hideUI)return
  el('tip').textContent=msg;el('tip').hidden=false;clearTimeout(tipEnd)
  tipEnd=setTimeout(()=>el('tip').hidden=true,ms)
 }
 function clearMotion(){keys.clear();taps.clear();stick.x=stick.y=0;el('pad').firstElementChild.style.transform='none';touches.clear();drag=false}
 function paint(){
  ctl.aim()
  render.weather(weather.hour,weather.windTime)
  weather.changed=false
  // Use a single weather sample for both sides of a live comparison.
  if(mode)render.draw(mode,0,split/100)
  render.draw(0,mode?split/100:0)
  dirty=false;skyMark=skyTime;lastPaint=previous
 }
 function splitAt(x){
  split=clamp(x,1,99);dirty=true
  document.documentElement.style.setProperty('--split',split+'%')
  el('wipe').setAttribute('aria-valuenow',Math.round(split))
  el('leftTag').style.visibility=split*innerWidth/100<156?'hidden':''
  el('rightTag').style.visibility=(100-split)*innerWidth/100<92?'hidden':''
 }
 function chooser(open){
  if(open&&times.opened)times.toggle()
  el('pad').hidden=open
  nav.hidden=!open;el('location').setAttribute('aria-expanded',String(open))
  if(open)nav.querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest'})
 }
 function caption(index,walking=false){
  el('point').textContent=walking?'··':two(index+1)
  el('locationName').textContent=walking?'자유 산책':views[index][0]
  for(let i=0;i<points.children.length;i++)points.children[i].setAttribute('aria-current',String(i===index&&!walking))
 }
 function showUI(show){
  awaitingInput=false
  root.hidden=!show;hideUI=!show
  el('track').hidden=hideUI||!playing
  if(!show){
   times.toggle();el('tip').hidden=true
   if(root.contains(document.activeElement))canvas.focus({preventScroll:true})
  }
  chooser(false)
 }
 function tour(on){
  if(on&&mode)compare(0)
  playing=on;began=performance.now();render.wind(0)
  clearMotion();chooser(false);root.classList.toggle('running',on)
  el('tour').querySelector('use').setAttribute('href',on?'#stop':'#play')
  el('tour').querySelector('span').textContent=on?'산책 정지':'자동 산책'
  el('tour').setAttribute('aria-label',on?'산책 정지':'자동 산책')
  el('tour').setAttribute('aria-pressed',String(on))
  el('tour').title=on?'산책 정지 (Space)':'21초 자동 산책 (Space)'
  el('track').hidden=!on||hideUI;el('elapsed').style.width='0%'
  dirty=true
 }
 function at(t){
  const k=travel(t)
  ctl.pose(k.pose,k.index);render.wind(t)
  if(current!==k.index||t<.1){current=k.index;caption(k.index)}
  dirty=true
 }
 function jump(i){
  tour(false);rest=false;current=(i+views.length)%views.length
  ctl.preset(current);caption(current);chooser(false);dirty=true
 }
 function compare(to){
  if(playing)tour(false)
  clearMotion();chooser(false);times.toggle()
  mode=to;render.wind(0);root.classList.toggle('comparing',!!mode)
  el('compare').setAttribute('aria-pressed',String(!!mode))
  el('compare').querySelector('span').textContent=mode?'비교 닫기':'제작 비교'
  el('compare').querySelector('use').setAttribute('href',mode?'#close':'#split')
  el('compare').setAttribute('aria-label',mode?'비교 닫기':'제작 비교')
  el('compare').title=mode?'비교 닫기 (B)':'제작 비교 (B)'
  tray.hidden=!mode
  el('tip').hidden=true
  if(mode){
   showUI(true)
   const [,left,note]=lessons[mode-1]
   el('leftTag').textContent=left;el('note').textContent=note
   for(let i=0;i<lessons.length;i++)el('modes').children[i].setAttribute('aria-pressed',String(i+1===mode))
   splitAt(50)
  }
  dirty=true
 }
 for(let i=0;i<views.length;i++){
  const b=document.createElement('button'),n=document.createElement('small')
  n.textContent=two(i+1);b.append(n,views[i][0]);b.onclick=()=>jump(i);points.append(b)
 }
 for(let i=0;i<lessons.length;i++){
  const b=document.createElement('button')
  b.textContent=lessons[i][0];b.onclick=()=>compare(i+1);el('modes').appendChild(b)
 }
 el('best').onclick=()=>{if(mode)jump(lessons[mode-1][3])}
 el('skyView').onclick=()=>{times.toggle();jump(11)}
 el('location').onclick=()=>chooser(nav.hidden)
 el('prev').onclick=()=>jump(current-1);el('next').onclick=()=>jump(current+1)
 el('tour').onclick=()=>tour(!playing)
 el('compare').onclick=()=>compare(mode?0:1)
 el('hide').onclick=el('hideTouch').onclick=()=>showUI(false)
 const fullscreen=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('이 환경에서는 전체 화면을 지원하지 않습니다.')}}
 el('full').onclick=fullscreen
 if(!document.fullscreenEnabled)el('full').hidden=true
 document.addEventListener('fullscreenchange',()=>{
  const full=!!document.fullscreenElement
  el('full').title=full?'전체 화면 종료 (F)':'전체 화면 (F)'
  el('full').setAttribute('aria-label',full?'전체 화면 종료':'전체 화면')
  el('full').querySelector('use').setAttribute('href',full?'#shrink':'#expand')
 })
 function exit(){
  if(times.opened)times.toggle()
  else if(hideUI)showUI(true)
  else if(mode)compare(0)
  else if(!nav.hidden)chooser(false)
  else if(playing)tour(false)
 }
 const moveKey=k=>['KeyW','KeyA','KeyS','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyC','ShiftLeft','ShiftRight'].includes(k)
 window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey||e.isComposing)return
  const k=e.code
  if(k==='MetaLeft'||k==='MetaRight'||k==='ContextMenu')return
  // Do not consume the first input or restart the clock. H and Esc already
  // know how to reveal a hidden overlay.
  if(awaitingInput&&k!=='KeyH'&&k!=='Escape')showUI(true)
  if(k==='Space'&&e.target.matches?.('button:focus-visible'))return
  if(k==='Escape'){e.preventDefault();if(!e.repeat)exit();return}
  if(mode&&(k==='ArrowLeft'||k==='ArrowRight')){e.preventDefault();splitAt(split+(k==='ArrowRight'?2:-2));return}
  if(moveKey(k)){
   e.preventDefault();if(mode)return
   if(playing)tour(false)
   // Preserve a tap when both key events land before the next rendered frame.
   if(!e.repeat)taps.add(k)
   keys.add(k);chooser(false);return
  }
  if(e.repeat)return
  if(/^Digit[1-9]$/.test(k)||/^Numpad[1-9]$/.test(k))jump(Number(k.slice(-1))-1)
  else if(k==='Digit0'||k==='Numpad0'){compare(0);jump(11)}
  else if(k==='KeyR'){compare(0);jump(small()?7:0)}
  else if(k==='KeyP'){compare(0);jump(current===9?10:9)}
  else if(k==='Space'){e.preventDefault();tour(!playing)}
  else if(k==='KeyB')compare(mode?0:1)
  else if(['KeyK','KeyT','KeyY','KeyV'].includes(k))times.action(k)
  else if(k==='KeyF')fullscreen()
  else if(k==='KeyH'&&!mode)showUI(hideUI)
  else if(k==='BracketLeft'&&mode)compare(mode===1?6:mode-1)
  else if(k==='BracketRight'&&mode)compare(mode===6?1:mode+1)
 })
 window.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',clearMotion)
 document.addEventListener('visibilitychange',()=>{clearMotion();if(document.hidden&&playing)tour(false);previous=performance.now()})
 function zoom(factor){p.zoom=clamp(p.zoom*factor,.4,1.57);dirty=true}
 const gap=()=>{const [a,b]=Array.from(touches.values());return Math.max(4,Math.hypot(a.x-b.x,a.y-b.y))}
 canvas.onpointerdown=e=>{
  if(e.button!==0)return
  if(awaitingInput||mode&&hideUI)showUI(true)
  if(mode)return
  if(playing)tour(false);chooser(false);canvas.setPointerCapture(e.pointerId)
  touches.set(e.pointerId,{x:e.clientX,y:e.clientY,moved:0})
 }
 canvas.onpointermove=e=>{
  const q=touches.get(e.pointerId)
  if(!q||mode)return
  const a=e.clientX-q.x,b=e.clientY-q.y,old=touches.size===2?gap():0
  q.x=e.clientX;q.y=e.clientY;q.moved+=Math.abs(a)+Math.abs(b)
  if(old)zoom(old/gap());else ctl.turn(a,b)
  dirty=true
 }
 canvas.onpointerup=e=>{
  const q=touches.get(e.pointerId);touches.delete(e.pointerId)
  if(hideUI&&q&&q.moved<4)showUI(true)
 }
 canvas.onpointercancel=canvas.onlostpointercapture=e=>touches.delete(e.pointerId)
 canvas.onwheel=e=>{e.preventDefault();if(mode)return;if(playing)tour(false);zoom(Math.exp(clamp(e.deltaY,-210,210)*.00106))};canvas.oncontextmenu=e=>e.preventDefault()
 const pad=el('pad')
 function slide(e){
  const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width*.5,y=e.clientY-r.top-r.height*.5
  const radius=r.width*.31,dist=Math.max(Math.hypot(x,y),radius)
  stick.x=x/dist;stick.y=-y/dist;pad.firstElementChild.style.transform='translate('+stick.x*radius+'px,'+-stick.y*radius+'px)'
 }
 pad.onpointerdown=e=>{if(playing)tour(false);pad.setPointerCapture(e.pointerId);slide(e)}
 pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))slide(e)}
 pad.onpointercancel=pad.onpointerup=pad.onlostpointercapture=()=>{stick.x=stick.y=0;pad.firstElementChild.style.transform='none'}
 tray.onpointerdown=e=>{if(e.target.closest('#tray'))return;drag=true;tray.setPointerCapture(e.pointerId);splitAt(100*e.clientX/innerWidth)}
 tray.onpointermove=e=>{if(drag)splitAt(100*e.clientX/innerWidth)}
 tray.onpointercancel=tray.onpointerup=tray.onlostpointercapture=()=>drag=false
 window.addEventListener('resize',()=>{render.resize();splitAt(split);dirty=true})
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();failure('그래픽 메모리가 부족합니다. 다른 3D 앱을 정리하고 새로고침해 주세요.')})
 canvas.addEventListener('webglcontextrestored',()=>location.reload())
 function tick(time){
  const elapsed=clamp((time-previous)/1000,0,.25),dt=Math.min(elapsed,.06);previous=time
  if(!document.hidden&&!still){
   times.step(elapsed)
   if(weather.clouds)setSky(skyTime+elapsed)
  }
  if(playing){
   const t=Math.max(0,(time-began)/1000)
   at(Math.min(t,tourDuration));el('elapsed').style.width=Math.min(100,100*t/tourDuration)+'%'
   if(t>=tourDuration)tour(false)
  }else if(!mode){
   const held=k=>keys.has(k)||taps.has(k)
   const flag=(a,b)=>+(held(a)||held(b))
   const x=stick.x+flag('KeyD','ArrowRight')-flag('KeyA','ArrowLeft')
   const y=stick.y+flag('KeyW','ArrowUp')-flag('KeyS','ArrowDown')
   const changed=ctl.step(x,y,flag('ShiftLeft','ShiftRight'),held('KeyC'),dt)
   taps.clear()
   if(changed){
    dirty=true;if(p.walked&&!rest){caption(current,true);rest=true}
   }
  }
  const due=time-lastPaint>=1000/(render.low?20:30)-.65
  if(dirty||due&&(weather.changed||mode&&skyMark!==skyTime))paint()
  else if(due&&skyMark!==skyTime){render.present();skyMark=skyTime;lastPaint=time}
  requestAnimationFrame(tick)
 }
 const selected=Math.trunc(+params.get('view'))-1
 if(selected>=0&&selected<views.length)current=selected
 jump(current)
 if(!nav.hidden)chooser(false)
 times.seek(Number(load.dataset.hour))
 const pass=Number(params.get('compare'))
 if(Number.isInteger(pass)&&pass>=1&&pass<=lessons.length)compare(pass)
 if(params.has('clean'))showUI(false)
 if(inspect)window.demo={
  render,ctl,jump,compare,free,paint,travel,showUI,
  at(t){weather.windTime=t;setSky(t);at(t)},
  sky(t){setSky(t);render.present();skyMark=t},
  setWeather(hour,t,cloud=t){
   weather.hour=hour;weather.windTime=t;setSky(cloud);times.update(true)
  },
  view(v,m=0){jump(v);compare(m);showUI(false);paint()},
  get state(){return{...p,mode,playing,split,hidden:hideUI,skyTime,skyPaused:!weather.clouds,...weather}}
 }
 paint();progress(1)
 await waitPaint()
 if(bar.hidden)return
 reveal(inspect);root.hidden=hideUI
 document.body.dataset.ready='1';previous=performance.now()
 requestAnimationFrame(tick)
}
start().catch(e=>{
 console.error(e)
 const msg=/WebGL|graphics context/i.test(e.message)?'WebGL 2를 시작할 수 없습니다. 브라우저의 그래픽 가속을 확인해 주세요.':
  location.protocol==='file:'&&el('files')?'오프라인에서는 Cheoldanggan.html을 열어 주세요.':
  '광장을 불러오지 못했습니다. '+(el('files')?'인터넷 연결을 확인해 주세요.':'실행 파일을 다시 받아 주세요.')
 failure(msg)
})

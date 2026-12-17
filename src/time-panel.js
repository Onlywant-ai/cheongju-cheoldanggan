import {clockLabel,hourOf,minutes} from './day.js'
const el=id=>document.getElementById(id)
const chip=el('sunclock'),panel=el('weather'),slider=el('daySlider'),run=el('timeRun')
const periods=[...panel.querySelectorAll('[data-hour]')],speeds=[...panel.querySelectorAll('[data-cycle]')]
export function timePanel(change,toast,closeMenu){
 const state={hour:14,windTime:0,period:120,running:true,wind:true,clouds:true,changed:false}
 let previous=-1
 function toggle(show=false){
  if(show)closeMenu()
  panel.hidden=!show;chip.setAttribute('aria-expanded',String(show));update(true)
 }
 function update(force=false){
  const h=state.hour,m=minutes(h)
  if(m===previous&&!force)return
  previous=m
  const label=clockLabel(h)
  chip.querySelector('time').textContent=label
  chip.querySelector('time').dateTime=label
  chip.setAttribute('aria-label','시간과 바람, '+label+(state.running?'':' 일시 정지'))
  chip.classList.toggle('paused',!state.running)
  const night=h<5.1||h>18.91
  chip.querySelector('use').setAttribute('href',night?'#night-icon':h<7.46||h>=16.5?'#gold-icon':'#day-icon')
  if(panel.hidden)return
  slider.value=m;slider.setAttribute('aria-valuetext',label)
  const hour=Math.floor(h)
  el('hourLabel').textContent=(hour<12?'오전 ':'오후 ')+(hour%12||12)+':'+label.slice(3)
  const slot=night?4:h<7?0:h<11?1:h<16.55?2:3
  periods.forEach((b,i)=>b.setAttribute('aria-pressed',String(slot===i)))
  speeds.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.cycle===state.period)))
  run.querySelector('span').textContent=state.running?'시간 멈춤':'시간 재생'
  run.title=run.textContent.trim()+' (Y)'
  run.querySelector('use').setAttribute('href',state.running?'#pause':'#play')
  run.setAttribute('aria-pressed',String(state.running))
  el('breeze').setAttribute('aria-pressed',String(state.wind))
  el('cloudRun').setAttribute('aria-pressed',String(state.clouds))
 }
 function seek(hour){
  state.hour=hourOf(hour);update(true);change()
 }
 function action(code){
  if(code==='KeyT'){
   const next=periods.find(b=>+b.dataset.hour>state.hour+.025)||periods[0]
   seek(+next.dataset.hour)
   if(panel.hidden)toast(next.textContent+' · '+clockLabel(state.hour))
   return
  }
  const [property,label]=({KeyV:['wind','바람'],KeyK:['clouds','구름'],KeyY:['running','시간']})[code]
  state[property]=!state[property];update(true)
  if(panel.hidden)toast(label+(state[property]?' 재생':' 멈춤'))
 }
 update(true)
 chip.onclick=()=>toggle(panel.hidden)
 run.onclick=()=>action('KeyY')
 el('breeze').onclick=()=>action('KeyV')
 el('cloudRun').onclick=()=>action('KeyK')
 slider.oninput=()=>{state.running=false;seek(+slider.value/60)}
 panel.onkeydown=e=>{
  if(e.code==='Space'||e.code.startsWith('Arrow')||e.code==='Home'||e.code==='End')e.stopPropagation()
 }
 el('closeWeather').onclick=()=>{toggle();chip.focus({preventScroll:true})}
 for(const b of periods)b.onclick=()=>{state.running=false;seek(+b.dataset.hour)}
 for(const b of speeds)b.onclick=()=>{state.period=+b.dataset.cycle;state.running=true;update(true)}
 document.addEventListener('pointerdown',e=>{
  if(!panel.hidden&&!panel.contains(e.target)&&!chip.contains(e.target))toggle()
 })
 function step(dt){
  if(state.running){state.hour=hourOf(state.hour+dt*24/state.period);update()}
  if(state.wind)state.windTime=(state.windTime+dt)%24
  if(state.wind||state.running)state.changed=true
 }
 return {state,step,action,toggle,update,get opened(){return !panel.hidden}}
}

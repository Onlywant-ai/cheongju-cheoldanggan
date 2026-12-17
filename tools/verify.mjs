import {launch} from './inspect.mjs'
import {checkSky,checkLiveSky} from './sky-check.mjs'
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {join} from 'node:path'
const docs='.work/checks';mkdirSync(docs+'/compare',{recursive:true})
const stats={};const runTour=process.argv.includes('tour')
const {browser,page,errors,requests}=await launch(1280,720)
const settle=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))
const key=async k=>{await page.keyboard.press(k);await settle()}
const tap=async selector=>{await page.locator(selector).click({timeout:3000});await settle()}
const state=()=>page.evaluate(()=>demo.state)
const shot=async path=>page.screenshot({path,quality:93})
try{
 stats.geometry=await page.evaluate(()=>demo.render.info)
 const initial=await state()
 assert.equal(initial.hour,14)
 assert(initial.hidden&&initial.running&&initial.period===120)
 assert(await page.locator('#ui').isHidden())
 assert.equal(await page.locator('time').textContent(),'14:00')
 await shot(docs+'/start.jpg')
 await page.mouse.move(340,200)
 assert((await state()).hidden,'mouse movement should not reveal controls')
 await page.keyboard.down('w');await page.waitForTimeout(340);await page.keyboard.up('w')
 const entered=await state()
 assert(!entered.hidden&&entered.walked&&Math.hypot(entered.x-initial.x,entered.y-initial.y)>.08)
 await key('r');await page.waitForTimeout(150)
 await shot(docs+'/hud.jpg')
 await tap('#hide');await key('2');assert((await state()).hidden,'manual H keeps framing clean')
 await page.mouse.click(567,297);assert(!(await state()).hidden)
 await key('r')
 stats.arrival={start:14,periodSeconds:120,clean:true,firstKeyMoves:true,manualHide:true}
 stats.clouds=await checkSky(page)
 assert.equal((await state()).index,0)
 const plan=await page.evaluate(()=>{
  const rows=[]
  const x=481,h=466,n=x*h;let counts=0,safe=0
  const ok=new Uint8Array(n);const q=[]
  for(let j=0;j<h;j++)for(let i=0;i<x;i++)if(demo.free(i*.05-12,j*.05-8.5)){counts++;ok[j*x+i]=1}
  const toId=(px,py)=>Math.round((py+8.5)*20)*x+Math.round((px+12)*20)
  const start=toId(demo.state.x,demo.state.y)
  if(!ok[start])throw Error('start inside obstacle')
  q.push(start);ok[start]=2
  for(let i=0;i<q.length;i++){
   const a=q[i]
   for(let b of [a-1,a+1,a-x,a+x])if(ok[b]===1){ok[b]=2;q.push(b)}
  }
  for(let i=0;i<=5040;i++){
   const {pose:[px,py]}=demo.travel(i/240)
   if(ok[toId(px,py)]!==2)throw Error('tour point unreachable '+i)
   safe++
  }
  const bookmarks=document.querySelectorAll('#chooser button').length
  if(bookmarks!==16)throw Error('expected 16 preset views')
  for(let i=0;i<bookmarks;i++){
   demo.jump(i)
   if(ok[toId(demo.state.x,demo.state.y)]!==2)throw Error('bookmark blocked '+i)
  }
  demo.jump(0)
  const waypoints=[[0,-4.3],[5,-4.7],[5,5.2],[0,5.5],[-5,4.7],[-5.1,-4.9],[-4.96,-1.97],[.1,11.3],[10,3.1],[-7.94,12.77]]
  for(const pt of [[8.03,-3.43],[-7.94,.62],[6.8,8.44],[-3.95,14.35],[-6.722,-.379]])if(demo.free(...pt))throw Error('missing tree, seat or bicycle collision '+pt)
  if(counts!==q.length)throw Error('disconnected walkable area')
  for(const pt of waypoints)if(ok[toId(...pt)]!==2)throw Error('route blocked '+pt)
  const results=[]
  for(let i=0;i<4;i++){
   const a=i*Math.PI/2,c=Math.cos(a),s=Math.sin(a)
   demo.ctl.p.x=5.2*c;demo.ctl.p.y=5.2*s
   demo.ctl.move(-6*c,-6*s)
   const {x:px,y:py}=demo.state
   results.push(+Math.hypot(px,py).toFixed(2))
   if(Math.hypot(px,py)<3.1)throw Error('crossed monument')
  }
  demo.jump(0)
  return {bookmarks,reachableGridPoints:q.length,totalClearPoints:counts,connectedAreaM2:+(q.length*.0025).toFixed(2),routePoints:waypoints.length,framesChecked:safe,fenceStopDistancesM:results}
 })
 stats.walk=plan;console.log('Collision checks',plan)
 stats.plantViews=[]
 for(const [index,name] of [[9,'bed'],[10,'cafe']]){
  await key('p');const old=await state();assert.equal(old.index,index)
  const b64=await page.evaluate(()=>{
   demo.paint()
   return document.getElementById('view').toDataURL('image/jpeg',.962).split(',')[1]
  })
  writeFileSync(docs+'/'+name+'-after.jpg',Buffer.from(b64,'base64'))
  await page.keyboard.down('s');await page.waitForTimeout(260);await page.keyboard.up('s');await settle()
  const moved=await state()
  assert(moved.walked&&Math.hypot(moved.x-old.x,moved.y-old.y)>.08)
  stats.plantViews.push({index:index+1,name,walk:true})
 }
 await tap('#location');await tap('#chooser button:nth-child(10)');assert.equal((await state()).index,9)
 await key('r')
 let before=await state()
 await page.keyboard.down('w');await page.waitForTimeout(450);await page.keyboard.up('w');await settle()
 let s=await state();assert(s.walked&&Math.hypot(s.x-before.x,s.y-before.y)>.18)
 await page.keyboard.down('c');await page.waitForTimeout(330);assert((await state()).h<1.2);await page.keyboard.up('c')
 await key('r')
 await page.mouse.move(565,258);await page.mouse.down();await page.mouse.move(843,428,{steps:6});await page.mouse.up()
 s=await state();assert(Math.abs(s.pitch-before.pitch)>.085&&Math.abs(s.yaw-before.yaw)>.08)
 const layout=await page.evaluate(()=>{
  const bounds=selector=>document.querySelector(selector).getBoundingClientRect()
  return [bounds('.name').left<innerWidth/4,bounds('#sunclock').left>innerWidth/2,
    bounds('.dock').bottom>innerHeight*.85,bounds('#tour').left>bounds('#location').right]
 })
 assert.deepEqual(layout,[true,true,true,true],'original badge, right clock and bottom dock')
 await page.mouse.wheel(0,-180);await settle();assert((await state()).zoom<1)
 await key('r')
 await tap('#location');await tap('#chooser button:nth-child(3)');assert.equal((await state()).index,2)
 await tap('#next');assert.equal((await state()).index,3);await tap('#prev')
 await key('h');assert((await state()).hidden);await key('h')
 assert.equal(await page.locator('dialog,#how').count(),0)
 await tap('#location')
 await page.locator('.credits').scrollIntoViewIfNeeded()
 assert(await page.locator('.credits a[href*=openstreetmap]').isVisible())
 await key('Escape');assert(await page.locator('#chooser').isHidden())
 await key('2');await tap('#compare');assert.equal((await state()).mode,1)
 await page.mouse.move(644,360);await page.mouse.down();await page.mouse.move(211,361,{steps:5});await page.mouse.up()
 assert(Math.abs((await state()).split-16.5)<.3)
 await key('ArrowRight');assert((await state()).split>17)
 stats.comparisons=[]
 for(let i=1;i<=6;i++){
  await tap('#modes button:nth-child('+i+')');await tap('#best')
  const s=await state();assert.equal(s.mode,i)
  if(i===1)await shot(docs+'/compare.jpg')
  const version=await page.evaluate(i=>{
   const c=document.createElement('canvas');c.width=960;c.height=540
   const ctx=c.getContext('2d',{alpha:false,willReadFrequently:true})
   function frame(k){
    if(k===null)demo.paint()
    else demo.render.draw(k)
    ctx.drawImage(document.getElementById('view'),0,0,c.width,c.height)
    return [ctx.getImageData(0,0,c.width,c.height).data,c.toDataURL('image/jpeg',.919).split(',')[1]]
   }
   const [a,L]=frame(i),[b,R]=frame(0),[pair]=frame(null)
   const edge=Math.round(c.width*demo.state.split/100)
   let d=0,lit=0,above=0
   for(let j=0;j<a.length;j+=4){
    let delta=(Math.abs(a[j]-b[j])+Math.abs(a[j+1]-b[j+1])+Math.abs(a[j+2]-b[j+2]))/3
    const x=(j/4)%c.width,expected=x<edge?a:b
    if(Math.abs(x-edge)>1&&[0,1,2].some(k=>Math.abs(pair[j+k]-expected[j+k])>2))
     throw Error('Split differs from reference at '+x+', mode '+i)
    d+=delta;if(delta>10)above++;lit+=b[j+1]
   }
   return [L,R,+(d*4/a.length).toFixed(3),+(above*400/a.length).toFixed(3),+(lit*4/a.length).toFixed(3)]
  },i)
  const [a,b,meanDelta,percent10,brightness]=version
  assert(meanDelta>.42&&percent10>.5&&brightness>44&&brightness<220)
  writeFileSync(docs+'/compare/'+i+'-off.jpg',Buffer.from(a,'base64'))
  writeFileSync(docs+'/compare/'+i+'-on.jpg',Buffer.from(b,'base64'))
  stats.comparisons.push({mode:i,camera:s.index+1,meanDelta,percent10});console.log('Effect',i,s.index+1,meanDelta,percent10)
 }
 await key('Escape');assert.equal((await state()).mode,0)
 await key('9');assert((await state()).h>10)
 await page.keyboard.down('s');await page.waitForTimeout(190);await page.keyboard.up('s');assert((await state()).h<2)
 await key('r');await key('Space');assert((await state()).playing)
 if(runTour){
  let stamps=[]
  for(let i=0;i<7;i++){
   await page.waitForFunction(i=>demo.state.index===[0,1,3,2,4,5,6][i],i,{timeout:4700})
   stamps.push((await state()).index+1)
  }
  await page.waitForFunction(()=>!demo.state.playing,null,{timeout:4200})
  stats.completeTour=stamps
 }else{
  await page.waitForTimeout(410);assert((await state()).x>6.09)
  await key('Space');assert(!(await state()).playing)
 }
 assert.equal(await page.evaluate(()=>demo.render.gl.getContext().getError()),0)
 assert.deepEqual(errors,[]);assert.deepEqual(requests,[])
}finally{await browser.close()}
const mobile=await launch(390,844,true)
try{
 const q=mobile.page
 stats.touchClouds=await checkSky(q)
 const pad=q.locator('#pad');assert(await pad.isHidden())
 await q.touchscreen.tap(195,310)
 await q.waitForTimeout(420);assert(await pad.isVisible())
 assert.equal(await q.locator('dialog,#how').count(),0)
 await q.locator('#hideTouch').tap();assert(await pad.isHidden())
 await q.touchscreen.tap(205,310);await q.waitForTimeout(420)
 assert(await pad.isVisible())
 const prev=await q.evaluate(()=>demo.state)
 const cdp=await q.context().newCDPSession(q)
 const send=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))})
 const r=await pad.boundingBox(),x=Math.round(r.x+r.width*.5),y=Math.round(r.y+r.height*.5)
 await send('touchStart',[[x,y]]);await send('touchMove',[[x,y-35]]);await q.waitForTimeout(520);await send('touchEnd',[])
 let v=await q.evaluate(()=>demo.state)
 assert(v.walked&&Math.abs(v.y-prev.y)>.13)
 await send('touchStart',[[210,310]]);await send('touchMove',[[120,390]]);await send('touchEnd',[])
 v=await q.evaluate(()=>demo.state);assert(Math.abs(v.yaw-prev.yaw)>.04)
 await send('touchStart',[[130,310],[210,320]]);await send('touchMove',[[76,313],[305,320]]);await send('touchEnd',[])
 assert((await q.evaluate(()=>demo.state)).zoom<.8)
 await q.locator('#compare').tap();await q.locator('#modes button:nth-child(3)').tap()
 await send('touchStart',[[195,410]]);await send('touchMove',[[291,412]]);await send('touchEnd',[])
 assert((await q.evaluate(()=>demo.state)).split>70)
 await q.locator('#compare').tap();await q.keyboard.press('r');await q.waitForTimeout(300)
 await q.screenshot({path:docs+'/mobile.jpg',quality:93})
 await q.locator('#location').tap()
 await q.locator('#chooser button:nth-child(10)').tap({timeout:3500})
 assert.equal((await q.evaluate(()=>demo.state)).index,9)
 await q.locator('#next').tap();assert.equal((await q.evaluate(()=>demo.state)).index,10)
 await q.locator('#location').tap();await q.locator('#chooser button:nth-child(11)').tap({timeout:3500})
 assert.equal((await q.evaluate(()=>demo.state)).index,10)
 stats.touch=true;assert.deepEqual(mobile.errors,[]);assert.deepEqual(mobile.requests,[])
 const plain=await mobile.browser.newPage({viewport:{width:1366,height:768},offline:true})
 const faults=[];plain.on('pageerror',e=>faults.push(e.message));plain.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url())})
 await plain.goto(q.url().split('?')[0]);await plain.waitForFunction(()=>document.body.dataset.ready,null,{timeout:35000})
 assert.equal(await plain.evaluate(()=>typeof window.demo),'undefined')
 assert(await plain.locator('#ui').isHidden())
 await plain.mouse.click(600,330)
 assert(await plain.locator('#ui').isVisible())
 stats.liveSky=await checkLiveSky(plain)
 for(const name of ['벤치 옆 화단','카페 앞 화분']){
  await plain.keyboard.press('p');assert.equal(await plain.locator('#locationName').textContent(),name)
 }
 await plain.keyboard.press('b');await plain.locator('#inspect').waitFor({state:'visible',timeout:3200})
 await plain.keyboard.press('Escape');await plain.locator('#inspect').waitFor({state:'hidden',timeout:3200})
 assert.deepEqual(faults,[]);stats.offline=true
}finally{await mobile.browser.close()}
writeFileSync('docs/checks.json',JSON.stringify(stats,null,2)+'\n')
console.log('Walk, collision, camera, slider, six visual passes, keyboard, mobile and WebGL verified.')

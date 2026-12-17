// Use real shaded frames and independently advance wind, the solar clock and clouds.
import {strict as assert} from 'node:assert'
import {writeFileSync,mkdirSync} from 'node:fs'
import {launch} from './inspect.mjs'
mkdirSync('.work/checks',{recursive:true})
const {browser,page,errors,requests}=await launch(1280,720,false,true)
try{
 const shot=async name=>page.screenshot({path:'.work/checks/'+name+'.jpg',quality:95})
 const key=k=>page.keyboard.press(k)
 const state=()=>page.evaluate(()=>demo.state)
 const click=s=>page.locator(s).click({timeout:5500})
 const step=async(ms=265)=>page.waitForTimeout(ms)
 const start=await state();await step(480);const after=await state()
 assert(start.hour>=14&&start.hour<15&&start.period===120&&start.running)
 assert(start.hidden&&after.hidden&&after.hour>start.hour&&after.windTime>start.windTime&&after.skyTime>start.skyTime)
 assert(Math.abs((after.hour-start.hour)-(after.skyTime-start.skyTime)*24/120)<.001)
 await key('0');assert.equal((await state()).index,11)
 assert(!(await state()).hidden&&(await state()).hour>=after.hour)
 await key('y');await key('k');await key('v');await step()
 const fixed=await state();await step()
 assert.deepEqual(await state(),fixed)
 await click('#sunclock')
 await click('[data-hour="23.25"]');await step()
 const setting=await state()
 assert(setting.running&&setting.hour>23.25&&setting.hour<23.55)
 await click('#timeRun');const paused=await state()
 await step();assert(!paused.running&&(await state()).hour===paused.hour)
 await shot('clock')
 await click('#skyView');assert(!(await page.locator('#weather').isVisible()))
 await key('h');await step()
 const metrics=await page.evaluate(()=>{
  const view=document.getElementById('view'),w=view.width,h=view.height
  const c=document.createElement('canvas');c.width=w;c.height=h
  const ctx=c.getContext('2d',{alpha:false,willReadFrequently:true})
  function sample(index,hour,t=0,cloud=6){
   demo.jump(index);demo.setWeather(hour,t,cloud);demo.paint()
   ctx.drawImage(view,0,0)
   return ctx.getImageData(0,0,w,h).data
  }
  function region(a,b,x0=0,y0=0,x1=1,y1=1){
   let n=0,sum=0,changed=0
   for(let y=Math.floor(y0*h);y<Math.floor(y1*h);y++)for(let x=Math.floor(x0*w);x<Math.floor(x1*w);x++){
    const k=(y*w+x)*4,d=(Math.abs(a[k]-b[k])+Math.abs(a[k+1]-b[k+1])+Math.abs(a[k+2]-b[k+2]))/3
    n++;sum+=d;changed+=+(d>9)
   }
   return {mean:+(sum/n).toFixed(4),percent:+(100*changed/n).toFixed(3)}
  }
  const frontA=sample(0,9,.13),frontB=sample(0,9,1.76)
  const bedA=sample(9,10.1,.1),bedB=sample(9,10.1,1.8)
  const cafeA=sample(10,19.5,.08),cafeB=sample(10,19.5,1.81)
  const result={
   leaves:region(frontA,frontB,.568,.016,1,.343),
   ginkgoShadow:region(frontA,frontB,.67,.842,.97,.972),
   planted:region(bedA,bedB,.159,.095,.624,.775),
   wall:region(cafeA,cafeB,.52,.043,.69,.15),
   shrubs:region(cafeA,cafeB,.28,.15,.8,.59),
   windWrap:region(sample(0,10,0),sample(0,10,24)),
   shadowMovement:region(sample(8,9.23),sample(8,14.77),.17,.37,.84,.83),
   sunrise:region(sample(11,5.15),sample(11,8.3)),
   sunset:region(sample(11,16.5),sample(11,19.6)),
   repeating:region(sample(0,0,0),sample(0,24,0)),
   night:region(sample(0,23.45),sample(0,11.45)),
   fixtures:demo.render.info.fixtures,graphicsError:demo.render.gl.getContext().getError()
  }
  // The four new apertures must illuminate the face they point at, only at night.
  // Toggle just the incident radiance, keeping the camera and the rest of the plaza fixed.
  const lamps=demo.render.scene.children.find(o=>o.material?.uniforms?.lampRGB).material.uniforms.lampRGB.value
  const heads=lamps.slice(20,24),original=heads.map(rgb=>rgb.clone())
  function isolatingFront(y,hour){
   demo.ctl.pose([0,y,1.65,0,0,2.87,42],1)
   demo.setWeather(hour,1.6,6)
   const snapshot=()=>{
    demo.paint();ctx.drawImage(view,0,0)
    return ctx.getImageData(0,0,w,h).data
   }
   const bright=snapshot()
   heads.forEach(c=>c.set(0,0,0,c.w))
   const dark=snapshot()
   heads.forEach((c,i)=>c.copy(original[i]))
   return region(bright,dark,.39,.18,.61,.73)
  }
  result.frontAtNight=isolatingFront(-5.5,23+50/60)
  result.backAtNight=isolatingFront(5.5,23+50/60)
  result.frontAtNoon=isolatingFront(-5.5,12)
  return result
 })
 console.log('Measured pixel differences',metrics)
 assert(metrics.leaves.percent>2&&metrics.planted.percent>1&&metrics.shrubs.percent>.5)
 assert(metrics.ginkgoShadow.percent>1&&metrics.wall.percent<.01)
 assert(metrics.frontAtNight.mean>10&&metrics.backAtNight.mean<metrics.frontAtNight.mean*.12)
 assert(metrics.frontAtNoon.mean<.01)
 assert(metrics.windWrap.mean<.035&&metrics.repeating.mean<.01)
 assert(metrics.shadowMovement.mean>8&&metrics.sunrise.mean>25&&metrics.sunset.mean>25)
 assert(metrics.night.mean>38&&metrics.fixtures===24&&metrics.graphicsError===0)
 for(const [view,hour,name] of [[11,12,'noon'],[0,17.85,'sunset'],[11,23.25,'moonlight'],[0,21.75,'night']]){
  await page.evaluate(([v,h])=>{demo.jump(v);demo.setWeather(h,1.23,6);demo.paint()},[view,hour])
  await step(110);await shot(name)
 }
 // Inspect the east rail and then look into the pit from the opposite side.
 await page.setViewportSize({width:1884,height:761})
 for(const [pose,name] of [[[5.69,.63,1.565,0,0,1.52,57],'floodlights'],[[.15,4.45,1.66,.03,1.64,-.13,57],'front-lamps']]){
  await page.evaluate(p=>{
   demo.ctl.pose(p,1);demo.setWeather(23+50/60,5.666,12);demo.paint()
  },pose)
  await step(110);await shot(name)
 }
 await page.setViewportSize({width:1280,height:720})
 await key('h');await click('#sunclock')
 await page.locator('#daySlider').fill('366');await step()
 const slider=await state()
 assert(slider.running&&slider.hour>6.1&&slider.hour<6.4)
 for(const speed of [30,600,120]){
  await click('[data-cycle="'+speed+'"]')
  const a=await state();await step();const b=await state()
  assert.equal(a.period,speed);assert(b.running&&b.hour>a.hour)
 }
 await key('v');await key('k');await key('b')
 assert(await page.locator('#sunclock').isVisible())
 const comparing=await state();await step();const match=await state()
 assert(match.hour>comparing.hour&&match.windTime>comparing.windTime&&match.skyTime>comparing.skyTime)
 await key('y');const stillClock=await state();await step()
 assert.equal((await state()).hour,stillClock.hour)
 await key('y');await step();assert((await state()).hour>stillClock.hour)
 await key('Escape');await step();assert((await state()).hour>match.hour)
 await key('t');assert((await state()).hour>=9)
 assert.deepEqual(errors,[]);assert.deepEqual(requests,[])
 writeFileSync('docs/weather.json',JSON.stringify({metrics,clock:true,controls:true,liveComparison:true,seekAndPlay:true},null,2)+'\n')
}finally{await browser.close()}

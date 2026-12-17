// Compare uncompressed pixels from the very same viewpoint. No image fixtures.
import {strict as assert} from 'node:assert'
export async function checkSky(page){
 const test=await page.evaluate(()=>{
  const view=document.getElementById('view'),cam=demo.ctl.p,portrait=view.height>view.width
  const out=document.createElement('canvas'),w=out.width=view.width,h=out.height=view.height
  const ctx=out.getContext('2d',{willReadFrequently:true,alpha:false})
  function read(t,full=false){
   demo.sky(t)
   if(full)demo.paint()
   ctx.drawImage(view,0,0)
   return ctx.getImageData(0,0,w,h).data
  }
  function delta(a,b,x0=0,y0=0,x1=1,y1=1){
   let sum=0,n=0
   for(let y=Math.floor(y0*h);y<Math.floor(y1*h);y++)for(let x=Math.floor(x0*w);x<Math.floor(x1*w);x++){
    let start=4*(y*w+x)
    for(let j=start;j<start+3;j++){sum+=Math.abs(a[j]-b[j]);n++}
   }
   return +(sum/n).toFixed(5)
  }
  // This solar-disc reference is tied to the measured 09:00 sun, not the
  // time a visitor first sees. Restore the viewer's lighting afterwards.
  const initial=demo.state
  demo.setWeather(9,initial.windTime,0)
  demo.paint()
  const a=read(0),b=read(15)
  const metrics={
   sky:delta(a,b,.02,.01,.97,.25),paving:delta(a,b,.05,.89,.95,.98),
   sameAfterRedraw:delta(b,read(15,true)),loop:delta(a,read(96)),
   boundaryStep:delta(read(96-1/60),read(96+1/60)),reflect:demo.render.info.reflect
  }
  if(!portrait){
   metrics.pole=delta(a,b,.493,.13,.498,.51)
   metrics.windows=delta(a,b,.72,.60,.78,.634)
   // Check a fixed patch surrounding the actual sun, above the roofs.
   demo.jump(8);cam.pitch=32.5*Math.PI/180;cam.yaw=121*Math.PI/180
   demo.paint()
   const sun=read(0)
   // Moving clouds may cross the halo. Verify that the solar core itself
   // stays centred and saturated when the time of day is held at 09:00.
   metrics.solarDisc=Math.min(...[sun,...[21,48,75].map(t=>read(t))].map(data=>{
    const i=((h>>1)*w+(w>>1))*4
    return Math.min(...data.subarray(i,i+3))
   }))
  }
  demo.jump(portrait?7:0);demo.setWeather(initial.hour,initial.windTime,initial.skyTime);demo.paint()
  return metrics
 })
 console.log('Sky',test)
 assert(test.sky>3&&test.paving<1&&test.sameAfterRedraw<.02)
 assert(test.loop===0&&test.boundaryStep<.8)
 // Allow the narrow polished seams on the iron pole to reflect a little sky.
 if('solarDisc' in test)assert(test.solarDisc>231&&test.pole<.25)
 if(test.reflect&&'windows' in test)assert(test.windows>.025)
 return test
}

export async function checkLiveSky(plain){
 // Inspect only the exposed controls and the pixels of a normal file:// launch.
 await plain.keyboard.press('y')
 await plain.keyboard.press('v')
 await plain.keyboard.press('h')
 await plain.locator('#ui').waitFor({state:'hidden'})
 const sky=()=>plain.screenshot({clip:{x:245,y:12,width:395,height:140}})
 const a=await sky()
 await plain.waitForTimeout(400)
 assert(!(await sky()).equals(a),'sky still while standing')
 await plain.keyboard.press('k');await plain.waitForTimeout(120)
 const paused=await sky()
 await plain.waitForTimeout(270)
 assert((await sky()).equals(paused),'sky moved while paused')
 await plain.keyboard.press('k');await plain.waitForTimeout(270)
 assert(!(await sky()).equals(paused),'sky did not resume')
 await plain.keyboard.press('h')
 await plain.keyboard.press('y');await plain.keyboard.press('v')
 await plain.keyboard.press('b')
 await plain.locator('#inspect').waitFor({state:'visible'})
 // Let the HUD finish its entrance before comparing the same patch of sky.
 await plain.evaluate(async()=>{
  const animations=document.getAnimations().filter(a=>a.effect.getTiming().iterations!==Infinity)
  await Promise.allSettled(animations.map(a=>a.finished))
  await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))
 })
 const both=async()=>Promise.all([sky(),plain.screenshot({clip:{x:720,y:48,width:270,height:116}})])
 const [left,right]=await both()
 await plain.waitForTimeout(400)
 const [nextLeft,nextRight]=await both()
 assert(!left.equals(nextLeft)&&!right.equals(nextRight),'both halves of the comparison must keep moving')
 await plain.keyboard.press('Escape')
 return {idle:true,pause:true,resume:true,comparisonLive:true}
}

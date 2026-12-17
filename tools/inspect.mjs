import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
export async function launch(w=1280,h=720,touch=false,live=false){
 const browser=await chromium.launch({channel:process.env.STUDY_BROWSER||'chrome',headless:true,args:['--enable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--disable-gpu-watchdog',...(process.platform==='win32'?['--use-angle=d3d11']:[])]})
 const page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:touch})
 const errors=[],requests=[]
 page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())})
 await page.context().setOffline(true)
 page.on('pageerror',e=>{errors.push(e.message);console.log('JS',e.message)})
 page.on('console',m=>{const msg=m.text();if(m.type()==='error'||msg.includes('GL_INVALID'))errors.push(msg);if(m.type()!=='debug'&&errors.length<5)console.log(m.type(),msg.slice(0,1600))})
 try{
  const start=Date.now()
  await page.goto(pathToFileURL(resolve('outputs/Cheoldanggan.html')).href+(live?'?inspect':'?inspect&still'),{timeout:60000})
  await page.waitForFunction(()=>document.body.dataset.ready,null,{timeout:35000})
  console.log('Loaded in',Date.now()-start,'ms',await page.evaluate(()=>demo.render.info))
  return {browser,page,errors,requests}
 }catch(e){console.error(await page.locator('body').innerText().catch(()=>''));await browser.close();throw e}
}
if(process.argv[1]===resolve('tools/inspect.mjs')){
 const {browser,page,errors}=await launch(1280,720)
 try{
 for(let v of [0,1,4,5,3,2,6,8]){
  await page.evaluate(v=>demo.view(v),v)
  await page.screenshot({path:'.work/web'+v+'.png'})
  if(errors.length)break
 }
 }finally{await browser.close()}
 if(errors.length)throw new Error(errors[0].slice(0,280))
}

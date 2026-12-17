// Test the GitHub Pages build locally or at the published URL.
import {chromium} from 'playwright-core'
import {createServer} from 'node:http'
import {readFileSync,createReadStream,mkdirSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const name='cheongju-cheoldanggan'
const hosted=process.argv.includes('public')
const remote='https://onlywant-ai.github.io/'+name+'/'
const manifest=JSON.parse(readFileSync('index.html','utf8').match(/<script id="files" type="application\/json">(.*?)<\/script>/)[1])
const allow=new Map(manifest.map(([,p,n])=>[p.split('?')[0],n]))
const server=createServer((req,res)=>{
 const relative=new URL(req.url,'http://localhost').pathname.slice(name.length+2)||'index.html'
 if(relative!=='index.html'&&!allow.has(relative)){res.writeHead(404);res.end();return}
 res.setHeader('Content-Type',relative==='index.html'?'text/html; charset=utf-8':'application/octet-stream')
 createReadStream(relative).pipe(res)
})
if(!hosted)await new Promise(done=>server.listen(0,'127.0.0.1',done))
const home=hosted?remote:'http://127.0.0.1:'+server.address().port+'/'+name+'/'
const browser=await chromium.launch({channel:process.env.STUDY_BROWSER||'chrome',headless:true,args:['--enable-gpu','--disable-background-timer-throttling','--disable-gpu-watchdog',...(process.platform==='win32'?['--use-angle=d3d11']:[])]})
const folder='.work/'+(hosted?'published':'local')
mkdirSync(folder,{recursive:true})
try{
 for(const [label,query,width,height] of [
  ['start','',1280,720],['moon','?view=12&time=23:15',1280,720],['compare','?view=2&compare=1',1280,720],['touch','',390,844],
  ['pines','?view=13&time=13:45',1440,900],['maples','?view=14&time=09:00',1440,900],
  ['juniper','?view=15&time=09:35',1440,900],['touch-tree','?view=15&time=09:35',390,844],
  ['books','?view=16&time=17:54',1536,864],['touch-books','?view=16&time=17:54',390,844],
  ['day-photo','?view=1&time=14:00',1280,720],['night-photo','?view=1&time=23:15',1280,720],
  ['touch-compare','?view=2&time=09:00&compare=1',390,844],['midnight','?view=1&time=23:59',960,540]
 ]){
  const page=await browser.newPage({viewport:{width,height},hasTouch:label.startsWith('touch')})
  const errors=[],loaded=new Set(),start=Date.now()
  page.on('pageerror',e=>errors.push(e.message))
  page.on('response',r=>{
   const p=new URL(r.url())
   if(p.origin!==new URL(home).origin||(!r.ok()&&r.status()!==304))errors.push([r.status(),p.pathname])
   loaded.add(p.pathname)
  })
  page.on('console',m=>{if(m.type()==='error'||m.text().includes('GL_INVALID'))errors.push(m.text().slice(0,220))})
  // Record the first rendered minute before the live clock ticks on a slow device.
  await page.addInitScript(()=>{
   const watch=new MutationObserver(()=>{
    if(document.body?.dataset.ready!=='1')return
    window.firstMinute=document.querySelector('#sunclock time').textContent
    watch.disconnect()
   })
   watch.observe(document,{subtree:true,attributes:true,attributeFilter:['data-ready']})
  })
  const request=await page.goto(home+query,{timeout:90000,waitUntil:'domcontentloaded'})
  assert.equal(request.status(),200)
  await page.waitForFunction(()=>document.body.dataset.ready==='1'||document.querySelector('#line').hidden,null,{timeout:90000})
  assert.equal(await page.locator('body').getAttribute('data-ready'),'1',await page.locator('#progressTitle').textContent())
  for(const [path] of allow)assert(loaded.has('/'+name+'/'+path),path)
  const location=await page.locator('#locationName').textContent()
  const time=await page.evaluate(()=>window.firstMinute)
  assert.equal(time,new URLSearchParams(query).get('time')||'14:00')
  const assertPlaying=async()=>{
   const minute=await page.locator('#sunclock time').textContent()
   assert(!await page.locator('#sunclock').evaluate(el=>el.classList.contains('paused')))
   await page.waitForFunction(t=>document.querySelector('#sunclock time').textContent!==t,minute,{timeout:5000})
  }
  console.log(label,location,time,'ready',Date.now()-start,'ms','resources',loaded.size)
  if(label.endsWith('books'))assert.deepEqual([location,time],['너희문고 앞','17:54'])
  if(label==='moon'){assert.equal(location,'해와 달');assert.equal(time,'23:15')}
  const tree={pines:['돌담 너머 소나무','13:45'],maples:['단풍나무 벤치','09:00'],juniper:['가게 앞 향나무','09:35'],'touch-tree':['가게 앞 향나무','09:35']}[label]
  if(tree)assert.deepEqual([location,time],tree)
  const ui=page.locator('#ui')
  if(label.endsWith('compare')){
   assert(await page.locator('#inspect').isVisible())
   assert(await page.locator('#sunclock').isVisible())
  }else assert(await ui.isHidden(),'the first frame must show only the plaza')
  await page.mouse.move(120,100)
  await assertPlaying()
  if(label==='midnight')assert((await page.locator('#sunclock time').textContent()).startsWith('00:'))
  if(!label.endsWith('compare'))assert(await ui.isHidden())
  await page.screenshot({path:folder+'/'+label+'.jpg',quality:93})
  if(label==='start'||label==='touch'){
   const click=sel=>label==='touch'?page.locator(sel).tap():page.locator(sel).click()
   await click('#view')
   assert(await ui.isVisible())
   await page.waitForTimeout(420)
   await page.screenshot({path:folder+'/'+label+'-playing.jpg',quality:93})
   await click('#location')
   const presets=page.locator('#chooser button')
   assert.equal(await presets.count(),16)
   await presets.last().scrollIntoViewIfNeeded()
   await click('#chooser button:last-child')
   assert.equal(await page.locator('#locationName').textContent(),'너희문고 앞')
   await click('#sunclock');await click('[data-hour="23.25"]')
   await click('#skyView')
   assert((await page.locator('#sunclock time').textContent()).startsWith('23:'))
   await assertPlaying()
   assert.equal(await page.locator('#locationName').textContent(),'해와 달')
   await click('#compare');assert(await page.locator('#inspect').isVisible())
   await assertPlaying()
   await click('#modes button:nth-child(5)');await click('#best')
   await assertPlaying()
   await click('#sunclock');await click('[data-hour="9"]')
   await assertPlaying()
   await click('#sunclock');await click('#compare')
   await assertPlaying()
   await page.keyboard.press('p');assert.equal(await page.locator('#locationName').textContent(),'벤치 옆 화단')
  }
  if(label==='moon'){
   await page.keyboard.down('w')
   await page.waitForFunction(()=>document.getElementById('locationName').textContent==='자유 산책',null,{timeout:4500})
   await page.keyboard.up('w')
   assert(await ui.isVisible())
   await assertPlaying()
  }
  assert.deepEqual(errors,[])
  await page.close()
 }
}finally{await browser.close();if(!hosted)server.close()}

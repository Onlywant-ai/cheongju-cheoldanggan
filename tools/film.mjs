// Deterministic film from the live renderer, including the drifting ginkgo leaves.
// No interface, capture software, recording of the desktop or microphone.
import {launch} from './inspect.mjs'
import {mkdirSync,writeFileSync,readFileSync,appendFileSync,statSync} from 'node:fs'
import {execFileSync as run} from 'node:child_process'
import {strict as assert} from 'node:assert'
import {createHash} from 'node:crypto'
const fps=60,w=1440,h=2560,width=1080,height=1920
const dir='.work/film-day';mkdirSync(dir,{recursive:true})
const raw=dir+'/tour.h264',movie='outputs/Cheoldanggan-Day.mp4'
const tag=createHash('sha256').update(readFileSync('outputs/Cheoldanggan.html')).update(readFileSync('tools/film.mjs')).digest('hex')
const preview=process.argv.includes('preview'),count=preview?60:1440
if(!process.argv.includes('encode')){
 const {browser,page,errors}=await launch(w,h)
 try{
  const conf=await page.evaluate(async({w,h,fps})=>{
   demo.showUI(false);demo.jump(0)
   demo.ctl.pose([3.1,12.48,1.06,0,-.05,6.81,71],1)
   demo.ctl.p.zoom=.887
   // A full day, one 24 s foliage period, one 96 s cloud period.
   const moving=t=>demo.setWeather((14+t)%24,t,4*t)
   const config={codec:'avc1.640033',width:w,height:h,bitrate:72000000,framerate:fps,latencyMode:'realtime',avc:{format:'annexb'}}
   const check=await VideoEncoder.isConfigSupported(config)
   if(!check.supported)throw Error('This browser cannot encode Level 5.1 AVC.')
   const view=document.getElementById('view'),mid=document.createElement('canvas')
   mid.width=w;mid.height=h
   if(view.width!==w||view.height!==h)throw Error('incorrect capture resolution')
   const ctx=mid.getContext('2d',{alpha:false})
   const off=[[-.23,.141],[.23,-.141]]
   window.shoot=async(a,b)=>{
    let fail,count=0
    const chunks=[]
    const enc=new VideoEncoder({
     output(piece){const d=new Uint8Array(piece.byteLength);piece.copyTo(d);chunks.push(d);count++},
     error(err){fail=err}
    })
    enc.configure(config)
    for(let i=a;i<b;i++){
     for(let j=0;j<off.length;j++){
      const [du,dv]=off[j]
      demo.render.cam.setViewOffset(w,h,du,dv,w,h)
      moving((i+.15+.53*(j+.5)/off.length)/fps)
      demo.paint()
      ctx.globalAlpha=1/(j+1);ctx.drawImage(view,0,0)
     }
     if(demo.render.gl.getContext().isContextLost())throw Error('lost graphics context')
     const f=new VideoFrame(mid,{timestamp:Math.round(i*1e6/fps),duration:Math.round(1e6/fps)})
     enc.encode(f,{keyFrame:i===a});f.close()
     if(enc.encodeQueueSize>5)await new Promise(r=>{enc.ondequeue=()=>{enc.ondequeue=null;r()};setTimeout(r,250)})
     if(fail)throw fail
    }
    await enc.flush();enc.close()
    if(count!==b-a)throw Error('missing frames '+count+' vs '+(b-a))
    const stream=new Blob(chunks,{type:'video/h264'})
    return await new Promise((resolve,reject)=>{
     const fr=new FileReader();fr.onload=()=>resolve(fr.result.split(',')[1]);fr.onerror=reject;fr.readAsDataURL(stream)
    })
   }
   return check.config
  },{w,h,fps})
  console.log('capture',conf.codec,'@',conf.bitrate,conf.width,conf.height)
  writeFileSync(raw,'')
  for(let i=0;i<count;i+=60){
   const data=await page.evaluate(([a,b])=>window.shoot(a,b),[i,i+60]);assert(data.length>100)
   if(errors.length)throw Error(errors.join('\n'))
   appendFileSync(raw,Buffer.from(data,'base64'))
   console.log('Captured',i+60,'/',count)
  }
  writeFileSync(dir+'/id',tag)
 }finally{await browser.close()}
}
assert.equal(readFileSync(dir+'/id','utf8'),tag)
const target=preview?dir+'/mini.mp4':movie
const ff=(cmd,args)=>run(cmd,args,{stdio:'inherit'})
ff('ffmpeg',['-v','error','-xerror','-y','-fflags','+genpts','-framerate','60','-f','h264','-i',raw,'-an','-vf','scale='+width+':'+height+':flags=lanczos:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1','-threads','6','-c:v','libx264','-preset','medium','-crf','15','-maxrate','16M','-bufsize','20M','-profile:v','high','-force_key_frames','0,3,6,9,12,15,18','-g','180','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart+use_metadata_tags','-metadata','title=광장의 하루 · 청주 용두사지 철당간 앞에서','-metadata','comment=© OpenStreetMap contributors https://www.openstreetmap.org/copyright · 국토교통부 GIS건물통합정보 / 브이월드 · https://github.com/onlywant-ai/cheongju-cheoldanggan/blob/main/docs/SOURCES.md',target])
const {streams}=JSON.parse(run('ffprobe',['-v','error','-of','json','-show_streams',target],{encoding:'utf8'}))
const v=streams[0]
console.log(v.width,v.height,v.nb_frames,v.avg_frame_rate,v.duration,statSync(target).size)
assert.equal(v.width,width);assert.equal(v.height,height);assert.equal(+v.nb_frames,count);assert.equal(v.avg_frame_rate,'60/1')
assert.equal(+v.duration,count/fps);assert.equal(streams.length,1)
const n=144*81,decoded=run('ffmpeg',['-v','error','-xerror','-i',target,'-vf','scale=81:144'+',format=gray','-f','rawvideo','pipe:1'],{maxBuffer:count*n+5000})
assert.equal(decoded.length,count*n)
let diffs=[],minMean=255,maxMean=0
for(let i=0;i<count;i++){
 let d=0,y=0
 for(let k=i*n;k<(i+1)*n;k++){
  if(i>0)d+=Math.abs(decoded[k]-decoded[k-n]);y+=decoded[k]
 }
 diffs.push(d/n);minMean=Math.min(minMean,y/n);maxMean=Math.max(maxMean,y/n)
}
const changes=diffs.map((x,i)=>[i,+x.toFixed(2)]).filter(([i])=>i>0).sort((a,b)=>b[1]-a[1]).slice(0,6)
console.log('Largest changes',changes,'Range',minMean,maxMean)
if(!preview){
 assert(minMean>24&&maxMean<235)
 const stats={fps,count,width,height,changes,minMean,maxMean}
 let seam=0
 for(let p=0;p<n;p++)seam+=Math.abs(decoded[p]-decoded[(count-1)*n+p])
 stats.loopChange=seam/n
 assert(maxMean-minMean>60&&stats.loopChange<3&&changes[0][1]<7)
 writeFileSync('docs/day.json',JSON.stringify({...stats,startHour:14},null,2)+'\n')
 mkdirSync('media',{recursive:true})
 writeFileSync('media/day.mp4',readFileSync(target))
}

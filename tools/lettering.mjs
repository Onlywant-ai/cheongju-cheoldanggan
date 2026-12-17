// Original typesetting on the plaque and an interpretive fragment on drum 3.
// The selected inscription follows https://db.history.go.kr/goryeo/gskoCompareViewer.do?levelId=gsko_003_0280
import { chromium } from 'playwright-core'
import { writeFileSync } from 'node:fs'
const browser=await chromium.launch({channel:process.env.STUDY_BROWSER||'chrome',headless:true})
try{
 const page=await browser.newPage()
 const textures=await page.evaluate(async()=>{
 const out={}
 function sheet(name,w,h,draw){
  let cv=document.createElement('canvas');cv.width=w;cv.height=h
  const p=cv.getContext('2d');p.fillStyle='#142c2d';p.fillRect(0,0,w,h)
  const rect=(x,y,w,h,c)=>{p.fillStyle=c;p.fillRect(x,y,w,h)}
  const label=(s,x,y,size,color,font='Noto Sans KR',weight=500,anchor='left')=>{
   p.textAlign=anchor;p.font=weight+' '+size+'px "'+font+'","Malgun Gothic",sans-serif';p.fillStyle=color
   p.fillText(s,x,y)
  }
  const line=(points,c,l=2)=>{p.strokeStyle=c;p.lineWidth=l;p.beginPath();for(const [x,y] of points)p.lineTo(x,y);p.stroke()}
  const circle=(x,y,r,c)=>{p.fillStyle=c;p.beginPath();p.arc(x,y,r,0,6.284);p.fill()}
  draw(label,rect,line,circle,p)
  out[name]=cv.toDataURL().split(',')[1]
 }
 const gold='#e9bf7a',cream='#f5f0dc',mint='#aac0b2',dark='#142c2d'
 sheet('guide',2400,1420,(t,r,l,c,p)=>{
  for(let k=0;k<2;k++){p.strokeStyle=k?'#746e4f':gold;p.lineWidth=k?1.8:5;p.strokeRect(29+k*13,29+k*13,2342-k*26,1362-k*26)}
  t('국보    國寶',108,148,49,gold,'Noto Serif KR',650)
  t('청주  ·  성안길',2250,148,39,cream,'Noto Sans KR',550,'right')
  l([[108,199],[2291,199]],'#698275')
  t('청주 용두사지 철당간',98,387,136,cream,'Noto Serif KR',700)
  t('淸州  龍頭寺址  鐵幢竿',112,490,57,gold,'Batang',500)
  t('Iron Flagpole at Yongdusa Temple Site, Cheongju',111,576,56,mint,'Georgia',400)
  l([[112,640],[1651,640]],'#737e63')
  const rows=['당간은 절의 깃발을 높이 걸던 기둥입니다.','이곳에 있던 용두사는 사라졌지만, 두 돌기둥 사이에는','철통 스무 개를 맞물려 세운 당간이 남아 있습니다.','','아래에서 세 번째 철통에 새긴 글에서 고려 광종 13년','(962)에 세운 내력을 읽을 수 있습니다.']
  rows.forEach((s,i)=>t(s,112,748+74*i,49,cream,'Noto Sans KR',400))
  l([[112,1191],[1651,1191]],'#737e63')
  t('고려  962년',117,1290,55,gold,'Noto Serif KR',650)
  t('Goryeo dynasty, 962',504,1290,49,mint,'Georgia',400)
  t('청주',1651,1290,44,cream,'Noto Serif KR',600,'right')
  p.save();p.translate(1995,1218)
  const w=206
  for(let k=0;k<20;k++){let y=-k*47-47,sz=19-k*.17;r(-sz,y,2*sz,44,k===2?gold:'#b5bba4');r(-sz-2,y,sz*2+4,5,k===2?gold:'#e7dfc8')}
  for(let i of [-1,1]){const x=i*49;r(x-20,-292,40,292,'#ecdfbb');r(x-14,-275,3,275,'#968468');c(x,-292,20,'#ecdfbb')}
  r(-85,-287,170,9,'#b4905a');r(-112,0,224,9,cream);r(-150,12,300,11,cream)
  l([[-w+39,0],[-w,0],[-w,-940],[-w+39,-940]],gold,2);p.save();p.rotate(-Math.PI/2);t('12.7 m',470,-w-16,39,gold,'Georgia',400,'center');p.restore()
  l([[0,-118],[127,-176],[228,-176]],gold,3);c(0,-118,9,gold);t('명문',185,-197,32,cream,'Noto Sans KR',500,'center')
  p.restore()
  t('철당간  ·  지주',1995,1310,37,mint,'Noto Serif KR',600,'center')
  for(let a of [67,2333])for(let b of [67,1353]){c(a,b,12,'#725d42');c(a-2,b-3,9,'#bd9964');l([[a-7,b+3],[a+7,b-3]],'#78664d',2)}
 })
 sheet('epigraph',4096,2048,(t,r,l,c,p)=>{
  r(0,0,4096,2048,'#000')
  const lines=['龍頭寺鐵幢記','維峻豊三年','太歲壬戌','二月二十九日','鑄成']
  for(const[g,txt]of lines.entries())for(let i=0;i<txt.length;i++){
   const size=g===0?103:85
   t(txt[i],3460-g*126,623+i*144,size,'#fff','Batang',700,'center')
  }
 })
 return out
 })
 for(const [name,image] of Object.entries(textures))writeFileSync('source/'+name+'.png',Buffer.from(image,'base64'))
}finally{await browser.close()}

// Print artwork for the fictional shops. All the drawing is local, in CSS pixels.
import { chromium } from 'playwright-core'
import { mkdirSync, writeFileSync } from 'node:fs'
const dest='.work/prints'
mkdirSync(dest,{recursive:true})
const browser=await chromium.launch({channel:process.env.STUDY_BROWSER||'chrome',headless:true})
try{
 const page=await browser.newPage()
 const sheets=await page.evaluate(async()=>{
  await document.fonts.ready
  const prints={},cream='#f5e8ca',teal='#174843',brown='#41291f',orange='#d5572c',gold='#eaa53c'
  let p
  function print(name,w,h,background,draw){
   const sheet=document.createElement('canvas')
   sheet.width=w;sheet.height=h;p=sheet.getContext('2d',{alpha:false})
   rect(0,0,w,h,background);draw()
   prints[name+'_d.jpg']=sheet.toDataURL('image/jpeg',.98).split(',')[1]
  }
  function rect(x,y,w,h,c){p.fillStyle=c;p.fillRect(x,y,w,h)}
  function circle(x,y,r,c){p.fillStyle=c;p.beginPath();p.arc(x,y,r,0,Math.PI*2);p.fill()}
  function path(d,c){p.fillStyle=c;p.fill(new Path2D(d))}
  function text(s,x,y,size,c,weight=650,align='center',limit=4000,face='Noto Sans KR'){
   p.textAlign=align;p.textBaseline='middle'
   p.font=weight+' '+size+'px "'+face+'",sans-serif';p.fillStyle=c
   p.fillText(s,x,y,limit)
  }
  function range(){
   circle(660,675,312,orange)
   for(let i=0;i<6;i++)rect(0,724+i*43,1024,5+i*2,cream)
   path('M-2 534 Q220 555 528 828 T1040 938 V1510 H-2Z',gold)
   path('M1034 592 Q823 614 538 900 T-10 1022 V1510 H1034Z','#38827a')
   path('M-2 767 Q220 812 560 1075 T1030 1132 V1510 H-2Z',teal)
   path('M1025 940 C610 1010 650 1430 -5 1150 V1510 H1025Z','#0d3330')
   for(let j=0;j<5;j++){
    p.save();p.translate(0,j*25);p.strokeStyle=cream;p.lineWidth=6
    p.stroke(new Path2D('M-20 955 C265 955 426 1380 1050 720'));p.restore()
   }
  }
  print('moru',1024,1500,cream,()=>{
   text('MORU 27',512,182,211,teal,900,'center',920)
   rect(62,307,900,5,teal)
   text('산책을 위한 신발',65,357,38,teal,720,'left')
   text('WALKING GOODS',959,357,30,teal,800,'right')
   range()
   text('한 걸음 더,  가을 속으로',512,1355,60,cream,650,'center',920,'Noto Serif KR')
   text('A U T U M N    /    2 7',512,1444,24,gold)
  })
  print('blade',400,1300,teal,()=>{
   circle(200,165,97,gold);rect(0,171,400,19,teal);rect(0,217,400,18,teal)
   p.translate(202,787);p.rotate(Math.PI/2)
   text('MORU 27',0,0,206,cream,900,'center',895)
  })
  print('menu',614,1126,cream,()=>{
   rect(33,34,548,1058,teal);rect(38,39,538,1048,cream)
   text('너희문고',307,167,108,teal,780,'center',480,'Noto Sans KR')
   text('N E O H U I   B O O K S',307,267,30,brown,650)
   circle(307,454,109,orange)
   path('M98 447 Q235 443 307 510 Q390 444 516 447 V578 Q385 575 307 644 Q230 575 98 578Z',teal)
   rect(305,515,4,120,cream)
   for(const [i,row] of ['이달의 책','새로 들어온 책','문구와 엽서'].entries()){
    const y=730+120*i;rect(85,y-60,444,3,teal)
    text('0'+(i+1),88,y,39,orange,780,'left');text(row,525,y,45,teal,600,'right')
   }
  })
  print('menu2',614,1126,'#f6db92',()=>{
   text('온길톡',307,133,124,teal,850);text('모바일 상담소',307,272,63,brown,630)
   for(let i=0;i<4;i++)rect(113+i*102,674-78*(i+1),80,78*(i+1),[teal,teal,teal,orange][i])
   for(const [i,s] of ['요금제 안내','인터넷 결합','기기 변경'].entries())text(s,307,788+i*115,58,teal)
  })
  const labels=[
   ['소설 · 에세이','01   FICTION'],['인문 · 역사','02   HISTORY'],['예술 · 여행','03   ART & TRAVEL'],['이달의 책','MONTHLY PICKS'],
   ['신간 도서','NEW ARRIVALS'],['계산대','CHECKOUT'],['오늘의 커피','HAND DRIP'],['주문 · 픽업','ORDER & PICKUP'],
   ['피팅룸','FITTING ROOM'],['신상품','NEW SEASON'],['모바일','MOBILE'],['액세서리','ACCESSORIES'],
   ['안경테','FRAMES'],['선글라스','SUNGLASSES'],['스니커즈','SNEAKERS'],['가죽 공방','LEATHER GOODS'],
   ['너희문고','NEOHUI BOOKS'],['커피 · 디저트','DALMOK BREW'],['하루빛안경','EYEWEAR'],['온길톡','MOBILE STORE'],
   ['광장','CHEOLDANGGAN'],['성안길','SEONGAN-GIL'],['일반 쓰레기','WASTE'],['재활용','RECYCLE']
  ]
  print('district',2048,2048,teal,()=>{
   const colors=[teal,'#984939','#254454','#743d34',teal,'#243e41','#3b5242','#623527','#493747','#61333a','#882c36','#273448']
   for(let i=0;i<32;i++){
    p.save();p.translate(i%4*512,Math.floor(i/4)*256)
    p.beginPath();p.rect(0,0,512,256);p.clip()
    rect(0,0,512,256,colors[i%12])
    const left=(s,y,n,c=cream)=>text(s,33,y,n,c,670,'left',445)
    if(i<24){
     const [a,b]=labels[i];rect(41,36,430,3,gold)
     text(a,256,104,65,cream,710,'center',439);text(b,256,194,28,cream,600)
    }else if(i===24){
     left('청주 용두사지 철당간',56,38);left('CHEONGJU   /   YONGDUSA TEMPLE SITE',105,18,gold)
     left('국보   ·   고려시대',157,28);left('철로 만든 기둥과 양쪽의 돌지주',205,21)
     for(const x of [408,459])rect(x,155,20,73,cream)
     for(let j=0;j<20;j++)rect(435,125+j*5,16,4,gold)
    }else if(i===25||i===28){
     rect(0,0,512,256,i===25?'#183344':brown)
     left(i===25?'주문 내역':'DALMOK BREW',41,32,gold);rect(31,72,448,2,cream)
     const list=i===25?['소설     1권','엽서     2장','합계']:['오늘의 커피','카페라테','유자차']
     const prices=i===25?['12,000','2,000','14,000']:['4,000','4,500','4,800']
     list.forEach((s,k)=>{left(s,104+53*k,27);text(prices[k],475,104+53*k,26,cream,600,'right')})
    }else if(i===26||i===27){
     rect(0,0,512,256,cream);circle(394,110,88,i===26?orange:gold)
     path('M0 257 Q130 156 213 208 T528 122 V270 H0Z',teal)
     left(i===26?'가을 산책':'동네의 책',66,51,teal);left(i===26?'WALKING GOODS':'NEOHUI BOOKS',132,25,brown)
    }else if(i===29){
     rect(0,0,512,256,cream)
     ;['E','F  P','T  O  Z','L  P  E  D'].forEach((s,k)=>text(s,256,45+61*k,58-k*9,teal,850))
    }else if(i===30){
     circle(456,204,163,teal);circle(456,204,113,orange);circle(456,204,63,gold)
     left('온길톡',68,51);left('스마트폰 체험',150,39);left('MOBILE    /    5G',215,22,gold)
    }else for(let j=0;j<4;j++){
     const x=128*j;rect(x,0,128,256,colors[j+6]);circle(x+65,135,52,[teal,orange,gold,'#876da2'][j])
     text('10  08',x+64,44,27,cream)
     for(let k=0;k<8;k++)rect(x+11+k%4*27,185+Math.floor(k/4)*29,18,18,[cream,gold,orange,'#84b9b0'][(j+k)%4])
    }
    p.restore()
   }
  })
  return prints
 })
 for(const [name,jpg] of Object.entries(sheets))writeFileSync(dest+'/'+name,Buffer.from(jpg,'base64'))
 console.log('Printed',Object.keys(sheets))
}finally{await browser.close()}

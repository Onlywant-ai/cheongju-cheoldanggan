// This small script runs before the large scene buffers and the WebGL bundle.
;(()=>{
 const load=document.getElementById('load')
 const params=new URLSearchParams(location.search)
 const time=params.get('time')?.match(/^([01]\d|2[0-3]):([0-5]\d)$/)
 const hour=time?Number(time[1])+Number(time[2])/60:14
 load.dataset.hour=hour
 const night=hour<6||hour>=18
 load.classList.toggle('night',night)
 if(night)document.getElementById('photoCredit').href='https://www.heritage.go.kr/heri/cul/imgHeritage.do?ccimId=7011899&ccbaKdcd=11&ccbaAsno=0000410000000&ccbaCtcd=33'
 const art=document.getElementById('arrivalArt')
 art.onerror=()=>{art.hidden=true}
 art.src=night?'/*NIGHT*/':'/*DAY*/'
 const pass=Number(params.get('compare'))
 const places={
  2:'난간의 무늬를 따라가 보세요.\n돌바닥 위에도 같은 무늬가 보입니다.',
  3:'철통에 새겨진 글을 살펴보세요.\n철당간을 세운 날짜가 남아 있습니다.',
  5:'자전거 앞 바구니에 담긴\n작은 꽃을 찾아보세요.',
  7:'은행나무 아래에서 하늘을 올려다보세요.\n잎 사이로 구름이 흘러갑니다.',
  12:night?'달을 가만히 지켜보세요.\n2분이면 다시 같은 밤이 찾아옵니다.':'광장의 하루는 2분입니다.\n해가 진 자리에 별이 하나둘 나타납니다.',
  13:'돌담 너머 소나무를 살펴보세요.\n가지 끝의 솔잎이 바람에 흔들립니다.',
  14:'벤치에 드리운 단풍잎 그림자는\n해가 기울수록 길어집니다.',
  16:'서점 유리문 가까이 다가가 보세요.\n안쪽 책장까지 들여다볼 수 있습니다.'
 }
 const tip=Number.isInteger(pass)&&pass>=1&&pass<=6?'가운데 선을 좌우로 밀어\n두 장면을 비교해 보세요.':
  places[Number(params.get('view'))]||(night?'아래에서 세 번째 철통에\n‘용두사철당기’가 새겨져 있습니다.':'')
 if(tip)document.getElementById('arrivalTip').textContent=tip
 document.getElementById('retry').onclick=()=>location.reload()
})()

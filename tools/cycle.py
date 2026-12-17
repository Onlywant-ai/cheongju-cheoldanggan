"""A step-through city bike and bouquet, built directly in metres."""
from surfaces import *
BIKE=(-6.722,-.379,.866)
def bicycle():
 x,y,a=BIKE;F=Fr((x,y),(x+cos(a),y+sin(a)));M=Mesh()
 def p(x,z,d=0):return F.p(x,z,d+z*.092)
 def tube(points,r,k='enamel',N=9,cap=True):M.tube([p(*q) for q in points],r,k,N,cap)
 def loop(x,z,d,R,r,k,num=48,steps=7,A=0,B=2*pi):
  tube([(x+R*cos(u),z+R*sin(u),d) for u in [A+(B-A)*q/num for q in range(num+1)]],r,k,steps,A!=0)
 def axle(x,z,d0,d1,r,k,n=13):tube([(x,z,d0),(x,z,d1)],r,k,n)
 def wheel(x,front):
  z=.339
  loop(x,z,0,.316,.023,'tyre',72,12)
  loop(x,z,0,.293,.012,'chrome',64)
  loop(x,z,0,.305,.013,'ivory',64)
  for d in (-.011,.011):
   loop(x,z,d,.298,.004,'carbon',64,5)
   loop(x,z,d,.322,.012,'tyre',72,6)
  axle(x,z,-.091,.091,.014,'chrome')
  for i in range(32):
   a=i*math.tau/32
   j=i%2;d=-.034 if j else .034
   end=a+(.78 if (i//2)%2 else -.78)
   tube([(x+.031*cos(end),z+.031*sin(end),d),(x+.287*cos(a),z+.287*sin(a),0)],.00138,'chrome',4,False)
   if i in [6,22]:
    tube([(x+.225*cos(a),z+.225*sin(a),.001),(x+.26*cos(a),z+.26*sin(a),0)],.009,'reflector',6)
  for sg in [-1,1]:
   axle(x,z,sg*.032,sg*.04,.033,'hardware')
   axle(x,z,sg*.06,sg*.079,.018,'slate',6)
   tube([(x,z,sg*.056),(x+(-.16 if front else -.19),.414,sg*.051),(x+(-.341 if front else -.329),.468,sg*.031)],.003,'hardware',6)
  for d in (-.019,0,.019):
   loop(x,z,d,.363,.012,'enamel',42,6,.32 if front else .87,3.95 if front else 3.33)
  for d in (-.031,.031):loop(x,z,d,.361,.0028,'brass',42,5,.32 if front else .87,3.95 if front else 3.33)
 wheel(-.519,False);wheel(.539,True)
 # Curved fork, joined drop tubes, lugged seat tube and chain stays.
 for sg in [-1,1]:
  d=sg*.055
  tube([(.539,.339,d),(.51,.373,d),(.477,.47,d),(.407,.716,.038*sg),(.402,.744,0)],[.011,.013,.015,.018,.019])
  tube([(-.52,.34,d),(-.18,.736,.016*sg)],.012)
  tube([(-.52,.34,d),(-.184,.313,.039*sg),(-.037,.31,.013*sg)],.012)
  tube([(-.52,.34,d),(-.68,.735,d),(-.36,.735,d),(-.52,.34,d)],.006,'chrome',6)
 tube([(-.045,.306),(-.193,.825)],.023)
 tube([(-.19,.81),(-.205,.897)],.015,'chrome')
 tube([(.405,.717),(.349,.899)],.026)
 tube([(-.05,.313),(.096,.353),(.17,.396),(.26,.488),(.41,.733)],.023)
 tube([(-.10,.488),(.01,.477),(.09,.486),(.215,.586),(.381,.822)],.016)
 tube([(.391,.742),(.346,.902)],.015,'brass')
 for x1,y1,rad in ((-.187,.812,.025),(.347,.894,.028),(.4,.72,.028)):
  tube([(x1,y1),(x1-.008,y1+.022)],rad,'brass')
 tube([(.35,.88),(.317,1.019),(.337,1.06)],.016,'chrome')
 tube([(.325,1.049,-.068),(.325,1.049,.068)],.017,'chrome')
 for sg in (-1,1):
  tube([(.325,1.049,.067*sg),(.306,1.077,.149*sg),(.245,1.091,.219*sg),(.074,1.093,.25*sg)],.012,'chrome')
  tube([(.179,1.093,.232*sg),(.073,1.093,.25*sg)],.019,'leather')
  tube([(.214,1.096,.223*sg),(.158,1.063,.278*sg),(.094,1.062,.285*sg)],.005,'chrome')
  tube([(.214,1.096,.223*sg),(.27,.989,.254*sg),(.398,.93,.16*sg),(.418,.849,.107*sg),(.383,.789,.023*sg)],.003,'tyre',5)
  tube([(-.52,.398,.048*sg),(-.77,.419,.048*sg),(-.763,.427,.048*sg)],.004,'hardware')
 # Crankset, sprocket teeth, chain, pedals and stand.
 for xx,zz,r in [(-.045,.313,.09),(-.519,.339,.041)]:
  loop(xx,zz,.078,r,.006,'carbon',36,7);axle(xx,zz,.06,.09,.026,'hardware')
  for i in range(5):
   u=i*math.tau/5;tube([(xx,zz,.075),(xx+r*cos(u),zz+r*sin(u),.075)],.006,'chrome',5)
 for sg in (-1,1):
  tube([(-.519,.339+sg*.043,.079),(-.045,.313+sg*.092,.079)],.004,'tyre')
  end=(-.045+sg*.137,.313-sg*.086)
  tube([(-.045,.313,sg*.095),(*end,sg*.11)],.011,'chrome')
  axle(*end,sg*.11,sg*.208,.009,'brass')
  for dist in (.124,.198): tube([(end[0]-.031,end[1],sg*dist),(end[0]+.031,end[1],sg*dist)],.008,'chrome',6)
  for add in (-.028,.028):axle(end[0]+add,end[1],sg*.12,sg*.206,.009,'tyre',6)
 tube([(-.223,.31),(-.308,.21,.16),(-.399,.013,.30)],.009,'hardware')
 tube([(-.379,.043,.279),(-.402,.01,.3)],.014,'tyre')
 # Stitched saddle and sprung rear carrier.
 tube([(-.306,.93),(-.278,.929),(-.223,.927),(-.119,.923),(-.062,.923)],[.028,.047,.045,.026,.018],'leather',14)
 for sg in (-1,1):
  tube([(-.302,.93,.028*sg),(-.263,.935,.047*sg),(-.206,.932,.04*sg),(-.071,.927,.013*sg)],.0021,'ivory',5)
  tube([(-.217,.825),(-.265,.881,.027*sg),(-.111,.896,.012*sg)],.005,'chrome')
 for k in range(7):
  axle(-.708+k*.061,.738,-.066,.066,.005,'carbon')
 for d in [-.06,.06]:tube([(-.721,.74,d),(-.242,.74,d),(-.19,.77,d)],.008,'carbon')
 axle(-.79,.588,-.024,.024,.022,'oxblood')
 tube([(.41,.791),(.526,.839),(.683,.839)],.007,'hardware')
 for sg in [-1,1]:tube([(.54,.353,sg*.055),(.68,.825,sg*.082),(.51,.826,sg*.115)],.005,'chrome')
 # Tapered wire basket, rolled rim, lamp and a wrapped bunch of daisies.
 for k in range(6):
  r=.143+k*.007
  tube([(.593+r*.86*cos(a),.837+k*.039,r*sin(a)) for a in [i*2*pi/32 for i in range(33)]],.006 if k==5 else .0029,'leather',6,False)
 for k in range(26):
  a=k*math.tau/26
  tube([(.593,.837),(.593+.123*cos(a),.837,.143*sin(a)),(.593+.153*cos(a),1.035,.177*sin(a))],.003,'brass',5)
 tube([(.728,.856),(.769,.856),(.79,.856)],[.019,.043,.043],'chrome',12)
 tube([(.79,.856),(.797,.856)],.04,'lampgold',14)
 tube([(.574,.85),(.57,1.056),(.559,1.099)],[.019,.07,.092],'ivory',12)
 rnd=random.Random(279)
 solid('fern',(83,112,44),.82)
 for j in range(17):
  a=j*2.399; l=rnd.uniform(.044,.142);cx=.56+cos(a)*l;cy=1.135+rnd.random()*.116;cz=sin(a)*l
  tube([(.559,1.06),(cx,cy,cz)],.0037,'fern',5)
  tube([(cx,cy,cz),(cx,cy+.011,cz)],.014,'brass',7)
  for k in range(7):
   f=k*math.tau/7
   tube([(cx,cy,cz),(cx+.027*cos(f),cy+.014*cos(k),cz+.027*sin(f))],[.005,.011],'ivory' if j%3 else 'fan0',4)
 ob=M.make('City bicycle',coll('GARDEN'),42)
 ob['center']=(x,y);ob['direction']=BIKE[2]
 return ob

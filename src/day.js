// Deliberately compressed solar path over the plaza. Three.js uses +Y up,
// +X east and -Z north. At 09:00 it matches the original 121° / 32.5° sun.
import * as T from 'three'
const {PI,cos,sin,sqrt}=Math
export const hourOf=value=>((value%24)+24)%24
const ramp=(x,a,b)=>T.MathUtils.smoothstep(x,a,b)
export const minutes=h=>Math.floor(hourOf(h)*60+1e-6)%1440
export const clockLabel=h=>[Math.floor(minutes(h)/60),minutes(h)%60].map(n=>String(n).padStart(2,'0')).join(':')
export function dayUniforms(sun){
 const keyDir=new T.Vector3(),key=new T.Vector3(),albedo=new T.Vector3(),probes=new T.Vector3()
 const light=new T.Vector4(),atmosphere=new T.Vector3()
 const heightMax=Math.sin(32.5*PI/180)*Math.SQRT2
 function set(time){
  const hour=hourOf(time)
  const angle=(hour-6)*PI/12
  const az=PI/2+angle-(14*PI/180)*sin(2*angle)
  const h=heightMax*sin(angle),r=sqrt(1-h*h)
  sun.set(r*sin(az),h,-r*cos(az))
  const sky=ramp(h,-.169,.36),twilight=ramp(h,-.21,.012)*(1-ramp(h,.03,.414))
  const dark=1-ramp(h,-.22,.0),lanterns=1-ramp(h,-.099,.116)
  light.set(sky,twilight,dark,lanterns)
  const noon=ramp(h,.5373,heightMax),high=ramp(h,.0,.5373)
  // The opposing moon takes over once sunlight has faded completely.
  // At the changeover both direct irradiances are zero.
  keyDir.copy(sun)
  if(h<0){
   keyDir.negate()
   key.set(.068,.118,.239).multiplyScalar(ramp(-h,.03,.35))
  }else{
   const energy=ramp(h,.007,.207)*(.61+.39*high)
   key.set(8.25+noon*.61,1.83+3.6*high+noon*2.42,.51+2.65*high+noon*3.65).multiplyScalar(energy)
  }
  // Reconstruct low frequency bounce by interpolating two adjacent light fields.
  if(hour<6||hour>=18)probes.set(3,3,0)
  else if(hour<9)probes.set(3,0,ramp(hour,6,9))
  else if(hour<12)probes.set(0,1,ramp(hour,9,12))
  else if(hour<15)probes.set(1,2,ramp(hour,12,15))
  else probes.set(2,3,ramp(hour,15,18))
  albedo.set(.09+.91*sky+.258*twilight,.14+.86*sky+.115*twilight,.237+.763*sky+.128*twilight)
  atmosphere.set(.031+.509*sky+.27*twilight,.052+.54*sky+.123*twilight,.098+.618*sky+.107*twilight)
 }
 set(9)
 return {set,values:{sun,keyDir,key,albedo,light,probes,atmosphere}}
}

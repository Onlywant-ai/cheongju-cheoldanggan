// Wind travels from the east across the whole square. Use the same world-space
// field for each branch, its fan leaves and their shadow-map vertices.
uniform vec2 flex; // kind, root height
uniform float windTime;
vec3 rustle(vec3 p,vec2 tex){
 float k=flex.x;
 if(k<.5||windTime<0.)return p;
 float t=windTime;
 float height=max(0.,p.y-flex.y);
 float phase=dot(p.xz,vec2(.42,.095))-.18*p.y;
 float gust=.61+.22*sin(.785398*t+.49*phase)+.17*sin(1.308997*t+.75*phase-.66);
 float swing=sin(1.570796*t+phase)+.37*sin(2.356194*t+1.7*phase-.52);
 vec3 axis=vec3(-.976,0.,-.217);
 vec3 crossWind=vec3(-.217,0.,.976);
 float curl=sin(2.617994*t+.68*p.x+.62*p.z-.56*p.y);
 float ripples=sin(4.45059*t+dot(p,vec3(1.36,1.87,-.58)));
 float flutter=sin(7.853982*t+dot(p,vec3(6.4,5.86,-3.2)));
 float bend=gust*(.42+.75*swing);
 vec3 motion;
 if(k<2.5){
  // Keep a woody base, let long thin boughs arc more than the trunk.
  float crown=smoothstep(.54,7.9,height);
  float reach=clamp(height*.115,0.,1.2);
  float large=.087*bend*reach+.023*gust*curl;
  float fine=.019*gust*ripples;
  motion=axis*(large+fine)+crossWind*(.033*curl*gust+.008*ripples);
  motion.y=gust*(.011*curl+.012*ripples)-.051*abs(large);
  // The first vertex of every folded fan is tied to its stem.
  if(k>1.5){
   float leaf=gust*clamp(tex.y,0.,1.);
   motion+=leaf*(axis*.011*flutter+vec3(.0,.017*flutter,.011*ripples));
  }
  motion*=crown;
 }else{
  float offset=smoothstep(.006,.48,height)*(.016+.013*min(2.5,height));
  motion=offset*(axis*(bend+.28*gust*ripples)+crossWind*.43*curl*gust);
  motion.y=-.115*length(motion)+offset*.13*ripples;
  float tip=clamp(tex.y,0.,1.);
  if(k>5.5){
   float lean=tip*tip*smoothstep(.008,.12,height);
   motion+=lean*gust*(axis*(.05*swing+.016*flutter)+crossWind*.018*ripples);
   motion.y-=.009*lean*abs(swing);
  }else if(k>3.5){
   motion+=tip*smoothstep(.009,.096,height)*gust*vec3(.0036*ripples,.0046*flutter,.0028*curl);
  }
 }
 return p+motion;
}

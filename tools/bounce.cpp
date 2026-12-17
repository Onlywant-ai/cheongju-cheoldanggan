// A small offline diffuse integrator for the Cheongju plaza. Units are metres.
// Input is a flat triangle soup from the actual Three.js transforms.
// Output has six RGB irradiance lobes per voxel, sqrt encoded in RGBA8.
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <chrono>
#include <omp.h>

struct V{
  float x=0,y=0,z=0;
  float at(int a)const{return !a?x:(a==1?y:z);}
  V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
  V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
  V operator*(V b)const{return{x*b.x,y*b.y,z*b.z};}
  V operator*(float a)const{return{x*a,y*a,z*a};}
  V inv()const{return {1.f/(fabsf(x)<1e-10f?1e-10f:x),1.f/(fabsf(y)<1e-10f?1e-10f:y),1.f/(fabsf(z)<1e-10f?1e-10f:z)};}
};
V mn(V a,V b){return {std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
V mx(V a,V b){return {std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V norm(V v){return v*(1.f/sqrtf(std::max(1e-14f,dot(v,v))));}
struct Tri{V p,u,v,base,emit;};
struct Bound{
  V low{1e8f,1e8f,1e8f},hi{-1e8f,-1e8f,-1e8f};
  void add(V p){low=mn(low,p);hi=mx(hi,p);}
  void merge(Bound b){low=mn(low,b.low);hi=mx(hi,b.hi);}
  float area()const{V s=hi-low;return s.x*s.y+s.x*s.z+s.y*s.z;}
};
struct Pr{Bound b;V center;int tri;};
struct Node{Bound b;int index=0,count=0,axis=0;};
std::vector<Tri> tri,ordered;
std::vector<Pr> primitives;
std::vector<Node> nodes;
V sunlight,energy;
int nextNode=1;

// 12-bin SAH. Wide facades and lane paving share the hierarchy with small props.
void build(int id,int a,int b,int depth=0){
  Node& n=nodes[id];Bound cent;
  for(int i=a;i<b;i++){cent.add(primitives[i].center);n.b.merge(primitives[i].b);}
  const int N=12;float best=1e35f,pivot=0;
  int axis=-1;
  if(b-a>5&&depth<45){
    for(int d=0;d<3;d++){
      float l=cent.low.at(d),span=cent.hi.at(d)-l;
      if(span<.0001f)continue;
      Bound bins[N],tmp;
      int cnt[N]={},nr=0;float cost[N]={};
      for(int i=a;i<b;i++){
        int q=std::min(N-1,int(N*(primitives[i].center.at(d)-l)/span));
        bins[q].merge(primitives[i].b);cnt[q]++;
      }
      for(int q=0;q<N-1;q++){
        tmp.merge(bins[q]);nr+=cnt[q];cost[q]=nr*tmp.area();
      }
      tmp=Bound();nr=0;
      for(int q=N-1;q>0;q--){
        tmp.merge(bins[q]);nr+=cnt[q];
        float c=cost[q-1]+nr*tmp.area();
        if(nr&&nr<b-a&&c<best){best=c;axis=d;pivot=l+q*span/N;}
      }
    }
  }
  int half=a;
  if(axis>=0)half=int(std::partition(primitives.begin()+a,primitives.begin()+b,[&](const Pr& p){return p.center.at(axis)<pivot;})-primitives.begin());
  if(half<=a||half>=b){
    n.index=int(ordered.size());n.count=b-a;
    for(int i=a;i<b;i++)ordered.push_back(tri[primitives[i].tri]);
    return;
  }
  n.axis=axis;n.index=nextNode;nextNode+=2;
  build(n.index,a,half,depth+1);build(n.index+1,half,b,depth+1);
}
struct Hit{int id=-1;float t=175.f;};
Hit scan(V p,V d,bool occlusion=false){
  V r=d.inv();
  int stack[64],size=1;stack[0]=0;
  Hit hit;
  while(size){
    const Node& n=nodes[stack[--size]];
    V a=(n.b.low-p)*r,b=(n.b.hi-p)*r,l=mn(a,b),h=mx(a,b);
    if(std::max(std::max(l.x,l.y),std::max(l.z,.0001f))>std::min(std::min(h.x,h.y),std::min(h.z,hit.t)))continue;
    if(!n.count){
      int order=d.at(n.axis)<0;
      stack[size++]=n.index+1-order;stack[size++]=n.index+order;continue;
    }
    for(int i=n.index;i<n.index+n.count;i++){
      const Tri& t=ordered[i];
      V m=cross(d,t.v);float det=dot(t.u,m);
      if(fabsf(det)<1e-9f)continue;
      V q=p-t.p;
      float s=1.f/det,u=dot(q,m)*s;
      if(u<0.f||u>1.f)continue;
      V k=cross(q,t.u);float v=dot(d,k)*s;
      if(v<0.f||u+v>1.f)continue;
      float dist=dot(t.v,k)*s;
      if(dist>.0004f&&dist<hit.t){
        hit={i,dist};
        if(occlusion)return hit;
      }
    }
  }
  return hit;
}
constexpr float pi=3.14159265f;
float rng(uint32_t& s){
  s^=s<<13;s^=s>>17;s^=s<<5;return (s&0xffffff)*(1.f/16777216.f);
}
V sphere(float a,float b){
  float t=a*2.f*pi,h=b*2.f-1.f,l=sqrtf(std::max(0.f,1.f-h*h));
  return{l*cosf(t),h,l*sinf(t)};
}
V sky(V d){
  // Low-frequency sky, no solar disc here. Direct sun is sampled explicitly.
  float f=std::max(0.f,d.y);
  if(d.y<-.03f)return{.106f,.095f,.086f};
  float facing=std::max(0.f,dot(d,sunlight));
  float halo=facing*facing;halo=halo*halo*halo;
  return V{.522f,.561f,.598f}*(1.f-f)+V{.184f,.307f,.557f}*f+V{.831f,.536f,.25f}*halo;
}
V indirect(V pos,V dir,uint32_t& seed){
  V sum,throughput{1,1,1};
  for(int bounce=0;bounce<3;bounce++){
    Hit h=scan(pos,dir);
    if(h.id<0){sum=sum+throughput*sky(dir);break;}
    const Tri& t=ordered[h.id];
    V n=norm(cross(t.u,t.v));
    if(dot(n,dir)>0.f){
      if(bounce==0&&h.t<.34f)return{-1,0,0};
      n=n*(-1.f);
    }
    pos=pos+dir*h.t+n*.002f;
    sum=sum+throughput*t.emit;throughput=throughput*t.base;
    float cosine=dot(n,sunlight);
    if(cosine>0.f&&scan(pos,sunlight,true).id<0)sum=sum+throughput*energy*(cosine/pi);
    if(bounce==2||dot(throughput,throughput)<.0003f)break;
    float u=rng(seed),v=rng(seed);
    dir=norm(n+sphere(u,v));
  }
  return sum;
}
int main(int argc,char**argv){
  if(argc!=3)return 2;
  FILE* in=fopen(argv[1],"rb");float cfg[15];
  if(!in||fread(cfg,sizeof(float),15,in)!=15)return 3;
  int X=int(cfg[0]),Y=int(cfg[1]),Z=int(cfg[2]),samples=int(cfg[13]),count=int(cfg[14]);
  if(samples<16||count<100||samples>16384)return 4;
  V origin{cfg[4],cfg[5],cfg[6]};sunlight={cfg[7],cfg[8],cfg[9]};energy={cfg[10],cfg[11],cfg[12]};
  tri.resize(count);nodes.resize(count*2);ordered.reserve(count);
  if(fread(tri.data(),sizeof(Tri),count,in)!=size_t(count))return 5;
  fclose(in);
  for(int i=0;i<count;i++){
    const auto& t=tri[i];Bound b;b.add(t.p);b.add(t.p+t.u);b.add(t.p+t.v);
    primitives.push_back({b,(b.low+b.hi)*.5f,i});
  }
  build(0,0,count);
  const int points=X*Y*Z;
  std::vector<uint8_t> buf(size_t(points)*24);
  std::vector<V> dirs(samples);
  for(int i=0;i<samples;i++)dirs[i]=sphere(fmodf((i+.5f)*.61803399f,1.f),(i+.5f)/samples);
  printf("Triangles %d, BVH nodes %d, probes %d, samples %d, primary paths %d\n",count,nextNode,points,samples,points*samples);
  auto start=std::chrono::steady_clock::now();
  int threads=std::min(7,std::max(1,omp_get_max_threads()-2));
  #pragma omp parallel for schedule(dynamic,12) num_threads(threads)
  for(int index=0;index<points;index++){
    int x=index%X,y=(index/X)%Y,z=index/(X*Y);
    V p=origin+V{float(x),float(y),float(z)}*cfg[3];
    V acc[6]={};float weight[6]={};
    uint32_t s=(index+3)*2654435761U;
    for(int j=0;j<samples;j++){
      V d=dirs[j], light=indirect(p,d,s);
      if(light.x<0)continue;
      for(int c=0;c<3;c++){
        float v=d.at(c),w=fabsf(v);int face=c*2+int(v<0.f);
        acc[face]=acc[face]+light*w;
        weight[face]+=w;
      }
    }
    for(int f=0;f<6;f++){
      int base=((index-x)*6+f*X+x)*4;
      V L=weight[f]>.001f?acc[f]*(1.f/weight[f]):V{.081f,.075f,.069f};
      for(int channel=0;channel<3;channel++)
        buf[base+channel]=uint8_t(std::min(255.f,.5f+255.f*sqrtf(L.at(channel)/3.f)));
      buf[base+3]=255;
    }
  }
  FILE* out=fopen(argv[2],"wb");if(!out)return 6;
  if(fwrite(buf.data(),1,buf.size(),out)!=buf.size())return 7;
  fclose(out);
  printf("Baked %d bytes in %.2f seconds on %d threads\n",int(buf.size()),std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count(),threads);
}

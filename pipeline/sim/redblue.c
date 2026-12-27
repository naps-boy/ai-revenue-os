// Red against Blue: two pillow presses clap inside a glass ball. Every touch splits a ball and paints it that side's colour.
// usage: redblue bg.rgb out.raw events.txt seed [nodraw]   (1080x1920 rgb24, 30 fps)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1080
#define H 1920
#define MAXN 2100
#define LIMIT 1000
static float CX=540, CY=1060, R=468;
typedef struct{float x,y,vx,vy,cd,hue,spin,pop;int c;} B;
static B b[MAXN]; static int n=1; static unsigned char *bg,*fb; static float (*pal)[3];
static unsigned rs=12345; static float rf(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs%100000)/100000.f;}
static unsigned r2=99;static float rg(){r2^=r2<<13;r2^=r2>>17;r2^=r2<<5;return (r2%100000)/100000.f;}
static float cl(float v,float a,float c){return v<a?a:v>c?c:v;}
static void hsv(float h,float s,float v,float*o){h=fmodf(h,1)*6;int i=(int)h;float f=h-i,p=v*(1-s),q=v*(1-s*f),t=v*(1-s*(1-f));float T[6][3]={{v,t,p},{q,v,p},{p,v,t},{p,q,v},{t,p,v},{v,p,q}};memcpy(o,T[i%6],12);}
static inline void px(int x,int y,float r,float g,float bl,float a){if(x<0||y<0||x>=W||y>=H||a<=0)return;if(a>1)a=1;unsigned char*p=fb+3*(y*W+x);p[0]+=(r*255-p[0])*a;p[1]+=(g*255-p[1])*a;p[2]+=(bl*255-p[2])*a;}
static inline void add(int x,int y,float r,float g,float bl){if(x<0||y<0||x>=W||y>=H)return;unsigned char*p=fb+3*(y*W+x);p[0]=cl(p[0]+r*255,0,255);p[1]=cl(p[1]+g*255,0,255);p[2]=cl(p[2]+bl*255,0,255);}
static void disc(float x,float y,float r,float cr,float cg,float cb,float a){for(int j=(int)(y-r-1);j<=y+r+1;j++)for(int i=(int)(x-r-1);i<=x+r+1;i++){float d=hypotf(i-x,j-y);px(i,j,cr,cg,cb,cl(r-d+.5f,0,1)*a);}}
static void glow(float x,float y,float r,float cr,float cg,float cb,float k){for(int j=(int)(y-r);j<=y+r;j++)for(int i=(int)(x-r);i<=x+r;i++){float d=hypotf(i-x,j-y)/r;if(d<1){float q=(1-d)*(1-d)*k;add(i,j,cr*q,cg*q,cb*q);}}}
static void ell(float x,float y,float rx,float ry,float cr,float cg,float cb){for(int j=(int)(y-ry-1);j<=y+ry+1;j++)for(int i=(int)(x-rx-1);i<=x+rx+1;i++){float d=hypotf((i-x)/rx,(j-y)/ry);px(i,j,cr,cg,cb,cl((1-d)*fminf(rx,ry)+.5f,0,1));}}
static void ball(float x,float y,float r,int team,float hue,float pop,float lx,float ly){
  float c[3];if(team<0){c[0]=1;c[1]=.96f;c[2]=.88f;}else if(team==0){c[0]=1;c[1]=.20f+.12f*hue;c[2]=.24f+.1f*hue;}else{c[0]=.14f+.1f*hue;c[1]=.52f+.14f*hue;c[2]=1;}
  if(r>13)glow(x,y,r*1.9f,c[0],c[1],c[2],.22f+.5f*pop);
  for(int j=(int)(y-r-1);j<=y+r+1;j++)for(int i=(int)(x-r-1);i<=x+r+1;i++){float dx=(i-x)/r,dy=(j-y)/r,d2=dx*dx+dy*dy,d=sqrtf(d2);float a=cl((1-d)*r+.5f,0,1);if(a<=0)continue;
    float nz=sqrtf(fmaxf(0,1-d2)),df=cl(-.45f*dx-.6f*dy+.66f*nz,0,1);float s=powf(cl(-.42f*dx-.55f*dy+.72f*nz,0,1),26)*.85f;float k=.34f+.8f*df+.6f*pop,rim=.22f*(1-nz);
    px(i,j,cl(c[0]*k+s+rim*c[0],0,1),cl(c[1]*k+s+rim*c[1],0,1),cl(c[2]*k+s+rim*c[2],0,1),a);}
  if(r>10.5f){float ex=cl(lx*.004f,-.16f,.16f)*r,ey=cl(ly*.004f,-.14f,.14f)*r;for(int s=-1;s<=1;s+=2){ell(x+s*.33f*r+ex,y-.12f*r+ey,.2f*r,.27f*r,1,1,1);ell(x+s*.32f*r+ex*1.6f,y-.1f*r+ey*1.6f,.115f*r,.17f*r,.05f,.03f,.08f);}
    if(r>18)for(int q=-6;q<=6;q++){float a=q/6.f;disc(x+a*.24f*r+ex,y+.34f*r-.11f*r*a*a+ey,r*.045f,.12f,.03f,.06f,1);}}}
static const float TC[2][3]={{.96f,.17f,.24f},{.13f,.46f,.98f}};
#define BW 62.f
#define BH 172.f
static float rrect(float x,float y,float hw,float hh,float c){float qx=fabsf(x)-hw+c,qy=fabsf(y)-hh+c;return hypotf(fmaxf(qx,0),fmaxf(qy,0))+fminf(fmaxf(qx,qy),0)-c;}
static void press(int k,float x,float t,float mood,float hit){ // a soft pillow character on a spring arm
  int s=k?-1:1; const float*c=TC[k]; float wall=CX-s*(R+60),bk=x-s*BW;
  for(float q=0;q<1;q+=.0016f){float X=wall+(bk-wall)*q,Y=CY+26*sinf(q*6.2832f*7);float lit=.62f+.38f*cosf(q*6.2832f*7);disc(X,Y,8.5f,.55f+.4f*lit,.55f+.38f*lit,.62f+.36f*lit,1);}
  disc(wall,CY,52,c[0]*.55f,c[1]*.55f,c[2]*.55f,1);disc(wall,CY,36,1,.8f,.34f,1);
  float hw=BW*(1-.10f*hit),hh=BH*(1+.05f*hit);
  for(int j=CY-hh-14;j<=CY+hh+20;j++)for(int i=x-hw-14;i<=x+hw+20;i++){float d=rrect(i-x,j-CY,hw,hh,46);float sh=rrect(i-x-5,j-CY-10,hw,hh,46);if(d>0&&sh<8)px(i,j,0,0,.03f,cl((8-sh)/16,0,.35f));
    float a=cl(.5f-d,0,1);if(a>0){float u=(i-x)/hw,v=(j-CY)/hh,l=.80f-.16f*u-.22f*v+.20f*cl((-d)/22,0,1);float sp=.5f*powf(cl(1-hypotf(u+.35f,(v+.72f)*1.8f)*1.7f,0,1),1.5f);px(i,j,cl(c[0]*l+sp+.05f,0,1),cl(c[1]*l+sp+.05f,0,1),cl(c[2]*l+sp+.05f,0,1),a);}}
  float fx=x+s*8,fy=CY-34; for(int e=-1;e<=1;e+=2){float ex=fx+e*24;if(hit>.35f){for(float q=-1;q<=1;q+=.05f)disc(ex+q*13,fy+8*fabsf(q)*(1)-2,3.4f,.08f,.05f,.12f,1);}else{ell(ex,fy,17,23,1,1,1);ell(ex+s*5,fy+3,9.5f,14,.06f,.04f,.12f);disc(ex+s*5-3,fy-4,3.8f,1,1,1,1);}
    for(float q=-1;q<=1;q+=.05f)disc(ex+q*17,fy-34+(mood<-.03f?-1:1)*e*s*0+(e*q)*(mood<-.03f?-7:6)+(mood<-.03f?0:0),4.2f,.10f,.05f,.12f,1);}
  if(hit>.35f){ell(fx,fy+58,17,20,.32f,.04f,.12f);ell(fx,fy+67,11,9,1,.45f,.5f);}else for(float q=-1;q<=1;q+=.04f)disc(fx+q*22,fy+58+(mood>=-.03f?-12*q*q:12*q*q-8),4,.10f,.05f,.12f,1);
  if(mood>9){float y=CY-BH-8;for(int m=0;m<3;m++){float X=x-46+m*46;for(float q=0;q<1;q+=.02f){float w=24*(1-q);for(float z=-w;z<=w;z+=2)disc(X+z,y-q*56,2.4f,1,.80f,.24f,1);}disc(X,y-62,9,1,.95f,.6f,1);}for(float z=-62;z<=62;z+=2)disc(x+z,y,10,1,.72f,.16f,1);}
}
typedef struct{float x,y,vx,vy,a,va,s,h;}P; static P gl[260]; typedef struct{float x,y,vx,vy,t,h;}F; static F fw[4000]; static int nf=0;
static float rad(float N){return 48.f*powf(N,-.196f);}
int main(int c,char**v){
  int seed=c>4?atoi(v[4]):1,nodraw=c>5;rs=7919u*seed+77;for(int i=0;i<20;i++)rf();bg=malloc(W*H*3);fb=malloc(W*H*3);FILE*f=fopen(v[1],"rb");if(!fread(bg,1,W*H*3,f))return 1;fclose(f);FILE*o=fopen(v[2],"wb"),*e=fopen(v[3],"w");
  b[0]=(B){CX-150,CY-20,520,-60,0,.5f,0,0,-1}; float r=rad(1),t=0,boom=-1,full=-1,shake=0,flash=0,ph=.22f,PX[2],PV[2]={0,0},hit[2]={0,0},reach[2]={0,0},lag[2]={0,0},nexts=0;int win=-1;PX[0]=CX-R*.62f;PX[1]=CX+R*.62f; int fr=0,last=1; const int SUB=10; const float dt=1.f/(30*SUB);
  static int head[80][80],nx[MAXN];
  for(fr=0;fr<30*34;fr++){
    for(int s=0;s<SUB;s++){ t+=dt; float T=cl(t/11.f,0,1); float oph=ph; if(boom<0)ph+=dt*(1.25f+.55f*T)*(full>0?1.9f:1); if((int)oph!=(int)ph)for(int k=0;k<2;k++){reach[k]=(rf()-.5f)*230;lag[k]=.07f*rf();}
      for(int k=0;k<2;k++){int sg=k?-1:1;float u=fmodf(ph-lag[k]+1,1),cv=u<.40f?powf(u/.40f,2.2f):u<.50f?1:1-(1-cosf((u-.5f)*6.2832f))*.5f;float mid=CX+(reach[0]+reach[1])*.5f;float open=CX-sg*R*.70f,cl_=mid-sg*(BW+r*.72f);if(boom>0){cv=0;}float nxp=open+(cl_-open)*cv;if(boom>0)nxp=PX[k]+(nxp-PX[k])*.02f;PV[k]=(nxp-PX[k])/dt;PV[k]=cl(PV[k],-2600,2600);PX[k]=nxp;hit[k]+=((cv>.97f?1:0)-hit[k])*.03f;}
      float grav=620;
      float tr=rad(n);r+=(tr-r)*dt*5;
      for(int i=0;i<n;i++){B*q=b+i;{float pull=boom<0?cl((140-n)/110.f,0,1):0;q->vy+=(grav*(1-pull)+(CY-q->y)*7*pull)*dt;q->vx+=(CX-q->x)*7*pull*dt;}if(boom<0){q->vx*=.9995f;q->vy*=.9995f;}q->x+=q->vx*dt;q->y+=q->vy*dt;q->cd-=dt;q->pop*=.985f;}
      if(boom<0){ float tgt=powf(LIMIT*1.02f,cl((t+.6f)/11.2f,0,1))*1.3f+3; int m=n;
        #define SPAWN(q) {q->cd=.16f+.16f*rf();q->pop=1;B z=*q;float an=rf()*6.283f;z.x+=cosf(an)*r*.9f;z.y+=sinf(an)*r*.9f;z.vx=-q->vx*.5f+(rf()-.5f)*520;z.vy=(rf()-.5f)*1100;z.hue=rf();z.cd=.2f+.2f*rf();b[n++]=z;fprintf(e,"%.4f %d %d\n",t,n,q->c);}
        for(int i=0;i<m;i++){B*q=b+i;for(int k=0;k<2;k++){float dx=q->x-PX[k],dy=q->y-CY,cx=cl(dx,-(BW-30),BW-30),cy=cl(dy,-(BH-30),BH-30),nxv=dx-cx,nyv=dy-cy,d=hypotf(nxv,nyv),M=30+r;if(d<M){if(d<1e-3f){nxv=k?-1:1;nyv=0;d=1;q->x=PX[k]+nxv*(BW+r);}else{nxv/=d;nyv/=d;q->x+=nxv*(M-d);q->y+=nyv*(M-d);}
            float rv=(q->vx-PV[k])*nxv+q->vy*nyv;if(rv<0){q->vx-=1.6f*rv*nxv;q->vy-=1.6f*rv*nyv;q->vy+=(rf()-.5f)*260;}
            if(rv<-30&&nxv*(k?-1:1)>.3f){q->c=k;if(q->cd<=0&&n<LIMIT&&n<tgt)for(int z_=0;z_<(n<40?2:1);z_++)SPAWN(q)}}}}
        if(t>nexts&&n>50&&n<tgt*.9f&&n<LIMIT){nexts=t+.002f;B*q=b+(int)(rf()*(n-1));if(q->c>=0)SPAWN(q)}
        if(n>=LIMIT&&full<0){full=t;}
        if(full>0&&t-full>.75f){boom=t;flash=1;{int a=0;for(int i=0;i<n;i++)a+=b[i].c==0;win=a*2>=n?0:1;}shake=46;for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry)+20,k=700+1500*rf();b[i].vx=rx/d*k+(rf()-.5f)*500;b[i].vy=ry/d*k-500*rf()-200;b[i].pop=1;}
          for(int i=0;i<260;i++){float a=i/260.f*6.2832f,k=500+1100*rf();gl[i]=(P){CX+cosf(a)*R,CY+sinf(a)*R,cosf(a)*k,sinf(a)*k-250,rf()*6,(rf()-.5f)*18,12+34*rf(),rf()};}}
        for(int it=0;it<(n>300?3:2);it++){ float g=2*r+.5f;int G=(int)(2*R/g)+3;if(G>79)G=79;for(int i=0;i<G;i++)for(int j=0;j<G;j++)head[i][j]=-1;
          #define CELL(q) cl((q),0,G-1)
          for(int i=0;i<n;i++){int gx=CELL((b[i].x-CX+R)/g),gy=CELL((b[i].y-CY+R)/g);nx[i]=head[gx][gy];head[gx][gy]=i;}
          for(int i=0;i<n;i++){int gx=CELL((b[i].x-CX+R)/g),gy=CELL((b[i].y-CY+R)/g);for(int p=gx-1;p<=gx+1;p++)for(int q=gy-1;q<=gy+1;q++){if(p<0||q<0||p>=G||q>=G)continue;for(int j=head[p][q];j>=0;j=nx[j])if(j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-4f){float d=sqrtf(d2),ov=(2*r-d)*.5f;dx/=d;dy/=d;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;if(!it){float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){float J=-(n>200?.72f:.9f)*rv;b[i].vx-=J*dx;b[i].vy-=J*dy;b[j].vx+=J*dx;b[j].vy+=J*dy;}}}}}}
          for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry),M=R-9-r;if(d>M){rx/=d;ry/=d;b[i].x=CX+rx*M;b[i].y=CY+ry*M;float vn=b[i].vx*rx+b[i].vy*ry;if(vn>0){float k=n<40?1.82f:1.45f;b[i].vx-=k*vn*rx;b[i].vy-=k*vn*ry;}}float sp=hypotf(b[i].vx,b[i].vy);if(sp>1900){b[i].vx*=1900/sp;b[i].vy*=1900/sp;}}}
      } else { for(int i=0;i<260;i++){gl[i].vy+=1100*dt;gl[i].x+=gl[i].vx*dt;gl[i].y+=gl[i].vy*dt;gl[i].a+=gl[i].va*dt;}
        for(int i=0;i<nf;i++){fw[i].vx*=.996f;fw[i].vy=fw[i].vy*.996f+260*dt;fw[i].x+=fw[i].vx*dt;fw[i].y+=fw[i].vy*dt;fw[i].t-=dt;}
        for(int i=0;i<n;i++)if(b[i].y>1700-r&&b[i].vy>0&&b[i].x>-50&&b[i].x<W+50){b[i].y=1700-r+rf()*2;b[i].vy*=-.52f;b[i].vx*=.86f;} }
      if(boom>0){static float nextf=.15f;if(t-boom>nextf&&t-boom<2.2f&&nf<3760){float x=140+rf()*800,y=520+rf()*520,h=(win?.56f:.97f)+.06f*rf();for(int i=0;i<230;i++){float a=rf()*6.283f,k=(i%3?620:380)*(.82f+.3f*rf());fw[nf++]=(F){x,y,cosf(a)*k,sinf(a)*k,1.0f+.5f*rf(),h+(i%3?0:.12f)};}fprintf(e,"%.4f -2 %.3f\n",t,(x-540)/540);nextf+=.26f+.14f*rf();}}
      shake*=.9965f;flash*=.994f;
    }
    if(boom>0&&last>0){fprintf(e,"%.4f -1 0\n",boom);last=-1;} if(boom>0&&t-boom>3.3f)break;
    {int a=0,bb=0;for(int i=0;i<n;i++){a+=b[i].c==0;bb+=b[i].c==1;}fprintf(e,"F %d %d %d %.3f %d\n",fr,a,bb,boom,win);if(nodraw)continue;}
    // draw (on a copy, so drawing never changes the race)
    static B keep[MAXN];memcpy(keep,b,sizeof(b));float kP0=PX[0],kP1=PX[1];
    float tens=full>0&&boom<0?(t-full):0;int sx=(int)((rg()-.5f)*(shake+tens*26)),sy=(int)((rg()-.5f)*(shake+tens*26));
    for(int y=0;y<H;y++){int yy=cl(y+sy,0,H-1);if(!sx){memcpy(fb+3*y*W,bg+3*yy*W,3*W);}else for(int x=0;x<W;x++){int xx=cl(x+sx,0,W-1);memcpy(fb+3*(y*W+x),bg+3*(yy*W+xx),3);}}
    float ox=CX,oy=CY;CX-=sx;CY-=sy;for(int i=0;i<n;i++){b[i].x-=sx;b[i].y-=sy;}
    if(boom<0){ float hot=cl((n-600)/400.f,0,1)+tens;
      for(int y=CY-R-60;y<=CY+R+60;y++)for(int x=CX-R-60;x<=CX+R+60;x++){float d=hypotf(x-CX,y-CY);if(d<R)px(x,y,.03f+.05f*hot,.02f,.08f,.66f);}
      
    }
    for(int i=0;i<n;i++)ball(b[i].x,b[i].y,r,b[i].c,b[i].hue,b[i].pop,b[i].vx,b[i].vy);
    if(boom<0){ float hot=cl((n-600)/400.f,0,1)+tens;
      for(int y=CY-R-40;y<=CY+R+40;y++)for(int x=CX-R-40;x<=CX+R+40;x++){float d=hypotf(x-CX,y-CY)-R;float a=cl(7.5f-fabsf(d),0,1);if(a>0){float an=atan2f(y-CY,x-CX);float k=.75f+.25f*cosf(an*2+1.2f);px(x,y,k,k*(.86f-.5f*hot*.6f),k*(1-.8f*cl(hot,0,1)),a);}else if(fabsf(d)<34){float q=(1-fabsf(d)/34);q*=q*(.16f+.4f*hot);add(x,y,q,q*.75f,q*(1-.7f*cl(hot,0,1)));}
        if(d<-26&&d>-46){float an=atan2f(y-CY,x-CX);if(an>-2.75f&&an<-1.95f){float w=1-fabsf(an+2.35f)/.4f;add(x,y,.16f*w,.17f*w,.2f*w);}}}
      if(tens>0)for(int k=0;k<9;k++){float a=k*.7f+.3f,q=R;float x=CX+cosf(a)*q,y=CY+sinf(a)*q;for(int s=0;s<(int)(tens*70);s++){a+=(rg()-.5f)*.5f;x-=cosf(a)*5;y-=sinf(a)*5;disc(x,y,1.8f,1,1,1,.9f);}}
    } else { for(int i=0;i<260;i++){P*q=gl+i;float ca=cosf(q->a),sa=sinf(q->a);for(int y=q->y-q->s;y<=q->y+q->s;y++)for(int x=q->x-q->s;x<=q->x+q->s;x++){float u=((x-q->x)*ca+(y-q->y)*sa)/q->s,w=(-(x-q->x)*sa+(y-q->y)*ca)/q->s;if(w>-.6f&&fabsf(u)<(.7f-w)*.55f)px(x,y,.8f,.92f,1,.5f);}}
      for(int i=0;i<nf;i++)if(fw[i].t>0){float k[3];hsv(fw[i].h,.65f,1,k);float a=cl(fw[i].t,0,1);glow(fw[i].x,fw[i].y,26,k[0],k[1],k[2],.95f*a);disc(fw[i].x,fw[i].y,4.6f,1,.96f,.85f,a);} }
    {int a=0,bb=0;for(int i=0;i<n;i++){a+=b[i].c==0;bb+=b[i].c==1;}float m0=(float)(a-bb)/(a+bb+1);for(int k=0;k<2;k++)press(k,PX[k]-sx,t,boom>0?(win==k?10:-1):(k?-m0:m0),boom>0?(win==k?.0f:0):hit[k]);}
    if(flash>.01f)for(int i=0;i<W*H*3;i++)fb[i]+=(255-fb[i])*flash;
    CX=ox;CY=oy;for(int i=0;i<n;i++){b[i].x+=sx;b[i].y+=sy;}
    memcpy(b,keep,sizeof(b));PX[0]=kP0;PX[1]=kP1;
    fwrite(fb,1,W*H*3,o);
  }
  fclose(o);fclose(e);fprintf(stderr,"frames %d boom %.2f full %.2f n %d\n",fr,boom,full,n);return 0;}

// "How many before it goes BOOM?" - one ball in a glass New Year clock; every hit by a clock hand makes one more, up to 2027.
// usage: clockboom bg.rgb out.raw events.txt   (1080x1920 rgb24, 30 fps)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1080
#define H 1920
#define MAXN 2100
#define LIMIT 2027
static float CX=540, CY=1010, R=468;
typedef struct{float x,y,vx,vy,cd,hue,spin,pop;} B;
static B b[MAXN]; static int n=1; static unsigned char *bg,*fb; static float (*pal)[3];
static unsigned rs=12345; static float rf(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs%100000)/100000.f;}
static float cl(float v,float a,float c){return v<a?a:v>c?c:v;}
static void hsv(float h,float s,float v,float*o){h=fmodf(h,1)*6;int i=(int)h;float f=h-i,p=v*(1-s),q=v*(1-s*f),t=v*(1-s*(1-f));float T[6][3]={{v,t,p},{q,v,p},{p,v,t},{p,q,v},{t,p,v},{v,p,q}};memcpy(o,T[i%6],12);}
static inline void px(int x,int y,float r,float g,float bl,float a){if(x<0||y<0||x>=W||y>=H||a<=0)return;if(a>1)a=1;unsigned char*p=fb+3*(y*W+x);p[0]+=(r*255-p[0])*a;p[1]+=(g*255-p[1])*a;p[2]+=(bl*255-p[2])*a;}
static inline void add(int x,int y,float r,float g,float bl){if(x<0||y<0||x>=W||y>=H)return;unsigned char*p=fb+3*(y*W+x);p[0]=cl(p[0]+r*255,0,255);p[1]=cl(p[1]+g*255,0,255);p[2]=cl(p[2]+bl*255,0,255);}
static void disc(float x,float y,float r,float cr,float cg,float cb,float a){for(int j=(int)(y-r-1);j<=y+r+1;j++)for(int i=(int)(x-r-1);i<=x+r+1;i++){float d=hypotf(i-x,j-y);px(i,j,cr,cg,cb,cl(r-d+.5f,0,1)*a);}}
static void glow(float x,float y,float r,float cr,float cg,float cb,float k){for(int j=(int)(y-r);j<=y+r;j++)for(int i=(int)(x-r);i<=x+r;i++){float d=hypotf(i-x,j-y)/r;if(d<1){float q=(1-d)*(1-d)*k;add(i,j,cr*q,cg*q,cb*q);}}}
static void ell(float x,float y,float rx,float ry,float cr,float cg,float cb){for(int j=(int)(y-ry-1);j<=y+ry+1;j++)for(int i=(int)(x-rx-1);i<=x+rx+1;i++){float d=hypotf((i-x)/rx,(j-y)/ry);px(i,j,cr,cg,cb,cl((1-d)*fminf(rx,ry)+.5f,0,1));}}
static void ball(float x,float y,float r,float hue,float pop,float lx,float ly){
  float c[3];hsv(hue,.78f,1,c);
  if(r>13)glow(x,y,r*1.9f,c[0],c[1],c[2],.22f+.5f*pop);
  for(int j=(int)(y-r-1);j<=y+r+1;j++)for(int i=(int)(x-r-1);i<=x+r+1;i++){float dx=(i-x)/r,dy=(j-y)/r,d2=dx*dx+dy*dy,d=sqrtf(d2);float a=cl((1-d)*r+.5f,0,1);if(a<=0)continue;
    float nz=sqrtf(fmaxf(0,1-d2)),df=cl(-.45f*dx-.6f*dy+.66f*nz,0,1);float s=powf(cl(-.42f*dx-.55f*dy+.72f*nz,0,1),26)*.85f;float k=.34f+.8f*df+.6f*pop,rim=.22f*(1-nz);
    px(i,j,cl(c[0]*k+s+rim*c[0],0,1),cl(c[1]*k+s+rim*c[1],0,1),cl(c[2]*k+s+rim*c[2],0,1),a);}
  if(r>10.5f){float ex=cl(lx*.004f,-.16f,.16f)*r,ey=cl(ly*.004f,-.14f,.14f)*r;for(int s=-1;s<=1;s+=2){ell(x+s*.33f*r+ex,y-.12f*r+ey,.2f*r,.27f*r,1,1,1);ell(x+s*.32f*r+ex*1.6f,y-.1f*r+ey*1.6f,.115f*r,.17f*r,.05f,.03f,.08f);}
    if(r>18)for(int q=-6;q<=6;q++){float a=q/6.f;disc(x+a*.24f*r+ex,y+.34f*r-.11f*r*a*a+ey,r*.045f,.12f,.03f,.06f,1);}}}
static void hand(float ang,float len,float w0,float w1,float g){float dx=cosf(ang),dy=sinf(ang);int x0=CX-len-60,x1=CX+len+60,y0=CY-len-60,y1=CY+len+60;
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float rx=i-CX,ry=j-CY,t=cl((rx*dx+ry*dy)/len,0,1),d0=rx*(-dy)+ry*dx,d=hypotf(rx-dx*t*len,ry-dy*t*len),w=w0+(w1-w0)*t;
    float sh=hypotf(rx-6-dx*t*len,ry-10-dy*t*len);if(sh<w+12)px(i,j,0,0,.03f,cl((w+12-sh)/22,0,.4f));}
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float rx=i-CX,ry=j-CY,t=cl((rx*dx+ry*dy)/len,0,1),d0=rx*(-dy)+ry*dx,d=hypotf(rx-dx*t*len,ry-dy*t*len),w=w0+(w1-w0)*t;
    float a=cl(w-d+.5f,0,1);if(a>0){float u=d0/w,k=.72f+.38f*sqrtf(fmaxf(0,1-u*u))-.22f*u*(dx>0?1:-1);px(i,j,cl(1.0f*k+g,0,1),cl(.66f*k+g*.8f,0,1),cl(.16f*k+g*.3f,0,1),a);}}
  disc(CX+dx*len,CY+dy*len,w1+9,1,.2f,.26f,1);disc(CX+dx*len-4,CY+dy*len-5,(w1+9)*.35f,1,.8f,.8f,.8f);}
typedef struct{float x,y,vx,vy,a,va,s,h;}P; static P gl[260]; typedef struct{float x,y,vx,vy,t,h;}F; static F fw[4000]; static int nf=0;
static float rad(float N){return 46.f*powf(N,-.222f)<8.35f?8.35f:46.f*powf(N,-.222f);}
int main(int c,char**v){
  bg=malloc(W*H*3);fb=malloc(W*H*3);FILE*f=fopen(v[1],"rb");if(!fread(bg,1,W*H*3,f))return 1;fclose(f);FILE*o=fopen(v[2],"wb"),*e=fopen(v[3],"w");
  b[0]=(B){CX+120,CY-250,-60,0,0,.12f,0,0}; float r=rad(1),am=-1.5708f,ah=-1.5708f+2.1f,t=0,boom=-1,full=-1,shake=0,flash=0; int fr=0,last=1; const int SUB=10; const float dt=1.f/(30*SUB);
  static int head[80][80],nx[MAXN];
  for(fr=0;fr<30*34;fr++){
    for(int s=0;s<SUB;s++){ t+=dt; float T=cl((t-.3f)/15.f,0,1);
      float wm=3.6f+4.4f*T, wh=-(2.3f+2.0f*T); if(full>0&&boom<0){wm*=.25f;wh*=.25f;} if(boom<0){am+=wm*dt;ah+=wh*dt;}
      float tr=rad(n);r+=(tr-r)*dt*5; float grav=950;
      for(int i=0;i<n;i++){B*q=b+i;q->vy+=grav*dt;if(boom<0){q->vx*=.9995f;q->vy*=.9995f;}q->x+=q->vx*dt;q->y+=q->vy*dt;q->cd-=dt;q->pop*=.985f;}
      if(boom<0){ // hands
        float tgt=powf(LIMIT*1.02f,cl((t-.3f)/17.0f,0,1))*1.35f+4; int m=n;
        for(int k=0;k<2;k++){float a=k?ah:am,L=k?R*.62f:R*.9f,w=k?wh:wm,dx=cosf(a),dy=sinf(a),hw=k?17:13;
          for(int i=0;i<m;i++){B*q=b+i;float rx=q->x-CX,ry=q->y-CY,tt=cl((rx*dx+ry*dy),0,L),qx=rx-dx*tt,qy=ry-dy*tt,d=hypotf(qx,qy);
            if(d<hw+r&&d>1e-3f){float nxv=qx/d,nyv=qy/d;q->x=CX+dx*tt+nxv*(hw+r);q->y=CY+dy*tt+nyv*(hw+r);float hvx=-dy*w*tt,hvy=dx*w*tt,rv=(q->vx-hvx)*nxv+(q->vy-hvy)*nyv;
              if(rv<0){q->vx-=1.75f*rv*nxv;q->vy-=1.75f*rv*nyv;}
              if(q->cd<=0&&n<LIMIT&&n<tgt&&fabsf(rv)>15){q->cd=.42f+.3f*rf();q->pop=1;B z=*q;float an=rf()*6.283f;z.x+=cosf(an)*r*.9f;z.y+=sinf(an)*r*.9f;z.vx=-q->vx*.4f+(rf()-.5f)*420;z.vy=q->vy*.6f-140-rf()*160;z.hue=fmodf(n*.381966f+.12f,1);z.cd=.45f+.3f*rf();b[n++]=z;fprintf(e,"%.4f %d %.3f\n",t,n,(q->x-CX)/R);}}}}
        if(n>=LIMIT&&full<0){full=t;}
        if(full>0&&t-full>1.0f){boom=t;flash=1;shake=46;for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry)+20,k=700+1500*rf();b[i].vx=rx/d*k+(rf()-.5f)*500;b[i].vy=ry/d*k-500*rf()-200;b[i].pop=1;}
          for(int i=0;i<260;i++){float a=i/260.f*6.2832f,k=500+1100*rf();gl[i]=(P){CX+cosf(a)*R,CY+sinf(a)*R,cosf(a)*k,sinf(a)*k-250,rf()*6,(rf()-.5f)*18,12+34*rf(),rf()};}}
        for(int it=0;it<(n>300?3:2);it++){ float g=2*r+.5f;int G=(int)(2*R/g)+3;if(G>79)G=79;for(int i=0;i<G;i++)for(int j=0;j<G;j++)head[i][j]=-1;
          #define CELL(q) cl((q),0,G-1)
          for(int i=0;i<n;i++){int gx=CELL((b[i].x-CX+R)/g),gy=CELL((b[i].y-CY+R)/g);nx[i]=head[gx][gy];head[gx][gy]=i;}
          for(int i=0;i<n;i++){int gx=CELL((b[i].x-CX+R)/g),gy=CELL((b[i].y-CY+R)/g);for(int p=gx-1;p<=gx+1;p++)for(int q=gy-1;q<=gy+1;q++){if(p<0||q<0||p>=G||q>=G)continue;for(int j=head[p][q];j>=0;j=nx[j])if(j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-4f){float d=sqrtf(d2),ov=(2*r-d)*.5f;dx/=d;dy/=d;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;if(!it){float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){float J=-(n>200?.72f:.9f)*rv;b[i].vx-=J*dx;b[i].vy-=J*dy;b[j].vx+=J*dx;b[j].vy+=J*dy;}}}}}}
          for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry),M=R-9-r;if(d>M){rx/=d;ry/=d;b[i].x=CX+rx*M;b[i].y=CY+ry*M;float vn=b[i].vx*rx+b[i].vy*ry;if(vn>0){float k=n<40?1.82f:1.45f;b[i].vx-=k*vn*rx;b[i].vy-=k*vn*ry;}}float sp=hypotf(b[i].vx,b[i].vy);if(sp>1900){b[i].vx*=1900/sp;b[i].vy*=1900/sp;}}}
      } else { for(int i=0;i<260;i++){gl[i].vy+=1100*dt;gl[i].x+=gl[i].vx*dt;gl[i].y+=gl[i].vy*dt;gl[i].a+=gl[i].va*dt;}
        for(int i=0;i<nf;i++){fw[i].vx*=.996f;fw[i].vy=fw[i].vy*.996f+260*dt;fw[i].x+=fw[i].vx*dt;fw[i].y+=fw[i].vy*dt;fw[i].t-=dt;}
        for(int i=0;i<n;i++)if(b[i].y>1700-r&&b[i].vy>0&&b[i].x>-50&&b[i].x<W+50){b[i].y=1700-r+rf()*2;b[i].vy*=-.52f;b[i].vx*=.86f;} }
      if(boom>0){static float nextf=.15f;if(t-boom>nextf&&t-boom<3.1f&&nf<3760){float x=140+rf()*800,y=230+rf()*620,h=rf();for(int i=0;i<230;i++){float a=rf()*6.283f,k=(i%3?620:380)*(.82f+.3f*rf());fw[nf++]=(F){x,y,cosf(a)*k,sinf(a)*k,1.0f+.5f*rf(),h+(i%3?0:.12f)};}fprintf(e,"%.4f -2 %.3f\n",t,(x-540)/540);nextf+=.26f+.14f*rf();}}
      shake*=.9965f;flash*=.994f;
    }
    if(boom>0&&last>0){fprintf(e,"%.4f -1 0\n",boom);last=-1;} if(boom>0&&t-boom>4.0f)break;
    // draw
    float tens=full>0&&boom<0?(t-full):0;int sx=(int)((rf()-.5f)*(shake+tens*26)),sy=(int)((rf()-.5f)*(shake+tens*26));
    for(int y=0;y<H;y++){int yy=cl(y+sy,0,H-1);if(!sx){memcpy(fb+3*y*W,bg+3*yy*W,3*W);}else for(int x=0;x<W;x++){int xx=cl(x+sx,0,W-1);memcpy(fb+3*(y*W+x),bg+3*(yy*W+xx),3);}}
    float ox=CX,oy=CY;CX-=sx;CY-=sy;for(int i=0;i<n;i++){b[i].x-=sx;b[i].y-=sy;}
    if(boom<0){ float hot=cl((n-1200)/800.f,0,1)+tens;
      for(int y=CY-R-60;y<=CY+R+60;y++)for(int x=CX-R-60;x<=CX+R+60;x++){float d=hypotf(x-CX,y-CY);if(d<R)px(x,y,.03f+.1f*hot,.02f,.09f,.62f);}
      for(int i=0;i<60;i++){float a=i*6.2832f/60;int big=i%5==0;float r0=R+16,r1=R+(big?46:28);float lit=((i+.0f)/60.f<(float)n/LIMIT);for(float q=r0;q<r1;q+=1)disc(CX+cosf(a-1.5708f)*q,CY+sinf(a-1.5708f)*q,big?5:2.6f,1,lit?.72f:.5f,lit?.2f:.45f,lit?1:.35f);}
      hand(ah,R*.62f,20,15,.25f*hot);hand(am,R*.9f,15,11,.25f*hot);
    }
    for(int i=0;i<n;i++)ball(b[i].x,b[i].y,r,b[i].hue,b[i].pop,b[i].vx,b[i].vy);
    if(boom<0){ float hot=cl((n-1200)/800.f,0,1)+tens; if(n<220){hand(am,R*.9f,15,11,0);} disc(CX,CY,34,1,.7f,.2f,1);disc(CX,CY,22,.85f,.1f,.2f,1);disc(CX-8,CY-9,6,1,.7f,.7f,.9f);
      for(int y=CY-R-40;y<=CY+R+40;y++)for(int x=CX-R-40;x<=CX+R+40;x++){float d=hypotf(x-CX,y-CY)-R;float a=cl(7.5f-fabsf(d),0,1);if(a>0){float an=atan2f(y-CY,x-CX);float k=.75f+.25f*cosf(an*2+1.2f);px(x,y,k,k*(.86f-.5f*hot*.6f),k*(1-.8f*cl(hot,0,1)),a);}else if(fabsf(d)<34){float q=(1-fabsf(d)/34);q*=q*(.16f+.4f*hot);add(x,y,q,q*.75f,q*(1-.7f*cl(hot,0,1)));}
        if(d<-26&&d>-46){float an=atan2f(y-CY,x-CX);if(an>-2.75f&&an<-1.95f){float w=1-fabsf(an+2.35f)/.4f;add(x,y,.16f*w,.17f*w,.2f*w);}}}
      if(tens>0)for(int k=0;k<9;k++){float a=k*.7f+.3f,q=R;float x=CX+cosf(a)*q,y=CY+sinf(a)*q;for(int s=0;s<(int)(tens*70);s++){a+=(rf()-.5f)*.5f;x-=cosf(a)*5;y-=sinf(a)*5;disc(x,y,1.8f,1,1,1,.9f);}}
    } else { for(int i=0;i<260;i++){P*q=gl+i;float ca=cosf(q->a),sa=sinf(q->a);for(int y=q->y-q->s;y<=q->y+q->s;y++)for(int x=q->x-q->s;x<=q->x+q->s;x++){float u=((x-q->x)*ca+(y-q->y)*sa)/q->s,w=(-(x-q->x)*sa+(y-q->y)*ca)/q->s;if(w>-.6f&&fabsf(u)<(.7f-w)*.55f)px(x,y,.8f,.92f,1,.5f);}}
      for(int i=0;i<nf;i++)if(fw[i].t>0){float k[3];hsv(fw[i].h,.65f,1,k);float a=cl(fw[i].t,0,1);glow(fw[i].x,fw[i].y,26,k[0],k[1],k[2],.95f*a);disc(fw[i].x,fw[i].y,4.6f,1,.96f,.85f,a);} }
    if(flash>.01f)for(int i=0;i<W*H*3;i++)fb[i]+=(255-fb[i])*flash;
    CX=ox;CY=oy;for(int i=0;i<n;i++){b[i].x+=sx;b[i].y+=sy;}
    fwrite(fb,1,W*H*3,o);fprintf(e,"F %d %d %.3f %.3f\n",fr,n,shake,boom);
  }
  fclose(o);fclose(e);fprintf(stderr,"frames %d boom %.2f full %.2f n %d\n",fr,boom,full,n);return 0;}

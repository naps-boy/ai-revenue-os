// Musical ball: a smiling ball smashes bars along a glowing track shaped like something giant. usage: smash dir out.raw
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1080
#define H 1920
static float *fb,*q1,*q2; static float cx,cy,zm;
static unsigned rs=4242; static float rf(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs%100000)/100000.f;}
static float cl(float v,float a,float c){return v<a?a:v>c?c:v;}
static void hsv(float h,float s,float v,float*o){h=(h-floorf(h))*6;int i=(int)h;float f=h-i,p=v*(1-s),q=v*(1-s*f),t=v*(1-s*(1-f));float T[6][3]={{v,t,p},{q,v,p},{p,v,t},{p,q,v},{t,p,v},{v,p,q}};memcpy(o,T[i%6],12);}
static inline void px(int x,int y,const float*c,float a){float*p=fb+3*(y*W+x);p[0]+=(c[0]-p[0])*a;p[1]+=(c[1]-p[1])*a;p[2]+=(c[2]-p[2])*a;}
static void line(float x0,float y0,float x1,float y1,float w,const float*c,float al){ // screen space, round ends
  float r=w*.5f;int a=(int)(fminf(x0,x1)-r-1),b=(int)(fmaxf(x0,x1)+r+2),d=(int)(fminf(y0,y1)-r-1),e=(int)(fmaxf(y0,y1)+r+2);if(b<0||e<0||a>=W||d>=H)return;a=a<0?0:a;d=d<0?0:d;b=b>W?W:b;e=e>H?H:e;
  float dx=x1-x0,dy=y1-y0,L=dx*dx+dy*dy+1e-6f;for(int y=d;y<e;y++)for(int x=a;x<b;x++){float t=cl(((x-x0)*dx+(y-y0)*dy)/L,0,1),h=hypotf(x-x0-dx*t,y-y0-dy*t),k=cl(r-h+.5f,0,1);if(k>0)px(x,y,c,k*al);}}
static float SX(float x){return (x-cx)*zm+W*.5f;} static float SY(float y){return (y-cy)*zm+H*.53f;}
typedef struct{float x,y,nx,ny,g;}PT; typedef struct{float i,h;}BR; typedef struct{float bx,by,cx,cy,zm,broken,hit,rev,ang,ix;}FR; typedef struct{float x,y,vx,vy,t,h,s;}P;
static void*rd(const char*d,const char*n,int*c,int sz){char p[400];sprintf(p,"%s/%s",d,n);FILE*f=fopen(p,"rb");fseek(f,0,2);long l=ftell(f);rewind(f);void*m=malloc(l);if(!fread(m,1,l,f))exit(1);fclose(f);*c=l/sz;return m;}
static void el(float x,float y,float rx,float ry,const float*c,float al){float X=SX(x),Y=SY(y),a=rx*zm,b=ry*zm;if(b<.5f)return;for(int j=fmaxf(0,Y-b-1);j<=fminf(H-1,Y+b+1);j++)for(int i=fmaxf(0,X-a-1);i<=fminf(W-1,X+a+1);i++){float d=hypotf((i-X)/a,(j-Y)/b),k=cl((1-d)*fminf(a,b)+.5f,0,1);if(k>0)px(i,j,c,k*al);}}
static void cv(float x0,float y0,float xc,float yc,float x1,float y1,float w,const float*c){float px0=x0,py0=y0;for(int i=1;i<=18;i++){float t=i/18.f,x=(1-t)*(1-t)*x0+2*t*(1-t)*xc+t*t*x1,y=(1-t)*(1-t)*y0+2*t*(1-t)*yc+t*t*y1;line(SX(px0),SY(py0),SX(x),SY(y),w*zm,c,1);px0=x;py0=y;}}
// the giant cat sleeps until the last bar breaks, then wakes up
static void catface(float t,float rev,float bx,float by){float w=cl((rev-.45f)*7,0,1);float pop=w*(1+.35f*expf(-5*(rev-.55f))*sinf((rev-.55f)*22)*(rev>.55f));float ln[3]={.62f,.55f,.85f},wh[3]={1,1,1},ir[3]={.45f,1,.42f},dk[3]={.03f,.02f,.06f},pk[3]={1,.50f,.66f};float br=12*sinf(t*2.4f)*(1-w);
  for(int s=-1;s<=1;s+=2){float ex=s*600,ey=-60+br;if(w<=.02f)cv(ex-250,ey,ex,ey+190,ex+250,ey,44,ln);else{el(ex,ey,300*(.8f+.2f*pop),330*pop,wh,1);el(ex,ey+15,235*(.8f+.2f*pop),265*pop,ir,1);float d=hypotf(bx-ex,by-ey)+1;el(ex+(bx-ex)/d*60,ey+15+(by-ey)/d*60,110*pop,205*pop,dk,1);el(ex-85,ey-115,58*pop,68*pop,wh,1);}
    for(int k=-1;k<=1;k++)line(SX(s*640),SY(390+k*95+br),SX(s*1120),SY(340+k*190+br),24*zm,ln,.9f);el(s*830,300+br,130,75,pk,.25f+.45f*w);}
  float nx_[3]={-95,95,0};(void)nx_;el(0,300+br,105,70,pk,1);if(w>.5f){el(0,560,150*pop,170*pop,dk,1);el(0,665,85*pop,48*pop,pk,1);}else{cv(0,370+br,-70,520+br,-210,440+br,34,ln);cv(0,370+br,70,520+br,210,440+br,34,ln);}
  if(w<.02f&&zm<.55f)for(int k=0;k<3;k++){float q=fmodf(t*.55f+k/3.f,1),x=150+q*420,y=-1230-q*640,z=70+110*q;float al=sinf(q*3.14159f)*cl((.55f-zm)*8,0,1);line(SX(x-z),SY(y-z),SX(x+z),SY(y-z),26*zm,ln,al);line(SX(x+z),SY(y-z),SX(x-z),SY(y+z),26*zm,ln,al);line(SX(x-z),SY(y+z),SX(x+z),SY(y+z),26*zm,ln,al);}}
int main(int c,char**v){int cat=c>3;int np,nb,nf;PT*p=rd(v[1],"path.bin",&np,sizeof(PT));BR*b=rd(v[1],"bars.bin",&nb,sizeof(BR));FR*F=rd(v[1],"frames.bin",&nf,sizeof(FR));FILE*o=fopen(v[2],"wb");
  fb=malloc(W*H*12);q1=malloc(W/4*(H/4)*12);q2=malloc(W/4*(H/4)*12);unsigned char*out=malloc(W*H*3);static P ps[9000];int n=0;int last=0;float HW=95;static float tx[14],ty[14];int tn=0;
  for(int f=0;f<nf;f++){FR*r=F+f;cx=r->cx;cy=r->cy;zm=r->zm;if(cat)for(int y=0;y<H;y++){float q=y/(float)H;for(int x=0;x<W;x++){float*p_=fb+3*(y*W+x);float u=1-.55f*fabsf(x-540.f)/540;p_[0]=(.050f+.075f*q)*u;p_[1]=(.028f+.020f*q)*u;p_[2]=(.125f+.070f*q)*u;}}else memset(fb,0,W*H*12);
    int br=(int)r->broken;for(int k=last;k<br;k++){PT*q=p+(int)b[k].i;int m=br-last>40?3:br-last>12?6:14;for(int j=0;j<m&&n<9000;j++){float u=(rf()*2-1)*HW,a=rf()*6.283f,s=120+520*rf();float dx=q->ny,dy=-q->nx;ps[n++]=(P){q->x+q->nx*u,q->y+q->ny*u,cosf(a)*s*.7f+dx*160,sinf(a)*s*.7f+dy*160,.5f+.6f*rf(),b[k].h,4+7*rf()};}}
    last=br;
    // walls: dim white ahead, rainbow once passed
    float lw=cl(5.5f*zm,2.6f,9);int st=zm>.7f?6:12;
    for(int i=0;i+st<np;i+=st){if(p[i].g>.5f||p[i+st].g>.5f)continue;float X=SX(p[i].x),Y=SY(p[i].y),m=HW*zm*2+60;if(X<-m||X>W+m||Y<-m||Y>H+m)continue;float col[3];int done=i<r->ix;if(done){hsv((float)i/np*2.2f+.02f+r->rev*.35f,.72f,1,col);}else{col[0]=.80f;col[1]=.82f;col[2]=.9f;}
      if(done&&r->rev>0){float co[3];for(int k=0;k<3;k++)co[k]=col[k]*(.55f+.25f*sinf(r->rev*9-i*.004f));line(X,Y,SX(p[i+st].x),SY(p[i+st].y),HW*2*zm*r->hit*.0f+HW*1.55f*zm,co,.55f*cl(r->rev*3,0,1));}
      for(int s=-1;s<=1;s+=2)line(SX(p[i].x+s*HW*p[i].nx),SY(p[i].y+s*HW*p[i].ny),SX(p[i+st].x+s*HW*p[i+st].nx),SY(p[i+st].y+s*HW*p[i+st].ny),lw,col,done?1:.72f);}
    if(cat)catface(f/30.f,r->rev,r->bx,r->by);
    // bars still standing
    for(int k=br;k<nb;k++){PT*q=p+(int)b[k].i;float X=SX(q->x),Y=SY(q->y),m=HW*zm+20;if(X<-m||X>W+m||Y<-m||Y>H+m)continue;float col[3];hsv(b[k].h,.85f,1,col);float gp=k+1<nb?fabsf(b[k+1].i-b[k].i)*4*zm:9,w=cl(gp*.62f,1.5f,10*zm);line(SX(q->x+q->nx*HW*.96f),SY(q->y+q->ny*HW*.96f),SX(q->x-q->nx*HW*.96f),SY(q->y-q->ny*HW*.96f),w,col,1);}
    for(int i=0;i<n;i++){P*q=ps+i;q->x+=q->vx/30;q->y+=q->vy/30;q->vx*=.95f;q->vy=q->vy*.95f+14;q->t-=1/30.f;if(q->t<=0){ps[i--]=ps[--n];continue;}float col[3];hsv(q->h,.6f,1,col);float s=q->s*zm*.5f,X=SX(q->x),Y=SY(q->y),k=.022f;line(X,Y,X-q->vx*k*zm,Y-q->vy*k*zm,s*1.3f,col,cl(q->t*2,0,1));}
    // ball with trail
    if(r->rev<=0||1){for(int i=13;i>0;i--){tx[i]=tx[i-1];ty[i]=ty[i-1];}tx[0]=r->bx;ty[0]=r->by;if(tn<14)tn++;for(int i=tn-1;i>0;i--){float col[3]={1,.62f,.15f};if(hypotf(tx[i]-tx[i-1],ty[i]-ty[i-1])<700)line(SX(tx[i]),SY(ty[i]),SX(tx[i-1]),SY(ty[i-1]),70*zm*(1-i/14.f),col,.16f*(1-i/14.f));}}
    // bloom
    int w4=W/4,h4=H/4;for(int y=0;y<h4;y++)for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float s=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)s+=fb[3*((y*4+j)*W+x*4+i)+k];q1[3*(y*w4+x)+k]=s/16;}
    for(int pass=0;pass<3;pass++){int R=7;for(int y=0;y<h4;y++)for(int k=0;k<3;k++){float s=0;for(int x=-R;x<w4;x++){if(x+R<w4)s+=q1[3*(y*w4+x+R)+k];if(x-R-1>=0)s-=q1[3*(y*w4+x-R-1)+k];if(x>=0)q2[3*(y*w4+x)+k]=s/(2*R+1);}}
      for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float s=0;for(int y=-R;y<h4;y++){if(y+R<h4)s+=q2[3*((y+R)*w4+x)+k];if(y-R-1>=0)s-=q2[3*((y-R-1)*w4+x)+k];if(y>=0)q1[3*(y*w4+x)+k]=s/(2*R+1);}}}
    for(int y=0;y<H;y++){float fy=cl((y-1.5f)/4,0,h4-1.01f);int iy=fy;fy-=iy;for(int x=0;x<W;x++){float fx=cl((x-1.5f)/4,0,w4-1.01f);int ix=fx;fx-=ix;for(int k=0;k<3;k++){float*a=q1+3*(iy*w4+ix)+k,*d=a+3*w4;fb[3*(y*W+x)+k]+=.75f*((a[0]*(1-fx)+a[3]*fx)*(1-fy)+(d[0]*(1-fx)+d[3]*fx)*fy);}}}
    {float R=46*fmaxf(zm,.62f)*(1+.10f*r->hit),X=SX(r->bx),Y=SY(r->by);for(int y=Y-R-3;y<=Y+R+3;y++)for(int x=X-R-3;x<=X+R+3;x++){if(x<0||y<0||x>=W||y>=H)continue;float dx=(x-X)/R,dy=(y-Y)/R,d=hypotf(dx,dy),a=cl((1-d)*R+.5f,0,1);if(a<=0)continue;float nz=sqrtf(fmaxf(0,1-d*d)),k=.55f+.6f*cl(-.4f*dx-.6f*dy+.6f*nz,0,1),s=powf(cl(-.42f*dx-.55f*dy+.72f*nz,0,1),24)*.8f;float col[3]={cl(1*k+s,0,1),cl(.66f*k+s,0,1),cl(.12f*k+s,0,1)};px(x,y,col,a);}
      float wh[3]={1,1,1},dk[3]={.07f,.04f,.08f},ex=cosf(r->ang)*.10f*R,ey=sinf(r->ang)*.10f*R;for(int s=-1;s<=1;s+=2){float ax=X+s*.32f*R+ex,ay=Y-.14f*R+ey;line(ax,ay-.09f*R,ax,ay+.09f*R,.40f*R,wh,1);line(ax+ex*.7f,ay-.03f*R+ey*.5f,ax+ex*.7f,ay+.06f*R+ey*.5f,.22f*R,dk,1);}
      for(int q=-7;q<7;q++){float a=q/7.f,b2=(q+1)/7.f,op=1+.5f*r->hit;line(X+a*.27f*R+ex,Y+(.42f-.16f*a*a*op)*R+ey,X+b2*.27f*R+ex,Y+(.42f-.16f*b2*b2*op)*R+ey,.09f*R,dk,1);}}
    for(int i=0;i<W*H*3;i++)out[i]=(unsigned char)(cl(fb[i],0,1)*255+.5f);fwrite(out,1,W*H*3,o);}
  return 0;}

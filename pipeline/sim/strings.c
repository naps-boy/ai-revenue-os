// Country string battle: every wall bounce ties a string, touching a rival's string cuts it, no strings = out. usage: strings dir out.raw|- seed
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1080
#define H 1920
#define NB 6
#define MS 220
#define TX 256
#ifndef NS0
#define NS0 18
#define SPR .04f
#define CCD .07f
#define SPD 620
#endif
static float *fb,*q1,*q2; static const float CX=540,CY=1040,R=486,BR=43;
static unsigned rs=1,r2=77; static float rf(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs%100000)/100000.f;} static float rg(){r2^=r2<<13;r2^=r2>>17;r2^=r2<<5;return (r2%100000)/100000.f;}
static float cl(float v,float a,float c){return v<a?a:v>c?c:v;}
static const float C[NB][3]={{1,.84f,.10f},{1,.52f,.12f},{.10f,.80f,.36f},{.22f,.48f,1},{.96f,.12f,.20f},{.95f,.93f,1}};
typedef struct{float x,y,vx,vy,cd,pop,cc;int on,ns;float sx[MS],sy[MS],sb[MS];}B; static B b[NB];
typedef struct{float x0,y0,x1,y1,t;int c;}CUT; static CUT cu[4000];static int nc=0; typedef struct{float x,y,vx,vy,t,s;int c;}P; static P ps[6000];static int np=0;
static inline void px(int x,int y,const float*c,float a){float*p=fb+3*(y*W+x);p[0]+=(c[0]-p[0])*a;p[1]+=(c[1]-p[1])*a;p[2]+=(c[2]-p[2])*a;}
static void line(float x0,float y0,float x1,float y1,float w,const float*c,float al){float r=w*.5f;float dx=x1-x0,dy=y1-y0,L=dx*dx+dy*dy+1e-6f,len=sqrtf(L);int steep=fabsf(dy)>fabsf(dx);
  if(steep){int a=fmaxf(0,fminf(y0,y1)-r-1),e=fminf(H-1,fmaxf(y0,y1)+r+1);float m=(r+1)*len/(fabsf(dy)+1e-6f);for(int y=a;y<=e;y++){float xc=x0+dx*cl((y-y0)/dy,0,1);for(int x=fmaxf(0,xc-m-1);x<=fminf(W-1,xc+m+1);x++){float t=cl(((x-x0)*dx+(y-y0)*dy)/L,0,1),k=cl(r-hypotf(x-x0-dx*t,y-y0-dy*t)+.5f,0,1);if(k>0)px(x,y,c,k*al);}}}
  else{int a=fmaxf(0,fminf(x0,x1)-r-1),e=fminf(W-1,fmaxf(x0,x1)+r+1);float m=(r+1)*len/(fabsf(dx)+1e-6f);for(int x=a;x<=e;x++){float yc=y0+dy*(fabsf(dx)<1e-5f?0:cl((x-x0)/dx,0,1));for(int y=fmaxf(0,yc-m-1);y<=fminf(H-1,yc+m+1);y++){float t=cl(((x-x0)*dx+(y-y0)*dy)/L,0,1),k=cl(r-hypotf(x-x0-dx*t,y-y0-dy*t)+.5f,0,1);if(k>0)px(x,y,c,k*al);}}}}
static unsigned char*tex; static void flag(int k,float X,float Y,float r,float dim,float al){for(int y=Y-r-1;y<=Y+r+1;y++)for(int x=X-r-1;x<=X+r+1;x++){if(x<0||y<0||x>=W||y>=H)continue;float dx=(x-X)/r,dy=(y-Y)/r,d=hypotf(dx,dy),a=cl((1-d)*r+.5f,0,1);if(a<=0)continue;float u=cl((dx+1)*.5f*TX-.5f,0,TX-1.01f),v=cl((dy+1)*.5f*TX-.5f,0,TX-1.01f);int i=u,j=v;u-=i;v-=j;float c[3];for(int q=0;q<3;q++){unsigned char*t=tex+3*(k*TX*TX+j*TX+i)+q;c[q]=((t[0]*(1-u)+t[3]*u)*(1-v)+(t[3*TX]*(1-u)+t[3*TX+3]*u)*v)/255;}
    float nz=sqrtf(fmaxf(0,1-d*d)),l=.74f+.30f*nz,s=.35f*powf(cl(-.42f*dx-.55f*dy+.72f*nz,0,1),18);float g=(c[0]+c[1]+c[2])/3;for(int q=0;q<3;q++){c[q]=cl(c[q]*l+s,0,1);c[q]=(c[q]*(1-dim)+g*.30f*dim);}px(x,y,c,a*al);}}
static void ring(float X,float Y,float r,float w,const float*c,float al){for(int y=fmaxf(0,Y-r-w-1);y<=fminf(H-1,Y+r+w+1);y++)for(int x=fmaxf(0,X-r-w-1);x<=fminf(W-1,X+r+w+1);x++){float a=cl(w*.5f-fabsf(hypotf(x-X,y-Y)-r)+.5f,0,1);if(a>0)px(x,y,c,a*al);}}
static void bloom(){int w4=W/4,h4=H/4;for(int y=0;y<h4;y++)for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float s=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)s+=fb[3*((y*4+j)*W+x*4+i)+k];q1[3*(y*w4+x)+k]=s/16;}
  for(int pass=0;pass<3;pass++){int Q=6;for(int y=0;y<h4;y++)for(int k=0;k<3;k++){float s=0;for(int x=-Q;x<w4;x++){if(x+Q<w4)s+=q1[3*(y*w4+x+Q)+k];if(x-Q-1>=0)s-=q1[3*(y*w4+x-Q-1)+k];if(x>=0)q2[3*(y*w4+x)+k]=s/(2*Q+1);}}for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float s=0;for(int y=-Q;y<h4;y++){if(y+Q<h4)s+=q2[3*((y+Q)*w4+x)+k];if(y-Q-1>=0)s-=q2[3*((y-Q-1)*w4+x)+k];if(y>=0)q1[3*(y*w4+x)+k]=s/(2*Q+1);}}}
  for(int y=0;y<H;y++){float fy=cl((y-1.5f)/4,0,h4-1.01f);int iy=fy;fy-=iy;for(int x=0;x<W;x++){float fx=cl((x-1.5f)/4,0,w4-1.01f);int ix=fx;fx-=ix;for(int k=0;k<3;k++){float*a=q1+3*(iy*w4+ix)+k,*d=a+3*w4;fb[3*(y*W+x)+k]+=.8f*((a[0]*(1-fx)+a[3]*fx)*(1-fy)+(d[0]*(1-fx)+d[3]*fx)*fy);}}}}
int main(int c,char**v){char p[400];sprintf(p,"%s/ev_%s.txt",v[1],v[3]);FILE*e=fopen(p,"w");int draw=v[2][0]!='-';FILE*o=draw?fopen(v[2],"wb"):0;rs=7919u*atoi(v[3])+13;for(int i=0;i<30;i++)rf();
  if(draw){fb=malloc(W*H*12);q1=malloc(W*H);q2=malloc(W*H);tex=malloc(NB*TX*TX*3);sprintf(p,"%s/flags.rgb",v[1]);FILE*f=fopen(p,"rb");if(!fread(tex,1,NB*TX*TX*3,f))return 1;fclose(f);}
  unsigned char*out=draw?malloc(W*H*3):0; const float SP=SPD; int perm[NB];for(int i=0;i<NB;i++)perm[i]=i;for(int i=NB-1;i>0;i--){int j=rf()*(i+1);int t=perm[i];perm[i]=perm[j];perm[j]=t;}
  for(int k=0;k<NB;k++){float a=6.2832f*k/NB-1.5708f;B*q=b+perm[k];q->x=CX+cosf(a)*R*.62f;q->y=CY+sinf(a)*R*.62f;float d=a+(rf()-.5f)*2.4f;q->vx=cosf(d)*SP;q->vy=sinf(d)*SP;q->on=1;q->ns=NS0;q->cd=0;q->pop=0;for(int i=0;i<NS0;i++){float g=a+(i-(NS0-1)*.5f)*SPR;q->sx[i]=CX+cosf(g)*R;q->sy[i]=CY+sinf(g)*R;q->sb[i]=-1;}}
  int alive=NB,win=-1;float t=0,tw=-1,flash=0;const int SUB=8;const float dt=1.f/(30*SUB);
  for(int f=0;f<30*60;f++){for(int s=0;s<SUB;s++){t+=dt;flash*=.975f;for(int k=0;k<NB;k++){B*q=b+k;q->pop*=.985f;if(!q->on)continue;if(win>=0){q->x+=(CX-q->x)*dt*4;q->y+=(CY-q->y)*dt*4;continue;}if(t<.35f)continue;q->x+=q->vx*dt;q->y+=q->vy*dt;q->cd-=dt;q->cc-=dt;
        float rx=q->x-CX,ry=q->y-CY,d=hypotf(rx,ry);if(d>R-BR){rx/=d;ry/=d;q->x=CX+rx*(R-BR);q->y=CY+ry*(R-BR);float vn=q->vx*rx+q->vy*ry;if(vn>0){q->vx-=2*vn*rx;q->vy-=2*vn*ry;float a=atan2f(q->vy,q->vx)+(rf()-.5f)*.5f;q->vx=cosf(a)*SP;q->vy=sinf(a)*SP;if(q->cd<=0&&q->ns<MS){q->cd=.12f;q->sx[q->ns]=CX+rx*R;q->sy[q->ns]=CY+ry*R;q->sb[q->ns++]=t;q->pop=1;fprintf(e,"B %.4f %d %d\n",t,k,q->ns);}}}}
      if(win>=0)continue;
      for(int i=0;i<NB;i++)for(int j=i+1;j<NB;j++)if(b[i].on&&b[j].on){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d=hypotf(dx,dy);if(d<2*BR&&d>1e-3f){dx/=d;dy/=d;float ov=(2*BR-d)*.5f;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){b[i].vx+=rv*dx;b[i].vy+=rv*dy;b[j].vx-=rv*dx;b[j].vy-=rv*dy;for(int m=0;m<2;m++){B*q=m?b+j:b+i;float h=hypotf(q->vx,q->vy)+1e-3f;if(h<60){float a=rf()*6.283f;q->vx=cosf(a)*SP;q->vy=sinf(a)*SP;}else{q->vx*=SP/h;q->vy*=SP/h;}}fprintf(e,"H %.4f %d %d\n",t,i,j);}}}
      for(int k=0;k<NB;k++){B*q=b+k;if(!q->on||q->cc>0)continue;for(int j=0;j<NB;j++){B*w=b+j;if(j==k||!w->on||q->cc>0)continue;for(int i=0;i<w->ns;i++){float x0=w->sx[i],y0=w->sy[i],dx=w->x-x0,dy=w->y-y0,L=dx*dx+dy*dy+1e-3f,u=cl(((q->x-x0)*dx+(q->y-y0)*dy)/L,0,1);float len=sqrtf(L);if(u*len>len-BR*3.2f)continue;if(hypotf(q->x-x0-dx*u,q->y-y0-dy*u)<BR*.72f){if(nc<4000)cu[nc++]=(CUT){x0,y0,w->x,w->y,.35f,j};fprintf(e,"C %.4f %d %d %d\n",t,k,j,w->ns-1);q->cc=CCD;w->ns--;w->sx[i]=w->sx[w->ns];w->sy[i]=w->sy[w->ns];w->sb[i]=w->sb[w->ns];break;}}
          if(w->ns==0){w->on=0;alive--;fprintf(e,"X %.4f %d %d\n",t,j,k);flash=1;for(int z=0;z<90&&np<6000;z++){float a=rg()*6.283f,h=120+720*rg();ps[np++]=(P){w->x+cosf(a)*BR*rg(),w->y+sinf(a)*BR*rg(),cosf(a)*h,sinf(a)*h,.7f+.7f*rg(),5+12*rg(),j};}if(alive==1){win=k;tw=t;fprintf(e,"W %.4f %d 0\n",t,k);}}}}
      }
    fprintf(e,"F %d",f);for(int k=0;k<NB;k++)fprintf(e," %d",b[k].on?b[k].ns:0);fprintf(e,"\n");if(win>=0&&t-tw>3.3f)break;if(!draw)continue;
    memset(fb,0,W*H*12);float wt=win>=0?t-tw:0;float wh[3]={.95f,.95f,1};
    if(win>=0){int N=150;int m=N*cl((wt-.35f)/1.5f,0,1);for(int i=0;i<m;i++){float a=-1.5708f+6.2832f*i/N;line(CX+cosf(a)*R,CY+sinf(a)*R,b[win].x,b[win].y,2.4f,C[win],.80f+.2f*sinf(i*.35f-wt*8));}}
    for(int k=0;k<NB;k++)if(b[k].on)for(int i=0;i<b[k].ns;i++){float g=cl(1-(t-b[k].sb[i])*2.5f,0,1);float cc[3];for(int q=0;q<3;q++)cc[q]=C[k][q]+(1-C[k][q])*g;line(b[k].sx[i],b[k].sy[i],b[k].x,b[k].y,b[k].ns<4?4.2f:3.0f+2*g,cc,win>=0?cl(1-wt*2,0,1):.92f);}
    for(int i=0;i<nc;i++){CUT*q=cu+i;q->t-=1/30.f;if(q->t<=0){cu[i--]=cu[--nc];continue;}float k=1-q->t/.35f;float mx=(q->x0+q->x1)/2,my=(q->y0+q->y1)/2;line(q->x0,q->y0,mx+(q->x0-mx)*k,my+(q->y0-my)*k+30*k*k,2.4f,C[q->c],(1-k)*.8f);line(q->x1,q->y1,mx+(q->x1-mx)*k,my+(q->y1-my)*k+30*k*k,2.4f,C[q->c],(1-k)*.8f);}
    ring(CX,CY,R,5.5f,wh,1);
    for(int i=0;i<np;i++){P*q=ps+i;q->x+=q->vx/30;q->y+=q->vy/30;q->vx*=.94f;q->vy=q->vy*.94f+18;q->t-=1/30.f;if(q->t<=0){ps[i--]=ps[--np];continue;}line(q->x,q->y,q->x-q->vx*.02f,q->y-q->vy*.02f,q->s,C[q->c],cl(q->t*1.6f,0,1));}
    for(int k=0;k<NB;k++)if(b[k].on)ring(b[k].x,b[k].y,BR*(win>=0?1+.9f*cl(wt*1.6f,0,1):1)+3,7,C[k],.9f);
    bloom();
    for(int k=0;k<NB;k++)if(b[k].on){float r=BR*(1+.10f*b[k].pop)*(win>=0?1+.9f*cl(wt*1.6f,0,1):1);flag(k,b[k].x,b[k].y,r,0,1);ring(b[k].x,b[k].y,r+1,4,b[k].ns<4&&win<0&&((int)(t*8)&1)?wh:C[k],1);}
    if(win>=0&&wt>.7f){float y=b[win].y-BR*1.9f-6-40*(1-cl((wt-.7f)*5,0,1)),X=b[win].x,g[3]={1,.80f,.22f},g2[3]={1,.93f,.6f},al=cl((wt-.7f)*5,0,1);for(int m=-1;m<=1;m++){for(float q=0;q<1;q+=.03f)line(X+m*34-19*(1-q),y-q*46,X+m*34+19*(1-q),y-q*46,3,g,al);line(X+m*34,y-52,X+m*34,y-51,14,g2,al);}line(X-50,y+2,X+50,y+2,16,g,al);}
    for(int k=0;k<NB;k++){float X=540+(k-2.5f)*132,r=win==k?56:46;flag(k,X,330,r,b[k].on?0:.92f,b[k].on?1:.6f);if(b[k].on)ring(X,330,r+2,5,C[k],1);}
    if(flash>.02f)for(int i=0;i<W*H*3;i++)fb[i]+=.12f*flash*(1-cl(fb[i],0,1));
    for(int i=0;i<W*H*3;i++)out[i]=(unsigned char)(cl(fb[i],0,1)*255+.5f);fwrite(out,1,W*H*3,o);}
  fclose(e);if(o)fclose(o);return 0;}

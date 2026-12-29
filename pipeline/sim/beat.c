// A dark metal heart beats at one steady pace; every ball the beat touches becomes two. usage: beat bg.rgb out.raw|- events seed limit reach
#define main clock_main
#include "clockboom.c"
#undef main
static float hx[72],hy[72],hr[361];
static float HS=9.6f;
static void heartpoly(float s,float*X,float*Y){for(int i=0;i<72;i++){float a=6.2832f*i/72,q=sinf(a);X[i]=CX+s*16*q*q*q;Y[i]=CY-s*(13*cosf(a)-5*cosf(2*a)-2*cosf(3*a)-cosf(4*a)+2.2f);}}
static void initr(){for(int d=0;d<=360;d++)hr[d]=0;for(int i=0;i<7200;i++){float a=6.2832f*i/7200,q=sinf(a),x=16*q*q*q,y=-(13*cosf(a)-5*cosf(2*a)-2*cosf(3*a)-cosf(4*a)+2.2f);int d=((int)(atan2f(y,x)*57.2958f)+360)%360;float r=hypotf(x,y);if(r>hr[d])hr[d]=r;}for(int k=0;k<4;k++)for(int d=0;d<360;d++)if(hr[d]<=0)hr[d]=fmaxf(hr[(d+359)%360],hr[(d+1)%360]);hr[360]=hr[0];}
static float hrad(float dx,float dy){float a=atan2f(dy,dx)*57.2958f;if(a<0)a+=360;int i=(int)a;if(i>359)i=359;a-=i;return hr[i]*(1-a)+hr[i+1]*a;}
static void heart(float s,float g){heartpoly(s,hx,hy);float y0=1e9,y1=-1e9;for(int i=0;i<72;i++){y0=fminf(y0,hy[i]);y1=fmaxf(y1,hy[i]);}
  glow(CX,CY,s*30,1,.10f,.16f,.10f+.55f*g);
  for(int y=y0-1;y<=y1+1;y++)for(int x=CX-s*17;x<=CX+s*17;x++){float dx=x-CX,dy=y-CY,d=hypotf(dx,dy)+1e-3f,R0=hrad(dx,dy)*s,e=R0-d;float a=cl(e+.5f,0,1);if(a<=0)continue;float n=d/R0,l=.30f+.16f*(-dx-dy*1.2f)/(s*16)+.10f*sinf(y*.9f)*.12f;float m=cl(1-e/(s*.95f),0,1);float r=l*.86f+(1.0f*(.75f+.25f*g))*m+.55f*g*(1-n),gg=l*.88f+(.13f+.5f*g*g)*m,b=l*1.0f+(.18f+.45f*g*g)*m;
    float sp=.35f*powf(cl(1-hypotf(dx/(s*16)+.42f,dy/(s*16)+.48f)*2.6f,0,1),1.4f);px(x,y,cl(r+sp,0,1),cl(gg+sp,0,1),cl(b+sp,0,1),a);}
  float ey=CY-s*1.4f;for(int k=-1;k<=1;k+=2){if(g>.45f){for(float q=-1;q<=1;q+=.06f)disc(CX+k*s*4.6f+q*s*1.5f,ey+fabsf(q)*s*.9f-s*.4f,s*.36f,1,.92f,.9f,1);}else{ell(CX+k*s*4.6f,ey,s*1.35f,s*1.8f,1,.95f,.93f);ell(CX+k*s*4.6f,ey+s*.25f,s*.72f,s*1.05f,.10f,.05f,.10f);disc(CX+k*s*4.6f-s*.3f,ey-s*.4f,s*.3f,1,1,1,1);}}
  for(float q=-1;q<=1;q+=.05f)disc(CX+q*s*2.2f,ey+s*4.0f-q*q*s*1.0f,s*.30f,1,.92f,.9f,1);}
int main(int c,char**v){int draw=v[2][0]!='-';bg=malloc(W*H*3);fb=malloc(W*H*3);if(draw){FILE*f=fopen(v[1],"rb");if(!fread(bg,1,W*H*3,f))return 1;fclose(f);}FILE*o=draw?fopen(v[2],"wb"):0,*e=fopen(v[3],"w");int seed=atoi(v[4]),LIM=atoi(v[5]);float REACH=atof(v[6]);rs=7919u*seed+5;for(int i=0;i<20;i++)rf();initr();CY=1050;
  static int bid[MAXN];b[0]=(B){CX-300,CY-250,150,-40,0,.12f,0,0};n=1;for(int i=0;i<MAXN;i++)bid[i]=-1;float r=44,t=0,boom=-1,full=-1,shake=0,flash=0;const int SUB=10;const float dt=1.f/(30*SUB),PER=1.1f;int last=1;static int head[80][80],nx[MAXN];static B keep[MAXN];int beat=-1;
  for(int fr=0;fr<30*50;fr++){float bs=1,wv=-1,g=0;
    for(int s=0;s<SUB;s++){t+=dt;float ph=fmodf(t+.45f,PER);int bn=(int)((t+.45f)/PER);g=ph<.05f?ph/.05f:expf(-(ph-.05f)*7);if(boom>0&&t-boom>.1f)g*=.6f;bs=1+.24f*g;wv=ph<.34f?ph/.34f:-1;
      if(bn!=beat){beat=bn;fprintf(e,"P %.4f %d\n",t,n);}
      float tr=46*powf(n,-.192f);r+=(tr-r)*dt*5;
      if(boom<0){float WR=wv>=0?(hr[270]*HS*.9f)+(REACH-hr[270]*HS*.9f)*wv:-1;int m=n;
        for(int i=0;i<n;i++){B*q=b+i;float rx=q->x-CX,ry=q->y-CY,d=hypotf(rx,ry)+1e-3f;float pull=n<30?520:420;q->vx-=rx/d*pull*dt;q->vy-=ry/d*pull*dt;q->vx+=-ry/d*70*dt;q->vy+=rx/d*70*dt;q->vx*=.9994f;q->vy*=.9994f;q->x+=q->vx*dt;q->y+=q->vy*dt;q->pop*=.985f;}
        for(int i=0;i<m;i++){B*q=b+i;float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy)+1e-3f,Rh=hrad(dx,dy)*HS*bs;dx/=d;dy/=d;if(d<Rh+r){q->x=CX+dx*(Rh+r);q->y=CY+dy*(Rh+r);float vn=q->vx*dx+q->vy*dy;if(vn<0){q->vx-=1.75f*vn*dx;q->vy-=1.75f*vn*dy;}if(ph<.06f){q->vx+=dx*9;q->vy+=dy*9;}}
          if(WR>0&&d-r<WR&&bid[i]!=bn&&n<LIM){bid[i]=bn;q->pop=1;float push=300*(1-wv*.6f);q->vx+=dx*push;q->vy+=dy*push;B z=*q;float an=rf()*6.283f;z.x+=cosf(an)*r;z.y+=sinf(an)*r;z.vx+=(rf()-.5f)*220;z.vy+=(rf()-.5f)*220;z.hue=fmodf(n*.381966f+.12f,1);bid[n]=bn;b[n++]=z;fprintf(e,"S %.4f %d\n",t,n);}}
        if(n>=LIM&&full<0)full=t;
        if(full>0&&t-full>.35f&&ph<.02f){boom=t;flash=1;shake=40;fprintf(e,"X %.4f %d\n",t,n);for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry)+20,k=600+1300*rf();b[i].vx=rx/d*k+(rf()-.5f)*400;b[i].vy=ry/d*k-400*rf()-150;b[i].pop=1;}for(int i=0;i<260;i++){float a=i/260.f*6.2832f,k=500+1000*rf();gl[i]=(P){CX+cosf(a)*R,CY+sinf(a)*R,cosf(a)*k,sinf(a)*k-250,rf()*6,(rf()-.5f)*18,12+34*rf(),rf()};}}
        for(int it=0;it<3;it++){float G0=2*r+.5f;int G=(int)(2*R/G0)+3;if(G>79)G=79;for(int i=0;i<G;i++)for(int j=0;j<G;j++)head[i][j]=-1;
          for(int i=0;i<n;i++){int gx=cl((b[i].x-CX+R)/G0,0,G-1),gy=cl((b[i].y-CY+R)/G0,0,G-1);nx[i]=head[gx][gy];head[gx][gy]=i;}
          for(int i=0;i<n;i++){int gx=cl((b[i].x-CX+R)/G0,0,G-1),gy=cl((b[i].y-CY+R)/G0,0,G-1);for(int p=gx-1;p<=gx+1;p++)for(int q=gy-1;q<=gy+1;q++){if(p<0||q<0||p>=G||q>=G)continue;for(int j=head[p][q];j>=0;j=nx[j])if(j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-4f){float d=sqrtf(d2),ov=(2*r-d)*.5f;dx/=d;dy/=d;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;if(!it){float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){float J=-.72f*rv;b[i].vx-=J*dx;b[i].vy-=J*dy;b[j].vx+=J*dx;b[j].vy+=J*dy;}}}}}}
          for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry),M=R-9-r;if(d>M){rx/=d;ry/=d;b[i].x=CX+rx*M;b[i].y=CY+ry*M;float vn=b[i].vx*rx+b[i].vy*ry;if(vn>0){b[i].vx-=1.7f*vn*rx;b[i].vy-=1.7f*vn*ry;}}float sp=hypotf(b[i].vx,b[i].vy);if(sp>1100){b[i].vx*=1100/sp;b[i].vy*=1100/sp;}}}
      }else{for(int i=0;i<260;i++){gl[i].vy+=1100*dt;gl[i].x+=gl[i].vx*dt;gl[i].y+=gl[i].vy*dt;gl[i].a+=gl[i].va*dt;}for(int i=0;i<n;i++){b[i].vy+=950*dt;b[i].x+=b[i].vx*dt;b[i].y+=b[i].vy*dt;b[i].pop*=.985f;}}
      shake*=.9965f;flash*=.994f;}
    fprintf(e,"F %d %d %.3f\n",fr,n,boom);if(boom>0&&t-boom>2.6f)break;if(!draw)continue;
    memcpy(keep,b,sizeof(b));unsigned save=rs;float ox=CX,oy=CY;int sx=(rf()-.5f)*shake,sy=(rf()-.5f)*shake;CX-=sx;CY-=sy;for(int i=0;i<n;i++){b[i].x-=sx;b[i].y-=sy;}
    memcpy(fb,bg,W*H*3);float hot=cl((n-LIM*.55f)/(LIM*.45f),0,1);
    if(boom<0){for(int y=CY-R;y<=CY+R;y++)for(int x=CX-R;x<=CX+R;x++)if(hypotf(x-CX,y-CY)<R)px(x,y,.035f,.037f,.05f,.8f);
      for(int i=0;i<90;i++){float a=i*6.2832f/90-1.5708f;int lit=i/90.f<(float)n/LIM;for(float q=R+18;q<R+(i%5?30:40);q+=1.5f)disc(CX+cosf(a)*q,CY+sinf(a)*q,1.8f,1,lit?.35f:.9f,lit?.38f:.95f,lit?1:.28f);}
      if(wv>=0){float WR=(hr[270]*HS*.9f)+(REACH-hr[270]*HS*.9f)*wv,al=(1-wv)*.5f;for(int y=CY-WR-9;y<=CY+WR+9;y++)for(int x=CX-WR-9;x<=CX+WR+9;x++){float d=fabsf(hypotf(x-CX,y-CY)-WR);if(d<9){float q=(1-d/9)*al;add(x,y,q,q*.3f,q*.35f);}}}}
    heart(HS*(boom>0?fmaxf(bs,1+.35f*cl((t-boom)*2,0,1)):bs),g);
    for(int i=0;i<n;i++)ball(b[i].x,b[i].y,r,b[i].hue,b[i].pop*.7f,b[i].vx,b[i].vy);
    if(boom<0){for(int y=CY-R-36;y<=CY+R+36;y++)for(int x=CX-R-36;x<=CX+R+36;x++){float d=hypotf(x-CX,y-CY)-R,a=cl(5.f-fabsf(d),0,1);if(a>0)px(x,y,.95f,.95f-.6f*hot,.97f-.6f*hot,a);else if(fabsf(d)<30){float q=1-fabsf(d)/30;q*=q*(.10f+.3f*hot);add(x,y,q,q*(1-.7f*hot),q*(1-.7f*hot));}}}
    else for(int i=0;i<260;i++){P*q=gl+i;float ca=cosf(q->a),sa=sinf(q->a);for(int y=q->y-q->s;y<=q->y+q->s;y++)for(int x=q->x-q->s;x<=q->x+q->s;x++){float u=((x-q->x)*ca+(y-q->y)*sa)/q->s,w=(-(x-q->x)*sa+(y-q->y)*ca)/q->s;if(w>-.6f&&fabsf(u)<(.7f-w)*.55f)px(x,y,.85f,.92f,1,.5f);}}
    if(flash>.01f)for(int i=0;i<W*H*3;i++)fb[i]+=(255-fb[i])*flash*.8f;
    CX=ox;CY=oy;memcpy(b,keep,sizeof(b));rs=save;fwrite(fb,1,W*H*3,o);}
  fclose(e);if(o)fclose(o);return 0;}

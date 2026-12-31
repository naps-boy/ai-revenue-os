// New Year champagne: every steady shake doubles the balls until the cork pops. usage: bottle bg.rgb out.raw|- events
#define main clock_main
#include "clockboom.c"
#undef main
static const float TOP=470,SH0=760,SH1=1010,BOT=1700,NW=66,BW=232;
static float prof(float y){if(y<SH0)return NW;if(y>SH1)return BW;float u=(y-SH0)/(SH1-SH0);u=u*u*(3-2*u);return NW+(BW-NW)*u;}
static float slope(float y){return (prof(y+4)-prof(y-4))/8;}
static float bx=0,ba=0;
int main(int c,char**v){int draw=v[2][0]!='-';bg=malloc(W*H*3);fb=malloc(W*H*3);if(draw){FILE*f=fopen(v[1],"rb");if(!fread(bg,1,W*H*3,f))return 1;fclose(f);}FILE*o=draw?fopen(v[2],"wb"):0,*e=fopen(v[3],"w");rs=9001;for(int i=0;i<20;i++)rf();
  b[0]=(B){540,1250,0,0,0,.13f,0,0};n=1;float r=46,t=0,boom=-1,shake=0,flash=0,tk=0,nextf=.75f,fear=0;const int SUB=12;const float dt=1.f/(30*SUB),T0=.75f,PER=.95f;int done=0;static int head[80][140],nx[MAXN];static B keep[MAXN];static char outb[MAXN];float ckx=540,cky=TOP-26,ckvx=0,ckvy=0,cka=0,ckd=0;const float X0=250,Y0=430;
  for(int fr=0;fr<30*18;fr++){for(int s=0;s<SUB;s++){t+=dt;tk*=.985f;
      int want=(int)floorf((t-T0)/PER)+1;if(want<0)want=0;
      if(boom<0&&want>done&&done<9){done++;tk=1;int m=n;for(int i=0;i<m;i++){B*q=b+i;q->pop=1;q->vy-=380+420*rf();q->vx+=(done%2?1:-1)*(260+300*rf());B z=*q;float an=rf()*6.283f;z.x+=cosf(an)*r;z.y+=sinf(an)*r;z.vx=-q->vx*.8f;z.vy-=rf()*220;z.hue=fmodf(n*.381966f+.13f,1);b[n++]=z;}fprintf(e,"T %.4f %d\n",t,n);}
      float ph=t-(T0+PER*(done-1));bx=done&&boom<0?(done%2?1:-1)*46*expf(-5.5f*ph)*sinf(ph*21):bx*.99f;
      float late=boom<0&&done==9?cl((ph-.25f)/.9f,0,1):0;bx+=late*7*sinf(t*95);
      if(boom<0&&done==9&&ph>1.15f){boom=t;flash=.75f;shake=40;ckvx=170;ckvy=-2300;ckd=9;fprintf(e,"X %.4f %d\n",t,n);}
      if(boom>0){ckvy+=1500*dt;ckx+=ckvx*dt;cky+=ckvy*dt;cka+=ckd*dt;}else cky=TOP-26-10*late-5*tk;
      float tr=boom<0?46*powf(n,-.186f):12.5f;r+=(tr-r)*dt*6;
      for(int i=0;i<n;i++){B*q=b+i;q->pop*=.985f;if(outb[i]){q->vy+=1050*dt;q->vx*=.9995f;}else{q->vy+=(boom<0?1000:-5200)*dt;if(boom>0)q->vx+=(540-q->x)*(q->y<SH1+60?26:9)*dt;q->vx*=.9994f;}q->x+=q->vx*dt;q->y+=q->vy*dt;
        if(!outb[i]&&boom>0&&q->y<TOP-6){outb[i]=1;q->vy=-(1050+900*rf());q->vx=(rf()-.5f)*760;q->pop=1;}}
      for(int it=0;it<3;it++){float G0=2*r+.5f;int GX=(int)(580/G0)+3,GY=(int)(1290/G0)+3;if(GX>79)GX=79;if(GY>139)GY=139;for(int i=0;i<GX;i++)for(int j=0;j<GY;j++)head[i][j]=-1;
        for(int i=0;i<n;i++){if(outb[i])continue;int gx=cl((b[i].x-X0)/G0,0,GX-1),gy=cl((b[i].y-Y0)/G0,0,GY-1);nx[i]=head[gx][gy];head[gx][gy]=i;}
        for(int i=0;i<n;i++){if(outb[i])continue;int gx=cl((b[i].x-X0)/G0,0,GX-1),gy=cl((b[i].y-Y0)/G0,0,GY-1);for(int p=gx-1;p<=gx+1;p++)for(int q=gy-1;q<=gy+1;q++){if(p<0||q<0||p>=GX||q>=GY)continue;for(int j=head[p][q];j>=0;j=nx[j])if(j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-4f){float d=sqrtf(d2),ov=(2*r-d)*.5f;dx/=d;dy/=d;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;if(!it){float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){float J=-.72f*rv;b[i].vx-=J*dx;b[i].vy-=J*dy;b[j].vx+=J*dx;b[j].vy+=J*dy;}}}}}}
        for(int i=0;i<n;i++){if(outb[i])continue;B*q=b+i;if(q->y>BOT-r){q->y=BOT-r;if(q->vy>0)q->vy*=-.7f;}if(boom<0&&q->y<TOP+r){q->y=TOP+r;if(q->vy<0)q->vy*=-.6f;}float sg=q->x<540?-1:1,m=slope(q->y),L=sqrtf(1+m*m),lim=prof(q->y)-r*L-3,ex=fabsf(q->x-540)-lim;if(ex>0){float nxv=-sg/L,nyv=m/L;q->x+=nxv*ex/L;q->y+=nyv*ex/L;float vn=q->vx*nxv+q->vy*nyv;if(vn<0){q->vx-=1.65f*vn*nxv;q->vy-=1.65f*vn*nyv;}}float sp=hypotf(q->vx,q->vy);if(sp>2100){q->vx*=2100/sp;q->vy*=2100/sp;}}}
      if(boom>0){float u=t-boom;for(int i=0;i<nf;i++){fw[i].vx*=.996f;fw[i].vy=fw[i].vy*.996f+240*dt;fw[i].x+=fw[i].vx*dt;fw[i].y+=fw[i].vy*dt;fw[i].t-=dt;}if(u>nextf&&u<4.3f&&nf<3700){float x=100+rf()*880,y=170+rf()*900,h=rf();for(int i=0;i<190;i++){float a=rf()*6.283f,q=(i%3?640:390)*(.82f+.3f*rf());fw[nf++]=(F){x,y,cosf(a)*q,sinf(a)*q,.9f+.6f*rf(),h+(i%3?0:.12f)};}fprintf(e,"W %.4f 0\n",t);nextf+=.2f+.12f*rf();}}
      shake*=.9965f;flash*=.990f;}
    fear+=((boom>0?0:cl((n-30)/400.f,0,1))-fear)*.1f;fprintf(e,"F %d %d %d %.3f\n",fr,n,done,boom);if(boom>0&&t-boom>4.9f)break;if(!draw)continue;
    memcpy(keep,b,sizeof(b));int sx=(rf()-.5f)*shake,sy=(rf()-.5f)*shake;float ox=bx-sx,oy=-sy;memcpy(fb,bg,W*H*3);
    for(int i=0;i<nf;i++)if(fw[i].t>0){float k[3];hsv(fw[i].h,.65f,1,k);float a=cl(fw[i].t,0,1);glow(fw[i].x,fw[i].y,24,k[0],k[1],k[2],.8f*a);disc(fw[i].x,fw[i].y,3.8f,1,.96f,.85f,a);}
    // glass back
    for(int y=TOP;y<=BOT+26;y++)for(int x=540-BW-30;x<=540+BW+30;x++){float yy=y,w=prof(yy)+12;if(y>BOT-60){float q=(y-(BOT-60))/86.f;w-=60*(1-sqrtf(fmaxf(0,1-q*q)));}float d=w-fabsf(x-540);float a=cl(d+.5f,0,1);if(a>0){float u=(x-540)/w,rim=powf(fabsf(u),7);px(x+ox,y+oy,.025f+.10f*rim,.075f+.36f*rim,.055f+.22f*rim,a*.93f);}}
    for(int i=0;i<n;i++)if(!outb[i])ball(b[i].x+ox,b[i].y+oy,r,b[i].hue,b[i].pop*.6f,b[i].vx,b[i].vy);
    // glass front: edge light, highlight, foil, face
    for(int y=TOP;y<=BOT+26;y++){float w=prof(y)+12;if(y>BOT-60){float q=(y-(BOT-60))/86.f;w-=60*(1-sqrtf(fmaxf(0,1-q*q)));}for(int s=-1;s<=1;s+=2)for(int k=-1;k<9;k++){float a=cl(1-fabsf(k-3.5f)/5,0,1);px(540+s*(w-k)+ox,y+oy,.45f,.98f,.70f,a*.9f);}
      for(int k=0;k<16;k++)px(540-w*.74f+k+ox,y+oy,1,1,1,.17f*sinf(k/16.f*3.14159f)*(y>SH0+60&&y<BOT-110?1:.5f));}
    for(int x=-BW+62;x<=BW-62;x++)for(int k=0;k<7;k++)px(540+x+ox,BOT+20+k+oy,.45f,.98f,.70f,.8f);
    for(int y=TOP-4;y<TOP+120;y++)for(int x=-NW-15;x<=NW+15;x++){float w=NW+(y<TOP+26?15:12);if(fabsf(x)<w){float u=x/w,l=.55f+.5f*sqrtf(1-u*u)-.18f*u+(fabsf(u+.4f)<.09f?.35f:0);px(540+x+ox,y+oy,cl(1.0f*l,0,1),cl(.76f*l,0,1),cl(.28f*l,0,1),boom>0&&y<TOP+4?.7f:1);}}
    {float fx=540+ox,fy=1290+oy;for(int s=-1;s<=1;s+=2){float X=fx+s*62;if(boom>0){for(float q=-1;q<=1;q+=.03f)disc(X+q*34,fy-26+26*q*q,7.5f,1,1,1,1);}else{ell(X,fy,38*(1+.18f*fear),49*(1+.22f*fear),1,1,1);ell(X+bx*.12f,fy+5-6*fear,19*(1-.25f*fear),28*(1-.25f*fear),.05f,.04f,.10f);disc(X-7,fy-10,8,1,1,1,1);}ell(fx+s*122,fy+58,24,14,1,.45f,.58f);}
      if(fear>.35f){ell(fx,fy+92,20+14*fear,18+26*fear,.35f,.04f,.12f);ell(fx,fy+104+10*fear,13+9*fear,8+8*fear,1,.45f,.52f);}else if(boom>0){for(int y=0;y<62;y++){float w=62*sqrtf(1-(y/62.f)*(y/62.f));for(int x=-w;x<=w;x++)px(fx+x,fy+62+y,y>34?1:.42f,y>34?.45f:.05f,y>34?.52f:.14f,1);}}else for(float q=-1;q<=1;q+=.03f)disc(fx+q*46,fy+88-24*q*q,7,1,1,1,1);}
    // cork
    {float X=ckx+(boom<0?ox:0),Y=cky+(boom<0?oy:0),ca=cosf(cka),sa=sinf(cka);for(int y=-90;y<=90;y++)for(int x=-90;x<=90;x++){float u=x*ca+y*sa,w=-x*sa+y*ca;float hw=w<-14?62:50;if(w>-62&&w<40&&fabsf(u)<hw){float l=.72f+.35f*sqrtf(fmaxf(0,1-u*u/hw/hw))-.12f*u/hw;float sp=((int)(u*3+w*7+900)%23==0)?.78f:1;px(X+x,Y+y,.86f*l*sp,.64f*l*sp,.40f*l*sp,cl(hw-fabsf(u)+.5f,0,1));}}}
    for(int i=0;i<n;i++)if(outb[i])ball(b[i].x-sx,b[i].y-sy,r*1.15f,b[i].hue,b[i].pop*.7f,b[i].vx,b[i].vy);
    if(flash>.01f)for(int i=0;i<W*H*3;i++)fb[i]+=(255-fb[i])*flash*.8f;memcpy(b,keep,sizeof(b));fwrite(fb,1,W*H*3,o);}
  fclose(e);if(o)fclose(o);return 0;}

// New Year countdown: ten ticks, every tick doubles the balls, at midnight they burst and become 2027. usage: countdown bg.rgb out.raw|- events targets.bin
#define main clock_main
#include "clockboom.c"
#undef main
static void bar(float a,float r0,float r1,float w,float cr,float cg,float cb){float dx=cosf(a),dy=sinf(a);for(int y=CY-r1-20;y<=CY+r1+20;y++)for(int x=CX-r1-20;x<=CX+r1+20;x++){float rx=x-CX,ry=y-CY,u=cl(rx*dx+ry*dy,r0,r1),d=hypotf(rx-dx*u,ry-dy*u),k=cl(w-d+.5f,0,1);if(k>0)px(x,y,cr,cg,cb,k);}}
int main(int c,char**v){int draw=v[2][0]!='-';bg=malloc(W*H*3);fb=malloc(W*H*3);if(draw){FILE*f=fopen(v[1],"rb");if(!fread(bg,1,W*H*3,f))return 1;fclose(f);}static float tg[1024][2];{FILE*f=fopen(v[4],"rb");if(!fread(tg,4,2048,f))return 1;fclose(f);}
  FILE*o=draw?fopen(v[2],"wb"):0,*e=fopen(v[3],"w");rs=4177;for(int i=0;i<20;i++)rf();CY=1040;b[0]=(B){CX+40,CY-200,130,0,0,.12f,0,0};n=1;
  float r=46,t=0,boom=-1,shake=0,flash=0,nextf=.5f,hand=-1.5708f-1.0472f,ht=hand,tk=0;const int SUB=10;const float dt=1.f/(30*SUB),T0=.8f;int done=0;static int head[80][80],nx[MAXN];static B keep[MAXN];
  for(int fr=0;fr<30*17;fr++){for(int s=0;s<SUB;s++){t+=dt;tk*=.982f;
      int want=(int)floorf(t-T0)+1;if(want<0)want=0;
      if(boom<0&&want>done&&done<10){done++;tk=1;ht+=.10472f;int m=n;for(int i=0;i<m;i++){B*q=b+i;q->pop=1;q->vy-=420+160*rf();q->vx+=(rf()-.5f)*420;B z=*q;float an=rf()*6.283f;z.x+=cosf(an)*r;z.y+=sinf(an)*r;z.vx=-q->vx+(rf()-.5f)*260;z.vy-=rf()*200;z.hue=fmodf(n*.381966f+.12f,1);b[n++]=z;}fprintf(e,"T %.4f %d\n",t,n);}
      hand+=(ht-hand)*dt*26;
      if(boom<0&&done==10&&t>T0+10-.001f){boom=t;flash=1;shake=46;fprintf(e,"X %.4f %d\n",t,n);for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry)+20,k=700+1300*rf();b[i].vx=rx/d*k;b[i].vy=ry/d*k-250;b[i].pop=1;}for(int i=0;i<260;i++){float a=i/260.f*6.2832f,k=500+1000*rf();gl[i]=(P){CX+cosf(a)*R,CY+sinf(a)*R,cosf(a)*k,sinf(a)*k-250,rf()*6,(rf()-.5f)*18,12+34*rf(),rf()};}}
      float tr=boom<0?46*powf(n,-.192f):10.2f;r+=(tr-r)*dt*6;
      if(boom<0){for(int i=0;i<n;i++){B*q=b+i;q->vy+=900*dt;q->vx*=.9996f;q->x+=q->vx*dt;q->y+=q->vy*dt;q->pop*=.984f;}
        for(int it=0;it<3;it++){float G0=2*r+.5f;int G=(int)(2*R/G0)+3;if(G>79)G=79;for(int i=0;i<G;i++)for(int j=0;j<G;j++)head[i][j]=-1;for(int i=0;i<n;i++){int gx=cl((b[i].x-CX+R)/G0,0,G-1),gy=cl((b[i].y-CY+R)/G0,0,G-1);nx[i]=head[gx][gy];head[gx][gy]=i;}
          for(int i=0;i<n;i++){int gx=cl((b[i].x-CX+R)/G0,0,G-1),gy=cl((b[i].y-CY+R)/G0,0,G-1);for(int p=gx-1;p<=gx+1;p++)for(int q=gy-1;q<=gy+1;q++){if(p<0||q<0||p>=G||q>=G)continue;for(int j=head[p][q];j>=0;j=nx[j])if(j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-4f){float d=sqrtf(d2),ov=(2*r-d)*.5f;dx/=d;dy/=d;b[i].x-=dx*ov;b[i].y-=dy*ov;b[j].x+=dx*ov;b[j].y+=dy*ov;if(!it){float rv=(b[j].vx-b[i].vx)*dx+(b[j].vy-b[i].vy)*dy;if(rv<0){float J=-.8f*rv;b[i].vx-=J*dx;b[i].vy-=J*dy;b[j].vx+=J*dx;b[j].vy+=J*dy;}}}}}}
          for(int i=0;i<n;i++){float rx=b[i].x-CX,ry=b[i].y-CY,d=hypotf(rx,ry),M=R-9-r;if(d>M){rx/=d;ry/=d;b[i].x=CX+rx*M;b[i].y=CY+ry*M;float vn=b[i].vx*rx+b[i].vy*ry;if(vn>0){b[i].vx-=1.7f*vn*rx;b[i].vy-=1.7f*vn*ry;}}float sp=hypotf(b[i].vx,b[i].vy);if(sp>1500){b[i].vx*=1500/sp;b[i].vy*=1500/sp;}}}
      }else{float u=t-boom,k=cl((u-.45f)/.5f,0,1);for(int i=0;i<n;i++){B*q=b+i;q->vx+=((tg[i][0]-q->x)*70*k-q->vx*(1.2f+13*k))*dt;q->vy+=((tg[i][1]-q->y)*70*k-q->vy*(1.2f+13*k)+500*(1-k))*dt;q->x+=q->vx*dt;q->y+=q->vy*dt;q->pop*=.985f;if(u>1.7f&&fabsf(tg[i][0]-(u-1.7f)*900)<25)q->pop=1;}
        for(int i=0;i<260;i++){gl[i].vy+=1100*dt;gl[i].x+=gl[i].vx*dt;gl[i].y+=gl[i].vy*dt;gl[i].a+=gl[i].va*dt;}for(int i=0;i<nf;i++){fw[i].vx*=.996f;fw[i].vy=fw[i].vy*.996f+240*dt;fw[i].x+=fw[i].vx*dt;fw[i].y+=fw[i].vy*dt;fw[i].t-=dt;}
        if(u>nextf&&u<4.2f&&nf<3700){float x=90+rf()*900,y=120+rf()*(rf()<.5f?260:1500),h=rf();for(int i=0;i<170;i++){float a=rf()*6.283f,q=(i%3?560:340)*(.82f+.3f*rf());fw[nf++]=(F){x,y,cosf(a)*q,sinf(a)*q,.9f+.5f*rf(),h+(i%3?0:.12f)};}fprintf(e,"W %.4f 0\n",t);nextf+=.2f+.16f*rf();}}
      shake*=.9965f;flash*=.993f;}
    fprintf(e,"F %d %d %d %.3f\n",fr,n,done,boom);if(boom>0&&t-boom>5.0f)break;if(!draw)continue;
    memcpy(keep,b,sizeof(b));float ox=CX,oy=CY;int sx=(rf()-.5f)*(shake+tk*7),sy=(rf()-.5f)*(shake+tk*7);CX-=sx;CY-=sy;for(int i=0;i<n;i++){b[i].x-=sx;b[i].y-=sy;}memcpy(fb,bg,W*H*3);
    for(int i=0;i<nf;i++)if(fw[i].t>0){float k[3];hsv(fw[i].h,.65f,1,k);float a=cl(fw[i].t,0,1);glow(fw[i].x,fw[i].y,22,k[0],k[1],k[2],.75f*a);disc(fw[i].x,fw[i].y,3.6f,1,.96f,.85f,a*.9f);}
    if(boom<0){for(int y=CY-R;y<=CY+R;y++)for(int x=CX-R;x<=CX+R;x++)if(hypotf(x-CX,y-CY)<R)px(x,y,.035f,.037f,.055f,.85f);
      for(int i=0;i<60;i++){float a=i*.10472f-1.5708f;int big=i%5==0,lit=(i>=50&&i<=50+done)||(i==0&&done==10);bar(a,R-(big?52:30),R-14,big?5:2.4f,lit?1:.62f,lit?.78f:.63f,lit?.25f:.70f);}
      bar(-1.5708f-.035f,0,R*.50f,13,.78f,.80f,.86f);bar(-1.5708f-.017f,0,R*.74f,9,.78f,.80f,.86f);bar(hand,-60,R*.90f,5.5f,1,.22f,.26f);glow(CX+cosf(hand)*R*.9f,CY+sinf(hand)*R*.9f,60,1,.2f,.2f,.3f+.6f*tk);}
    for(int i=0;i<n;i++)ball(b[i].x,b[i].y,r,b[i].hue,b[i].pop*.7f,b[i].vx,b[i].vy);
    if(boom<0){disc(CX,CY,24,1,.80f,.30f,1);disc(CX,CY,13,.9f,.16f,.2f,1);float hot=done/10.f;for(int y=CY-R-40;y<=CY+R+40;y++)for(int x=CX-R-40;x<=CX+R+40;x++){float d=hypotf(x-CX,y-CY)-R,a=cl(6.f-fabsf(d),0,1);if(a>0)px(x,y,1,1-.25f*hot,1-.75f*hot,a);else if(fabsf(d)<34){float q=1-fabsf(d)/34;q*=q*(.10f+.25f*hot+.4f*tk);add(x,y,q,q*(1-.3f*hot),q*(1-.8f*hot));}}}
    else for(int i=0;i<260;i++){P*q=gl+i;float ca=cosf(q->a),sa=sinf(q->a);for(int y=q->y-q->s;y<=q->y+q->s;y++)for(int x=q->x-q->s;x<=q->x+q->s;x++){float u=((x-q->x)*ca+(y-q->y)*sa)/q->s,w=(-(x-q->x)*sa+(y-q->y)*ca)/q->s;if(w>-.6f&&fabsf(u)<(.7f-w)*.55f)px(x,y,.85f,.92f,1,.5f);}}
    if(flash>.01f)for(int i=0;i<W*H*3;i++)fb[i]+=(255-fb[i])*flash*.85f;
    CX=ox;CY=oy;memcpy(b,keep,sizeof(b));fwrite(fb,1,W*H*3,o);}
  fclose(e);if(o)fclose(o);return 0;}

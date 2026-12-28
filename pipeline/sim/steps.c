// Step by step: a smiling ball drops from shape to shape, every landing plays one note. usage: steps dir out.raw
#define main smash_main
#include "smash.c"
#undef main
typedef struct{float x,y,shape,hue,t,big;}ST; typedef struct{float bx,by,cy,zm,sq,hit,ang,end;}FF;
static int poly(int k,float r,float*X,float*Y){int n=0;if(k==0){float w=1.55f*r,h=.36f*r;for(int i=0;i<32;i++){float a=6.2832f*i/32,c=cosf(a),s=sinf(a);X[n]=(c>0?1:-1)*(w-h)+c*h;Y[n++]=s*h;}}
  if(k==1)for(int i=0;i<40;i++){float a=6.2832f*i/40;X[n]=cosf(a)*r*.82f;Y[n++]=sinf(a)*r*.82f;}
  if(k==2)for(int i=0;i<10;i++){float a=3.14159f*i/5-1.5708f,q=i%2?r*.52f:r*1.05f;X[n]=cosf(a)*q;Y[n++]=sinf(a)*q;}
  if(k==3)for(int i=0;i<44;i++){float a=6.2832f*i/44,s=sinf(a);X[n]=r*.062f*16*s*s*s;Y[n++]=-r*.062f*(13*cosf(a)-5*cosf(2*a)-2*cosf(3*a)-cosf(4*a));}
  if(k==4){float q[4][2]={{0,-1},{1.05f,0},{0,1},{-1.05f,0}};for(int i=0;i<4;i++){X[n]=q[i][0]*r*.9f;Y[n++]=q[i][1]*r*.9f;}}
  if(k==5)for(int i=0;i<6;i++){float a=6.2832f*i/6;X[n]=cosf(a)*r*.9f;Y[n++]=sinf(a)*r*.9f;}return n;}
static void fillp(int n,float*X,float*Y,const float*c,float al){float a=1e9,b=-1e9;for(int i=0;i<n;i++){a=fminf(a,Y[i]);b=fmaxf(b,Y[i]);}for(int y=fmaxf(0,a);y<=fminf(H-1,b);y++){float xs[16];int m=0;for(int i=0;i<n;i++){int j=(i+1)%n;if((Y[i]<=y)!=(Y[j]<=y)&&m<16)xs[m++]=X[i]+(y-Y[i])*(X[j]-X[i])/(Y[j]-Y[i]);}for(int i=0;i<m;i++)for(int j=i+1;j<m;j++)if(xs[j]<xs[i]){float q=xs[i];xs[i]=xs[j];xs[j]=q;}for(int i=0;i+1<m;i+=2)for(int x=fmaxf(0,xs[i]);x<fminf(W,xs[i+1]);x++)px(x,y,c,al);}}
int main(int c,char**v){int ns,nf;ST*s=rd(v[1],"steps.bin",&ns,sizeof(ST));FF*F=rd(v[1],"frames.bin",&nf,sizeof(FF));FILE*o=fopen(v[2],"wb");fb=malloc(W*H*12);q1=malloc(W*H);q2=malloc(W*H);unsigned char*out=malloc(W*H*3);static P ps[9000];int n=0,done=0;float tx[14],ty[14];int tn=0;
  for(int f=0;f<nf;f++){FF*r=F+f;float t=f/30.f;cx=0;cy=r->cy;zm=r->zm;memset(fb,0,W*H*12);
    while(done<ns&&s[done].t<=t){ST*q=s+done;int m=q->big>0?420:26;for(int i=0;i<m&&n<9000;i++){float a=rf()*6.283f,h=(q->big>0?300+1500*rf():150+480*rf());ps[n++]=(P){r->bx,r->by+34,cosf(a)*h,sinf(a)*h-(q->big>0?300:160),.5f+(q->big>0?1.5f:.5f)*rf(),q->big>0?rf():q->hue,5+8*rf()};}done++;}
    for(int k=0;k<ns;k++){ST*q=s+k;float R=(q->big>0?190:84)*zm,X=SX(q->x),Y=SY(q->y);if(Y<-R*1.5f||Y>H+R*1.5f)continue;float col[3],wh[3]={1,1,1};hsv(q->hue,.80f,1,col);float age=t-q->t,g=age>=0?expf(-4.5f*age):0;float px_[48],py_[48];float dip=age>=0?16*zm*expf(-7*age)*sinf(age*26):0;int m=poly((int)q->shape,R*(1+.16f*g),px_,py_);for(int i=0;i<m;i++){px_[i]+=X;py_[i]+=Y+dip;}
      if(age>=0){float cc[3];for(int i=0;i<3;i++)cc[i]=col[i]+(1-col[i])*g*.8f;fillp(m,px_,py_,cc,.42f+.58f*g);}else fillp(m,px_,py_,col,.10f);
      float ec[3];for(int i=0;i<3;i++)ec[i]=age>=0?col[i]+(1-col[i])*g:col[i]*.55f+.18f;for(int i=0;i<m;i++)line(px_[i],py_[i],px_[(i+1)%m],py_[(i+1)%m],(age>=0?8:5)*zm,ec,1);
      if(age>=0&&age<.55f){float rr=R*(1.1f+3.2f*age),al=(1-age/.55f)*.75f,pxx=X+rr,pyy=Y;for(int i=1;i<=48;i++){float a=6.2832f*i/48,x=X+cosf(a)*rr,y=Y+sinf(a)*rr;line(pxx,pyy,x,y,5*zm*(1-age),col,al);pxx=x;pyy=y;}}}
    for(int i=0;i<n;i++){P*q=ps+i;q->x+=q->vx/30;q->y+=q->vy/30;q->vx*=.95f;q->vy=q->vy*.95f+26;q->t-=1/30.f;if(q->t<=0){ps[i--]=ps[--n];continue;}float col[3];hsv(q->h,.6f,1,col);float X=SX(q->x),Y=SY(q->y);line(X,Y,X-q->vx*.02f*zm,Y-q->vy*.02f*zm,q->s*zm,col,cl(q->t*2,0,1));}
    for(int i=13;i>0;i--){tx[i]=tx[i-1];ty[i]=ty[i-1];}tx[0]=r->bx;ty[0]=r->by;if(tn<14)tn++;for(int i=tn-1;i>0;i--){float col[3]={1,.62f,.15f};line(SX(tx[i]),SY(ty[i]),SX(tx[i-1]),SY(ty[i-1]),76*zm*(1-i/14.f),col,.15f*(1-i/14.f));}
    int w4=W/4,h4=H/4;for(int y=0;y<h4;y++)for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float z=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)z+=fb[3*((y*4+j)*W+x*4+i)+k];q1[3*(y*w4+x)+k]=z/16;}
    for(int pass=0;pass<3;pass++){int R=7;for(int y=0;y<h4;y++)for(int k=0;k<3;k++){float z=0;for(int x=-R;x<w4;x++){if(x+R<w4)z+=q1[3*(y*w4+x+R)+k];if(x-R-1>=0)z-=q1[3*(y*w4+x-R-1)+k];if(x>=0)q2[3*(y*w4+x)+k]=z/(2*R+1);}}for(int x=0;x<w4;x++)for(int k=0;k<3;k++){float z=0;for(int y=-R;y<h4;y++){if(y+R<h4)z+=q2[3*((y+R)*w4+x)+k];if(y-R-1>=0)z-=q2[3*((y-R-1)*w4+x)+k];if(y>=0)q1[3*(y*w4+x)+k]=z/(2*R+1);}}}
    for(int y=0;y<H;y++){float fy=cl((y-1.5f)/4,0,h4-1.01f);int iy=fy;fy-=iy;for(int x=0;x<W;x++){float fx=cl((x-1.5f)/4,0,w4-1.01f);int ix=fx;fx-=ix;for(int k=0;k<3;k++){float*a=q1+3*(iy*w4+ix)+k,*d=a+3*w4;fb[3*(y*W+x)+k]+=.62f*((a[0]*(1-fx)+a[3]*fx)*(1-fy)+(d[0]*(1-fx)+d[3]*fx)*fy);}}}
    {float R=50*zm*(1+.25f*r->end),sx=1+.24f*r->sq,sy=1-.24f*r->sq,X=SX(r->bx),Y=SY(r->by)+R*(1-sy);for(int y=Y-R*sy-3;y<=Y+R*sy+3;y++)for(int x=X-R*sx-3;x<=X+R*sx+3;x++){if(x<0||y<0||x>=W||y>=H)continue;float dx=(x-X)/(R*sx),dy=(y-Y)/(R*sy),d=hypotf(dx,dy),a=cl((1-d)*R+.5f,0,1);if(a<=0)continue;float nz=sqrtf(fmaxf(0,1-d*d)),k=.55f+.6f*cl(-.4f*dx-.6f*dy+.6f*nz,0,1),q=powf(cl(-.42f*dx-.55f*dy+.72f*nz,0,1),24)*.8f;float col[3]={cl(k+q,0,1),cl(.66f*k+q,0,1),cl(.12f*k+q,0,1)};px(x,y,col,a);}
      float wh[3]={1,1,1},dk[3]={.07f,.04f,.08f},ex=cosf(r->ang)*.10f*R,ey=sinf(r->ang)*.10f*R;for(int e=-1;e<=1;e+=2){float ax=X+e*.32f*R*sx+ex,ay=Y-.14f*R*sy+ey;line(ax,ay-.09f*R*sy,ax,ay+.09f*R*sy,.40f*R,wh,1);line(ax+ex*.7f,ay-.03f*R+ey*.5f,ax+ex*.7f,ay+.06f*R+ey*.5f,.22f*R,dk,1);}
      for(int q=-7;q<7;q++){float a=q/7.f,b2=(q+1)/7.f,op=1+.8f*fmaxf(r->sq,r->end);line(X+a*.27f*R*sx+ex,Y+(.42f-.16f*a*a*op)*R*sy+ey,X+b2*.27f*R*sx+ex,Y+(.42f-.16f*b2*b2*op)*R*sy+ey,.09f*R,dk,1);}}
    for(int i=0;i<W*H*3;i++)out[i]=(unsigned char)(cl(fb[i],0,1)*255+.5f);fwrite(out,1,W*H*3,o);}
  return 0;}

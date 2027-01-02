"""Planner promo: a storm of messy notes, then the ball bounces over our REAL January page and every bounce puts one in place."""
import math,os,random,subprocess,sys,glob
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out=sys.argv[1]; T="/tmp/plv"; os.makedirs(T,exist_ok=True); W,H=1080,1920; FPS=30; R=random.Random(7)
PDF=os.path.join(HERE,"..","..","products","new_year_2027","final","2027_Family_Planner_Colour_A4.pdf"); K=150/125
def page(n):
    subprocess.run(["pdftoppm","-r","150","-f",str(n),"-l",str(n),"-png",PDF,f"{T}/p{n}"],check=True); return cv2.cvtColor(cv2.imread(sorted(glob.glob(f"{T}/p{n}-*.png"))[0]),cv2.COLOR_BGR2RGB)
jan,cho,sav,cov=page(10),page(28),page(32),page(1); PH,PW=jan.shape[:2]
S=3
def spr(w,h,f):
    im=Image.new("RGBA",(w*S,h*S)); f(ImageDraw.Draw(im),S); return np.asarray(im.resize((w,h),Image.LANCZOS))
COL=[(255,214,92),(255,150,140),(140,205,255),(160,226,160),(214,176,255),(255,190,120)]; INK=(64,52,74)
def icon(d,k,x,y,r):
    L=lambda *p,w=.16:d.line(p,fill=INK,width=int(r*w*2),joint="curve")
    if k==0: d.polygon([(x+r*.062*16*math.sin(a)**3,y-r*.062*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0,6.283,60)],fill=(236,64,88))
    if k==1: d.polygon([(x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5),y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)],fill=(255,255,255),outline=INK,width=int(r*.12))
    if k==2: d.rounded_rectangle((x-r*.9,y-r*.1,x+r*.9,y+r*.85),int(r*.15),fill=(255,255,255),outline=INK,width=int(r*.14)); d.rectangle((x-r*.9,y+r*.25,x+r*.9,y+r*.45),fill=(236,64,88)); [d.line((x+q*r*.5,y-r*.1,x+q*r*.5,y-r*.6),fill=INK,width=int(r*.16)) for q in(-1,0,1)]; [d.ellipse((x+q*r*.5-r*.12,y-r*.95,x+q*r*.5+r*.12,y-r*.6),fill=(255,140,40)) for q in(-1,0,1)]
    if k==3: d.ellipse((x-r*.9,y-r*.9,x+r*.9,y+r*.9),fill=(255,255,255),outline=INK,width=int(r*.14)); d.regular_polygon((x,y,r*.38),5,fill=INK); [d.line((x+r*.38*math.sin(a),y-r*.38*math.cos(a),x+r*.85*math.sin(a),y-r*.85*math.cos(a)),fill=INK,width=int(r*.12)) for a in np.arange(5)*1.2566]
    if k==4: L(x-r*.95,y-r*.7,x-r*.6,y-r*.7,x-r*.3,y+r*.35,x+r*.65,y+r*.35,x+r*.9,y-r*.4,x-r*.5,y-r*.4); [d.ellipse((x+q*r-r*.17,y+r*.55,x+q*r+r*.17,y+r*.9),fill=INK) for q in(-.15,.5)]
    if k==5: d.polygon([(x-r,y),(x,y-r*.9),(x+r,y)],fill=(236,64,88)); d.rectangle((x-r*.72,y,x+r*.72,y+r*.85),fill=(255,255,255),outline=INK,width=int(r*.12)); d.rectangle((x-r*.2,y+r*.3,x+r*.2,y+r*.85),fill=INK)
    if k==6: L(x-r*.35,y+r*.6,x-r*.35,y-r*.75,x+r*.65,y-r*.9,x+r*.65,y+r*.45); d.ellipse((x-r*.85,y+r*.35,x-r*.25,y+r*.85),fill=INK); d.ellipse((x+r*.15,y+r*.2,x+r*.75,y+r*.7),fill=INK)
    if k==7: d.ellipse((x-r*.55,y-r*.1,x+r*.55,y+r*.8),fill=INK); [d.ellipse((x+a*r-r*.22,y+b*r-r*.27,x+a*r+r*.22,y+b*r+r*.27),fill=INK) for a,b in((-.75,-.15),(-.3,-.65),(.3,-.65),(.75,-.15))]
    if k==8: [d.line((x+r*.6*math.cos(a),y+r*.6*math.sin(a),x+r*math.cos(a),y+r*math.sin(a)),fill=(255,140,30),width=int(r*.2)) for a in np.arange(8)*.7854]; d.ellipse((x-r*.5,y-r*.5,x+r*.5,y+r*.5),fill=(255,170,40))
    if k==9: d.polygon([(x-r*.95,y-r*.55),(x,y-r*.3),(x+r*.95,y-r*.55),(x+r*.95,y+r*.6),(x,y+r*.85),(x-r*.95,y+r*.6)],fill=(255,255,255),outline=INK,width=int(r*.13)); L(x,y-r*.3,x,y+r*.85,w=.07)
def note(c,k):
    def f(d,s): d.rounded_rectangle((14*s,18*s,214*s,218*s),16*s,fill=(0,0,0,46)); d.rounded_rectangle((10*s,10*s,210*s,210*s),14*s,fill=COL[c]+(255,)); d.polygon([(210*s,172*s),(172*s,210*s),(210*s,210*s)],fill=tuple(int(q*.82) for q in COL[c])+(255,)); icon(d,k,108*s,108*s,58*s)
    return spr(224,224,f)
NOTES=[note(i%6,(i*7+3)%10) for i in range(31)]
def ball(mood):
    yy,xx=np.mgrid[0:240,0:240]; dx,dy=(xx-120)/108,(yy-120)/108; d=np.hypot(dx,dy); nz=np.sqrt(np.clip(1-d*d,0,1)); l=.60+.52*np.clip(-.4*dx-.6*dy+.6*nz,0,1); s=np.clip(-.42*dx-.55*dy+.72*nz,0,1)**24*.75
    rgb=np.stack([1*l+s,.66*l+s,.12*l+s],-1); a=np.clip((1-d)*108+.5,0,1); im=Image.fromarray((np.dstack([np.clip(rgb,0,1),a])*255).astype(np.uint8)).resize((720,720),Image.BICUBIC); D=ImageDraw.Draw(im); q=3
    for e in(-1,1):
        x=120+e*36
        if mood=="happy": D.arc(((x-20)*q,86*q,(x+20)*q,126*q),190,350,fill=(40,26,40),width=8*q)
        else: D.ellipse(((x-22)*q,76*q,(x+22)*q,132*q),fill=(255,255,255)); D.ellipse(((x-12)*q,(94 if mood=="ok" else 84)*q,(x+12)*q,(124 if mood=="ok" else 112)*q),fill=(40,26,40)); D.ellipse(((x-9)*q,(97 if mood=="ok" else 87)*q,(x-1)*q,(105 if mood=="ok" else 95)*q),fill=(255,255,255))
        if mood=="worry": D.line(((x-20)*q,(66+e*-7)*q,(x+20)*q,(66+e*7)*q),fill=(40,26,40),width=6*q)
        D.ellipse(((120+e*72-15)*q,134*q,(120+e*72+15)*q,152*q),fill=(255,120,110,150))
    if mood=="worry": D.arc((96*q,150*q,144*q,190*q),200,340,fill=(40,26,40),width=7*q)
    elif mood=="ok": D.arc((90*q,122*q,150*q,172*q),20,160,fill=(40,26,40),width=7*q)
    else: D.chord((84*q,112*q,156*q,184*q),8,172,fill=(110,20,40)); D.chord((100*q,152*q,140*q,186*q),190,350,fill=(255,110,120))
    return np.asarray(im.resize((240,240),Image.LANCZOS))
BALL={m:ball(m) for m in("worry","ok","happy")}
def paste(F,s,cx,cy,sx,sy=None,ang=0,al=1):
    sy=sx if sy is None else sy; h,w=s.shape[:2]; c,n=math.cos(ang),math.sin(ang); M=np.array([[c*sx,-n*sy,cx-(c*sx*w-n*sy*h)/2],[n*sx,c*sy,cy-(n*sx*w+c*sy*h)/2]]); q=M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1]]); x0,y0=max(0,int(q[0].min())-1),max(0,int(q[1].min())-1); x1,y1=min(W,int(q[0].max())+2),min(H,int(q[1].max())+2)
    if x1<=x0 or y1<=y0 or al<=0: return
    M[0,2]-=x0; M[1,2]-=y0; r=cv2.warpAffine(s,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if sx<.7 else cv2.INTER_LINEAR); a=r[...,3:].astype(np.uint16)*int(al*256)>>8; z=F[y0:y1,x0:x1]; z[:]=((z.astype(np.uint16)*(255-a)+r[...,:3].astype(np.uint16)*a)//255).astype(np.uint8)
def rgba(p): return np.dstack([p,np.full(p.shape[:2],255,np.uint8)])
SH=np.asarray(Image.new("RGBA",(PW+160,PH+160)).convert("RGBA")).copy(); m=Image.new("L",(PW+160,PH+160)); ImageDraw.Draw(m).rectangle((80,90,80+PW,90+PH),fill=120); SH[...,3]=np.asarray(m.filter(ImageFilter.GaussianBlur(26)))
yy,xx=np.mgrid[0:H,0:W]; v=np.clip(np.hypot((xx-540)/1000,(yy-800)/1500),0,1)[...,None]; BG=(np.array([190,236,222])*(1-v)+np.array([96,190,176])*v).astype(np.uint8)
for i in range(40): cv2.circle(BG,(R.randint(0,W),R.randint(0,H)),R.randint(6,22),tuple(int(q) for q in (np.array([210,244,233]) if i%2 else np.array([128,208,194]))),-1,cv2.LINE_AA)
PS=.80; PX,PY=540,1020    # page scale and centre
def P2S(x,y): return PX+(x*K-PW/2)*PS,PY+(y*K-PH/2)*PS
cx_=[76,201,327,453,579,706,832,957]; ry=[192,357,531,704,879,1052,1227]; cells=[]
for dd in range(1,32): k=dd+4; c,r=k%7,k//7; cells.append(((cx_[c]+cx_[c+1])/2+4,(ry[r]+ry[r+1])/2+10))
SP=[P2S(*c) for c in cells]
mel=[(0,2)]+[(4,2),(4,2),(4,2),(2,1),(0,1),(7,4),(7,1),(5,1)]*2+[(4,2),(5,1),(7,1),(5,2),(4,2),(2,4)]+[(4,2),(5,1),(7,1),(5,2),(4,2),(2,2),(2,1),(0,4)]   # Vivaldi, Spring (1725)
assert len(mel)==31; U=.138; t=1.05; LT=[]
for n,l in mel: LT.append(t); t+=l*U
T1=LT[-1]+.55; T2=T1+2.15; T3=T2+2.35; DUR=T3+3.0
cho_x=[329,419,509,599,689,779,867,957]; cho_y=[222,306,392,478,564,650,736,822,906,992,1078]; ticks=sorted([(c+r*.55+R.random()*.3,c,r) for c in range(7) for r in range(10) if not(c>4 and R.random()<.15)]); mx=max(q[0] for q in ticks)
g=(sav.min(2)>235).astype(np.uint8); n_,_,st,_=cv2.connectedComponentsWithStats(g,connectivity=4); box=sorted([tuple(int(q) for q in s[:4]) for s in st if 150*K<s[2]<185*K and 180*K<s[3]<230*K],key=lambda b:(round(b[1]/60),b[0])); print("savings boxes",len(box))
def tickspr(c):
    return spr(90,90,lambda d,s:d.line([(18*s,48*s),(38*s,68*s),(74*s,22*s)],fill=c+(255,),width=13*s,joint="curve"))
TK=[tickspr(c) for c in((236,82,60),(18,128,120),(255,166,30),(120,90,210),(60,150,230))]
orb=[(R.uniform(0,6.283),R.uniform(90,520),R.uniform(150,760),R.uniform(.9,1.9)*R.choice((-1,1)),R.uniform(0,6.28),R.uniform(1.15,1.75)) for _ in range(31)]
def storm(i,t):
    a,rx,ry_,w,p,s=orb[i]; g_=min(1,max(0,(t-.9)/3)); rx=rx*(1-g_)+(330+rx*.45)*g_; ry_=ry_*(1-g_)+(560+ry_*.45)*g_; s=s*(1-.22*g_); return 540+rx*math.cos(a+w*t*1.5),960+ry_*math.sin(a+w*t*1.5+p*.2),p+w*t*2,s
e3=lambda x:1-(1-min(1,max(0,x)))**3
def back(x): x=min(1,max(0,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
jb=jan.copy(); done=0; cb=cho.copy(); cd=0; sb=sav.copy(); sd=0
def put(pg,s,x,y,sc,ang=0):   # stamp a sprite into the page itself
    global W,H; w0,h0=W,H; W,H=PW,PH; paste(pg,s,x*K,y*K,sc,ang=ang); W,H=w0,h0
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=subprocess.PIPE)
tilt=[R.uniform(-.10,.10) for _ in range(31)]; conf=[(R.uniform(-1,1),R.uniform(-1,-.25),R.randint(0,5),R.uniform(4,12),R.choice((0,1,8))) for _ in range(90)]
def showpage(F,p,x,y,s,a=0): paste(F,SH,x,y,s,ang=a); paste(F,rgba(p),x,y,s,ang=a)
for f in range(int(DUR*FPS)):
    t=f/FPS; F=BG.copy(); i=int(np.searchsorted(LT,t+1e-6,"right"))-1
    while done<=i: put(jb,NOTES[done],*cells[done],.50*1.12,tilt[done]); done+=1
    if t<T1+.45:
        k=e3((t-T1)/.45); showpage(F,jb,PX-k*1250,PY,PS,-.25*k)
        if t<T1:
            if i>=0 and t-LT[i]<.22: u=(t-LT[i])/.22; paste(F,NOTES[i],*SP[i],.50*1.12*PS*(1+.38*(1-u)**2),ang=tilt[i])
            for j in range(30,i,-1):
                ft=LT[j]-.34; x,y,a,s=storm(j,t); gz=e3(t/.3) if t<.3 else 1
                if t>ft: u=min(1,(t-ft)/.34); u=u*u*(3-2*u); x0,y0,a0,s0=storm(j,ft); a0=(a0+math.pi)%(2*math.pi)-math.pi; x=x0+(SP[j][0]-x0)*u; y=y0+(SP[j][1]-y0)*u-90*math.sin(math.pi*u); a=a0+(tilt[j]-a0)*u; s=s0+(.56*PS*1.0-s0)*u
                paste(F,NOTES[j],x,y,s*(.9+.1*gz),ang=a)
            if i<0: u=t/LT[0]; bx,by=540+(SP[0][0]-540)*u**2,960+14*math.sin(t*26)*(u<.7)+(SP[0][1]-50-960)*max(0,(u-.45)/.55)**1.0-260*math.sin(math.pi*max(0,(u-.45)/.55)); paste(F,BALL["worry"],bx,by,.95-.39*u)
            else:
                nx=min(30,i+1); d=(LT[nx]-LT[i]) if nx>i else 1; u=min(1,(t-LT[i])/d) if nx>i else 0; x0,y0=SP[i]; x1,y1=SP[nx]; hop=(70+330*d)*4*u*(1-u); q=math.exp(-16*(t-LT[i])); bx,by=x0+(x1-x0)*u,(y0+(y1-y0)*u)-44-hop; paste(F,BALL["happy" if i==30 else "ok"],bx,by+14*q-8,.56*(1+.25*q),.56*(1-.25*q),ang=.9*(u-.5)*(1 if x1>=x0 else -1)*(d>.2)*.5)
    if T1<=t<T2+.45:
        k=1-e3((t-T1)/.45); k2=e3((t-T2)/.45); wv=(t-T1-.42)/1.45*(mx+1)
        while cd<len(ticks) and ticks[cd][0]<wv: _,c,r=ticks[cd]; put(cb,TK[(c+r)%5],(cho_x[c]+cho_x[c+1])/2,(cho_y[r]+cho_y[r+1])/2,.80); cd+=1
        showpage(F,cb,PX+k*1250-k2*1250,PY,PS,.25*k-.25*k2)
        if t<T2: c=cl=min(6,max(0,wv*.55)); u=(t-T1)/(T2-T1); x,y=P2S(cho_x[0]+u*600,205); paste(F,BALL["happy"],x,y-60-90*abs(math.sin(t*13)),.5)
    if T2<=t<T3+.5:
        k=1-e3((t-T2)/.45); w_=(t-T2-.45)/1.5*len(box)
        while sd<len(box) and sd<w_:
            x,y,w,h=box[sd]; z=sb[y+4:y+h-4,x+4:x+w-4]; z[:]=(z.astype(np.uint16)*np.array(COL[sd%6],np.uint16)//255).astype(np.uint8); sd+=1
        k2=e3((t-T3)/.5); showpage(F,sb,PX+k*1250+k2*250,PY+k2*40,PS*(1-.30*k2),.25*k+.27*k2)
        if t<T3 and box: b=box[min(len(box)-1,max(0,sd-1))]; x,y=P2S((b[0]+b[2]/2)/K,(b[1]+b[3]/2)/K); u=w_-math.floor(w_); paste(F,BALL["happy"],x,y-40-60*4*u*(1-u)*(w_>0),.5)
    if t>=T3:
        u=t-T3; k2=e3(u/.5)
        if u>=.5: showpage(F,sb,PX+250,PY+40,PS*.70,.27)
        showpage(F,cb,PX-235-1250*(1-e3((u-.08)/.5)),PY+36,PS*.70,-.27); showpage(F,jb,PX+105+1250*(1-e3((u-.16)/.5)),PY-34,PS*.70,.12)
        c=min(1,max(0,(u-.42)/.28)); 
        if u>.42: z=PS*.66*(1+.9*(1-c)**2); showpage(F,cov,PX-20,PY+60,z,-.03); 
        if u>.7: ub=u-.7; top=PY+60-PH*PS*.66/2; y=top-58-(900*(1-min(1,ub/.35))**2)-(70*abs(math.sin((ub-.35)*6.5))*math.exp(-1.1*(ub-.35)) if ub>.35 else 0); q=math.exp(-12*abs(ub-.35)); paste(F,BALL["happy"],PX-20,y+12*q,.62*(1+.2*q),.62*(1-.2*q))
        if u>1.02:
            uc=u-1.02
            for a,b,c_,r_,kk in conf: x=540+a*900*uc**.6; y=620+b*1100*uc**.7+900*uc*uc; cv2.ellipse(F,(int(x),int(y)),(int(r_*1.5),max(1,int(r_*abs(math.sin(uc*7+r_))))),int(uc*300+r_*40),0,360,tuple(int(q) for q in COL[c_]),-1,cv2.LINE_AA)
    enc.stdin.write(F.tobytes())
enc.stdin.close(); enc.wait()
SR=A.SR; au=np.zeros(int((DUR+3)*SR)); rng=np.random.default_rng(2)
def tone(f,am,d=1.0): x=np.arange(int(d*SR))/SR; return am*(np.sin(2*np.pi*f*x)*np.exp(-4*x)+.42*np.sin(4*np.pi*f*x)*np.exp(-7*x)+.15*np.sin(2*np.pi*3.01*f*x)*np.exp(-11*x)+.25*np.sin(np.pi*f*x)*np.exp(-6*x))*np.clip(x*800,0,1)
def whoosh(d,am): n=int(d*SR); w=np.convolve(rng.normal(size=n),np.ones(10)/10,"same"); return am*w*np.sin(np.pi*np.arange(n)/n)**2
def pop(t,am=.3): x=np.arange(int(.07*SR))/SR; A.add(au,am*np.sin(2*np.pi*(300+2200*x)*x)*np.exp(-50*x),t)
A.add(au,whoosh(1.0,.55),0.02)
for t,(n,l) in zip(LT,mel): A.add(au,tone(659.26*2**(n/12),.5),t); A.add(au,tone(659.26*2**((n-12 if n else -8)/12),.16,.5),t); pop(t,.22)
for t in(T1,T2,T3): A.add(au,whoosh(.45,.5),t)
sc=[0,2,4,7,9,12,14,16,19,21,24]
for j in range(16): A.add(au,tone(523.25*2**(sc[j%11 if j<11 else 10]/12),.30,.5),T1+.45+j*1.42/16); pop(T1+.45+j*1.42/16,.18)
for j in range(20): A.add(au,tone(523.25*2**((sc[j//2])/12+(j%2)*.25),.32,.5),T2+.45+j*1.5/20); pop(T2+.45+j*1.5/20,.18)
x=np.arange(int(.4*SR))/SR; A.add(au,1.0*np.sin(2*np.pi*(95-90*x)*x)*np.exp(-11*x),T3+.68)
for j,n in enumerate((0,4,7,12,16,19)): A.add(au,tone(659.26*2**(n/12),.42,2.2),T3+1.05+j*.055)
au=au[:int(DUR*SR)]; au=np.tanh(au/np.percentile(abs(au),99.7)*1.0)*.9; q=int(.35*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(DUR,1),[round(q,2) for q in(T1,T2,T3)])

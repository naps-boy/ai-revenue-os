"""acc2 episode 1: 2027 falls apart around the Nonchalant Goat. He only reacts when he loses his snack."""
import math,random,subprocess,sys,os
import numpy as np, cairocffi as cairo
from goat import *
sys.path.insert(0,"/home/claude/aro/pipeline/ornaments"); import assemble as A
W,H,FPS=1080,1920,30; out=sys.argv[1]; still=[float(x) for x in sys.argv[2:]]; R=random.Random(5)
L=1.75; SC=5; T_END=SC*L; DROP=T_END+1.55; DUR=DROP+2.1
P=[[R.random() for _ in range(6)] for _ in range(90)]
def grad(c,a,b,y0=0,y1=H): g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); c.set_source(g); c.paint()
def burst(c,x,y,r,u,col):
    for i in range(18): a=i*.349; q=r*(1-(1-u)**3); ln(c,[(x+math.cos(a)*q*.55,y+math.sin(a)*q*.55+60*u*u),(x+math.cos(a)*q,y+math.sin(a)*q+90*u*u)],11*(1-u)+2,col,1-u)
def city(c,y,col,win,seed=1):
    r=random.Random(seed); x=-20
    while x<W+20:
        w=r.randint(110,190); h=r.randint(300,760); c.rectangle(x,y-h,w,h+500); fill(c,col)
        for a in range(int(x)+18,int(x+w)-26,38):
            for b in range(int(y-h)+26,int(y)-20,54):
                if r.random()<.55: c.rectangle(a,b,20,28); fill(c,win)
        x+=w+r.randint(-4,14)
def person(c,x,y,s,t,col,ph):   # panicking / partying crowd figure
    j=abs(math.sin(t*9+ph))*40*s; c.save(); c.translate(x,y-j); c.scale(s,s); w=math.sin(t*13+ph)*.5
    for k in(-1,1): ln(c,[(k*26,-150),(k*70,-215),(k*(70+30*w*k),-300)],26,INK); ln(c,[(k*26,-150),(k*70,-215),(k*(70+30*w*k),-300)],15,col); ln(c,[(k*16,-20),(k*(22+14*w),60)],30,INK); ln(c,[(k*16,-20),(k*(22+14*w),60)],18,(.25,.27,.36))
    smooth(c,[(-44,-165),(44,-165),(38,0),(-38,0)]); fs(c,col,8); ell(c,0,-222,46,50); fs(c,(.95,.78,.62) if ph%2<1 else (.50,.33,.22),8)
    for k in(-1,1): ell(c,k*16,-230,10,12); fs(c,(1,1,1),4); ell(c,k*16,-229,4,5); fill(c,INK)
    ell(c,0,-196,13,17); fs(c,(.45,.1,.14),5); c.restore()
def frame(c,t):
    i=min(SC,int(t/L)) if t<T_END else 5; u=t-i*L; sh=0; kw=dict(lid=.56); gx,gy,gs=540,1120,1.18; post=None; punch=1+.10*math.exp(-9*u)
    if i==0:   # midnight party
        grad(c,(.07,.05,.20),(.28,.12,.38)); city(c,1500,(.12,.09,.26),(1,.82,.42))
        for k in range(7): v=(u*1.1+P[k][0])%1; burst(c,90+P[k][1]*900,140+P[k][2]*620,190+120*P[k][3],v,[(1,.8,.3),(1,.4,.5),(.4,.85,1),(.6,1,.5)][k%4])
        c.rectangle(0,1500,W,420); fill(c,(.20,.14,.32)); [person(c,x,1640+40*(k%2),1.15,t,[(1,.45,.45),(.35,.75,1),(1,.8,.3),(.6,.9,.5),(.9,.55,1)][k%5],k*1.3) for k,x in enumerate((70,230,860,1010,-10,960))]
        post=lambda: [(c.save(),c.translate(P[k][0]*W,(P[k][1]*H+u*700+P[k][2]*300)%H),c.rotate(u*6+k),c.rectangle(-11,-6,22,12),fill(c,[(1,.8,.3),(1,.4,.5),(.4,.85,1),(.6,1,.5)][k%4]),c.restore()) for k in range(70)]
    if i==1:   # Monday at work
        f=.5+.5*math.sin(t*16); grad(c,(.93,.90,.84),(.80,.76,.70)); c.rectangle(0,0,W,H); fill(c,(1,.15,.15),.28*f)
        for k in range(4): rr(c,60+k*260,330,200,270,10); fs(c,(.62,.82,.94),9); ln(c,[(160+k*260,330),(160+k*260,600)],7)
        ell(c,900,200,84,84); fs(c,(1,1,1),12); ln(c,[(900,200),(900+54*math.cos(t*25),200+54*math.sin(t*25))],10,(.85,.2,.2)); ln(c,[(900,200),(900+38*math.cos(t*9),200+38*math.sin(t*9))],10)
        c.rectangle(0,1560,W,360); fill(c,(.52,.42,.38)); [person(c,x,1660,1.2,t,q,k*1.7) for k,(x,q) in enumerate(((90,(.95,.95,.98)),(250,(.5,.7,.95)),(850,(.98,.9,.6)),(1000,(.95,.95,.98))))]
        for x,ph in((60,0),(770,2)): rr(c,x,1440,250,170,14); fs(c,(.22,.25,.33),9); rr(c,x+16,1456,218,126,8); fill(c,(.95,.30,.30) if math.sin(t*20+ph)>0 else (.55,.1,.1)); ln(c,[(x+125,1484),(x+125,1530)],16,(1,1,1)); ell(c,x+125,1560,9,9); fill(c,(1,1,1))
        post=lambda: [(c.save(),c.translate(((P[k][0]*1400-160)+u*260*(P[k][3]-.5)*3)%W,(P[k][1]*H-u*420*(.4+P[k][2]))%H),c.rotate(k+u*5*(P[k][4]-.5)*2),c.rectangle(-44,-58,88,116),fs(c,(1,1,1),6),[ln(c,[(-28,q),(28,q)],5,(.7,.7,.76)) for q in(-32,-12,8,28)],c.restore()) for k in range(22)]; kw['wind']=.5*math.sin(t*12)
    if i==2:   # flood
        grad(c,(.36,.44,.52),(.55,.63,.68)); city(c,1300,(.30,.36,.44),(.75,.80,.70),4); lv=1560-760*min(1,u/1.1)
        for k in range(46): x=P[k][0]*W; y=(P[k][1]*H+u*2600)%H; ln(c,[(x,y),(x-14,y+70)],5,(.80,.88,.95),.6)
        def post():
            for q,(al,col,d) in enumerate(((.55,(.18,.48,.66),0),(.55,(.12,.38,.58),46))):
                c.move_to(0,H); [c.line_to(x,lv+d+math.sin(x/120+t*4+q*2)*18) for x in range(0,W+20,20)]; c.line_to(W,H); c.close_path(); fill(c,col,al)
            c.move_to(0,lv); [c.line_to(x,lv+math.sin(x/120+t*4)*18) for x in range(0,W+20,20)]; c.set_source_rgba(1,1,1,.85); c.set_line_width(9); c.stroke()
            X=-90+u*720; Y=lv-14+math.sin(X/120+t*4)*18; c.save(); c.translate(X,Y); c.rotate(.12*math.sin(t*5)); smooth(c,[(-74,-16),(-40,-34),(10,-30),(34,-44),(70,-30),(60,24),(0,40),(-60,24)]); fs(c,(1,.84,.24),8); ell(c,44,-66,34,32); fs(c,(1,.84,.24),8); ell(c,54,-72,6,7); fill(c,INK); smooth(c,[(72,-70),(104,-60),(74,-50)]); fs(c,(1,.5,.15),6); c.restore()
        kw['tilt']=.04*math.sin(t*3)
    if i==3:   # abduction
        grad(c,(.03,.06,.14),(.08,.20,.22)); [(ell(c,P[k][0]*W,P[k][1]*1200,3+3*P[k][2],3+3*P[k][2]),fill(c,(1,1,1),.8)) for k in range(50)]; c.rectangle(0,1560,W,400); fill(c,(.10,.24,.16))
        ux=540+16*math.sin(t*5); c.move_to(ux-150,330); c.line_to(ux+150,330); c.line_to(ux+430,1760); c.line_to(ux-430,1760); c.close_path(); fill(c,(.55,1,.70),.30+.06*math.sin(t*30)); gy=1190-150*(1-(1-min(1,u/1.5))**2); kw['tilt']=.10*math.sin(t*2.6)
        def post():
            smooth(c,[(ux-150,250),(ux-110,120),(ux,76),(ux+110,120),(ux+150,250)]); fs(c,(.60,.92,1),10); ell(c,ux,262,330,86); fs(c,(.62,.64,.72),11); [(ell(c,ux+q*106,272+abs(q)*-10,25,21),fs(c,[(1,.85,.3),(1,.35,.4),(.4,1,.6)][(q+int(t*10))%3],7)) for q in(-2,-1,0,1,2)]
            for x,ph,s in((130,0,1),(950,2,1)): y=1480-300*min(1,u/1.5)+20*math.sin(t*3+ph); c.save(); c.translate(x,y); c.rotate(u*1.6*(1 if ph else -1)); rr(c,-70,-44,140,88,34); fs(c,(.98,.98,.98),8); ell(c,-20,-6,22,18); fill(c,INK); ell(c,34,14,16,12); fill(c,INK); [ln(c,[(q,40),(q+4,84)],13) for q in(-46,-16,20,48)]; ell(c,86,-26,32,26); fs(c,(.98,.98,.98),8); ell(c,106,-18,14,12); fs(c,PINK,5); ell(c,84,-36,5,6); fill(c,INK); c.restore()
    if i==4:   # meteors and fire
        grad(c,(.35,.05,.05),(1,.45,.12)); city(c,1480,(.16,.05,.08),(1,.55,.12),9); sh=16
        for k in range(6):
            v=(u*.9+P[k][0])%1; x=P[k][1]*1300-60-v*380; y=-120+v*1500; c.save(); c.translate(x,y); smooth(c,[(-40,30),(30,-60),(150,-260),(70,-30),(44,44)]); fill(c,(1,.75,.2),.9); ell(c,0,0,54,54); fs(c,(.34,.20,.18),9); ell(c,-14,-10,13,11); fill(c,(.2,.1,.1)); ell(c,16,16,9,8); fill(c,(.2,.1,.1)); c.restore()
        def post():
            for q,(col,hh) in enumerate((((.98,.34,.08),430),((1,.68,.14),290),((1,.92,.45),150))):
                c.move_to(0,H); [c.line_to(x,H-hh*(.55+.45*math.sin(x*.021+t*13+q*2)*math.sin(x*.009-t*7+q))) for x in range(0,W+18,18)]; c.line_to(W,H); c.close_path(); fill(c,col,.92)
        kw["fire"]=1; punch=max(punch,1.04)
    if i==5:   # silence. one blink... then the snack drops
        grad(c,(1,.80,.58),(1,.92,.76)); ell(c,800,620,120,120); fill(c,(1,.96,.80)); smooth(c,[(-60,1420),(240,1330),(560,1400),(860,1310),(1160,1400),(1160,2000),(-60,2000)]); fill(c,(.62,.76,.46)); c.rectangle(0,1620,W,320); fill(c,(.52,.68,.38))
        d=t-DROP; kw['blink']=max(0,1-abs(u-.75)/.11); punch=1+.05*min(1,u/2)
        if d>-.05:
            k=max(0,d); wd=min(1,max(0,(d-.28)/.07)); kw.update(straw=1,chew=max(0,1-k*5),lid=.56-.60*wd,mouth=wd,pup=1-.34*wd,brow=1.2*wd,look=(.25*min(1,k*3),.9*min(1,k*3))); punch=1.05+.42*min(1,max(0,(d-.28)/.09))+.03*max(0,d-.3)
            sh=9*math.exp(-5*max(0,d-.3)) if wd else 0
            def post():
                f=min(1,k/.34); x=gx+70*gs+60*f; y=gy-284*gs-70*gs*0+(-60*f*(1-f)*4)+640*f*f*gs*.62; c.save(); c.translate(x,y); c.scale(gs,gs); c.rotate(f*3.0); sprig(c); c.restore()
    c.save(); fy=760; c.translate(540,fy); c.scale(punch,punch); c.translate(-540,-fy); c.translate(sh*math.sin(t*71),sh*math.cos(t*57))
    if i in(0,1,5): ell(c,gx,gy+745*gs,300*gs,40); fill(c,(0,0,0),.22)
    goat(c,t,gx,gy,gs,**kw); (post() if post else None); c.restore()
    if u<.07 and i>0: c.set_source_rgba(1,1,1,.75*(1-u/.07)); c.paint()
S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H)
def get(t):
    c=cairo.Context(S)
    # background must also be zoomed: draw scene with the same context
    frame(c,t); S.flush(); return np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4)[...,2::-1]
if still:
    from PIL import Image; ims=[Image.fromarray(get(t)).resize((270,480)) for t in still]; o=Image.new("RGB",(270*len(ims),480)); [o.paste(m,(270*k,0)) for k,m in enumerate(ims)]; o.save(out); sys.exit()
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","/tmp/ep1_v.mp4"],stdin=subprocess.PIPE)
for f in range(int(DUR*FPS)): p.stdin.write(get(f/FPS).tobytes())
p.stdin.close(); p.wait()
SR=A.SR; n=int((DUR+2)*SR); au=np.zeros(n); rng=np.random.default_rng(3); xs=lambda d:np.arange(int(d*SR))/SR
def lp(a,k): return np.convolve(a,np.ones(k)/k,"same")
# our own lazy lo-fi beat (soft chords + drums), it only stops when the snack drops
beat=L/3; mus=np.zeros(n); ch=[(0,4,7,11),(-3,0,4,7),(-7,-3,0,4),(-5,-1,2,5)]
b=0; t=0
while t<DROP:
    k=ch[(b//3)%4]
    if b%3==0:
        x=xs(beat*3.1); [A.add(mus,.085*(np.sin(2*np.pi*261.6*2**(q/12)*x+.4*np.sin(2*np.pi*4.2*x))+.3*np.sin(4*np.pi*261.6*2**(q/12)*x))*np.exp(-1.1*x)*np.clip(x*40,0,1),t+j*.018) for j,q in enumerate(k)]; A.add(mus,.30*np.sin(2*np.pi*65.4*2**(k[0]/12)*x)*np.exp(-1.6*x)*np.clip(x*60,0,1),t)
    x=xs(.25); A.add(mus,.55*np.sin(2*np.pi*(95*x-120*x*x))*np.exp(-13*x),t) if b%2==0 else A.add(mus,.22*lp(rng.normal(size=len(x)),3)*np.exp(-20*x),t)
    for h in(0,.55): x=xs(.05); A.add(mus,.07*np.diff(rng.normal(size=len(x)+1))*np.exp(-70*x),t+beat*h)
    b+=1; t+=beat
mus[int(DROP*SR):]=0; au+=mus*1.15
def nz(t0,d,k,am,f=None): a=lp(rng.normal(size=int(d*SR)),k); a*=np.sin(np.pi*np.arange(len(a))/len(a))**.35*(f(np.arange(len(a))/SR) if f else 1); A.add(au,am*a,t0)
for q in range(5): x=xs(.5); A.add(au,.5*np.sin(2*np.pi*(80-50*x)*x)*np.exp(-9*x),q*.33+.05); nz(q*.33+.05,.5,6,.22,lambda v:np.exp(-6*v))           # fireworks
nz(0,L,14,.5,lambda v:.6+.4*np.sin(2*np.pi*7*v))                                                                                                       # crowd
for q in range(7): x=xs(.11); A.add(au,.26*np.sign(np.sin(2*np.pi*(880 if q%2 else 1175)*x))*np.clip((.11-x)*60,0,1),L+q*.24)                           # alarm
nz(L,L,5,.16); nz(2*L,L,22,1.1); nz(2*L,L,4,.10)                                                                                                       # paper, flood, rain
x=xs(.16); [A.add(au,.24*np.sin(2*np.pi*(700+900*x/.16)*x)*np.exp(-9*x),2*L+w) for w in(.7,.95)]                                                       # duck squeak
x=xs(L); A.add(au,.22*np.sin(2*np.pi*(420*x+18*np.sin(2*np.pi*6*x)))*np.sin(np.pi*x/L)**.5,3*L); A.add(au,.12*np.sin(2*np.pi*(840*x+30*np.sin(2*np.pi*6*x))),3*L)      # ufo
nz(4*L,L,40,2.2); [A.add(au,1.0*np.sin(2*np.pi*(70-35*xs(.6))*xs(.6))*np.exp(-6*xs(.6)),4*L+w) for w in(.1,.6,1.1,1.5)]; nz(4*L,L,3,.10)                 # meteors, fire
x=xs(.09); A.add(au,.5*np.sin(2*np.pi*1900*x)*np.exp(-60*x),DROP+.34); x=xs(.06); A.add(au,.3*np.sin(2*np.pi*900*x)*np.exp(-60*x),DROP+.02)             # tiny tick of the snack landing
for q,f0 in enumerate((110,116.5,155.6)): x=xs(1.5); A.add(au,.42*(np.sin(2*np.pi*f0*x)+.5*np.sin(4*np.pi*f0*x)+.3*np.sin(6*np.pi*f0*x))*np.exp(-2.3*x)*np.clip(x*300,0,1),DROP+.34)   # dun!
au=au[:int(DUR*SR)]; au=np.tanh(au/np.percentile(abs(au),99.6)*1.0)*.9; q=int(.15*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav("/tmp/ep1_a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/ep1_v.mp4","-i","/tmp/ep1_a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(DUR,2))

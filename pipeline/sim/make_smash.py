import math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out=sys.argv[1]; SHAPE=sys.argv[2] if len(sys.argv)>2 else '2027'; tmp="/tmp/sm"; os.makedirs(tmp,exist_ok=True); FPS=30; STEP=4.0; TOTAL=2027 if SHAPE=='2027' else 1000
# --- the giant shape: 20 over 27
w,h=1250,2100; gx,gy=430,430
def rs(p):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=np.arange(0,d[-1],STEP); return np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
def smooth(p,sig=42):
    k=np.exp(-.5*(np.arange(-3*sig,3*sig+1)/sig)**2); k/=k.sum(); q=np.pad(p,((3*sig,3*sig),(0,0)),mode="reflect",reflect_type="odd"); return rs(np.c_[np.convolve(q[:,0],k,"valid"),np.convolve(q[:,1],k,"valid")])
def two(ox,oy):
    r=w/2; a=np.radians(np.linspace(195,395,90)); return smooth(rs([(ox+r+r*math.cos(t),oy+r+r*math.sin(t)) for t in a]+[(ox,oy+h),(ox+w,oy+h)]))
def zero(ox,oy):
    a=np.radians(np.linspace(100,440,240)); return rs([(ox+w/2+w/2*math.cos(t),oy+h/2+h/2*math.sin(t)) for t in a])
def seven(ox,oy): return smooth(rs([(ox+w*.34,oy+h),(ox+w,oy),(ox,oy)]))
def star(R=1900,k=.47):
    v=[((R if i%2==0 else R*k)*math.sin(i*math.pi/5),-(R if i%2==0 else R*k)*math.cos(i*math.pi/5)) for i in range(10)]
    a,b=np.array(v[9]),np.array(v[0]); m=a+(b-a)*.42; n=a+(b-a)*.30
    return smooth(rs([tuple(m)]+v+[tuple(n)]),36)
def moon(R=1850):
    a=np.radians(np.r_[np.arange(186,301,2)]); b0=np.radians(np.r_[np.arange(60,181,2)]); cx=.72*R; r=math.hypot(.5*R-cx,.866*R); t=math.atan2(-.866*R,.5*R-cx); t2=math.atan2(.866*R,.5*R-cx); t=t+2*math.pi
    top=[(R*math.cos(q),R*math.sin(q)) for q in a]; inn=[(cx+r*math.cos(q),r*math.sin(q)) for q in np.linspace(t,t2,120)]; bot=[(R*math.cos(q),R*math.sin(q)) for q in b0]
    return smooth(rs(top+inn[1:]+bot[1:]),44)
def cat():
    p=[(330,1235),(900,1130),(1330,800),(1500,300),(1480,-250),(1560,-900),(1500,-1500),(1380,-1560),(900,-1150),(450,-1020),(0,-1000)]
    return smooth(rs(p+[(-x,y) for x,y in p[::-1][1:]]+[(-60,1262),(110,1262)]),40)
G=[cat()] if SHAPE=='cat' else [moon()] if SHAPE=='moon' else [star()] if SHAPE=='star' else [two(0,0),zero(w+gx,0),two(0,h+gy),seven(w+gx,h+gy)]
pts=[];gap=[]
for i,g in enumerate(G):
    if i:
        a,b=pts[-1][-1],g[0]; t=np.linspace(0,1,60)[:,None]; m=(a+b)/2+np.array([0,-260]) if i!=2 else np.array([-150.,h-110]); q=rs((1-t)**2*a+2*t*(1-t)*m+t*t*b); pts.append(q); gap.append(np.ones(len(q)))
    pts.append(g); gap.append(np.zeros(len(g)))
P=np.concatenate(pts); gap=np.concatenate(gap); T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]; NP=len(P)
np.c_[P,N,gap].astype(np.float32).tofile(tmp+"/path.bin")
# --- In the Hall of the Mountain King (Grieg, 1875): (semitones from B, length in eighths)
a=[(0,1),(2,1),(3,1),(5,1),(7,1),(3,1),(7,2),(6,1),(2,1),(6,2),(5,1),(1,1),(5,2),(0,1),(2,1),(3,1),(5,1),(7,1),(3,1),(7,1),(12,1),(10,1),(7,1),(3,1),(7,1),(10,4)]
b=[(7,1),(9,1),(11,1),(12,1),(14,1),(11,1),(14,2),(15,1),(11,1),(15,2),(14,1),(11,1),(14,2),(7,1),(9,1),(11,1),(12,1),(14,1),(11,1),(14,2),(15,1),(11,1),(15,2),(14,4)]
mel=[(n,l) for n,l in a]+[(n,l) for n,l in b]+[(n+12,l) for n,l in a[:-1]]+[(22,2),(24,4)]
T0,T1=.262,.150
if SHAPE=='star':  # Offenbach, Galop infernal (Can-Can), 1858
    c1=[(2,1),(5,1),(4,1),(2,1),(7,2),(7,2),(7,1),(9,1),(4,1),(5,1),(2,2),(2,2),(2,1),(5,1),(4,1),(2,1)]
    can=[(0,2)]+c1+[(0,1),(12,1),(11,1),(9,1),(7,1),(5,1),(4,1),(2,1),(0,4)]+c1+[(0,1),(7,1),(2,1),(4,1)]
    mel=[(n+1,l) for n,l in can]+[(n+13,l) for n,l in [(0,4)]+can[1:]]+[(13,4)]; T0,T1=.185,.075
if SHAPE=='moon':  # Mozart, Rondo alla Turca (1783), semitones from A4
    B,A_,Gs,C,D,E,F,Dsh,b,a_,gs,c2,g,fs=2,0,-1,3,5,7,8,6,14,12,11,15,10,9
    run=[(B,1),(A_,1),(Gs,1),(A_,1),(C,4),(D,1),(C,1),(B,1),(C,1),(E,4),(F,1),(E,1),(Dsh,1),(E,1),(b,1),(a_,1),(gs,1),(a_,1),(b,1),(a_,1),(gs,1),(a_,1),(c2,4)]
    p1=run+[(a_,2),(c2,2)]+[(b,2),(a_,2),(g,2),(a_,2)]*2+[(b,2),(a_,2),(g,2),(fs,2),(E,4)]
    p2=[(E,2),(F,2),(10,2),(10,2),(a_,1),(10,1),(F,1),(E,1),(D,4)]*2+[(C,2),(D,2),(E,2),(E,2),(F,1),(E,1),(D,1),(C,1),(B,4)]*2
    p3=run+[(a_,2),(b,2),(c2,2),(b,2),(a_,2),(gs,2),(a_,2),(E,2),(F,2),(D,2),(C,4),(B,4),(A_,4)]
    mel=[(n-2,l) for n,l in p1+p2+p3]; T0,T1=.118,.044
if SHAPE=='cat':  # Rossini, William Tell overture finale (1829), semitones from B4
    l1=[(0,1),(0,1),(0,2),(0,1),(0,1),(0,2),(0,1),(0,1),(5,2),(7,2),(9,2)]; l2=[(0,1),(0,1),(0,2),(0,1),(0,1),(5,2),(9,1),(9,1),(7,2),(4,2),(0,2)]; l3=[(5,1),(9,1),(12,4),(10,1),(9,1),(7,1),(5,2),(9,2),(5,3)]
    A1=l1+l2+l1+l3; mel=A1+[(n+12,l) for n,l in A1[:-1]]+[(17,4)]; T0,T1=.172,.076
t=.75; notes=[]; pos=0; units=sum(l for _,l in mel)
for n,l in mel: notes.append((t,n)); u=pos/units; t+=l*(T0-T1*u); pos+=l
NT=len(notes); tend=notes[-1][0]
wt=np.array([1+1.7*(i/NT) for i in range(NT-1)])*np.array([l**.6 for _,l in mel[:-1]]); si=40+np.r_[0,np.cumsum(wt)/wt.sum()]*(NP-90)
cn=np.exp(np.linspace(0,1,NT-1)*4.6); cn=1+cn/cn.sum()*(TOTAL-NT); cum=np.r_[0,np.round(np.cumsum(cn))].astype(int); cum[-1]=TOTAL-1
bars=[]
for i in range(NT-1):
    m=cum[i+1]-cum[i]
    for j in range(m): bars.append(si[i]+(si[i+1]-si[i])*j/m)
bars.append(si[-1])
for k,x in enumerate(bars):        # no bars in the jumps: slide them to the next digit
    x=int(x)
    while gap[x]>.5: x+=1
    bars[k]=x
bars=np.maximum.accumulate(np.array(bars,float)); np.c_[bars,(bars/NP*3.1+.04)].astype(np.float32).tofile(tmp+"/bars.bin")
# --- motion: hit, tiny recoil, push through to the next hit
nt=np.array([x for x,_ in notes]); dur=tend+(3.4 if SHAPE=='cat' else 3.0); nf=int(dur*FPS); FR=[]; cam=None; full=(P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2; zf=min(960/(np.ptp(P[:,0])+200),1420/(np.ptp(P[:,1])+200)); prev=np.array(P[int(si[0])])
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
for f in range(nf):
    T_=f/FPS; i=int(np.searchsorted(nt,T_,"right"))-1
    if i<0: s=si[0]-34*(1-(T_/nt[0])**2)
    elif i>=NT-1: s=min(NP-2,si[-1]+18*(1-math.exp(-3*(T_-tend))))
    else:
        u=(T_-nt[i])/(nt[i+1]-nt[i]); rec=min(9,.25*(si[i+1]-si[i])); s=si[i]-rec*math.sin(math.pi*min(1,u*2.2))*(u<1/2.2)+(si[i+1]-si[i])*(max(0,(u-.18)/.82)**1.45)
    k=int(max(0,min(NP-1,s))); side=30*math.sin(T_*5.2)*(gap[k]<.5); p=P[k]+N[k]*side
    broken=int(np.searchsorted(bars,s+7,"right")) if i>=0 else 0
    if i>=NT-1: broken=TOTAL
    look=P[min(NP-1,k+45)]; tgt=p*.55+look*.45; cam=tgt if cam is None else cam+(tgt-cam)*.16; pr=T_/tend; z=1.62-.72*ease(pr)
    c=cam.copy(); inn=ease((T_-(.34 if SHAPE=='cat' else .12))/.75); rev=max(0,T_-tend-.12); o=ease(rev/.85); mix=min(inn,1-o); z=math.exp(math.log(zf)*(1-mix)+math.log(z)*mix); cw=mix**.35 if o==0 else mix; c=np.array(full)*(1-cw)+cam*cw
    if o==0 and inn<1: c=np.array(full)+(p-np.array(full))*(1-(1-inn)**2)
    hit=math.exp(-9*(T_-nt[i])) if i>=0 else 0; d=p-prev; ang=math.atan2(d[1],d[0]) if np.hypot(*d)>.5 else (FR[-1][8] if FR else 0); prev=p
    sh=(6+10*pr)*hit*(1 if o==0 else 0); c=c+np.array([math.sin(f*2.1),math.cos(f*2.7)])*sh/z*.5
    FR.append((p[0],p[1],c[0],c[1],z,broken,hit,rev,ang,s if i>=0 else 0))
np.array(FR,np.float32).tofile(tmp+"/frames.bin")
subprocess.run(["gcc","-O3","-march=native","-ffast-math",HERE+"/smash.c","-o","/tmp/smash","-lm"],check=True); subprocess.run(["/tmp/smash",tmp,tmp+"/o.raw"]+(["cat"] if SHAPE=="cat" else []),check=True)
font=subprocess.run(["fc-match","-f","%{file}","Poppins:bold"],capture_output=True,text=True).stdout; cache={}
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",tmp+"/v.mp4"],stdin=subprocess.PIPE); fi=open(tmp+"/o.raw","rb")
for fr in FR:
    im=np.frombuffer(fi.read(1080*1920*3),np.uint8).reshape(1920,1080,3).copy(); n=int(fr[5]); key=(n,int(fr[6]*4))
    if key not in cache:
        q=Image.new("L",(1080,190)); ImageDraw.Draw(q).text((540,95),f"{n:,}",font=ImageFont.truetype(font,112+3*key[1]),anchor="mm",fill=255); m=np.asarray(q).astype(np.float32)/255; g=np.asarray(q.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255; cache={key:(m[...,None],g[...,None])}
    m,g=cache[key]; z=im[170:360]; col=np.array([255,205,80] if n>=TOTAL else [255,255,255],np.float32); z[:]=np.clip(z*(1-.75*g)*(1-m)+col*m,0,255).astype(np.uint8); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); os.remove(tmp+"/o.raw")
# --- sound: one clean note per hit, nothing underneath
SR=A.SR; au=np.zeros(int((dur+3)*SR)); rng=np.random.default_rng(1)
def note(f,am,d=.9):
    x=np.arange(int(d*SR))/SR; y=np.sin(2*np.pi*f*x)*np.exp(-6*x)+.42*np.sin(2*np.pi*2*f*x)*np.exp(-9*x)+.16*np.sin(2*np.pi*3.98*f*x)*np.exp(-22*x); y+=.35*np.sin(2*np.pi*f/2*x)*np.exp(-8*x); k=int(.012*SR); y[:k]+=rng.normal(size=k)*.12*np.linspace(1,0,k); return am*y*np.clip(x*700,0,1)
for i,(t,n) in enumerate(notes):
    f=493.88*2**(n/12); A.add(au,note(f,.5+.25*i/NT),t); x=np.arange(int(.12*SR))/SR; A.add(au,.35*np.sin(2*np.pi*(95-160*x)*x)*np.exp(-26*x),t)
for k,n in enumerate((0,3,7,12,15,19)): A.add(au,note(246.94*2**(n/12),.5,2.6),tend+.004*k)
x=np.arange(int(1.6*SR))/SR; A.add(au,1.1*np.sin(2*np.pi*(64-12*x)*x)*np.exp(-3*x),tend); A.add(au,A.shatter(rng,dur=1.3,amp=.45),tend)
if SHAPE=='cat':  # a small synthetic mew when it wakes
    d_=.62; x=np.arange(int(d_*SR))/SR; u=x/d_; f0=430+330*np.sin(np.pi*np.minimum(1,u*1.15))**1.2; ph=2*np.pi*np.cumsum(f0)/SR; form=900+1500*np.sin(np.pi*u); y=sum(np.sin(k*ph)*np.exp(-((k*f0-form)/650)**2)+.12*np.sin(k*ph)/k for k in range(1,9)); A.add(au,.55*y*np.sin(np.pi*np.minimum(1,u))**.7,tend+1.15)
au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.6)*1.05)*.9; q=int(.35*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(tmp+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",tmp+"/v.mp4","-i",tmp+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True)
print("ok",round(dur,1),"notes",NT,"end",round(tend,1),"gaps",round(nt[1]-nt[0],3),round(nt[-3]-nt[-4],3),"counts",[int(FR[i][5]) for i in range(0,nf,45)],"path",NP)

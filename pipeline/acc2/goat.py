"""acc2 - the Nonchalant Goat: original character rig (vector, cairo). Beanie instead of horns, half-closed eyes, always chewing."""
import math, cairocffi as cairo
INK=(.13,.10,.14); CREAM=(.96,.90,.78); CREAM2=(.88,.79,.64); CAR=(.72,.50,.31); PINK=(.93,.66,.62); BEAN=(.93,.68,.16); BEAN2=(.80,.54,.08); HOOD=(.95,.95,.96); HOOD2=(.82,.83,.88); VEST=(.12,.50,.50); VEST2=(.07,.37,.39); VEST3=(.20,.62,.60); PANT=(.43,.43,.33); PANT2=(.34,.34,.26); GOLD=(1,.80,.24)
def smooth(c,p,close=True):
    n=len(p); c.move_to(*p[0])
    for i in range(n if close else n-1):
        a,b,d,e=p[(i-1)%n] if close or i else p[0],p[i],p[(i+1)%n],p[(i+2)%n] if close or i+2<n else p[-1]
        c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
    if close: c.close_path()
def fs(c,col,w=9,ink=INK,al=1):
    c.set_source_rgba(*col,al); c.fill_preserve(); c.set_source_rgba(*ink,al); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def fill(c,col,al=1): c.set_source_rgba(*col,al); c.fill()
def ln(c,p,w=8,col=INK,al=1):
    smooth(c,p,False); c.set_source_rgba(*col,al); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def ell(c,x,y,a,b,r=0): c.save(); c.translate(x,y); c.rotate(r); c.scale(a,b); c.new_sub_path(); c.arc(0,0,1,0,6.2832); c.restore()
def rr(c,x,y,w,h,r): c.new_sub_path(); c.arc(x+w-r,y+r,r,-1.5708,0); c.arc(x+w-r,y+h-r,r,0,1.5708); c.arc(x+r,y+h-r,r,1.5708,3.1416); c.arc(x+r,y+r,r,3.1416,4.7124); c.close_path()
def sprig(c,fire=0,t=0):
    ln(c,[(-8,2),(70,-6),(150,-30)],12,INK); ln(c,[(-8,2),(70,-6),(150,-30)],6.5,(.55,.78,.30))
    for q,z in((92,-12),(116,-20),(140,-28)): ell(c,q,z-9,15,6,-.7); fs(c,(.66,.86,.36),4); ell(c,q+5,z+8,15,6,.5); fs(c,(.66,.86,.36),4)
    if fire:
        f=1+.15*math.sin(t*31); smooth(c,[(138,-30),(150,-64*f),(160,-104*f),(176,-66*f),(184,-34),(162,-14)]); fs(c,(1,.55,.12),5); smooth(c,[(150,-32),(160,-62*f),(172,-34),(162,-22)]); fill(c,(1,.90,.35))
def goat(c,t,x=540,y=1000,s=1.0,chew=1.0,lid=.56,look=(0,0),tilt=0,wind=0,blink=0,brow=0,straw=None,mouth=0,pup=1.0,fire=0):
    """x,y = middle of the chest. lid 0 open..1 closed."""
    br=math.sin(t*1.9)*4; ch=t*5.2; jx=math.sin(ch)*15*chew; jy=(1-math.cos(ch*2))*6*chew
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(tilt*.3)
    # legs: cargo pants, white socks, slides
    for k in(-1,1):
        smooth(c,[(k*14,300),(k*150,290),(k*168,470),(k*158,640),(k*52,646),(k*36,470)]); fs(c,PANT)
        smooth(c,[(k*112,420),(k*164,412),(k*166,500),(k*116,508)]); fs(c,PANT2,6)
        smooth(c,[(k*58,636),(k*150,632),(k*152,700),(k*60,702)]); fs(c,(.98,.98,.98),7); ln(c,[(k*62,662),(k*150,658)],5,(.85,.25,.25))
        smooth(c,[(k*40,700),(k*100,680),(k*176,694),(k*190,736),(k*36,742)]); fs(c,(.97,.97,.97),8); smooth(c,[(k*50,694),(k*110,668),(k*170,690),(k*176,712),(k*48,718)]); fs(c,(.16,.17,.22),8); ln(c,[(k*34,742),(k*192,738)],11,INK)
    # arms behind vest: hoodie sleeves, hands in pockets
    for k in(-1,1):
        smooth(c,[(k*150,-130+br),(k*226,-96+br),(k*262,40),(k*244,170),(k*196,262),(k*140,250),(k*160,130),(k*150,20)]); fs(c,HOOD); ln(c,[(k*238,20),(k*212,50)],6,HOOD2); ln(c,[(k*240,90),(k*204,112)],6,HOOD2)
    # body
    smooth(c,[(-150,-150+br),(0,-176+br),(150,-150+br),(176,40),(172,300),(0,326),(-172,300),(-176,40)]); fs(c,HOOD)
    # puffer vest, two panels
    for k in(-1,1):
        P=[(k*58,-158+br),(k*158,-150+br),(k*196,-60),(k*192,70),(k*196,190),(k*180,272),(k*60,286),(k*44,120),(k*40,-30)]; smooth(c,P); fs(c,VEST,9)
        c.save(); smooth(c,P); c.clip()
        for j,q in enumerate((-78,4,86,168,250)): ln(c,[(k*30,q+8+br*.5),(k*110,q+20),(k*210,q+2)],7,VEST2); ln(c,[(k*60,q-34),(k*120,q-28)],9,VEST3,.75)
        c.restore(); smooth(c,P); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
        rr(c,min(k*92,k*176),206,84,12,6); fill(c,VEST2); ln(c,[(k*88,214),(k*178,206)],8)
    # neck + hood + chain with bell
    smooth(c,[(-92,-250+br),(92,-250+br),(104,-140+br),(0,-112+br),(-104,-140+br)]); fs(c,CREAM)
    smooth(c,[(-150,-176+br),(-70,-196+br),(0,-130+br),(70,-196+br),(150,-176+br),(110,-96+br),(0,-66+br),(-110,-96+br)]); fs(c,HOOD); ln(c,[(-34,-92+br),(-38,-10+br)],8,HOOD2); ln(c,[(34,-92+br),(38,-10+br)],8,HOOD2)
    sw=math.sin(t*1.9+1)*3+wind*10; ln(c,[(-84,-150+br),(-40,-84+br),(sw,-58+br),(40,-84+br),(84,-150+br)],11,INK); ln(c,[(-84,-150+br),(-40,-84+br),(sw,-58+br),(40,-84+br),(84,-150+br)],6,GOLD)
    smooth(c,[(sw-16,-56+br),(sw+16,-56+br),(sw+26,-8+br),(sw+32,4+br),(sw-32,4+br),(sw-26,-8+br)]); fs(c,GOLD,7); ell(c,sw,8+br,8,8); fs(c,(.75,.55,.1),5)
    # head
    c.translate(0,-250+br); c.rotate(tilt); c.translate(0,-150)
    for k in(-1,1):   # long relaxed ears
        f=math.sin(t*1.9+k)*.05+wind*.25*k; c.save(); c.translate(k*136,-62); c.rotate(k*(.42+f)); smooth(c,[(k*-20,-34),(k*80,-50),(k*188,-8),(k*214,36),(k*120,44),(k*0,36)]); fs(c,CAR); smooth(c,[(k*24,-12),(k*96,-20),(k*170,14),(k*104,24)]); fill(c,PINK); c.restore()
    smooth(c,[(-132,-150),(0,-186),(132,-150),(150,-40),(122,70),(96,150),(0,190),(-96,150),(-122,70),(-150,-40)]); fs(c,CREAM)
    c.save(); smooth(c,[(-132,-150),(0,-186),(132,-150),(150,-40),(122,70),(96,150),(0,190),(-96,150),(-122,70),(-150,-40)]); c.clip(); smooth(c,[(30,-200),(180,-180),(180,40),(96,66),(40,-10),(26,-90)]); fill(c,CAR,.92); smooth(c,[(-170,70),(-110,120),(-80,210),(-170,220)]); fill(c,CREAM2,.7); c.restore()
    # chewing muzzle
    c.save(); c.translate(jx*.55,jy*.5)
    smooth(c,[(-46+jx*.3,160+jy),(46+jx*.3,160+jy),(44+jx*.6,232+jy),(30+jx*.8,290+jy),(6+jx,352+jy),(-20+jx*.8,300+jy),(-42+jx*.6,236+jy)]); fs(c,(1,.98,.94),8); ln(c,[(-12+jx*.5,206+jy),(-6+jx*.9,290+jy)],5,CREAM2); ln(c,[(16+jx*.5,206+jy),(12+jx*.9,276+jy)],5,CREAM2)   # goatee
    smooth(c,[(-74+jx*.5,96+jy),(0,112+jy),(74+jx*.5,96+jy),(62+jx*.6,162+jy+mouth*26),(0+jx*.5,184+jy+mouth*34),(-62+jx*.6,162+jy+mouth*26)]); fs(c,(.99,.95,.86),8)
    smooth(c,[(-82,36),(-48,2),(0,-8),(48,2),(82,36),(86,94),(50,124),(0,118),(-50,124),(-86,94)]); fs(c,(1,.97,.90),8)
    if mouth>0: smooth(c,[(-46,112),(0,118),(46,112),(36,136+mouth*22),(0,142+mouth*28),(-36,136+mouth*22)]); fs(c,(.45,.12,.16),7)
    smooth(c,[(-38,26),(0,18),(38,26),(20,56),(0,64),(-20,56)]); fs(c,(.80,.50,.50),6)
    for k in(-1,1): ell(c,k*16,38,7,5,k*-.5); fill(c,(.42,.20,.22))
    ln(c,[(0,72),(0,112)],6); ln(c,[(-58,114),(-28,122),(0,112),(28,122),(60,106)],7)
    a=.10*math.sin(ch)*chew
    if straw is None: c.save(); c.translate(60,116); c.rotate(a-.10); sprig(c,fire,t); c.restore()
    c.restore()
    # eyes: heavy lids, tired friendly look
    L=max(lid,blink)
    for k in(-1,1):
        ex,ey=k*66,-44; ell(c,ex,ey,45,40); fs(c,(1,1,1),7); c.save(); ell(c,ex,ey,45,40); c.clip()
        px,py=ex+look[0]*18,ey+8+look[1]*12; ell(c,px,py,21*pup,23*pup); fill(c,(.36,.24,.12)); ell(c,px,py,12*pup,14*pup); fill(c,(.05,.04,.06)); ell(c,px-7,py-8,6,6); fill(c,(1,1,1))
        lc=CAR if k>0 else CREAM2; yy=ey-44+84*L; c.rectangle(ex-60,ey-60,120,yy-(ey-60)); fill(c,lc); ln(c,[(ex-52,yy+2),(ex,yy+3),(ex+52,yy+2)],8); c.restore(); ell(c,ex,ey,45,40); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        ln(c,[(ex-34,ey+50),(ex,ey+58),(ex+34,ey+50)],5,CREAM2 if k<0 else (.60,.40,.24)); ln(c,[(ex-40,ey-60-brow*(18 if k>0 else 0)),(ex,ey-66-brow*(26 if k>0 else 0)),(ex+40,ey-60-brow*(18 if k>0 else 0))],10)
    # beanie
    smooth(c,[(-150,-112),(-146,-200),(-84,-284),(0,-304),(84,-284),(146,-200),(150,-112),(0,-140)]); fs(c,BEAN); c.save(); smooth(c,[(-150,-112),(-146,-200),(-84,-284),(0,-304),(84,-284),(146,-200),(150,-112),(0,-140)]); c.clip()
    for q in range(-3,4): ln(c,[(q*16,-310),(q*34,-220),(q*46,-120)],5,BEAN2,.8)
    c.restore(); smooth(c,[(-164,-116),(-156,-176),(0,-204),(156,-176),(164,-116),(0,-146)]); fs(c,BEAN); 
    for q in range(-5,6): ln(c,[(q*28,-188+abs(q)*3.6),(q*29,-142+abs(q)*4.6)],5,BEAN2,.9)
    ell(c,wind*14,-318,34,31); fs(c,(1,.97,.9),8)
    c.restore()
if __name__=="__main__":
    S=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); c=cairo.Context(S); c.set_source_rgb(.70,.86,.92); c.paint(); c.set_source_rgb(.56,.76,.52); c.rectangle(0,1500,1080,420); c.fill(); ell(c,540,1700,300,40); fill(c,(.2,.3,.2),.35); goat(c,.2,540,960,1.0); S.write_to_png("/tmp/goat1.png")

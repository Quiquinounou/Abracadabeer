# Fabrique les textures du jeu (toutes calculées, aucune image empruntée).
import numpy as np, math
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
import os; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex','')
rs=np.random.default_rng(7)
def band(h,w,H,W,lo,hi,b=2.0):   # bruit périodique, longueurs d'onde lo..hi en mètres
    f=np.fft.fft2(rs.standard_normal((h,w))); fy=np.fft.fftfreq(h,H/h)[:,None]; fx=np.fft.fftfreq(w,W/w)[None]; k=np.hypot(fx,fy); k[0,0]=1
    f*=(k**(-b/2-.5))*np.exp(-(k*lo)**4*.2)*(1-np.exp(-(k*hi)**4)); r=np.real(np.fft.ifft2(f)); return r/r.std()
def worley(h,w,H,W,n):   # distance au point le plus proche + identifiant, périodique
    from scipy.spatial import cKDTree
    p=rs.random((n,2))*[H,W]; q=np.concatenate([p+[a*H,b*W] for a in(-1,0,1) for b in(-1,0,1)]); t=cKDTree(q); yy,xx=np.mgrid[0:h,0:w]; d,i=t.query(np.stack([(yy+.5)*H/h,(xx+.5)*W/w],-1).reshape(-1,2),k=2,workers=-1); return d[:,0].reshape(h,w),d[:,1].reshape(h,w),(i[:,0]%n).reshape(h,w)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:a+(b-a)*t
blur=lambda x,s:nd.gaussian_filter(x,s,mode='wrap'); C=lambda *c:np.array(c,float)
def cols(*l):   # empile (couleur, masque)
    o=np.ones(l[0][1].shape+(3,))*l[0][0]
    for c,m in l[1:]: o=mix(o,np.asarray(c),m[...,None])
    return o
def ecrit(nom,hm,col,ro,H,W,force=1,ao=1,taille=None):
    h,w=hm.shape; gy=(np.roll(hm,-1,0)-np.roll(hm,1,0))/(2*H/h)*force; gx=(np.roll(hm,-1,1)-np.roll(hm,1,1))/(2*W/w)*force; l=1/np.sqrt(gx*gx+gy*gy+1); n=np.stack([-gx*l,gy*l,l],-1)*.5+.5   # l'image est retournée au chargement : y vers le haut
    px=h/H; a=np.clip(1+(hm-blur(hm,.05*px))*7*ao,.45,1.15)*np.clip(1+(hm-blur(hm,.3*px))*3*ao,.55,1.15)
    sv=lambda a,e,q:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize(taille or (w,h),Image.LANCZOS).save(O+nom+e+'.jpg',quality=q,subsampling=0)
    sv(col*a[...,None],'_c',84); sv(n,'_n',80); Image.fromarray((np.clip(ro,0,1)*255).astype(np.uint8)).resize(tuple(s//2 for s in (taille or (w,h)))).save(O+nom+'_r.jpg',quality=82)
def pneus(h,w,H,W,voies,larg=.25):   # renvoie masque d'ornière, bourrelets, sculptures
    y=(np.arange(h)+.5)*H/h; x=(np.arange(w)+.5)*W/w-W/2; O_=np.zeros((h,w)); B=np.zeros((h,w)); S=np.zeros((h,w)); bruit=band(h,w,H,W,.05,.5,1.2)*.035
    for x0,am,ph,fo in voies:
        c=x0+am*np.sin(2*np.pi*y/H+ph)+am*.45*np.sin(4*np.pi*y/H+ph*2.3)+.05*np.sin(14*np.pi*y/H+ph)
        for e in(-.76,.76):
            d=np.abs(x[None]-c[:,None]-e); de=d+bruit; m=ss(larg*.62,larg*.40,de)*fo; O_=np.maximum(O_,m); B=np.maximum(B,np.exp(-((de-larg*.95)/(larg*.42))**2)*fo)
            u=(x[None]-c[:,None]-e)/larg*2; s=((y[:,None]*7+np.abs(u)*.8)%1<.55)*(np.abs((np.abs(u)-.42))>.08)*1.; S=np.where(m>=O_-1e-6,s*m,S)
    return O_,B,nd.gaussian_filter(S,.7,mode='wrap')
def cailloux(h,w,H,W,n,r0,r1,dens):
    d,d2,i=worley(h,w,H,W,n); R=(r0+(r1-r0)*rs.random(n)**2.5)*(rs.random(n)<dens); r=R[i]; k=np.sqrt(np.clip(1-(d/np.maximum(r,1e-4))**2,0,1))*(r>0); t=rs.random(n)[i]; return k*np.maximum(r,0),(k>.05)*1.,t
G=(2048,1024,36.,19.2)
def r_neige():
    h,w,H,W=G; W=19.2; g=band(h,w,H,W,.9,5)*.028+band(h,w,H,W,.16,.7,1.8)*.009+band(h,w,H,W,.03,.12,1)*.0015
    m,b,s=pneus(h,w,H,W,[(-2.3,.5,0,1),(-1.5,.7,1.2,.7),(1.7,.55,2.2,1),(2.5,.8,3.6,.65),(.2,1.5,5,.55),(-3.9,.5,2,.35),(4.2,.5,.5,.3)],.31)
    mot=np.clip(band(h,w,H,W,.07,.35,1.2),0,3); b2=b*(.35+mot*.75); kh,km,kt=cailloux(h,w,H,W,9000,.02,.12,.4); km*=ss(.15,.5,blur(b,12)+.12); kh*=km
    hm=g*(1-m*.7)-m*.085+b2*.055+s*.02+kh*.6; gl=ss(.5,1.3,band(h,w,H,W,.8,4))*(1-m)*(1-b*.8)*ss(6.6,4.5,np.abs((np.arange(w)+.5)*W/w-W/2))[None]
    terre=ss(.1,1.4,band(h,w,H,W,.1,1.4,1.4)+.65)*m; c=cols((C(.90,.915,.94),m),(C(.62,.66,.73),m*.75),(C(.31,.265,.225),terre*.82),(C(.56,.65,.72),gl*.5),(C(.95,.96,.98),km*.8)); c*=(1+band(h,w,H,W,.4,4)*.02)[...,None]
    ecrit('r_neige',hm,c,.74-gl*.52-m*.2-s*.05+terre*.2,H,W,1.25)
def s_neige():
    h=w=1024; H=W=10.; d,d2,i=worley(h,w,H,W,900); mo=np.clip(1-d/.22,0,1)**.6*(rs.random(900)<.35)[i]; mo=blur(mo,2)*ss(-.2,1.1,band(h,w,H,W,.8,5))
    b=band(h,w,H,W,.5,4,2.6); hm=b*.05+np.abs(band(h,w,H,W,.25,1.2,1.8))*-.02+band(h,w,H,W,.05,.25,1.2)*.006+mo*.06; c=np.ones((h,w,3))*C(.90,.915,.945); ecrit('s_neige',hm,c,.78-np.clip(band(h,w,H,W,.02,.08,.5),0,2)*.12,H,W,1.35,.8)
def r_desert():
    h,w,H,W=G; W=22.; m,b,s=pneus(h,w,H,W,[(-2.6,.5,0,1),(-1.7,.8,1.2,.6),(2,.6,2.2,1),(2.9,.8,3.6,.6),(.1,1.6,5,.5),(-5,.5,2,.4),(5.2,.6,.5,.4)],.3); y=(np.arange(h)+.5)*H/h; x=(np.arange(w)+.5)*W/w
    vag=np.sin(2*np.pi*(y[:,None]*60/H*1.+band(h,w,H,W,.8,5)*.16))*.5+.5; kh,km,kt=cailloux(h,w,H,W,16000,.015,.075,.32); km*=1-m*.85; kh*=km; hm=band(h,w,H,W,.6,5)*.03+vag*.014*(1-m)+band(h,w,H,W,.03,.3,1.2)*.006-m*.06+b*.04*(.6+np.clip(band(h,w,H,W,.08,.4,1),-.5,2)*.5)+s*.014+kh*.9
    t=band(h,w,H,W,.6,6); c=cols((C(.66,.45,.27),m),(C(.74,.53,.33),ss(-1,1.5,t)),(C(.50,.32,.185),m*.55),(C(.50,.36,.26),km*(.4+kt*.5)),(C(.78,.64,.5),km*(kt>.75)*.7)); ecrit('r_desert',hm,c,.93-m*.12-km*.1,H,W,1.25)
def s_desert():
    h=w=1024; H=W=9.; y=(np.arange(h)+.5)*H/h; p=(y[:,None]*18/H+band(h,w,H,W,.9,5,2.6)*.42)%1; r=np.where(p<.72,p/.72,(1-p)/.28); r=blur(r,3); kh,km,kt=cailloux(h,w,H,W,2600,.015,.07,.10); hm=r*.035+band(h,w,H,W,.8,4)*.02+band(h,w,H,W,.02,.12,1)*.002+kh; k=.76+r*.16+band(h,w,H,W,.5,4)*.02; c=cols((C(1,1,1),k),(C(.62,.55,.52),km*.7))*k[...,None]; ecrit('s_desert',hm,c,.95-km*.15,H,W,1.1,.6)
def r_foret():
    h,w,H,W=G; W=17.8; m,b,s=pneus(h,w,H,W,[(-1.9,.35,0,1),(-1.3,.5,1.4,.7),(1.8,.35,2.2,1),(2.3,.5,3.8,.6)],.34); m=blur(m,3); kh,km,kt=cailloux(h,w,H,W,30000,.012,.065,.55); km*=1-m*.55; kh*=km; fl,fm,ft=feuilles(h,w,H,W,900,m); x=(np.arange(w)+.5)*W/w-W/2
    hm=band(h,w,H,W,.6,5)*.03+band(h,w,H,W,.03,.4,1.2)*.009-m*.075+b*.03+s*.012*m+kh*.85+fm*.012; t=band(h,w,H,W,.5,6); bord=ss(4.3,6.6,np.abs(x)[None]+t*.4); c=cols((C(.40,.305,.215),m),(C(.48,.38,.28),ss(-1,1.6,t)),(C(.235,.17,.115),m*.8),(C(.47,.43,.38),km*(.35+kt*.5)),(C(.27,.28,.10),bord*.7)); c=mix(c,fl,(fm*(.9))[...,None]); ecrit('r_foret',hm,c,.92-m*.3-km*.12,H,W,1.25)
def feuilles(h,w,H,W,n,m=None):
    S=2; im=Image.new('RGBA',(w*S//2,h*S//2),(0,0,0,0)); d=ImageDraw.Draw(im); px=w*S/2/W; ton=[(176,84,30),(196,120,38),(150,58,22),(206,150,52),(122,76,40),(98,60,32)]
    for _ in range(n):
        x,y=rs.random()*W,rs.random()*H
        if m is not None and m[int(y/H*h)%h,int(x/W*w)%w]>.4 and rs.random()<.8: continue
        a=rs.random()*6.28; l=.045+rs.random()*.05; pts=[]
        for t in np.linspace(0,2*np.pi,11)[:-1]:
            r=l*(1 if abs(math.sin(t*2.5))>.5 else .62); pts.append((math.cos(t)*r*1.15,math.sin(t)*r*.8))
        c=ton[rs.integers(6)]; k=.8+rs.random()*.35
        for ox in(-W,0,W):
            for oy in(-H,0,H):
                X,Y=x+ox,y+oy
                if -.2<X<W+.2 and -.2<Y<H+.2: d.polygon([((X+p*math.cos(a)-q*math.sin(a))*px,(Y+p*math.sin(a)+q*math.cos(a))*px) for p,q in pts],fill=tuple(int(min(255,v*k)) for v in c)+(255,))
    A=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(float)/255; al=A[...,3]; return A[...,:3]/np.maximum(al,.02)[...,None]*(al>.02)[...,None],al,None
def s_foret():
    h=w=1024; H=W=8.; fl,fm,_=feuilles(h,w,H,W,2300); im=Image.new('L',(w,h),0); br=Image.new('L',(w,h),110); d=ImageDraw.Draw(im); db=ImageDraw.Draw(br)
    for _ in range(26000):
        x,y=rs.random(2)*w; a=rs.random()*6.28; l=8+rs.random()*20; q=int(90+rs.random()*165)
        for ox in(-w,0,w):
            if -30<x+ox<w+30: d.line([(x+ox,y),(x+ox+math.cos(a)*l,y+math.sin(a)*l)],fill=q,width=2)
    g=np.asarray(im)/255.; b=band(h,w,H,W,.5,4); hm=g*.03+b*.035+fm*.012; k=.42+g*.62; c=np.stack([k*1.0,k*1.0,k*.92],-1); mf=fm*ss(-.6,.9,band(h,w,H,W,.7,4)); c=mix(c,fl*C(2.2,1.9,2.0),mf[...,None]*.85); ecrit('s_foret',hm,c,.95-g*.1,H,W,1.2)
def r_ville():
    h,w,H,W=G; W=22.; g=band(h,w,H,W,.012,.05,.4); d,d2,i=worley(h,w,H,W,150); f=np.clip(1-(d2-d+band(h,w,H,W,.1,.8)*.05)/.028,0,1)*ss(.1,1.1,band(h,w,H,W,1.5,8)); x=(np.arange(w)+.5)*W/w-W/2; y=(np.arange(h)+.5)*H/h; t=band(h,w,H,W,1,8); rap=np.zeros((h,w)); j=np.zeros((h,w))
    for a,b,l,L in[(-5.5,4,2.6,7),(1.2,17,3,5),(4.4,27,2,6.5),(-2.4,30,1.3,3)]:
        q=np.minimum(l/2-np.abs(x-a-l/2),1)[None]*1.; q=np.minimum(l/2-np.abs(x[None]-a-l/2),L/2-np.abs(y[:,None]-b-L/2 if b+L<H else y[:,None]-b-L/2)); rap=np.maximum(rap,(q>0)*1.); j=np.maximum(j,(np.abs(q+band(h,w,H,W,.1,.6)*.012)<.05)*1.)
    X=np.abs(x)[None]; us=ss(-.9,.9,band(h,w,H,W,.05,.8,1.3)+.95); li=np.maximum((np.abs(x)[None]<.08)*((y[:,None]%9)<4.5),(np.abs(X-7.35)<.075)*1.)*us; ro=sum(np.exp(-((x-a)/.5)**2) for a in(-4.7,-2.9,2.9,4.7))[None]
    k=.275+g*.035+t*.012-ro*.03; k=np.where(rap>0,k*.8,k); k=k*(1-f*.6)*(1-j*.55); c=np.stack([k,k,k*1.04],-1); c=mix(c,C(.82,.81,.77),(li*.92)[...,None]); hm=g*.0025-f*.012+li*.003+band(h,w,H,W,.8,6)*.008; ecrit('r_ville',hm,c,.84-ro*.1-rap*.05-j*.4-li*.2,H,W,1.4,.7)
    h=w=1024; H=W=6.; y,x=np.mgrid[0:h,0:w]*H/h; q=np.minimum(np.minimum(x%.75,.75-x%.75),np.minimum(y%.75,.75-y%.75)); j=ss(.012,.004,q); id_=rs.random((8,8))[(y/.75).astype(int)%8,(x/.75).astype(int)%8]; k=.70+id_*.1+band(h,w,H,W,.01,.05,.4)*.02+band(h,w,H,W,.4,3)*.03-j*.35; ecrit('s_ville',-j*.01+id_*.003+band(h,w,H,W,.01,.05,.4)*.0008,np.stack([k,k*.985,k*.96],-1),.85-j*.1,H,W,1,.6)
def s_ville():
    h=w=1024; H=W=6.; y,x=np.mgrid[0:h,0:w]*H/h; q=np.minimum(np.minimum(x%.75,.75-x%.75),np.minimum(y%.75,.75-y%.75)); j=ss(.012,.004,q); d=rs.random((8,8))[(y/.75).astype(int)%8,(x/.75).astype(int)%8]; k=.70+d*.1+band(h,w,H,W,.01,.05,.4)*.02+band(h,w,H,W,.4,3)*.03-j*.35; ecrit('s_ville',-j*.01+d*.003+band(h,w,H,W,.01,.05,.4)*.0008,np.stack([k,k*.985,k*.96],-1),.85-j*.1,H,W,1,.6)
# ---- branche de sapin / feuillage (transparence) ----
def coul_bord(im):
    A=np.asarray(im).astype(float); al=A[...,3:]/255; m=(A[...,:3]*al).sum((0,1))/al.sum(); b=np.stack([nd.gaussian_filter(A[...,k]*al[...,0],8) for k in range(3)],-1)/np.maximum(nd.gaussian_filter(al[...,0],8),1e-3)[...,None]; q=np.where(al>.5,A[...,:3],np.where(nd.gaussian_filter(al,(8,8,0))>.004,b,m)); return Image.fromarray(np.concatenate([q,A[...,3:]],-1).clip(0,255).astype(np.uint8))
def branche(nom,neige):
    S=2; N=512*S; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); r=rs.random; seg=[]
    def aig(x,y,a,l,prof):   # rameau garni d'aiguilles
        n=int(l/3.2/S*1.5); lp=(17-prof*2.5)*S
        for i in range(n):
            t=i/n; px,py=x+math.cos(a)*l*t,y+math.sin(a)*l*t
            for s in(-1,1):
                b=a+s*(.75+r()*.5)-(.25*t*s); q=lp*(1-t*.35)*(.7+r()*.5); v=.55+r()*.75; c=(int(38*v+r()*10),int(50*v+r()*8),int(33*v)); d.line([(px,py),(px+math.cos(b)*q,py+math.sin(b)*q)],fill=c+(255,),width=int(1.7*S))
        d.line([(x,y),(x+math.cos(a)*l,y+math.sin(a)*l)],fill=(52,38,27,255),width=2*S); seg.append((x,y,a,l))
    aig(4*S,256*S,0,470*S,0)
    for i in range(15):
        t=.05+i/15*.84; 
        for s in(-1,1):
            l=(1-t)**.8*215*S*(.75+r()*.4)+20*S; a=s*(.86+r()*.22); x=4*S+470*S*t; aig(x,256*S,a,l,1)
            for j in range(int(l/(40*S))):
                u=.3+j*.22; 
                if u<.95: aig(x+math.cos(a)*l*u,256*S+math.sin(a)*l*u,a-s*.7*(1 if j%2 else -.9),l*(1-u)*.55+12*S,2)
    if neige:
        for x,y,a,l in seg:
            for i in range(int(l/(3.2*S))):
                if r()<.55:
                    t=r(); px,py=x+math.cos(a)*l*t+(r()-.5)*11*S,y+math.sin(a)*l*t+(r()-.5)*11*S; q=(1+r()**2*3.6)*S; v=int(165+r()*80); b=a+(r()-.5); d.line([(px-math.cos(b)*q*1.6,py-math.sin(b)*q*1.6),(px+math.cos(b)*q*1.6,py+math.sin(b)*q*1.6)],fill=(v-8,v-3,v+4,255),width=int(q*1.1)+1)
    coul_bord(im.resize((512,512),Image.LANCZOS)).save(O+nom+'.png',optimize=True)
def feuillage():
    S=2; N=512*S; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); r=rs.random
    for i in range(14):
        a=r()*6.28; l=(90+r()*120)*S; d.line([(N/2,N/2),(N/2+math.cos(a)*l,N/2+math.sin(a)*l)],fill=(80,64,50,255),width=3*S)
    for i in range(620):
        R=math.sqrt(r())*225*S; a=r()*6.28; x,y=N/2+math.cos(a)*R,N/2+math.sin(a)*R; b=r()*6.28; l=(13+r()*12)*S; v=int(105+r()*150); pts=[(x+math.cos(b+t)*l*(1 if k%2 else .6),y+math.sin(b+t)*l*(1 if k%2 else .6)*.75) for k,t in enumerate(np.linspace(0,6.28,11)[:-1])]; d.polygon(pts,fill=(v,int(v*.98),int(v*.94),255)); d.line([(x,y),(x+math.cos(b)*l,y+math.sin(b)*l*.75)],fill=(int(v*.7),)*3+(255,),width=S)
    coul_bord(im.resize((512,512),Image.LANCZOS)).save(O+'feuilles.png',optimize=True)
# ---- montagnes : anneau (angle, rayon) ----
def monts():
    NA,NR=4096,512; L=np.random.default_rng(3).random((512,512))
    def vn(x,y):
        i=np.floor(x).astype(int); j=np.floor(y).astype(int); f=x-i; g=y-j; u=f**3*(f*(f*6-15)+10); v=g**3*(g*(g*6-15)+10); du=30*f*f*(f*(f-2)+1); dv=30*g*g*(g*(g-2)+1); a=L[i%512,j%512]; b=L[(i+1)%512,j%512]; c=L[i%512,(j+1)%512]; d=L[(i+1)%512,(j+1)%512]; k=a-b-c+d; return a+(b-a)*u+(c-a)*v+k*u*v,du*((b-a)+k*v),dv*((c-a)+k*u)
    A=np.arange(NA)/NA*2*np.pi; T=np.linspace(0,1,NR); R=600+T*200+T*T*1500; X=np.cos(A)[:,None]*R; Z=np.sin(A)[:,None]*R
    def erode(x,y,o):
        s=np.zeros_like(x); a=.5; dx=np.zeros_like(x); dy=np.zeros_like(x)
        for k in range(o):
            n,p,q=vn(x,y); dx+=p*a*1.1; dy+=q*a*1.1; n=1-np.abs(n*2-1) if k<4 else n; s+=a*n/(1+.7*(dx*dx+dy*dy)); a*=.5; x,y=(x*1.6-y*1.2)+5.3,(x*1.2+y*1.6)+1.7
        return s
    def fini(nom,h,coul,na=4096):
        ex=lambda f:np.concatenate([f[-2:],f,f[:2]]); H=ex(h); da=2*np.pi/NA; ga=(H[3:-1]-H[1:-3])/(2*da)/R[None]; gr=np.gradient(h,axis=1)/np.gradient(R)[None]; ca,sa=np.cos(A)[:,None],np.sin(A)[:,None]; nx=-(gr*ca-ga*sa); nz=-(gr*sa+ga*ca); l=1/np.sqrt(nx*nx+nz*nz+1); n=np.stack([nx*l,l,nz*l],-1); lb=nd.gaussian_filter(h,(10,6),mode=('wrap','nearest')); ao=np.clip(1+(h-lb)/np.maximum(8,np.abs(h-lb).std()*2.2)*.22,.5,1.2); c=coul(h,n)*ao[...,None]
        for a,e,q in((c,'_c',82),(n*.5+.5,'_n',86)): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8).transpose(1,0,2)[::-1]).resize((na,NR),Image.LANCZOS).save(O+nom+e+'.jpg',quality=q,subsampling=0)
        hs=nd.gaussian_filter(h,(3,2),mode=('wrap','nearest'))[::8][:,np.linspace(0,NR-1,49).astype(int)]; (np.clip(hs+50,0,900)/900*65535).astype('<u2').tofile(O+nom+'.bin')
    e=erode(X/760+3,Z/760+8,10); env=ss(0,.42,T)[None]*(.6+.4*ss(1,.7,T)[None]); h=env*(e-.18)*900; g=erode(X/90,Z/90,5)
    fini('m_neige',h,lambda h,n:(lambda s:mix(C(.27,.245,.235)*(.7+g[...,None]*.9),C(.90,.915,.95),s[...,None]))(ss(.50,.70,n[...,1]+(g-.4)*.5)))
    e2=erode(X/900+31,Z/900+2,9); h2=env*(e2-.12)*330; v=vn(X/14,Z/14)[0]
    fini('m_foret',h2,lambda h,n:(lambda t:mix(mix(C(.36,.20,.075),C(.46,.31,.09),t[...,None]),C(.115,.145,.085),(v>.55)[...,None]*.85)*(.62+v[...,None]*.6))(ss(.3,.7,vn(X/70,Z/70)[0])),2048)
    q=sum(vn(X/f+9,Z/f+4)[0]*a for f,a in((420,.6),(170,.28),(60,.12))); pl=ss(.50,.545,q)*150+ss(.585,.61,q)*95+ss(.66,.68,q)*60; h3=pl*ss(.1,.3,T)[None]+vn(X/90,Z/90)[0]*22+erode(X/60,Z/60,5)*16*(pl>5)
    def cd(h,n):
        st=.5+.5*np.sin(h*.21+np.sin(h*.05)*2); f=ss(.9,.6,n[...,1]); return mix(C(.70,.47,.28)*(.9+g[...,None]*.2),mix(C(.42,.20,.11),C(.68,.40,.25),st[...,None])*(.75+g[...,None]*.6),f[...,None])
    fini('m_desert',h3,cd,2048)
if __name__=='__main__':
    import sys
    for f in(sys.argv[1:] or ['r_neige','s_neige','r_desert','s_desert','r_foret','s_foret','r_ville','s_ville','monts','feuillage']): globals()[f]()
    if len(sys.argv)<2: branche('sapin_neige',1); branche('sapin',0)

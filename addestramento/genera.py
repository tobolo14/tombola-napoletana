import numpy as np,cv2,glob,sys,colorsys
from PIL import Image,ImageDraw,ImageFont
H,W=40,32;M=.12
FF=[f for f in glob.glob('fonts/*.ttf')]
import subprocess
FF+=[l.split(':')[0] for l in subprocess.run("fc-list | grep -E 'Liberation(Sans|Serif)|FreeSans|Inter' | grep -viE 'italic|oblique|variable'",shell=True,capture_output=True,text=True).stdout.split('\n') if l.split(':')[0].endswith(('ttf','otf'))][:16]
cache={}
def font(rg):
    k=(rg.integers(len(FF)),rg.integers(3))
    if k not in cache:
        f=ImageFont.truetype(FF[k[0]],90)
        try:
            ax=f.get_variation_axes();v=[]
            for a in ax:
                lo,hi=a['minimum'],a['maximum'];n=str(a.get('name'))
                v.append(np.clip([450,600,750][k[1]],lo,hi) if hi>=600 and lo>=100 else lo+(hi-lo)*[0,.3,.7][k[1]])
            f.set_variation_by_axes(v)
        except Exception:pass
        cache[k]=f
    return cache[k]
gl={}
def glyph(f,t):
    k=(id(f),t)
    if k not in gl:
        b=f.getbbox(t);i=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4));ImageDraw.Draw(i).text((2-b[0],2-b[1]),t,font=f,fill=255);gl[k]=np.array(i)
    return gl[k]
def numbers(rg):
    while 1:
        m=np.zeros((3,9),int)
        for r in range(3):m[r,rg.permutation(9)[:5]]=1
        if rg.random()<.8 and (m.sum(0)==0).any():continue
        break
    o=np.zeros((3,9),int);alt=rg.random()<.12
    for c in range(9):
        pool=(range(c*10+1,c*10+11) if alt else range(max(1,c*10),91 if c==8 else c*10+10))
        k=m[:,c].sum()
        if k:
            v=rg.choice(list(pool),k,replace=False)
            if rg.random()<.8:v=np.sort(v)
            o[m[:,c]>0,c]=v
    return o
def col(rg,s=(.3,1),v=(.4,1)):return np.array(colorsys.hsv_to_rgb(rg.random(),rg.uniform(*s),rg.uniform(*v)))[::-1]*255
def card(rg):
    ch=84;cw=int(ch*rg.uniform(.62,1.25));P=60
    hh,ww=3*ch+2*P,9*cw+2*P
    N=numbers(rg);kind=rg.choice(3,p=[.5,.35,.15])
    paper=np.full(3,rg.uniform(200,255))+rg.normal(0,6,3)
    if rg.random()<.2:paper=col(rg,(.05,.4),(.8,1))
    im=np.empty((hh,ww,3),np.float32);im[:]=paper
    ink=np.full(3,rg.uniform(0,60)) if rg.random()<.8 else col(rg,(.6,1),(.2,.6))
    f=font(rg);gh=rg.uniform(.36,.8 if kind else .5);sx=rg.uniform(.75,1.15);dy=rg.uniform(-.1,.1);dx=rg.uniform(-.12,.12)
    if kind==0:dy=rg.uniform(.08,.24);gh=min(gh,.52)
    if kind!=0 and rg.random()<.3:   # caselle vuote decorate o grigie
        c2=paper*rg.uniform(.5,.95) if rg.random()<.5 else col(rg)
        for r in range(3):
            for c in range(9):
                if not N[r,c]:
                    y,x=P+r*ch,P+c*cw
                    if rg.random()<.5:im[y:y+ch,x:x+cw]=c2
                    else:cv2.circle(im,(x+cw//2,y+ch//2),int(min(cw,ch)*rg.uniform(.15,.4)),c2.tolist(),int(rg.choice([-1,2,4])));cv2.line(im,(x+8,y+8),(x+cw-8,y+ch-8),c2.tolist(),2)
    if rg.random()<.5: # scritte fuori dalla griglia
        for _ in range(12):
            g=glyph(f,str(rg.integers(1,91)));g=cv2.resize(g,None,fx=.35,fy=.35);y=int(rg.choice([2,hh-P+18]));x=rg.integers(0,ww-g.shape[1])
            g=g[:hh-y];a=g[...,None]/255.;im[y:y+g.shape[0],x:x+g.shape[1]]=im[y:y+g.shape[0],x:x+g.shape[1]]*(1-a)+ink*a
    for r in range(3):
        for c in range(9):
            if N[r,c]:
                g=glyph(f,str(N[r,c]));h=gh*ch;w=min(g.shape[1]*h/g.shape[0]*sx,cw*.92)
                g=cv2.resize(g,(max(3,int(w)),int(h)),interpolation=cv2.INTER_AREA)
                y=int(P+(r+.5+dy+rg.normal(0,.01))*ch-g.shape[0]/2);x=int(P+(c+.5+dx+rg.normal(0,.01))*cw-g.shape[1]/2)
                a=g[...,None]/255.*rg.uniform(.85,1);s=im[y:y+g.shape[0],x:x+g.shape[1]];s[:]=s*(1-a)+ink*a
    if kind==1:
        lc=(col(rg) if rg.random()<.5 else np.full(3,rg.uniform(0,150))).tolist();t=int(rg.integers(1,5))
        for r in range(4):cv2.line(im,(P,P+r*ch),(P+9*cw,P+r*ch),lc,t)
        for c in range(10):cv2.line(im,(P+c*cw,P),(P+c*cw,P+3*ch),lc,t)
    if kind==0:
        pc=col(rg,(.4,.9),(.45,1));mask=np.ones((hh,ww),np.uint8)
        top=rg.uniform(.28,.44);l,rr=rg.uniform(.01,.1),rg.uniform(.9,.99);sl=rg.uniform(.5,.95);sw=rg.uniform(.05,.16);slit=rg.random()<.8
        if dy<.14:top=min(top,.36)
        for r in range(3):
            for c in range(9):
                y,x=P+r*ch,P+c*cw
                cv2.rectangle(mask,(int(x+l*cw),int(y+top*ch)),(int(x+rr*cw),int(y+.98*ch)),0,-1)
                if slit:cv2.rectangle(mask,(int(x+sl*cw),int(y+.03*ch)),(int(x+(sl+sw)*cw),int(y+top*ch+2)),0,-1)
        sh=np.roll(cv2.GaussianBlur(mask.astype(np.float32),(0,0),3),(3,rg.integers(-3,4)),(0,1))
        im*=1-(sh*rg.uniform(.1,.6))[...,None]
        im[mask>0]=pc*rg.uniform(.92,1.05)
        e=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8));im[(e>0)&(mask>0)]*=rg.uniform(.6,1.1)
        if rg.random()<.45: # linguette chiuse
            sc=col(rg,(.4,1),(.3,.8));op=rg.uniform(.45,.88)
            for r in range(3):
                for c in range(9):
                    if rg.random()<.2:
                        y,x=P+r*ch,P+c*cw;s=im[int(y+(top-.06)*ch):y+ch,x:x+cw];s[:]=s*(1-op)+sc*op
    if rg.random()<.12: # segnaposto coperti a mano
        pass
    # luce
    yy,xx=np.mgrid[0:hh,0:ww]/max(hh,ww);a=rg.uniform(0,6.28);im*=(1+rg.uniform(0,.5)*((np.cos(a)*xx+np.sin(a)*yy)-.4))[...,None]
    g=np.clip(im,0,255)@np.array([.114,.587,.299],np.float32)
    # angoli imprecisi
    src=np.float32([[P,P],[P+9*cw,P],[P+9*cw,P+3*ch],[P,P+3*ch]])
    j=rg.choice([.04,.1,.16]);src+=np.float32(rg.uniform(-1,1,(4,2))*[cw*j*1.3,ch*j])+np.float32(rg.uniform(-1,1,2)*[cw*j,ch*j])
    S=2;D=np.float32([[0,0],[9,0],[9,3],[0,3]]);Hm=cv2.getPerspectiveTransform(D,src)
    b=rg.choice([0,.6,1.2,2.2,3.2]);b and None
    if b:g=cv2.GaussianBlur(g.astype(np.float32),(0,0),b)
    else:g=g.astype(np.float32)
    if rg.random()<.4:
        k=rg.uniform(.25,.6);g=cv2.resize(cv2.resize(g,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),(ww,hh))
    g=g+rg.normal(0,rg.uniform(0,9),g.shape)
    u=(np.arange(W*S)+.5)/(W*S)*(1+2*M)-M;v=(np.arange(H*S)+.5)/(H*S)*(1+2*M)-M
    X=(np.arange(9)[None,:,None,None]+u[None,None,None,:])+np.zeros((3,9,H*S,W*S));Y=(np.arange(3)[:,None,None,None]+v[None,None,:,None])+np.zeros((3,9,H*S,W*S))
    q=np.stack([X,Y,np.ones_like(X)],-1)@Hm.T;q=(q[...,:2]/q[...,2:]).astype(np.float32).reshape(27*H*S,W*S,2)
    o=cv2.remap(g.astype(np.float32),q[...,0]-.5,q[...,1]-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o=o.reshape(27,H,S,W,S).mean((2,4))
    if rg.random()<.1:o=255-o
    return np.clip(o,0,255).astype(np.uint8),N.reshape(-1),kind
if __name__=='__main__':
    s,n=int(sys.argv[1]),int(sys.argv[2]);rg=np.random.default_rng(s);A=[];B=[]
    for i in range(n):
        a,b,_=card(rg);A.append(a);B.append(b)
    np.savez(f'd{s}.npz',x=np.stack(A),y=np.stack(B))

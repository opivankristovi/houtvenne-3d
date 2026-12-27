"""Original procedural PBR textures (seamless). Each set -> colour strip + (nx,ny,rough) strip."""
from common import *
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
S=1024
def noise(seed,beta=2.0,lo=1,hi=S,n=S,ax=(1,1)):
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(n)[:,None]*n*ax[0],np.fft.rfftfreq(n)[None]*n*ax[1]); f[0,0]=1
    a=np.fft.irfft2(np.fft.rfft2(r.standard_normal((n,n)))*f**(-beta/2)*((f>=lo)&(f<=hi)),s=(n,n)); return a/a.std()
def nrm(h,k):   # h in px units
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k/2; l=np.sqrt(gx*gx+gy*gy+1); return np.stack([-gx/l,gy/l],-1)*.5+.5
def cells(w,h,shift,gap,seed,rnd=2.0,jit=0):
    """running bond blocks: returns id map, distance-to-joint mask 0..1"""
    r=np.random.default_rng(seed); y,x=np.mgrid[0:S,0:S].astype(float); wob=noise(seed+9,2.5,4,60)*jit; x=x+wob; y=y+np.roll(wob,300,0)
    row=np.floor(y/h).astype(int); xs=x+row*shift*w; c=np.floor(xs/w).astype(int); u=xs-c*w; v=y-row*h
    d=np.minimum(np.minimum(u,w-u),np.minimum(v,h-v)); nc,nr=round(S/w),round(S/h); i=(row%nr)*nc+c%nc; return i,np.clip((d-gap/2)/rnd,0,1),r.random((nc*nr+1,4)),u/w,v/h
def mixc(a,b,t): return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def brick(seed,base,var,mort,w=128,h=64,gap=7,dark=.12):
    i,m,r,u,v=cells(w,h,.5,gap,seed,3,1.0); q=r[i]; n=noise(seed,1.6,8); n2=noise(seed+1,2.2,2,40)
    c=np.array(base)*(1+(q[...,:1]-.5)*var*2)+(q[...,1:2]-.5)*np.array([.10,.03,.0]); c=c*np.where(q[...,3:4]<dark,.62,1)*(1+.10*n[...,None])*(1+.05*n2[...,None])
    m2=np.clip(m+.12*n*(m<1),0,1); col=mixc(np.array(mort)*(1+.07*noise(seed+2,1,20)[...,None]),c,m2)
    return col,nrm(m2*5+n*.35+q[...,2]*.8*m2,.55),.93-.06*m2+.02*n
def L_brick_r(): return brick(11,(.36,.125,.075),.24,(.36,.33,.29))
def L_brick_o(): return brick(12,(.46,.19,.095),.20,(.42,.38,.32))
def L_brick_b(): return brick(13,(.235,.135,.095),.26,(.30,.28,.25))
def L_brick_d(): return brick(14,(.085,.08,.078),.25,(.09,.085,.08),256,51.2,6)
def L_plaster(): n=noise(21,1.2,20);n2=noise(22,2.6,1,20); return np.ones((S,S,3))*.5*(1+.03*n+.05*n2)[...,None],nrm(n*.8,.6),.9+.02*n
def L_concrete(): n=noise(23,1.4,10);n2=noise(24,2.4,1,30); p=(noise(25,.8,60)>2.6); return np.ones((S,S,3))*.5*(1+.05*n+.10*n2-.25*nd.gaussian_filter(p.astype(float),1))[...,None],nrm(n*.7-p*2,.5),.88+.03*n
def L_wood():
    y,x=np.mgrid[0:S,0:S]; k=x//128; r=np.random.default_rng(3).random(8)[k]; g=noise(31,1.8,1,ax=(.06,1)); e=np.minimum(x%128,128-x%128); m=np.clip((e-2)/4,0,1)
    return np.stack([.5*(1+.22*(r-.5)*2+.13*g)*(.25+.75*m)]*3,-1)*np.array([1,.97,.93]),nrm(m*6+g*.7,.5),.78+.05*g
def L_tile():   # interlocking S-tiles, 4 columns x 4 rows
    y,x=np.mgrid[0:S,0:S].astype(float); u=(x%256)/256; row=np.floor(y/256); v=(y%256)/256; r=np.random.default_rng(5).random((4,4,2))[(row%4).astype(int),(x//256).astype(int)%4]
    prof=np.where(u<.68,np.sin(np.pi*u/.68)*-.28,np.sin(np.pi*(u-.68)/.32)*1.0); h=prof*26+(1-v)*0+v*16           # y grows upward along slope after flip
    edge=np.clip(np.minimum(v,1-v)/.03,0,1); n=noise(41,1.5,10); n2=noise(42,2.4,1,24)
    ao=np.clip(.62+.38*np.clip((prof+.35)/.8,0,1),0,1)*(.35+.65*np.clip((1-v)/.10,0,1)); c=.5*(1+.28*(r[...,0]-.5)+.06*n+.10*n2)*ao*1.12
    return np.stack([c]*3,-1),nrm(nd.gaussian_filter(h,1.4,mode='wrap')+n*.5,.62),.72+.05*n+.05*n2
def L_slate():
    i,m,r,u,v=cells(128,102.4,.5,4,51,2.5,.6); q=r[i]; n=noise(52,1.7,8); c=.5*(1+.36*(q[...,0]-.5)+.08*n)*(.35+.65*m); return np.stack([c,c*(1+.02*q[...,1]),c*(1+.05*q[...,2])],-1),nrm(m*5+v*7+n*.5,.5),.58+.12*q[...,1]+.03*n
def L_gravel(): n=nd.gaussian_filter(noise(61,.3,60),1,mode='wrap')*2;n2=noise(62,2.4,1,20); return np.ones((S,S,3))*.5*(1+.13*n+.12*n2)[...,None],nrm(n*2,.5),.95+0*n
def L_metal(): y,x=np.mgrid[0:S,0:S]; h=np.clip(np.sin(2*np.pi*x/205-.0)*2.2,-1,1)*np.where(1,1,1); x5=(x*5/1024)%1; h=np.clip(np.sin(2*np.pi*x5)*2.4,-1,1); n=noise(71,2.2,1,80); return np.ones((S,S,3))*.5*(1+.04*n+.07*h)[...,None],nrm(h*16,.6),.46+.06*n
def L_paint(): n=noise(81,2,4,100); return np.ones((S,S,3))*.5*(1+.012*n)[...,None],nrm(n*.12,.5),.45+.02*n
def L_glass(): n=noise(82,2.6,1,6); return np.ones((S,S,3))*.5,nrm(n*3.0,.35),.06+0*n
def L_door():
    y,x=np.mgrid[0:S,0:S]/S; h=np.zeros((S,S))
    for a,b,c,d in((.14,.86,.08,.42),(.14,.86,.52,.94)): e=np.minimum(np.minimum(x-a,b-x),np.minimum(y-c,d-y)); h+=np.clip(e/.025,0,1)*(1-np.clip((e-.05)/.02,0,1)*.6)
    n=noise(83,2,4,200); return np.ones((S,S,3))*.5*(1+.02*n-.10*(np.abs(h-.5)<.35))[...,None],nrm(h*9,.6),.42+.03*n
def L_stone(): n=noise(84,1.5,6);n2=noise(85,2.4,1,30); return np.ones((S,S,3))*.5*(1+.06*n+.10*n2)[...,None],nrm(n*.5,.5),.72+.04*n
def L_solar():
    y,x=np.mgrid[0:S,0:S]/S; e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); fr=e<.018; g=(np.minimum((x*6)%1,1-(x*6)%1)<.02)|(np.minimum((y*10)%1,1-(y*10)%1)<.02)
    c=np.where(fr[...,None],[.5,.5,.5],np.where(g[...,None],[.035,.04,.055],[.010,.014,.032])); return c,nrm(fr*4.,.5),np.where(fr,.4,.14)
def L_louvre(): y,x=np.mgrid[0:S,0:S]; v=(y%128)/128; h=v*30; return np.ones((S,S,3))*.5*(.45+.65*(v))[...,None],nrm(nd.gaussian_filter(h,2,mode='wrap'),.5),.6+0*v
def L_leaded():
    y,x=np.mgrid[0:S,0:S]/S; a=np.abs(((x+y)*4)%1-.5)<.035; b=np.abs(((x-y)*4)%1-.5)<.035; g=a|b; r=np.random.default_rng(9).random((8,8,3)); i=np.floor((x+y)*4+.5).astype(int)%8; j=np.floor((x-y)*4+.5).astype(int)%8
    c=np.where(g[...,None],.03,np.array([.055,.065,.075])*(.6+r[i,j]*.9)); return c,nrm(nd.gaussian_filter(g*5.+r[i,j][...,0]*3,1.2,mode='wrap'),.5),np.where(g,.6,.16)
BLD=[L_brick_r,L_brick_o,L_brick_b,L_brick_d,L_plaster,L_concrete,L_wood,L_tile,L_slate,L_gravel,L_metal,L_paint,L_glass,L_door,L_stone,L_solar,L_louvre,L_leaded]
# ground set: rgb = multiplier around 0.5
def G_asphalt(): n=nd.gaussian_filter(noise(101,.1,90),.9,mode='wrap')*2.4;n2=noise(102,2.4,1,16); sp=noise(103,.2,200)>2.1; c=.5*(1+.13*n+.09*n2+.35*sp); return np.stack([c]*3,-1),nrm(n*1.6,.55),.9-.06*n2
def G_concrete(): n=nd.gaussian_filter(noise(104,.4,40),.8,mode='wrap')*1.7;n2=noise(105,2.3,1,24); y=noise(106,1.2,8,ax=(1,.05)); ag=noise(107,.4,120)>1.9; c=.5*(1+.07*n+.11*n2+.03*y-.16*ag); return np.stack([c,c*.99,c*.965],-1),nrm(n*1.1+y*.5,.5),.86+.03*n
def G_paver(): # herringbone-ish running clinkers
    i,m,r,u,v=cells(128,64,.5,5,108,4,.8); q=r[i]; n=noise(109,1.4,14); c=.5*(1+.30*(q[...,0]-.5)+.07*n); col=np.stack([c*(1+.10*(q[...,1]-.4)),c,c*(1-.06*q[...,1])],-1)*(.38+.62*m)[...,None]; return col,nrm(m*6+q[...,2]*2*m+n*.6,.6),.88+0*n
def G_grass(): n=noise(110,.9,20);b=noise(111,.6,40,ax=(.35,1));n2=noise(112,2.2,2,30); c=.5*(1+.20*n+.16*b+.07*n2); return np.stack([c*(1+.04*n2),c,c*(.94-.03*n2)],-1),nrm(n*2.2+b*1.6,.6),.96+0*n
def G_dirt(): n=noise(113,1.1,8);p=nd.gaussian_filter((noise(114,.3,70)>1.7).astype(float),1.6,mode='wrap');n2=noise(115,2.4,1,20); c=.5*(1+.10*n+.14*n2+.42*p); return np.stack([c,c*.985,c*.95],-1),nrm(p*9+n*1.2,.6),.95+0*n
def G_forest():
    r=np.random.default_rng(16); h=np.zeros((S,S)); t=np.zeros((S,S,3)); im=Image.new('RGB',(S,S),(66,52,36)); d=ImageDraw.Draw(im); hi=Image.new('L',(S,S),0); dh=ImageDraw.Draw(hi)
    for k in range(5200):
        x,y=r.random(2)*S; a=r.random()*6.283; l=r.uniform(9,24); w=l*r.uniform(.3,.55); g=r.random(); col=tuple(int(v) for v in np.array([[128,92,54],[104,68,38],[150,118,72],[84,66,44],[92,96,46]][r.integers(5)])*r.uniform(.6,1.1)); ca,sa=np.cos(a),np.sin(a)
        P=[(x+ca*u*l/2-sa*v*w/2,y+sa*u*l/2+ca*v*w/2) for u,v in((-1,0),(-.4,.9),(.3,.8),(1,0),(.3,-.8),(-.4,-.9))]
        for ox in(-S,0,S):
            for oy in(-S,0,S):
                if -30<x+ox<S+30 and -30<y+oy<S+30: Q=[(px_+ox,py+oy) for px_,py in P]; d.polygon(Q,fill=col); dh.polygon(Q,fill=int(60+190*g))
    c=(np.asarray(im)/255.)**1.6; n=noise(117,2.2,2,40); c=c/c.mean((0,1))*.5*np.array([1.0,1,1])*(1+.12*n[...,None]); return c,nrm(nd.gaussian_filter(np.asarray(hi)/255.*7,.8,mode='wrap'),.6),.93+0*n
GND=[G_asphalt,G_concrete,G_paver,G_grass,G_dirt,G_forest]
def run(f):
    c,n,r=f(); c=np.clip(c,0,1)**(1/2.2); return (c*255).astype(np.uint8),(np.clip(np.dstack([n[::1],r]),0,1)*255).astype(np.uint8)
if __name__=='__main__':
    with ProcessPoolExecutor(7) as ex: R_=list(ex.map(run,BLD+GND))
    for nm,a,b in(('bld',0,len(BLD)),('gnd',len(BLD),len(BLD)+len(GND))):
        for k,sfx in((0,'c'),(1,'n')): Image.fromarray(np.vstack([q[k][::-1] for q in R_[a:b]])).save(DATA+f'tex_{nm}_{sfx}.'+('jpg' if k==0 else 'png'),**(dict(quality=92,subsampling=0) if k==0 else {}))
    # global 1 m maps for grass and far terrain
    alb=np.load(W_+'albedo.npy',mmap_mode='r'); Image.fromarray(np.asarray(alb)).reduce(2).save(OUT+'galb.jpg',quality=88)
    d,w=(Image.fromarray(np.load(W_+f'{k}.npy')).reduce(2) for k in('dens','wild')); Image.merge('RGB',(d,w,d)).save(OUT+'veg.png')
    Image.fromarray(np.hstack([q[0][::2,::2] for q in R_[:8]])).save(W_+'prev1.jpg'); Image.fromarray(np.vstack([np.hstack([q[0][::2,::2] for q in R_[8:16]]),np.hstack([q[0][::2,::2] for q in R_[16:24]])])).save(W_+'prev2.jpg')

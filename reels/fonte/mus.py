import numpy as np, wave
SR=48000;D=46.5;N=int(SR*D);L=np.zeros(N+SR*3);R=L.copy();rng=np.random.default_rng(7)
def put(x,t,g=1,p=0):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:len(L)-i];L[i:i+len(x)]+=x*g*np.sqrt((1-p)/2)*1.41;R[i:i+len(x)]+=x*g*np.sqrt((1+p)/2)*1.41
f=lambda m:440*2**((m-69)/12)
def tt(d):return np.arange(int(SR*d))/SR
from functools import lru_cache
@lru_cache(None)
def pluck(m,d=1.1,br=.5):          # cavaquinho (Karplus-Strong)
    n=SR/f(m);k=int(n);buf=np.random.default_rng(m).uniform(-1,1,k);buf=(buf+np.roll(buf,1)+np.roll(buf,2))/3;out=np.empty(int(SR*d));
    i=0
    while i<len(out):
        s=min(k,len(out)-i);out[i:i+s]=buf[:s];buf=.996*((1-br*.5)*buf+br*.5*np.roll(buf,1));i+=k
    out=np.interp(np.arange(int(len(out)*.97))*(k+br*.25)/n,np.arange(len(out)),out)
    out*=np.minimum(1,(len(out)-np.arange(len(out)))/2000);return out/np.max(abs(out))
@lru_cache(None)
def mar(m):t=tt(.7);w=f(m)*2*np.pi*t;return np.sin(w)*np.exp(-t*7)+.35*np.sin(3.93*w)*np.exp(-t*22)+.12*np.sin(9.2*w)*np.exp(-t*50)
@lru_cache(None)
def bass(m,d=.42):t=tt(d);w=f(m)*2*np.pi*t;return np.tanh(1.5*(np.sin(w)+.35*np.sin(2*w)))*np.exp(-t*3)*np.minimum(1,t*300)*np.minimum(1,(d-t)*60)
def kick():t=tt(.28);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*13)
def nz(d,lo,hi):x=rng.normal(size=int(SR*d));F=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);F[(q<lo)|(q>hi)]=0;y=np.fft.irfft(F,len(x));return y/np.max(abs(y))
def clap():
    t=tt(.22);e=sum(np.where(t>=o,np.exp(-(t-o)*(140 if o<.02 else 24)),0) for o in(0,.011,.022));return nz(.22,900,6000)*e
def shk():t=tt(.07);return nz(.07,6000,15000)*np.exp(-t*60)*np.minimum(1,t*200)
def slap():t=tt(.16);return nz(.16,250,3800)*np.exp(-t*38)+.6*np.sin(2*np.pi*120*t)*np.exp(-t*40)
def swish():t=tt(.32);return nz(.32,1500,9000)*np.sin(np.pi*t/.32)**3
def bell(d=1.2):t=tt(d);return sum(a*np.sin(2*np.pi*q*t)*np.exp(-t*k) for q,a,k in((2350,1,5),(4720,.5,8),(7010,.25,12)))
b=.5;K=kick();sw=.03
ch={'F':(65,69,72,77,41),'C':(64,67,72,76,36),'Dm':(65,69,74,77,38),'Bb':(65,70,74,77,34),'Gm':(67,70,74,79,43)}
prog=['F','C','Dm','Bb','F','C','Gm','C','F','Bb','Dm','C','Adeus','F','Bb','F','C']   # 1 compasso = 2 s
mel=[[0,72],[.5,74],[1,77],[1.5,81],[2.5,79],[3,77]],[[0,76],[.5,79],[1.5,76],[2,72],[3,74],[3.5,76]],[[0,77],[1,81],[1.5,79],[2,77],[3,74]],[[0,74],[.5,77],[1,82],[2,81],[2.5,79],[3,77]],[[0,81],[.5,84],[1,81],[2,77],[3,79]],[[0,79],[1,76],[1.5,79],[2,84],[3,79]],[[0,82],[.5,81],[1,79],[2,74],[3,77]],[[0,76],[.5,77],[1,79],[2,84],[2.5,82],[3,79]],[[0,81],[1,84],[1.5,81],[2,89],[3,84]],[[0,82],[1,86],[1.5,82],[2,81],[3,77]],[[0,77],[.5,81],[1.5,79],[2,77],[3,74]],[[0,76],[1,79],[2,82],[2.5,81],[3,79]],None,[[0,84],[.5,81],[1,84],[1.5,89],[2.5,86],[3,84]],[[0,82],[.5,86],[1.5,82],[2,81],[3,77]],[[0,81],[1,77],[2,79],[3,81]],[[0,79],[.5,82],[1,81],[2,79],[3,76]]
for bar,c in enumerate(prog):
    six=1<=bar<=11;T=0 if bar==0 else 2+3*(bar-1) if six else 35+2*(bar-12)
    if c=='Adeus':    # respira, depois rufo até 2027 aos 21,5
        for k,m in enumerate((58,62,65,70)):put(pluck(m,2.),T+k*.05,.3,.2)
        for k,m in enumerate((77,74,70)):put(mar(m),T+.25+k*.25,.3)
        for k in range(8):put(clap(),T+1+k/16,.04+.022*k)
        T2=T+1.5
        for m in(41,53,65,69,72,77):put(pluck(m,2.),T2,.3)
        put(K,T2,.9);put(clap(),T2,.5);put(nz(1.2,4000,16000)*np.exp(-tt(1.2)*4),T2,.18)
        continue
    v=ch[c];last=False
    if last:v=ch['C']
    for q,g in((0,1),(1,.55),(1.5,.8),(2.5,.8),(3,.6),(3.5,.75))+(((4,.85),(4.5,.5),(5,.6),(5.5,.75)) if six else ()):
        if last and q>=2:continue
        for k,m in enumerate(v[:4]):put(pluck(m,.55),T+q*b+(sw if q%1 else 0)+k*.007,.13*g,.35)
    for q in(0,1.5,2,3.5)+((4,5.5) if six else ()):
        if last and q>=2:continue
        put(bass(v[4]+(7 if q==3.5 else 0)),T+q*b,.42)
    for q in range(6 if six else 4):
        if last and q>=2:continue
        if bar>0 or q>1 or q==0:put(K,T+q*b,.75 if q%2==0 else .5)
        if q%2 and bar:put(clap(),T+q*b,.32)
        for e in(0,.5):put(shk(),T+(q+e)*b+(sw if e else 0),.09 if e else .05,-.4)
    for q,m in mel[bar]+([[4.5,v[2]+12],[5,v[1]+12]] if six else []):put(mar(m),T+q*b+(sw if q%1 else 0),.3,-.25);put(mar(m+12),T+q*b,.06,.3)
# fecho
for m in(41,53,60,65,69,72,77):put(pluck(m,2.),45,.2)
put(mar(89),45,.3);put(K,45,.7)
# papel a colar / a deslizar
for t in [2+3*k for k in range(11)]+[35,36.3,39,42]:put(swish(),t-.3,.13)
for t in [2.1+3*k for k in range(11)]+[2+3*k+1.05 for k in(0,1,7,8,10)]+[35.3,36.8,37.05,39.1,43.05,43.55,44.4]:put(slap(),t,.22,.1)
for t in(11.3,11.45,12.8,12.95):put(bell(),t,.07,.4)
x=np.stack([L[:N],R[:N]],1)
w=.0
for d,g in((.031,.12),(.047,.09),(.071,.06)):
    k=int(d*SR);y=np.zeros_like(x);y[k:]=x[:-k,::-1];x=x+g*y
x=np.tanh(x*1.1);x/=np.max(abs(x))/.89;x[-4800:]*=np.linspace(1,0,4800)[:,None]
o=wave.open('mus.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x*32767).astype('<i2').tobytes())

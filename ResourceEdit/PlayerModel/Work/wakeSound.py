import wave,numpy as n
R=44100;t=n.arange(5*R)/R;y=t*0
rng=n.random.default_rng(28)
def tap(at,pitch,vol,dur):
 u=t-at;z=u[(u>=0)&(u<dur*6)]
 y[(u>=0)&(u<dur*6)]+=vol*n.exp(-z/dur)*(.46*n.sin(6.283*pitch*z)+.24*n.sin(6.283*pitch*2.64*z)+.26*rng.normal(size=len(z))*n.exp(-z/.003))
tap(.03,490,.36,.028);tap(.287,1120,.56,.057)
u=n.maximum(0,t-.25);phase=6.283*(148*u-2.1*u*u-82*(1-n.exp(-3*u)))
en=(1-n.exp(-10*u))*n.exp(-u*.91)
y+=en*(.17*n.sin(phase)+.07*n.sin(phase*3.02)+.05*rng.normal(size=len(t)))
for i in range(14):tap(.29+.038*i+.005*i*i,810+13*i,.21*n.exp(-i/7),.009)
for a in [1.12,1.71,2.39]:
 tap(a,1370,.19,.022)
 z=n.maximum(0,t-a);y+=.12*n.sin(6.283*(610*z+1020*z*z))*n.exp(-18*z)*(1-n.exp(-500*z))
z=n.maximum(0,t-2.36);y+=.09*n.sin(6.283*(132*z-18*z*z))*z*n.exp(-2*z)
with wave.open('Project/Data/Sound/KomaWake.wav','wb') as w:
 w.setparams((1,2,R,0,'NONE','NONE'));w.writeframes((n.tanh(y*1.45)*30000).astype('<i2').tobytes())

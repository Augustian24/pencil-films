"""Original stereo score and foley. Produces the 48 kHz master next to this file."""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter,sosfilt
R=48000;N=252*R//24
mix=np.zeros((N,2));rng=np.random.default_rng(62842)
def tvec(d):return np.arange(round(R*d))/R
def clamp(a):return np.clip(a,0,1)
def emit(f,sig,level,pan=0,room=True):
 def put(delta,vol,pos):
  a=round((f+delta)*R/24);n=min(N-a,len(sig))
  if n<=0:return
  angle=(pos+1)*np.pi/4;mix[a:a+n,0]+=vol*np.cos(angle)*sig[:n];mix[a:a+n,1]+=vol*np.sin(angle)*sig[:n]
 put(0,level,pan)
 if room:put(.83,level*.084,-pan);put(1.81,level*.041,.4)
def noise(t,lo,hi):
 s=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=R,output='sos'),rng.normal(size=len(t)))
 return s/(np.std(s)+1e-8)
def note(f,n,v,voice='piano',pan=0,d=.57):
 t=tvec(d);phase=2*np.pi*440*2**((n-69)/12)*t
 if voice=='bass':
  s=(np.sin(phase+.6*np.sin(2*phase)*np.exp(-t*12))+.28*np.sin(2*phase)+.10*np.sin(3*phase))*np.exp(-t*5.7)*(1-np.exp(-115*t))
 elif voice=='mallet':
  s=(np.sin(phase)*np.exp(-7.9*t)+.5*np.sin(2.75*phase)*np.exp(-19*t)+.16*np.sin(5.08*phase)*np.exp(-37*t))*(1-np.exp(-470*t))
 elif voice=='bell':
  s=(np.sin(phase)*np.exp(-4*t)+.32*np.sin(2.03*phase)*np.exp(-8*t)+.15*np.sin(4.68*phase)*np.exp(-12*t))*(1-np.exp(-245*t))
 elif voice=='reed':
  s=sum(np.sin(k*phase+.035*k*np.sin(26*t))/k**1.5 for k in [1,2,3,5,7])*np.exp(-5.8*t)*(1-np.exp(-74*t))
 else:
  s=(np.sin(phase)*np.exp(-t*5.6)+.39*np.sin(2.004*phase)*np.exp(-t*9)+.17*np.sin(3.011*phase)*np.exp(-t*14))*(1-np.exp(-180*t))
 emit(f,s*clamp((d-t)*38),v,pan)
def rub(f,d,lo,hi,v,p=0,attack=.012,rate=3.4):
 t=tvec(d);e=clamp(t/attack)*np.exp(-t*rate/d)*clamp((d-t)*68)
 emit(f,noise(t,lo,hi)*e,v,p)
def sweep(f,d,f0,f1,v,p=0):
 t=tvec(d);a=2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/R
 emit(f,(np.sin(a)+.18*np.sin(a*2.02))*np.sin(np.pi*t/d)**1.3,v,p)
# A small, offbeat birthday waltz, interrupted twice by the candleside conversation.
for f,n in [(0,50),(12,57),(24,53),(49,48),(59,55),(70,47),(82,54),(93,50)]:
 note(f,n,.157,'bass',-.21,.54)
for f,n,v in [(1,69,.11),(6,74,.13),(13,72,.11),(19,65,.10),(25,69,.105),(48,67,.1),(52,71,.12),(59,74,.13),(66,69,.091)]:
 note(f,n,v,'piano' if f%2 else 'mallet',.11,.58)
for f in [8,19,54,62]:rub(f,.06,2500,6200,.026,.32)
# An unvoiced inhale, pursed-lip puff, and the papery tick of the wick going out.
q=tvec(.34);emit(21,noise(q,870,3010)*np.sin(np.pi*q/.34)**1.5,.064,-.28)
q=tvec(.50);emit(33,noise(q,420,4210)*(1-np.exp(-160*q))*np.exp(-8.7*q)*clamp((.50-q)*58),.170,-.19)
rub(46,.055,1000,5200,.095,.30,.002)
note(48,85,.083,'bell',.33,.34)
# The unlit candle has a tiny rhythmic motif of its own.
note(73,75,.124,'mallet',.32,.26);rub(77,.13,1300,6000,.091,.43,.002)
note(78,88,.145,'bell',.31,.66);note(84,69,.113,'reed',.28,.42)
for f,n in [(88,62),(93,65),(98,68),(102,70)]:note(f,n,.104,'mallet',.29,.33)
q=tvec(.47);emit(96,noise(q,260,1700)*np.sin(np.pi*q/.47)**2,.103,.39)
# The candle's answer is deeper and wider. A muted reed and a reed-like flap underline the lift.
q=tvec(.59);env=(1-np.exp(-q*130))*np.exp(-q*4.8)*clamp((.59-q)*35)
a=2*np.pi*(81*q+2.4*(1-np.exp(-q*13)))
emit(110,(.72*noise(q,160,2600)+.34*np.sin(a)+.21*np.sin(a*2))*env,.267,.24)
sweep(114,.25,242,628,.121,-.32)
rub(116,.18,560,3200,.081,-.34)
for i,(f,n) in enumerate([(122,74),(127,78),(132,81),(139,79),(146,74)]):
 note(f,n,.099,'mallet',-.48+i*.20,.32)
sweep(148,.22,690,299,.083,.21)
q=tvec(.17);emit(154,(np.sin(2*np.pi*(139*q+2.7*(1-np.exp(-35*q))))+.18*noise(q,420,2200))*np.exp(-q*31)*(1-np.exp(-q*320)),.245,.31)
note(155,81,.114,'bell',.36,.52)
for f in [166,181]:
 rub(f,.076,530,2200,.053,-.30,.003)
 note(f,73,.059,'mallet',-.29,.17)
rub(188,.21,700,3100,.054,-.26,.025)
for f,n in [(191,50),(200,57),(212,55),(223,59),(232,48),(241,55)]:note(f,n,.139,'bass',-.17,.46)
for f,n in [(194,65),(202,69),(211,72),(220,74),(228,71),(236,67),(242,62)]:note(f,n,.102,'piano',.08,.46)
# Each tooth catches separately on the tuft. Two short scratchy zipper sounds.
for onset in [207,221]:
 for k in range(7):
  rub(onset+k*.84,.037,700+k*70,3500+k*120,.085-k*.004,.36,.0018,3.4)
note(244,86,.087,'bell',.24,.32)
mix*=clamp(np.arange(N)[:,None]/(R*.003))*clamp(np.arange(N)[::-1,None]/(R*.06))
mix=np.tanh(1.55*mix);mix*=.86/np.max(np.abs(mix))
with wave.open(str(Path(__file__).with_name('score.wav')),'wb') as w:
 w.setparams((2,2,R,0,'NONE',''));w.writeframes(np.rint(mix*32767).astype('<i2').tobytes())

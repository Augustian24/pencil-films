"""Original stereo score and foley. Produces the 48 kHz master next to this file."""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter,sosfilt
R=48000;N=387*R//24
mix=np.zeros((N,2));rng=np.random.default_rng(93280)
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
# Loose pizzicato triplet: each tug pulls a new pitch from the same little motif.
for f,n in [(1,50),(14,57),(26,53),(42,55),(51,50),(62,57),(73,53),(84,55)]:
 note(f,n,.153,'bass',-.18,.48)
for f,n,amp in [(2,74,.118),(6,69,.082),(14,72,.109),(22,67,.094),(29,65,.11),(36,74,.14),(43,69,.072),(51,65,.115),(56,69,.106),(61,72,.114),(65,74,.097),(69,72,.091),(73,69,.09),(77,73,.11),(81,76,.10),(85,79,.118),(89,81,.1)]:
 note(f,n,amp,'mallet' if f%3 else 'piano',.06,.40)
rub(11,.19,600,3200,.047,-.21);sweep(30,.21,215,437,.09,-.16)
# Irregular catches in the yarn accelerate through the wind-up.
for j,f in enumerate([35,46,53,58,62,66,70,73,76,79,81.5,84,86,88,89.5,91]):
 rub(f,.09,460+(j%4)*190,3700,.065+.0015*j,-.20+j*.018,.002,4.9)
 if j%3==1:note(f,75+(j%6),.054,'mallet',.11,.16)
sweep(92,.15,380,840,.13,.15);rub(93,.22,940,5500,.072,.25)
sweep(103,.25,662,226,.10,.24)
for f,amp in [(110,.23),(122,.112),(128,.061)]:
 t=tvec(.22);phase=2*np.pi*(95*t+2.1*(1-np.exp(-t*32)));emit(f,(np.sin(phase)+.19*np.sin(phase*2))*np.exp(-26*t)*(1-np.exp(-340*t)),amp,.29)
for f,n in [(130,65),(137,71),(143,74)]:note(f,n,.12,'mallet',.32,.35)
# A small woolly bleat, synthesized from a pulsed, wavering source and three vowel resonances.
def bleat(f,d,gain):
 t=tvec(d);u=t/d;v=(1-np.exp(-t*29))*clamp((d-t)/.105)
 hz=181+66*np.sin(np.pi*u)-26*u+12*np.sin(2*np.pi*(6*t+1.3*t*t))
 a=2*np.pi*np.cumsum(hz)/R
 source=sum(np.sin(k*a+.25*k)/k**.87 for k in range(1,24))
 out=np.zeros_like(t)
 for center,band,vol in [(690,185,1),(1330,260,.75),(2460,375,.34)]:
  out+=vol*sosfilt(butter(2,[center-band,center+band],btype='bandpass',fs=R,output='sos'),source)
 out=out/(np.max(abs(out))+.01)
 emit(f,(out+.11*np.sin(a))*(.85+.15*np.sin(2*np.pi*9*t))*v,gain,.38)
bleat(144,.40,.229);bleat(225,.38,.153)
for j,f in enumerate(range(151,184,4)):
 rub(f,.06,520+(j%2)*270,2800,.080 if j%2==0 else .065,.22+j*.035,.003,5.2)
 if j%3==0:note(f,72+j%6,.076,'mallet',.25,.15)
for f,n in [(152,50),(162,57),(172,53),(181,55)]:note(f,n,.127,'bass',-.18,.45)
for f,n in [(155,69),(161,72),(167,74),(174,71),(179,67)]:note(f,n,.096,'reed',.12,.35)
note(184,90,.151,'bell',.43,.52);sweep(186,.29,690,340,.075,.20)
for k in range(4):note(196+k*1.72,84-k,.078-k*.009,'mallet',.06-k*.05,.13)
rub(207,.085,820,3250,.068,-.21,.002,4)
note(216,62,.099,'piano',-.20,.66);note(221,69,.083,'mallet',-.03,.63)
# A two-beat pause for the button, then a soft cadence accompanying the illustrated title and iris.
for j,(f,n,v,voice) in enumerate([(251,50,.12,'bass'),(258,62,.095,'piano'),(265,65,.10,'piano'),(272,69,.15,'mallet'),(282,74,.095,'bell'),(291,69,.10,'piano'),(301,65,.085,'piano'),(318,50,.105,'bass'),(328,62,.074,'piano'),(347,71,.077,'mallet'),(354,69,.089,'piano'),(363,65,.093,'mallet'),(374,62,.128,'piano'),(374,50,.105,'bass')]):
 note(f,n,v,voice,(-.15,.17)[j%2],.75)
mix*=clamp(np.arange(N)[:,None]/(R*.004))*clamp(np.arange(N)[::-1,None]/(R*.091))
mix=np.tanh(1.6*mix);mix*=.87/np.max(np.abs(mix))
with wave.open(str(Path(__file__).with_name('score.wav')),'wb') as w:
 w.setparams((2,2,R,0,'NONE',''));w.writeframes(np.rint(mix*32767).astype('<i2').tobytes())

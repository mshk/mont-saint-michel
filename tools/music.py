"""Lumière sur la baie — Valse, 56 bars in D, 3/4, quarter = 105.
Run from the project root. No recordings, sound fonts or plug-ins required.
"""
from pathlib import Path
import subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
import imageio_ffmpeg

SR = 44100
SECONDS = 96
N = SECONDS * SR
rng = np.random.default_rng(81203)
tau = 2*np.pi
dry = np.zeros((N,2))
strings = np.zeros_like(dry)
BARS = 56
BEAT = 60/105
bar = np.arange(BARS+1)
tempo = bar*3*BEAT + .034*np.sin(bar*tau/8) - .011*np.sin(bar*tau/4)
assert abs(tempo[-1]-SECONDS)<1e-8

def freq(note):
    return 440 * 2**((note-69)/12)

def place(track, onset, y, pan):
    start = round(onset*SR) % N
    stereo = y[:,None] * np.sqrt([1-pan,1+pan])
    first = min(len(y),N-start)
    track[start:start+first] += stereo[:first]
    track[:len(y)-first] += stereo[first:]

def filt(y, band, kind='lowpass', order=2):
    return signal.sosfilt(signal.butter(order,band,kind,fs=SR,output='sos'), y, axis=0)

def key(onset, midi, vel, hold, harp=False, short=False):
    # Coupled unisons and slightly stretched partials, with separate strike and
    # soundboard envelopes. The felt hammer has a quiet band-limited transient.
    f = freq(midi)
    t = np.arange(round((hold+(.32 if short else .85))*SR))/SR
    y = np.zeros_like(t)
    B = .000051 + .00014*(f/740)**1.7
    pan = np.clip((midi-60)*.012,-.24,.24) + (.31 if harp else 0)
    fall = 2.2*(262/f)**.37 * (.66 if harp else 1)
    harmonics = [1,.33,.19,.076,.068,.018,.03,.009,.006] if not harp else [1,.47,.13,.15,.065,.038,.02]
    for k,amp in enumerate(harmonics,1):
        hz = f*k*np.sqrt((1+B*k*k)/(1+B))
        if hz>10500:break
        strength = amp * (.80+min(.7,vel)*.32)**(k-1)
        if f<150 and k==2:strength*=1.6
        a = (1-np.exp(-t*(360 if harp else 210)))**1.9
        a *= np.exp(-t*(1+.33*(k-1)**1.23)/fall)
        a *= 1+.32*np.exp(-t*(7+2*k))
        phi = tau*hz*t + .56*k + .028*k*np.sin(tau*1.8*t)
        partial = np.sin(phi)
        if not harp and k<6:
            beat = tau*t*(.14+hz*.00063)*np.sqrt(k)
            partial = .65*partial+.21*np.sin(phi+beat)+.14*np.sin(phi-beat*.89)
        y += strength*partial*a
    tail = np.maximum(t-hold,0)
    y *= np.exp(-tail*((21 if short else 9)+f*.003))
    n = min(len(t),round(.17*SR))
    strike = filt(rng.normal(size=n),[150,1650+vel*1020],'bandpass')
    y[:n] += strike*(.085 if not harp else .04)*np.sin(np.minimum(1,t[:n]*220)*np.pi/2)*np.exp(-t[:n]*43)
    y[-700:] *= np.linspace(1,0,700)
    place(dry,onset,y*vel*(280/f)**.11,pan)

def bow(onset,midi,duration,level,pan):
    # Quiet sul tasto choir. Each desk has its own tuning, vibrato and bow speed.
    f=freq(midi)
    t=np.arange(round((duration+.64)*SR))/SR
    attack=np.sin(np.minimum(1,t/.69)*np.pi/2)**2
    release=np.cos(np.clip((t-duration+.20)/.84,0,1)*np.pi/2)**2
    for i in [-1,0,1]:
        drift=rng.uniform(0,tau)
        phase=tau*f*t*2**((i*4.8+rng.uniform(-1.6,1.6))/1200)
        phase+=.12*(f/260)*np.sin(tau*t*rng.uniform(4.6,5.4)+drift)
        phase+=.46*np.sin(tau*.33*t+drift)
        y=sum(a*np.sin(k*phase+drift*k) for k,a in enumerate([1,.51,.31,.19,.135,.06,.068,.03,.017],1))
        y*=attack*release*(.89+.11*np.sin(tau*.53*t+drift))
        place(strings,onset,y*level*.49,pan+i*.21)

# Bass and four inner notes, followed by melody as (beat, MIDI, intensity).
score=[
([38,45,54,57,64],[(.13,69,.65),(1,74,.72),(1.53,76,.48),(2.04,74,.64)]),
([49,52,57,59,64],[(.54,73,.59),(1.57,71,.48)]),
([47,54,57,62,66],[(.02,69,.66),(1.06,66,.54),(2.49,64,.33)]),
([43,50,54,59,62],[(.04,66,.59),(1.54,69,.45),(2.01,71,.55)]),
([42,50,57,62,64],[(.18,69,.62),(2.02,66,.47)]),
([40,47,54,55,62],[(.03,67,.55),(.53,69,.45),(1.1,71,.63),(2.22,67,.39)]),
([45,52,55,59,62],[(.04,64,.57),(1.03,62,.39)]),
([45,52,57,61,66],[(.57,64,.52),(2.51,66,.34)]),
([38,45,54,57,64],[(.07,69,.67),(1.08,74,.76),(1.54,76,.54),(2.06,78,.58)]),
([42,49,57,61,64],[(.51,76,.57),(1.48,73,.54),(2.05,69,.42)]),
([43,50,54,59,62],[(.07,71,.64),(.96,74,.68),(2.06,69,.52)]),
([45,52,57,59,64],[(.03,76,.56),(1.14,74,.49),(2.03,73,.46)]),
([47,54,57,62,66],[(.06,71,.62),(1.53,69,.46),(2.04,66,.52)]),
([45,52,57,61,66],[(.52,64,.46),(1.09,66,.59),(2.51,69,.38)]),
([40,47,55,59,62],[(.03,67,.60),(1,64,.50),(1.52,62,.45)]),
([45,52,55,61,64],[(.24,61,.39),(1.07,64,.46)]),
([43,50,54,59,62],[(.04,71,.64),(.57,74,.46),(1.06,78,.58),(2.10,76,.47)]),
([42,50,57,62,66],[(.04,74,.70),(1.53,69,.54),(2.04,66,.4)]),
([40,47,55,59,62],[(.03,67,.60),(1.04,71,.56),(2.08,74,.65)]),
([50,54,57,59,66],[(.55,73,.50),(1.07,71,.64),(2.45,69,.38)]),
([43,50,54,59,62],[(.06,74,.58),(.99,78,.55),(1.52,81,.45),(2.06,78,.48)]),
([45,50,54,57,62],[(.05,76,.57),(1.07,74,.63)]),
([48,55,59,64,67],[(.10,71,.52),(1.05,67,.56),(2.03,64,.44)]),
([45,52,57,61,64],[(.04,62,.46),(1.03,61,.53),(2.51,64,.37)]),
([38,45,54,57,64],[(.15,69,.58),(1.03,74,.64),(1.56,76,.41),(2.05,74,.54)]),
([49,52,57,59,64],[(.57,73,.49),(1.57,71,.4)]),
([47,54,57,62,66],[(.04,69,.59),(1.07,66,.5)]),
([43,50,54,59,62],[(.56,67,.43),(1.08,71,.57),(2.09,69,.41)]),
([42,50,57,62,66],[(.03,66,.49),(1.52,64,.36),(2.05,62,.44)]),
([40,47,55,59,62],[(.06,64,.47),(1.02,67,.52),(2.09,71,.4)]),
([45,52,55,59,62],[(.09,69,.55),(1.53,64,.43),(2.09,62,.38)]),
([45,52,57,61,64],[(.05,61,.39),(1.09,64,.46)])]

# A lilting answer in B minor, then a rising sequence back to the opening.
bridge=[
([47,54,57,62,66],[(0,71,.65),(.5,73,.48),(1,74,.61),(2,78,.54)]),
([42,49,58,61,64],[(0,76,.64),(1.5,73,.46),(2,70,.53)]),
([47,54,59,62,66],[(0,71,.59),(1,74,.62),(1.5,76,.40),(2,78,.54),(2.5,81,.40)]),
([45,52,57,61,64],[(0,76,.66),(2,73,.47)]),
([43,50,55,59,62],[(0,74,.63),(.5,71,.44),(1,67,.52),(2,71,.49)]),
([42,50,57,62,66],[(0,69,.62),(1,66,.55),(1.5,69,.43),(2,74,.62)]),
([40,47,55,59,62],[(0,71,.56),(1,67,.47),(2,64,.51),(2.5,66,.36)]),
([45,52,55,61,64],[(0,67,.59),(1,64,.52),(2,69,.53),(2.5,73,.39)]),
([38,45,54,57,62],[(0,74,.69),(1,78,.55),(2,81,.60)]),
([49,52,57,61,64],[(0,80,.55),(.5,81,.44),(1,76,.61),(2,73,.56)]),
([47,54,57,62,66],[(0,74,.67),(1.5,71,.46),(2,66,.50)]),
([42,49,57,61,64],[(0,69,.54),(1,73,.61),(2,76,.53)]),
([43,50,55,59,62],[(0,79,.64),(1,78,.53),(1.5,76,.44),(2,74,.55)]),
([42,50,57,62,66],[(0,78,.61),(1,74,.56),(2,69,.50)]),
([40,47,55,59,62],[(0,71,.62),(.5,69,.39),(1,67,.51),(2,64,.49)]),
([45,52,55,61,64],[(0,61,.50),(1,64,.53),(2,66,.46),(2.5,67,.36)])]
score=score[:24]+bridge+score[24:]+score[8:16]
score[-4:]=[
([43,50,55,59,62],[(0,71,.60),(1,74,.57),(1.5,76,.43),(2,78,.52)]),
([42,50,57,62,66],[(0,74,.65),(1.5,69,.45),(2,66,.51)]),
([40,47,55,59,62],[(0,67,.57),(1,71,.52),(2,67,.46)]),
([45,52,55,61,64],[(0,64,.51),(1.96,64,.38),(2.46,66,.40)])]
assert len(score)==BARS

def pizz(onset,note,level):
    t=np.arange(SR)/SR
    phi=tau*freq(note)*(t+.00048*(1-np.exp(-t*34)))
    y=sum(g*np.sin(k*phi+.17*k)*np.exp(-t*(4.7+k**1.3)) for k,g in
          enumerate([1,.75,.51,.21,.12,.08,.035],1))
    y*=1-np.exp(-t*340)
    y[-900:]*=np.linspace(1,0,900)
    place(dry,onset,y*level,-.11)

for i,(chord,melody) in enumerate(score):
    beatlen=(tempo[i+1]-tempo[i])/3
    def at(beat):
        return .035 + tempo[i]+beat*beatlen+rng.normal(0,.006)
    intensity=[.94,1.,1.035,.94,1.04,.90,.97][i//8]*(1+.052*np.sin(i*tau/8))
    # A plucked downbeat, then two short chords. Beat two leads slightly.
    first=at(0)
    pizz(first,chord[0],.42*intensity)
    key(first+.012,chord[0],.22*intensity,.42)
    for beat,accent in [(.969,1.),(2.006,.79)]:
        start=at(beat)
        for j,n in enumerate(chord[2:]):
            if beat>2 and j==2 and i%4==3:continue
            key(start+j*.008,n,.215*accent*intensity*rng.uniform(.91,1.09),
                (.143 if beat<2 else .114)+.018*j,short=True)
    for j,(beat,n,v) in enumerate(melody):
        following=melody[j+1][0] if j+1<len(melody) else 3+score[(i+1)%BARS][1][0][0]
        hold=min(1.14,(following-beat)*beatlen*(.79 if j==len(melody)-1 else .93))
        key(at(beat),n,v*intensity,hold)
    if i%4==3 or i in [13,17,21,33,41,45,49,53]:
        for j,n in enumerate(chord[1:]):
            key(at(1.51+j*.365),n+12,.09+.017*j,.57,True)
    elif i%4==1:
        pizz(at(2.51),chord[1],.118*intensity)
    # A thin string line leaves air between the piano chords.
    swell=[.41,.66,.94,.56,1.,.40,.74][i//8]
    for j,n in enumerate([chord[2],chord[3]]):
        bow(at(-.26+.1*j),n,beatlen*3,swell*[.080,.06][j],[-.27,.31][j])
    if i%8==7:print('Scored',i+1,'bars',flush=True)

# Stereo room: a few wooden early reflections and diffuse high-frequency damping.
# Wrap convolution tails into the head of the file so the room never cuts out.
def wrap(y):
    x=y[:N].copy()
    x[:len(y)-N]+=y[N:]
    return x
def room(x):
    t=np.arange(4*SR)/SR
    ir=np.zeros((len(t),2))
    for c in range(2):
        for cutoff,rt,gain in [(6800,1.8,.52),(2300,3.25,.95),(670,3.9,.68)]:
            u=filt(rng.normal(size=len(t)),cutoff)*np.exp(-6.91*t/rt)
            u*=np.clip((t-.034)/.045,0,1)
            ir[:,c]+=gain*u
        ir[:,c]/=np.linalg.norm(ir[:,c])
        for delay,level in [(.018,.25),(.029,.18),(.046,.17),(.07,.09)]:
            ir[int((delay+rng.uniform(-.004,.004))*SR),c]+=level
    return wrap(signal.oaconvolve(x,ir,axes=0))
def cyclic_filter(x,hz,kind):
    return filt(np.concatenate([x[-SR:],x]),hz,kind)[SR:]
strings=cyclic_filter(strings,2600,'lowpass')
mix=dry+strings+.19*room(dry*.82+dry[:,::-1]*.18+strings*1.5)
mix=cyclic_filter(mix,52,'highpass')
mix=cyclic_filter(mix,7900,'lowpass')
mix*=.104/np.sqrt(np.mean(mix**2))
mix=np.tanh(mix*1.08)
mix*=min(1.,.83/np.max(np.abs(mix)))
master=Path('Lumiere-sur-la-baie.wav')
pcm=np.rint(32767*mix+rng.random(mix.shape)-rng.random(mix.shape)).astype('<i2')
wavfile.write(master,SR,pcm)
print('Peak, RMS (dBFS)',20*np.log10([np.max(abs(mix)),np.sqrt(np.mean(mix**2))]))
print('Boundary jump',abs(mix[0]-mix[-1]),'typical step',np.std(np.diff(mix,axis=0),axis=0))
# Extra material at both ends protects playback against decoder padding.
Path('.tools').mkdir(exist_ok=True)
handles=Path('.tools/baie-handles.wav')
wavfile.write(handles,SR,np.concatenate([pcm[-SR:],pcm,pcm[:SR]]))
for src,dest in [(master,'Lumiere-sur-la-baie.mp3'),(handles,'public/baie.mp3')]:
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-i',str(src),
        '-c:a','libmp3lame','-b:a','192k','-metadata','title=Lumière sur la baie – Valse',
        '-metadata','album=Le Mont-Saint-Michel','-write_xing','1',dest],check=True)

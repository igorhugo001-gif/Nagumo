"""Gera a narração, os tempos e a mixagem. Uso: audio.py <voz.onnx> <pasta_de_trabalho>"""
import json,sys,os,wave
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig
R=44100; voz=PiperVoice.load(sys.argv[1]); W=sys.argv[2]; os.makedirs(W,exist_ok=True)
ESPERA=5
def fala(t):
    t=t.replace("Letra C.","Letra cê:").replace("Letra A.","Letra á:").replace("Letra B.","Letra bê:")
    c=list(voz.synthesize(t,SynthesisConfig(length_scale=1.14, noise_scale=.4, noise_w_scale=.2)))
    x=np.concatenate([a.audio_float_array for a in c]); sr=c[0].sample_rate
    i=np.where(abs(x)>.012)[0]; x=x[max(0,i[0]-400):i[-1]+1500]
    y=np.interp(np.arange(int(len(x)*R/sr))*sr/R,np.arange(len(x)),x)
    return y/abs(y).max()*.8
def tom(f,d,dec,v): t=np.arange(int(d*R))/R; return v*np.sin(2*np.pi*f*t)*np.exp(-t*dec)*np.minimum(1,t*400)
def sopro(): 
    n=int(.4*R); x=np.random.default_rng(1).normal(size=n); x=np.convolve(x,np.ones(9)/9,'same'); return x*np.sin(np.linspace(0,np.pi,n))**2*.22
for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'quiz.json'))):
    ev=[]; t=.1; a=fala(d['fala']); ev.append((t,a)); t+=len(a)/R+.25; qs=[]
    for q in d['q']:
        ini=t; ev.append((t,sopro())); f=t+.4; a=fala(q['p'].replace('CNH','carteira')); ev.append((f,a)); fim=f+len(a)/R+.1; rev=fim+ESPERA
        for k in range(ESPERA): ev.append((fim+k,tom(1100 if k<ESPERA-2 else 1500,.09,60,.3)))
        for j,h in enumerate((784,988,1319)): ev.append((rev+j*.07,tom(h,.7,6,.16)))
        a=fala(q['r']); ev.append((rev+.3,a)); t=rev+.3+max(len(a)/R+.6,2.4)
        qs.append(dict(ini=ini,fala=f,fim=fim,rev=rev))
    fimv=t; ev.append((t,sopro())); a=fala('Quantas você acertou? Comenta sua nota!'); ev.append((t+.4,a)); total=t+max(4.2,len(a)/R+1)
    d['tm']=dict(q=qs,fim=fimv,total=total); N=int(total*R); m=np.zeros(N+R*2)
    # trilha original: dedilhado simples e baixo volume
    ac=[(262,330,392,523),(220,262,330,440),(175,220,262,349),(196,247,294,392)]; s=0
    while s*.3<total:
        c=ac[(s//8)%4]; x=tom(c[(0,2,1,3,2,1,3,2)[s%8]],.6,7,.05)
        if s%8==0: x=x+tom(c[0]/2,.6,4,.07)
        i=int(s*.3*R); m[i:i+len(x)]+=x; s+=1
    m*=np.minimum(1,np.maximum(0,(total-np.arange(len(m))/R)/.8))
    for s,x in ev: i=int(s*R); m[i:i+len(x)]+=x
    with wave.open(f'{W}/{d["id"]}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(m[:N],-1,1)*32767).astype('<i2').tobytes())
    json.dump(d,open(f'{W}/{d["id"]}.json','w'),ensure_ascii=False); print(d['id'],round(total,1))

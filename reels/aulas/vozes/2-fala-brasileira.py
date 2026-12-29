import numpy as np,soundfile as sf,re,json,sys
from kokoro_onnx import Kokoro
sys.path.insert(0,'.');src=open('cria.py').read();T=eval(re.search(r'\nT=(\{.*?\})\nif',src,re.S)[1])
k=Kokoro('modelos/kokoro-v1.0.onnx','modelos/voices-v1.0.bin');V=k.get_voice_style
print(sorted(k.get_voices()))
M={'caio':{'pm_alex':.6,'am_michael':.4},'teo':{'pm_alex':.55,'am_puck':.45},'bento':{'pm_santa':.55,'am_onyx':.45},'lia':{'pf_dora':.6,'af_nicole':.0,'af_kore':.4},'nina':{'pf_dora':.6,'af_bella':.4},'dora':{'pf_dora':.6,'bf_emma':.4}}
VEL={'caio':1.05,'teo':1.16,'bento':.98,'lia':1.05,'nina':1.18,'dora':1.05}
for q in T:
    st=sum(V(v)*w for v,w in M[q].items());a,sr=k.create(T[q],voice=st,speed=VEL[q],lang='pt-br');sf.write(f'kk/{q}-k.wav',a,sr)
for q,v in(('caio','pm_alex'),('bento','pm_santa'),('lia','pf_dora')):a,sr=k.create(T[q],voice=v,speed=1.05,lang='pt-br');sf.write(f'kk/puro-{v}.wav',a,sr)
en="Hello there, my friend. I have been working on this film for a long time, and tonight we are finally going to see how the light changes everything in the room."
for v in 'am_michael am_puck am_onyx am_fenrir am_eric am_liam am_adam bm_george bm_lewis bm_daniel af_kore af_bella af_nicole af_sarah af_nova af_heart af_sky bf_emma bf_isabella bf_alice'.split():
    a,sr=k.create(en,voice=v,speed=1.,lang='en-us');sf.write(f'kk/alvo-{v}.wav',a,sr)

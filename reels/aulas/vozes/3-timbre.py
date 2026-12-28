import torch,soundfile as sf,librosa,numpy as np;from chatterbox.vc import ChatterboxVC
torch.set_num_threads(4);m=ChatterboxVC.from_local('cb','cpu')
A={'caio':('kk/alvo-am_michael.wav',1),'teo':('kk/alvo-am_eric.wav',1.17),'bento':('kk/alvo-am_onyx.wav',1),'lia':('am/lia-1.wav',.89),'nina':('am/nina-1.wav',.86),'dora':('kk/alvo-bf_emma.wav',.97)}
X=[]
for q,(a,k) in A.items():
    x,sr=sf.read(a);sf.write(f'fim/alvo-{q}.wav',librosa.resample(x,orig_sr=int(sr*k),target_sr=sr),sr);w=m.generate(f'kk/{q}-k.wav',target_voice_path=f'fim/alvo-{q}.wav')[0].numpy();sf.write(f'fim/{q}.wav',w,m.sr)
    e=m.s3gen.speaker_encoder.inference([torch.tensor(librosa.resample(w,orig_sr=m.sr,target_sr=16000))]);e=e[0] if isinstance(e,(tuple,list)) else e;e=e.flatten().detach().numpy();X.append(e/np.linalg.norm(e))
X=np.array(X);print(list(A));print((X@X.T).round(2))

"""Grava as falas dos roteiros com as vozes aprovadas. uso: falas.py modelo_voxcpm2 pasta_das_amostras saida processos [lista.json]
Cada fala vira saida/<reel>-<cena>-<n>.wav. lista.json = [[nome, semente], ...] regrava só essas."""
import sys,os,json,time,torch,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from roteiros import R;from amostras import T
# palavras que o modelo lê melhor escritas como se fala
JEITO=[('190','cento e noventa'),('Peraí','Péra aí'),('Herói ou vilão','Herói... ou vilão'),('match cut','métch cât'),('Cidadão Kane','Cidadão Quêin'),('dolly zoom','dóli zum'),('zoom','zum'),('HDR','agá dê érri'),('Hitchcock','Rítchi-cóqui'),('Téo','Téu'),('selfie','sélfi'),('Matrix','Mêitrics')]
def jeito(s):
    for a,b in JEITO:s=s.replace(a,b)
    return s
if __name__=='__main__':
    MO,AM,SA=sys.argv[1:4];n=int(sys.argv[4]);L=[(f'{r}-{i}-{j}',q,s) for r in R for i,(_,ls) in enumerate(R[r]) for j,(q,s) in enumerate(ls)];SE={}
    if len(sys.argv)>5:SE=dict(json.load(open(sys.argv[5])));L=[x for x in L if x[0] in SE]
    else:L=[x for x in L if not os.path.exists(f'{SA}/{x[0]}.wav')]
    from voxcpm import VoxCPM
    torch.set_num_threads(1);m=VoxCPM.from_pretrained(MO,load_denoiser=False,local_files_only=True,optimize=False,device='cpu');sr=m.tts_model.sample_rate;k=0
    for k in range(n):   # os processos dividem a mesma cópia do modelo na memória
        if k==n-1 or os.fork()==0:break
    torch.set_num_threads(max(1,4//n))
    for nome,q,s in L[k::n]:
        t=time.time();torch.manual_seed(SE.get(nome,5));f=f'{AM}/{q}.wav';w=m.generate(text=jeito(s),cfg_value=2.,inference_timesteps=8,prompt_wav_path=f,prompt_text=T[q],reference_wav_path=f)
        sf.write(f'{SA}/{nome}.tmp.wav',w,sr);os.replace(f'{SA}/{nome}.tmp.wav',f'{SA}/{nome}.wav');print(nome,q,round(len(w)/sr,1),'s em',round(time.time()-t),flush=True)

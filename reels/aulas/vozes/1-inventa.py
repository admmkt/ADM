# cria.py quem semente...: inventa a voz a partir da descrição
import sys,time,torch,soundfile as sf,os;from qwen_tts import Qwen3TTSModel
BR=" Native Brazilian Portuguese speaker from São Paulo, neutral Brazilian accent (sotaque brasileiro, never European Portuguese). Clean studio recording, natural conversational delivery, no music."
D={
'caio':"Male, around 32, warm confident baritone. A film director: calm, charismatic, firm, thoughtful, medium pace, slight smile.",
'teo':"Male, around 20, bright light youthful tenor. Curious, enthusiastic and playful, energetic and quick, sounds like a young friend telling a discovery.",
'bento':"Male, around 40, very deep, round, resonant bass voice. Big gentle man, slow, relaxed, velvety and good-humored, dry wit.",
'lia':"Female, around 27, clear medium-low voice, slightly husky. Cool, confident, precise and a bit mysterious, steady pace.",
'nina':"Female, around 23, bright high sweet voice. Fast, witty, lively and expressive, cheerful energy.",
'dora':"Female, around 38, full warm rich contralto. Motherly, very welcoming, strong and cheerful, big smile, organized leader."}
T={
'caio':"Oi, eu sou o Caio, da direção. Antes de gravar, decide: quem manda nessa cena? A câmera conta isso pra você.",
'teo':"Oi, eu sou o Téo, da câmera! Sabe por que a roda do carro parece girar ao contrário? Vem que eu te mostro.",
'bento':"Oi, eu sou o Bento, do som. No próximo filme, fecha os olhos e escuta. O som chega antes da imagem.",
'lia':"Oi, eu sou a Lia, da luz. O rosto é o mesmo. Só a luz mudou de lugar. E ele já virou vilão.",
'nina':"Oi, eu sou a Clara, da edição! Existe um corte escondido nessa cena. Presta atenção, porque ele passa voando.",
'dora':"Oi, eu sou a Dora, da produção. Pano bem esticado, luz por igual, e fica longe do fundo. O resto a gente resolve!"}
if __name__=='__main__':
    torch.set_num_threads(4);m=Qwen3TTSModel.from_pretrained('1.7B-VoiceDesign',device_map='cpu',dtype=torch.bfloat16)
    for z in sys.argv[1:]:
        q,s=z.split(':');t=time.time();torch.manual_seed(int(s));w,sr=m.generate_voice_design(text=T[q],language='Portuguese',instruct=D[q]+BR,max_new_tokens=220)
        sf.write(f'am/{q}-{s}.wav',w[0],sr);print(q,s,round(len(w[0])/sr,1),'s de fala em',round(time.time()-t),'s',flush=True)

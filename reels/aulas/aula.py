"""Filma as aulas em 3D. uso: aula.py reel pasta_saida pasta_das_malhas placas|atores [escala] [só estes planos, ex. 0,3] [quadros, ex. 10]
Vários processos podem rodar juntos: cada um pega o próximo trabalho livre."""
import sys,os,time,json,math;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../3d/blender']
import palco;from palco import *;from ator import Ator,SS;from filmes import filme;import cenarios
reel,sai,malhas,modo=sys.argv[1:5];ESC=float(sys.argv[5]) if len(sys.argv)>5 else .75;SO=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 and sys.argv[6] else None;UM=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else None
sai=os.path.abspath(sai);os.makedirs(sai,exist_ok=True);FPS=12;planos,m=filme(reel);W0,H0=1080,1920;MARG=1.22;T0=time.time()
def pega(arq):
    if os.path.exists(arq):return False
    try:os.close(os.open(arq+'.trava',os.O_CREAT|os.O_EXCL));return True
    except FileExistsError:return False
def solta(arq):os.remove(arq+'.trava')
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36
def filma(c,marg):
    p=V((c['x'],-c['D'],c['alt']));al=V((c['x'],0,c['z']));co.location=p;co.rotation_euler=(al-p).to_track_quat('-Z','Y').to_euler();cam.lens=36*(al-p).length/(c['W']*marg);cam.clip_end=500
sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.sample_clamp_indirect=6;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.image_settings.compression=15;sc.cycles.use_adaptive_sampling=True
atores={};luzes=[]
def limpa():
    global luzes
    for o in luzes:l=o.data;bpy.data.objects.remove(o);bpy.data.lights.remove(l)
    luzes=[]
def acende(q):
    for p,al,e,s,c in q:
        area(p,al,e,s,c);luzes.append(sc.collection.objects[-1])
def ator(a):
    k=(a['q'],a.get('roupa'),bool(a.get('sumir')),a.get('relevo',1.))
    if k not in atores:atores[k]=Ator(a['q'],malhas,roupa=k[1],sumir=k[2],relevo=k[3]) if os.listdir(malhas) else __import__('duble').Duble(a['q'])   # sem as malhas antigas: dublê com a arte do rig
    return atores[k]
rnd=lambda n:(math.sin(n*127.1+11.7)*43758.5453)%1
def atua(a,p,t):
    """pose e rosto no instante t"""
    o=ator(a);B,L=m['boca'],m['larga'];f=min(len(B)-1,int(t*30));meu=[f_ for f_ in m['falas'] if f_['q']==a['q'] and f_['a']-.02<=t<f_['a']+f_['d']] if a['fala'] else [];s=sum(map(ord,a['q']));b=B[f] if meu else 0.
    env=float(np.mean(B[max(0,f-6):f+7])) if meu else 0.;w=lambda v,k:math.sin(t*v+s*k)*.6+math.sin(t*v*1.7+s*k*2.3)*.4
    n=t/2.6+rnd(s);i=int(n);u=(n-i)*2.6-rnd(i+s)*1.4;pis=max(0.,1-abs(u-.10)/.12) if 0<u<.24 else 0.;sob=a['sob']*.8+(.5*env+.25*w(1.3,.3)*(1 if meu else .2));ol=(a['olha']/6.+.4*w(.9,.7),0)
    if meu:t1=t-meu[0]['a'];sob+=.5*max(0,1-abs(t1-.2)/.25)
    calm=.35 if a.get('quieto') else 1.
    b=max(b,a.get('folego',0)*(.75+.25*math.sin(t*9)));o.rosto(boca=b,larga=L[f] if meu else .5,pisca=pis,sob=max(-1,min(1,sob)),olhar=ol)
    h=dict(cab=((a['olha']*(1. if not meu else .45)+3.2*w(1.1,.1)*calm+(3*w(2.3,.9) if meu else 0)),(2.0*w(.8,.5)*calm-5.5*env+(-3 if a.get('humor')=='baixo' else 6 if a.get('humor')=='cima' else 0)),2.6*w(.9,1.3)*calm+(2.5*w(1.9,.2) if meu else 0)),incl=1.1*w(.7,.8)*calm+(1.0*w(1.6,.4) if meu else 0),resp=.5+.5*math.sin(t*1.9+s))
    if a.get('fn'):a['fn'](a,h,t,p)
    h.setdefault('x',a['x']);h.setdefault('y',a['y']);h.setdefault('giro',a['giro']);o.o.scale=(a['escala']*(-1 if a.get('espelho') else 1),a['escala'],a['escala']);x=h.pop('x');o.pose(x=x,**h)
def so(v):
    for o in sc.collection.objects:
        if o.type in('MESH','CURVE','FONT'):o.hide_render=o not in v
W=round(W0*MARG*ESC);Hh=round(H0*MARG*ESC);sc.render.resolution_x=W;sc.render.resolution_y=Hh
json.dump(dict(marg=MARG,esc=ESC,fps=FPS),open(sai+f'/meta-{modo}.json','w'));feitos=0
if modo=='placas':
    sc.render.threads=2;nome=None
    # placas iguais são filmadas uma vez só
    vis={}
    for p in planos:
        if p.get('tela'):continue
        k=json.dumps([p['set'],p['cam'],[(a['q'],a['x'],a['y'],a['giro'],a.get('espelho'),a.get('roupa'),a.get('sumir')) for a in p['at']],p.get('escuro'),p.get('fim'),p.get('lampada'),p.get('props'),p.get('passo'),p.get('obj'),p.get('tomada'),p.get('pano'),p.get('vinco')],default=str)
        if k in vis:json.dump(vis[k],open(f'{sai}/p{p["i"]:02d}.igual','w'));continue
        vis[k]=p['i']
        if SO and p['i'] not in SO:continue
        arq=f'{sai}/p{p["i"]:02d}.png'
        if not pega(arq):continue
        for o in list(sc.collection.objects):
            if o!=co and o not in [a.o for a in atores.values()]:bpy.data.objects.remove(o)
        luzes=[];cam_=p['cam'];cenarios.monta(p['set'],p,bool(p.get('fim')))
        fr=[o for o in sc.collection.objects if o.get('frente')];usa=[]
        for a in p['at']:o=ator(a);atua(a,p,(p['t0']+p['t1'])/2);usa.append(o.o)
        for q,o in atores.items():o.o.hide_render=o.o not in usa;o.o.visible_camera=False
        filma(cam_,MARG);sc.render.film_transparent=False;sc.cycles.samples=20 if ESC>.5 else 12;sc.cycles.max_bounces=6;sc.render.use_persistent_data=False;t=time.time()
        # fundo sem os objetos do meio; depois só os objetos do meio
        cs={}
        for o in sc.collection.objects:
            c=o.get('camada') or ('m' if o.get('meio') else None)
            if c:cs.setdefault(c,[]).append(o);o.visible_camera=False
        sc.render.filepath=arq[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(arq[:-4]+'.tmp.png',arq)
        for nc,meio in cs.items():
            for o in sc.collection.objects:
                if o.type in('MESH','CURVE','FONT'):o.visible_camera=o in meio
            lg=p.get('largo',1) if nc!='m' else 1;sc.render.resolution_x=round(W*lg);cam.lens/=lg;sc.render.film_transparent=True;sc.render.filepath=arq[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(arq[:-4]+'.tmp.png',arq[:-4]+('' if nc=='m' else '-')+nc+'.png');sc.render.resolution_x=W;cam.lens*=lg
            for o in sc.collection.objects:
                if o.type in('MESH','CURVE','FONT'):o.visible_camera=True
        solta(arq);print('placa',p['i'],round(time.time()-t,1),flush=True)
else:
    sc.render.threads=1;sc.render.film_transparent=True;sc.render.use_border=True;sc.render.use_crop_to_border=True;sc.cycles.samples=5;sc.cycles.denoising_quality='FAST';sc.cycles.denoising_prefilter='NONE';sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.render.use_persistent_data=True;cenarios.mundo(.5);lote=6
    for p in planos:
        if SO and p['i'] not in SO:continue
        k0,k1=round(p['t0']*FPS),round(p['t1']*FPS);ks=list(range(k0,k1))
        if UM:ks=sorted({min(k1-1,k0+q) for q in UM})
        for j,a in enumerate(p['at']):
            for c in range(0,len(ks),lote):
                bl=ks[c:c+lote];tr=f'{sai}/a{p["i"]:02d}-{j}-{bl[0]}'
                if os.path.exists(tr+'.ok') or not pega(tr):continue
                o=ator(a);so([o.o]);o.o.visible_camera=True;filma(p.get('cama') or p['cam'],MARG)
                # recorte fixo no plano: silhueta com folga
                w=(p.get('cama') or p['cam'])['W']*MARG;g=1.15*a['escala'];atua(a,p,(p['t0']+p['t1'])/2);bpy.context.view_layer.update();ca=co.matrix_world.inverted();cs=[ca@(o.o.matrix_basis@V(q)) for q in [(x,y,z) for x in(o.v[:,0].min(),o.v[:,0].max()) for y in(-2,1) for z in(0,o.alt)]];f=cam.lens/36;us=[.5+q.x/-q.z*f for q in cs];vs=[.5+q.y/-q.z*f*W/Hh for q in cs];mx=1.1/w;B=[max(0,min(us)-mx),min(1,max(us)+mx),max(0,min(vs)-.6*mx),min(1,max(vs)+.6*mx)];x0,x1=int(B[0]*W),math.ceil(B[1]*W);y0,y1=int(B[2]*Hh),math.ceil(B[3]*Hh)
                if a.get('livre') or p.get('camt'):x0,x1,y0,y1=0,W,0,Hh
                r=sc.render;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,y0/Hh,y1/Hh;json.dump([x0,Hh-y1,x1-x0,y1-y0],open(f'{sai}/a{p["i"]:02d}-{j}.json','w'))
                for k in bl:
                    # quem só escuta é filmado a cada dois quadros
                    if k not in(ks[0],ks[-1]) and k%2 and not any(f['q']==a['q'] and f['a']-.12<k/FPS<f['a']+f['d']+.12 for f in m['falas']) and not a.get('fn'):continue
                    arq=f'{sai}/a{p["i"]:02d}-{j}-{k:05d}.png';t=(k+.5)/FPS;limpa();cenarios.mundo(cenarios.AMBIENTE.get(a['rig'],.42) if isinstance(a['rig'],str) else a.get('amb',.42));acende(cenarios.rig(a['rig'],a,t,p,sum(x["a"]<=t for x in m["falas"])));p_e=.035 if a['rig'] in('aula',) else .006;o.p.inputs['Emission Strength'].default_value=a.get('emi',p_e);atua(a,p,t);filma(p['camt'](t,p),MARG) if p.get('camt') else 0;sc.render.filepath=arq;bpy.ops.render.render(write_still=True);feitos+=1
                open(tr+'.ok','w').close();solta(tr)
    print('quadros',feitos,round(time.time()-T0,1),'s',flush=True)

"""Filma a Mel (3D de verdade) sobre fundo transparente, com a sombra no chão. uso: filma3d.py reel pasta mel.npz [planos] [tempos] [escala] [amostras]
Vários processos podem rodar juntos: cada um pega o próximo lote livre."""
import sys,os,json,math,time,hashlib,shutil,cv2,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../3d/blender',H+'/../3d/mel']
import palco;from palco import *;import cenarios;from filmes import filme;from mel import Boneca,ossos
reel,sai,arq=sys.argv[1:4];SO=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4] else None;TS=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 and sys.argv[5] else None;ESC=float(sys.argv[6]) if len(sys.argv)>6 else .8;AM_=int(sys.argv[7]) if len(sys.argv)>7 else 14
planos,m=filme(reel);W0,H0,MARG,FPS=1080,1920,1.22,30;W,Hh=round(W0*MARG*ESC),round(H0*MARG*ESC);os.makedirs(sai,exist_ok=True);json.dump(dict(marg=MARG,esc=ESC,fps=FPS),open(sai+'/meta-atores.json','w'))
r=sc.render;r.engine='CYCLES';r.film_transparent=True;r.resolution_x,r.resolution_y=W,Hh;r.threads_mode='FIXED';r.threads=1;r.image_settings.compression=15;c_=sc.cycles;c_.samples=AM_;c_.use_adaptive_sampling=True;c_.use_denoising=True;c_.denoising_quality='BALANCED';c_.max_bounces=2;c_.diffuse_bounces=1;c_.glossy_bounces=1;c_.sample_clamp_indirect=4;sc.view_settings.view_transform='Standard';r.use_persistent_data=True;r.use_border=True;r.use_crop_to_border=True
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_end=500
chao=cx((0,0,-.1),(60,24,.2),mat('#1b191f',.6));chao.is_shadow_catcher=True;b=Boneca(arq);cenarios.mundo(.42)
# livro (aparece só na cena dele)
from mathutils import Matrix
LV=[cx((0,0,0),(2.1,.34,2.6),AM,ch=.04),cx((.03,.0,0),(2.06,.26,2.5),PA,ch=.01),cx((0,-.175,-.82),(1.3,.02,.07),PR,ch=.004)];OF=[Matrix.Translation(o.location) for o in LV]
for s_,z_,t_ in(('12',.22,1.15),('princípios',-.52,.30)):txt(s_,(0,0,0),t_,PR,ex=.01);LV.append(sc.collection.objects[-1]);OF.append(Matrix.Translation(V((0,-.185,z_)))@Matrix.Rotation(math.pi/2,4,'X'))
def livro(P,k):
    for o in LV:o.hide_render=k<.02
    if k<.02:return
    M=ossos(P)['peito'];e=b.e;B_=Matrix(np.vstack([np.c_[M[:3,:3],M[:3,3]*e],[0,0,0,1]]).tolist())@Matrix.Translation(V((0,-.74*e,(1.93-.9*(1-k))*e)))@Matrix.Rotation(-.12,4,'X')
    for o,p in zip(LV,OF):o.matrix_world=B_@p
def pega(a):
    if os.path.exists(a+'.ok'):return False
    try:os.close(os.open(a+'.trava',os.O_CREAT|os.O_EXCL));return True
    except FileExistsError:return False
n=0;t_=time.time()
for p in planos:
    if SO and p['i'] not in SO:continue
    c=p['cam'];q=V((c['x'],-c['D'],c['alt']));al=V((c['x'],0,c['z']));co.location=q;co.rotation_euler=(al-q).to_track_quat('-Z','Y').to_euler();cam.lens=36*(al-q).length/(c['W']*MARG)
    k0,k1=round(p['t0']*FPS),round(p['t1']*FPS);passo=2 if p.get('giros') is None and all(a['fn'].__name__ in('ap','livro','fala_') or 'vivo' in a['fn'].__code__.co_names for a in p['at']) else 1;ks=sorted({*range(k0,k1,passo),k1-1}) if TS is None else sorted({round(t*FPS) for t in TS if k0<=round(t*FPS)<k1})
    for j,a in enumerate(p['at']):
        for z in range(0,len(ks),10):
            bl=ks[z:z+10];tr=f'{sai}/a{p["i"]:02d}-{j}-{bl[0]}'
            if TS is None and not pega(tr):continue
            # recorte: a coluna da personagem, com folga para a sombra
            lg=4.6 if len(p['at'])>1 else 6.6;f=W/(c['W']*MARG);x0=max(0,int(W/2+(a['x']-c['x']-lg)*f));x1=min(W,int(W/2+(a['x']-c['x']+lg)*f));y0=0;y1=min(Hh,int(Hh/2+(15.5-c['z'])*f));r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,y0/Hh,y1/Hh;json.dump([x0,Hh-y1,x1-x0,y1-y0],open(f'{sai}/a{p["i"]:02d}-{j}.json','w'))
            for o in [o for o in sc.collection.objects if o.type=='LIGHT']:l=o.data;bpy.data.objects.remove(o);bpy.data.lights.remove(l)
            for q_ in cenarios.rig('aula',a,p['t0'],p):area(*q_)
            json_=(x0,Hh-y1,x1-x0,y1-y0)
            for k in bl:
                g=f'{sai}/a{p["i"]:02d}-{j}-{k:05d}.png'
                if TS is None and os.path.exists(g):continue
                P=a['fn']((k+.5)/FPS);dl=.12+.05*(abs(P.get('z',0))>0)
                ch=hashlib.md5(repr(sorted((q,str(np.round(np.array(v,dtype=float),3)) if not isinstance(v,dict) else str(sorted((u,str(np.round(np.array(w,dtype=float),3))) for u,w in v.items() if w is not None))) for q,v in P.items())).encode()).hexdigest()[:12];cp=f'{sai}/c{p["i"]:02d}-{j}-{ch}.txt'
                if os.path.exists(cp) and os.path.exists(f'{sai}/{open(cp).read()}'):shutil.copy(f'{sai}/{open(cp).read()}',g);continue
                b.pose(P);livro(P,P.get('livro',0.))
                for o in b.o.values():o.location=(a['x'],a['y'],0)
                # recorte justo: a silhueta deste quadro + a faixa do chão com a sombra
                bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();lim=[]
                for o in list(b.o.values())+([] if P.get('livro',0)<.02 else LV[:1]):
                    e=o.evaluated_get(dg);me=e.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);Mw=np.array(e.matrix_world);v=v@Mw[:3,:3].T+Mw[:3,3];d=v[:,1]+c['D'];fo=c['D'];lim.append([((v[:,0]-c['x'])*fo/d).min(),((v[:,0]-c['x'])*fo/d).max(),((v[:,2]-c['alt'])*fo/d).min(),((v[:,2]-c['alt'])*fo/d).max()])
                L_=np.array(lim);desl=c['alt']-c['z'];ex=a['x']-c['x'];bx0=min(L_[:,0].min()-.3,ex-2.9);bx1=max(L_[:,1].max()+.3,ex+2.9);bz0=min(L_[:,2].min()-.3,-c['alt']*1.0-1.1)+desl;bz1=L_[:,3].max()+.4+desl
                X0=max(x0,int(W/2+bx0*f));X1=min(x1,int(W/2+bx1*f));Y0=max(y0,int(Hh/2+bz0*f));Y1=min(y1,int(Hh/2+bz1*f));r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=X0/W,X1/W,Y0/Hh,Y1/Hh
                r.filepath=g[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);I=cv2.imread(r.filepath,-1);os.remove(r.filepath);h_,w_=I.shape[:2]
                # some a borda da sombra (só onde o pixel é sombra, sem cor)
                e_=np.minimum(np.minimum(np.arange(w_)+1,w_-np.arange(w_)),(h_-np.arange(h_))[:,None])/40.;so=I[...,:3].max(2)<14;I[...,3]=np.where(so,I[...,3]*np.clip(e_,0,1),I[...,3]).astype(I.dtype)
                T_=np.zeros((y1-y0,x1-x0,4),I.dtype);yy=y1-Y1;xx=X0-x0;h_=min(h_,T_.shape[0]-yy);w_=min(w_,T_.shape[1]-xx);T_[yy:yy+h_,xx:xx+w_]=I[:h_,:w_];cv2.imwrite(g[:-4]+'.tmp.png',T_,[cv2.IMWRITE_PNG_COMPRESSION,3]);os.replace(g[:-4]+'.tmp.png',g);open(cp,'w').write(os.path.basename(g));n+=1
            if TS is None:open(tr+'.ok','w').close();os.remove(tr+'.trava')
print('quadros',n,round(time.time()-t_),'s',flush=True)

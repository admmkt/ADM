"""Ator: arte 2D em relevo que fala, pisca, olha e se mexe, sob a luz da cena."""
import numpy as np,bpy,cv2
from palco import sc,lin
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
ARQ=dict(teo='m-magro',caio='m',bento='m-robusto',lia='f-magra',nina='f',dora='f-robusta')
def roupa_nova(pasta,n,cor,sumir):
    """troca a cor da camisa (ou a recorta, como no fundo verde)"""
    if not cor and not sumir:return f't-{n}.png'
    import os;f=f't-{n}-{"sumir" if sumir else cor[1:]}.png'
    if not os.path.exists(f'{pasta}/{f}'):
        a=cv2.imread(f'{pasta}/t-{n}.png').astype(np.float32);k=cv2.imread(f'{pasta}/c-{n}.png',0);W4=a.shape[1]//2;m=cv2.GaussianBlur(cv2.resize(k,(W4,a.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255,(0,0),1.5);m=np.clip(m*1.6-.3,0,1);m=np.concatenate([m,m],1)[...,None]
        if sumir:o=np.dstack([a,255*(1-(m[...,0]>.5))])
        else:l=a.max(-1);md=np.median(l[m[...,0]>.9]);c=np.array([int(cor[i:i+2],16) for i in(5,3,1)],float);o=a*(1-m)+np.clip(c*np.clip(l/md,.35,1.5)[...,None],0,255)*m
        t=f'{pasta}/{os.getpid()}-{f}';cv2.imwrite(t,o);os.replace(t,f'{pasta}/{f}')
    return f
class Ator:
    def __init__(s,quem,pasta,escala=1.,roupa=None,sumir=False,relevo=1.):
        n=ARQ[quem];d=dict(np.load(f'{pasta}/a-{n}.npz'));s.d=d;s.quem=quem;W,H=int(d['W']),int(d['H']);v=d['v']/100.;s.v=np.c_[v[:,0],-v[:,2],v[:,1]-v[:,1].min()].astype(np.float32);v=s.v;tex=roupa_nova(pasta,n,roupa,sumir)
        b=v[:,2]<1.1;h=np.histogram(v[b,0],60);c=(h[1][1:]+h[1][:-1])/2;mi=(c>np.quantile(v[b,0],.2))&(c<np.quantile(v[b,0],.8));cor=c[mi][np.argmin(h[0][mi])]
        for l in(v[:,0]<cor,v[:,0]>=cor):v[:,2]-=np.where(l,v[l,2].min()*(1-SS(0,3.,v[:,2])),0)
        py=np.concatenate([d['px'][:,1]]*2);z0=lambda y:float(np.interp(y,py[np.argsort(py)][::500],v[np.argsort(py),2][::500]));s.zp=z0(d['pe']);bx=d['b'][1][0];s.xp=(bx-W/2)/100.;nm=list(d['nomes']);cb=np.isin(d['lb'],[i+1 for i,x in enumerate(nm) if x in('cabelo','coque')])
        s.rel=relevo;s.wc=np.where(cb,SS(s.zp-1.5,s.zp+.35,v[:,2]),SS(s.zp-.22,s.zp+.22,v[:,2])).astype(np.float32);s.wc=np.where(np.isin(d['lb'],[i+1 for i,x in enumerate(nm) if x in('rosto','orelha','cabelo','coque')])&~cb,np.maximum(s.wc,SS(s.zp-.3,s.zp+.1,v[:,2])),s.wc)
        s.alt=v[:,2].max();m=bpy.data.meshes.new(quem);f=d['f'];m.vertices.add(len(v));m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32));m.vertices.foreach_set('co',v.ravel());m.update();m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.uv_layers.new(name='u').data.foreach_set('uv',d['uv'][f.ravel()].ravel());s.m=m;s.o=bpy.data.objects.new(quem,m);sc.collection.objects.link(s.o);s.o.scale=(escala,)*3
        mt=bpy.data.materials.new(quem);mt.use_nodes=True;t=mt.node_tree;p=t.nodes['Principled BSDF'];im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{__import__("os").path.abspath(pasta)}/{tex}');P=d['P'];s.im=bpy.data.images.new('rosto-'+quem,P.shape[1],P.shape[0],alpha=False);ir=t.nodes.new('ShaderNodeTexImage');ir.image=s.im;s.ir=ir;s.quem=quem;ir.extension='CLIP'
        uv=t.nodes.new('ShaderNodeUVMap');uv.uv_map='u';mp=t.nodes.new('ShaderNodeMapping');x0,y0,x1,y1=d['box'];sx,sy=2*W/(x1-x0),H/(y1-y0);mp.inputs['Scale'].default_value=(sx,sy,1);mp.inputs['Location'].default_value=(-x0/(2*W)*sx,-(1-y1/H)*sy,0);t.links.new(uv.outputs[0],im.inputs[0]);t.links.new(uv.outputs[0],mp.inputs[0]);t.links.new(mp.outputs[0],ir.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
        # máscara suave na borda do rosto animado
        a=np.zeros(P.shape[:2],np.float32);k=26;a[k:-k,k:-k]=1;a=cv2.GaussianBlur(a,(0,0),9);ia=bpy.data.images.new('m-'+quem,P.shape[1],P.shape[0],alpha=False,is_data=True);ia.pixels.foreach_set(np.repeat(a[::-1,:,None],4,2).ravel().astype(np.float32));ma=t.nodes.new('ShaderNodeTexImage');ma.image=ia;ma.extension='CLIP';t.links.new(mp.outputs[0],ma.inputs[0]);t.links.new(ma.outputs[0],mx.inputs[0]);t.links.new(im.outputs[0],mx.inputs[6]);t.links.new(ir.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],p.inputs['Base Color']);t.links.new(mx.outputs[2],p.inputs['Emission Color']);t.links.new(im.outputs[1],p.inputs['Alpha']) if sumir else 0;p.inputs['Emission Strength'].default_value=.035;p.inputs['Roughness'].default_value=.55;p.inputs['Specular IOR Level'].default_value=.25;mm=t.nodes.new('ShaderNodeMapRange');mm.inputs['To Min'].default_value=.25;mm.inputs['To Max'].default_value=.03;t.links.new(ma.outputs[0],mm.inputs[0]);t.links.new(mm.outputs[0],p.inputs['Specular IOR Level']);s.p=p;m.materials.append(mt);s.Z=np.meshgrid(np.arange(P.shape[1],dtype=np.float32),np.arange(P.shape[0],dtype=np.float32));s.q=lambda x,y:((x-x0)*8.,(y-y0)*8.);s.ult=None;s.rosto()
    def rosto(s,boca=0.,larga=.5,pisca=0.,sob=0.,olhar=(0.,0.),riso=.5):
        """boca 0..1 aberta; larga 0..1 (u..i); pisca 0..1; sob -1..1 sobrancelha; olhar (x,y) em pixels da arte"""
        ch=tuple(round(float(x),2) for x in(boca,larga,pisca,sob,*olhar))
        if ch==s.ult:return
        s.ult=ch;d=s.d;X,Y=s.Z;fala=boca>.05;I=(d['S'] if fala else d['P']);dx=np.zeros_like(X);dy=np.zeros_like(X);g=lambda x,y,a,b:np.exp(-((X-x)/a)**4-((Y-y)/b)**4)
        if abs(sob)>.02:
            for x,y in d['s']:a,b=s.q(x,y);dy+=sob*34*np.exp(-((X-a)/230)**4-((Y-b)/ (80 if sob>0 else 70))**4)
        if abs(olhar[0])+abs(olhar[1])>.05:
            for x,y,w,u,l in d['o']:a,b=s.q(x,y);k=np.exp(-((X-a)/(w*5.2))**4-((Y-b)/(u*4.8))**4);dx-=olhar[0]*8*k;dy-=olhar[1]*8*k
        I=cv2.remap(I,X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);A=16;cor=tuple(int(c) for c in d['cor']);pt=lambda p:[np.round(np.array(p)*A).astype(np.int32)]
        def pinta(pol,c,I):return cv2.fillPoly(I,pt(pol),c,cv2.LINE_AA,4)
        if pisca>.03:
            for k,(x,y,w,u,l) in enumerate(d['o']):
                a,b=s.q(x,y);U=np.linspace(-1.12,1.12,40);ar=np.clip(1-np.abs(U/1.12)**2.4,0,1);tl=(y-d['s'][k][1])*0+(.10 if k else -.02)*w*8;top=b-(u+3.2)*8*ar**.6+tl*U;bai=b+(l+.5)*8*ar**.62+tl*U;lid=top+(bai-top)*min(1,pisca)*.90;cx=int(np.clip(a,5,I.shape[1]-5));cy=int(np.clip(b-(u+6.5)*8,4,I.shape[0]-4));c=I[cy-6:cy+6,max(0,cx-60):cx+60].reshape(-1,3).mean(0);xs=a+U*w*8*1.04
                M=np.zeros(I.shape[:2],np.uint8);cv2.fillPoly(M,pt(np.r_[np.c_[xs,top],np.c_[xs,lid][::-1]]),255,cv2.LINE_AA,4);M=cv2.GaussianBlur(M,(0,0),2.2)[...,None]/255.;gr=.93+.13*np.clip((Y-top.min())/(np.ptp(bai)+u*8+1),0,1)[...,None];I=(I*(1-M)+np.clip(c*gr,0,255)*M).astype(np.uint8).copy();e=(20 if d['fem'] else 13)*np.clip(ar**.4,.25,1);lin_=np.r_[np.c_[xs,lid-e*.55],np.c_[xs,lid+e*.45][::-1]];I=pinta(lin_,cor,I)
                if d['fem']:
                    s_=1 if k else -1;j=-1 if k else 0;px,py=xs[j],lid[j];I=pinta([(px-s_*22,py-9),(px+s_*30,py-20-14*(1-pisca)),(px-s_*14,py+12)],cor,I)
        if fala:
            c0,cm,c1=[np.array(s.q(*p)) for p in d['b']];mid=(c0+c1)/2;ax=(c1-c0)/2;hw=np.linalg.norm(ax);ax/=hw;up=np.array([ax[1],-ax[0]]);hw*=.60+.34*larga;hw*=1-.16*max(0,boca-.5);mid=mid*.35+cm*.65-up*(-1);ab=boca*(88+16*(1-larga));U=np.linspace(-1,1,40);ar=np.clip(1-np.abs(U)**2.5,0,1);cur=(1-U**2)*(15+15*larga)
            L=lambda f:np.array([mid+ax*u*hw+up*q for u,q in zip(U,f)]);sup=L(-cur+ab*.34*ar**.6);inf=L(-cur-ab*.80*ar**.75);lab=(196,74,58) if d['fem'] else (176,84,62)
            borda=np.r_[L(-cur+ab*.34*ar**.6+(13 if d['fem'] else 6)*ar**.6),L(-cur-ab*.80*ar**.75-(17 if d['fem'] else 8)*ar**.6)[::-1]];I=pinta(borda,lab,I);buraco=np.r_[sup,inf[::-1]];I=pinta(buraco,(74,20,22),I)
            if ab>14:
                M=np.zeros(I.shape[:2],np.uint8);cv2.fillPoly(M,pt(buraco),255,cv2.LINE_AA,4);J=I.copy();ce=mid+up*(-13*larga-ab*.98);cv2.ellipse(J,tuple(np.round(ce).astype(int).tolist()),(int(hw*.62),int(max(4,ab*.50))),0,0,360,(206,92,84),-1,cv2.LINE_AA);de=np.r_[L(-cur+ab*.36*ar**.6+3),L(-cur+ab*.34*ar**.6-min(17,ab*.36)*ar**.5)[::-1]];J=pinta(de,(250,240,226),J);M=M[...,None]/255.;I=(I*(1-M)+J*M).astype(np.uint8)
        q=np.ones((*I.shape[:2],4),np.float32);q[...,:3]=I[::-1]/255.;s.im.pixels.foreach_set(q.ravel());s.im.update();s.im.update_tag();s.ir.id_data.update_tag();s.ir.image=s.im  # sem isso o Cycles reusa o rosto antigo
    def pose(s,x=0,y=0,giro=0,cab=(0,0,0),incl=0,resp=0,dz=0,bojo=0):
        """giro do corpo e cabeça (vira, abaixa, tomba) em graus; incl: inclina o corpo; resp: respiração 0..1"""
        v=s.v.copy();v[:,1]*=1+(s.rel-1)*s.wc;z=v[:,2]
        if bojo: # rosto muito perto da lente: o centro cresce e as bordas somem
            n=s.d['b'][1];cx=(n[0]-s.d['W']/2)/100.;cz=s.zp+(s.d['pe']-(n[1]-19))/100.;dx=v[:,0]-cx;dz_=v[:,2]-cz;r=np.hypot(dx,dz_*.9);k=1+bojo*s.wc*(.62*np.exp(-(r/.62)**2)+.10*np.exp(-(r/1.3)**2)-.17*(1-np.exp(-(r/1.35)**4)));v[:,0]=cx+dx*k;v[:,2]=cz+dz_*k
        pe=np.exp(-((z-s.zp*.80)/1.1)**2)*resp;v[:,1]-=.05*pe*(v[:,1]<0);v[:,2]+=.045*resp*SS(3,s.zp,z);v[:,0]*=1+.006*pe
        a,b,c=np.radians(cab);w=s.wc;P=np.array([s.xp-.1,.0,s.zp]);r=v-P;ca,sa=np.cos(a*w),np.sin(a*w);r=np.c_[r[:,0]*ca-r[:,1]*sa,r[:,0]*sa+r[:,1]*ca,r[:,2]];cb,sb=np.cos(b*w),np.sin(b*w);r=np.c_[r[:,0],r[:,1]*cb-r[:,2]*sb,r[:,1]*sb+r[:,2]*cb];cc,sn=np.cos(c*w),np.sin(c*w);r=np.c_[r[:,0]*cc+r[:,2]*sn,r[:,1],-r[:,0]*sn+r[:,2]*cc];v=r+P;t=z/s.alt;v[:,0]+=np.radians(incl)*s.alt*.6*t**1.6
        s.m.vertices.foreach_set('co',v.astype(np.float32).ravel());s.m.update();s.o.location=(x,y,dz);s.o.rotation_euler=(0,0,np.radians(giro))

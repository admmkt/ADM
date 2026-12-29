"""Atuação do rig: gestos por palavra-chave ou automáticos pela fala, com molas (peso e atraso), respiração, piscada e boca pela narração.
Em um ator do plano: gestos=[(t, braço esquerdo, braço direito, {extras})] com t em segundos do reel; sem isso, os gestos saem da fala.
anda=fase(t) em voltas e passo=força (1 anda, 2 corre): caminhada. perfil=-1..1: corpo e cabeça virados para o lado."""
import math,numpy as np
GESTO=dict(solto=(77,-6,4),cintura=(40,92,-25),aberta=(58,-72,-12),explica=(66,-108,-8),lado=(8,-12,4),cima=(-18,-60,0),volante=(46,46,0),junto=(64,112,6),peito=(66,118,-6),conta=(70,-140,0),acena=(62,-138,0),baixo=(56,-30,-8))
DESCANSO=dict(teo=('solto','solto'),caio=('peito','peito'),bento=('solto','solto'),lia=('solto','cintura'),nina=('cintura','solto'),dora=('cintura','cintura'))
FALANDO=[('explica','solto'),('aberta','aberta'),('solto','explica'),('explica','explica'),('cintura','aberta'),('aberta','cintura')]
rnd=lambda n:(math.sin(n*127.1+11.7)*43758.5453)%1
VMAX=np.array([300,460,300]*2,float) # graus por segundo: braço tem peso, não salta
def chaves(a,p,m):
    if a.get('gestos'):return sorted(a['gestos'],key=lambda g:g[0])
    q=a['q'];s=sum(map(ord,q));K=[(p.get('ini',p['t0'])-1,*DESCANSO[q],{})];n=int(rnd(s+p.get('ini_i',p['i']))*6)
    lado=0 if len(p['at'])<2 else 1 if a['x']<0 else -1;gordo=q in('bento','dora')
    def perto(g):
        # com um colega ao lado, o braço de dentro gesticula junto ao corpo
        g=list(g);i=1 if lado>0 else 0
        if lado:g[i]={'aberta':'solto' if gordo else 'explica','explica':'cintura' if gordo else 'solto'}.get(g[i],g[i]);g[1-i]={'solto':'explica','cintura':'explica'}.get(g[1-i],g[1-i])
        return g
    if a['fala']:
        for f in m['falas']:
            if f['q']!=q or f['a']+f['d']<p.get('ini',p['t0']) or f['a']>p['t1']:continue
            t=f['a']
            while t<f['a']+f['d']-.5:K.append((t,*perto(FALANDO[n%6]),{}));n+=1;t+=1.05+.5*rnd(n+s)
            K.append((f['a']+f['d']+.25,*DESCANSO[q],{}))
    # no fecho a equipe se despede, um depois do outro
    if p.get('fim'):
        j=[b['q'] for b in p['at']].index(q);u=max([p['t0']+1.6]+[f['a']+f['d']+.1 for f in m['falas'] if f['q']==q and f['a']<p['t1']]);u=min(u+.3*j,p['t1']-1.1);K=[k for k in K if k[0]<u]+[(u,*(('acena','solto') if a['x']<0 else ('solto','acena') if a['x']>0 else ('cintura','acena')),dict(olha=0,sob=.5))]
    return K
def liga(pl):
    """planos seguidos com a mesma câmera e o mesmo ator: o gesto atravessa o corte (o corte muda a luz ou o texto, não a pessoa)"""
    for a,b in zip(pl,pl[1:]):
        if a['t1']==b['t0'] and not b.get('banco') and not a.get('tela') and a['cam']==b['cam'] and a['set']==b['set'] and a['at'] and [(x['q'],x['x'],x['y'],x['fala']) for x in a['at']]==[(x['q'],x['x'],x['y'],x['fala']) for x in b['at']] and not any(x.get('gestos') or x.get('anda') for x in a['at']+b['at']):b['ini']=a.get('ini',a['t0']);b['ini_i']=a.get('ini_i',a['i'])
def passos(P,a,p,fps):
    """caminhada ou corrida: pernas alternam, o corpo sobe e desce, os braços balançam ao contrário das pernas"""
    k=a.get('passo',1.);co=k>1.5;R=[]
    for i,x in enumerate(P):
        w=2*math.pi*a['anda'](p['t0']+(i+.5)/fps);s,c=math.sin(w),math.cos(w);am,al=(46,58) if co else (30,24);y=dict(x)
        y['pe_e']=(am*c,-al*max(0,s),(16 if co else 8)*max(0,s));y['pe_d']=(-am*c,-al*max(0,-s),(16 if co else 8)*max(0,-s));y['bacia']=(3*s,(4 if co else 2)-(15 if co else 7)*abs(s),1.6*s*k);y['tronco']=(5 if co else 1.6)-1.8*s*k;y['cabeca']=x['cabeca']*.5-(3 if co else 1)+1.3*s*k;y['acena']=x['acena']*.5+1.6*k*math.sin(2*w)
        if co:y['esq']=(62+16*c,86+52*c,-10*c);y['dir']=(62-16*c,86-52*c,10*c)
        else:y['esq']=(78-6*c,-8+9*c,4);y['dir']=(78+6*c,-8-9*c,4)
        R.append(y)
    return R
def pista(a,p,m,fps=30):
    """lista de poses, uma por quadro do plano"""
    if p.get('banco'):a=dict(a,fala=False)
    if a.get('espelho'):a=dict(a,olha=-a['olha'])
    q=a['q'];s=sum(map(ord,q));K=chaves(a,p,m);ini=p.get('ini',p['t0']);pf=a.get('perfil',0);B,L=m['boca'],m['larga'];dt=1/120;t0,t1=p['t0'],p['t1'];w=lambda t,v,k:math.sin(t*v+s*k)*.6+math.sin(t*v*1.7+s*k*2.3)*.4
    fala=[f for f in m['falas'] if f['q']==q and a['fala']];falando=lambda t:any(f['a']-.02<=t<f['a']+f['d'] for f in fala)
    def alvo(t):
        g=[k for k in K if k[0]<=t] or K[:1];g=g[-1];e,d,x=np.array(GESTO[g[1]],float),np.array(GESTO[g[2]],float),g[3];f=falando(t);en=float(np.mean(B[max(0,int(t*30)-3):int(t*30)+4])) if f else 0.
        for v,n,sg in((e,g[1],1),(d,g[2],-1)):
            if n=='acena':v[1]+=17*math.sin((t-g[0])*10.5);v[2]+=10*math.sin((t-g[0])*10.5-.7)
            elif n not in('solto','cintura','peito'):v[1]-=16*en;v[0]+=3*w(t,1.6,.4*sg)
            else:v[0]+=1.6*w(t,1.1,.5*sg);v[1]+=2.*w(t,.9,.8*sg)
        lado=1 if rnd(int(t/2.7+rnd(s))+s)>.5 else -1;ol=x.get('olha',a['olha']*(.35 if f and not pf else 1))
        return np.r_[e,d,(x.get('peso',lado)*13,3+4*en,-1.6*lado),-1.4*lado+1.2*w(t,.8,.6),1.6*w(t,.9,1.3)+(2.6*w(t,1.9,.2) if f else 0)+x.get('tomba',0),pf*7+ol*.62*(1-abs(pf))+(2.2*w(t,2.1,.9) if f else 1.2*w(t,.7,.1)),1.2*w(t,.8,.5)+3.*en+x.get('acena',0),x.get('sob',a['sob']*.8)+.55*en]
    # frequência das molas: o punho chega depois do cotovelo, e o cotovelo depois do ombro
    W=np.r_[(11,10,8.),(11,10,8.),(5,7,5),5.5,6.5,8,9,10];Z=np.r_[(.72,.66,.55)*2,.95,.9,.95,.9,.85,.9,.85,.9];x=alvo(t0);v=x*0;t=ini-.6 if ini>0 else ini;x=alvo(t);v=x*0;P=[];n=round(t1*fps)-round(t0*fps);k=0
    while k<n:
        A=alvo(t);v+=(W*W*(A-x)-2*Z*W*v)*dt;v[:6]=VMAX*np.tanh(v[:6]/VMAX);x=x+v*dt;t+=dt
        if t>=t0+(k+.5)/fps-1e-9:
            i=min(len(B)-1,int(t*30));f=falando(t);b=B[i] if f else 0.;b=max(b,a.get('folego',0)*(.75+.25*math.sin(t*9)));u=t/2.6+rnd(s);j=int(u);c=(u-j)*2.6-rnd(j+s)*1.4;pis=min(1,max(0,c/.07)) if c<.07 else 1-min(1,max(0,(c-.11)/.13));g=([z for z in K if z[0]<=t] or K[:1])[-1][3]
            P.append(dict(medo=a.get('medo',0),perfil=pf*(.94+.06*w(t,.8,.3)),esq=tuple(x[:3]),dir=tuple(x[3:6]),bacia=tuple(x[6:9]),tronco=x[9],cabeca=x[10],vira=x[11],acena=x[12],sob=float(np.clip(x[13],-1,1)),boca=float(min(1,b*.92)) if b>.05 else g.get('boca',0.),larga=float(L[i]) if f else .75,pisca=pis if 0<c<.24 else 0.,olhar=(float(np.clip((pf*.9 or g.get('olha',a['olha']*(.35 if f else 1))/7.)+.25*w(t,.9,.7),-1,1)),.1*w(t,.6,.2)),resp=.5+.5*math.sin(t*2.2+s)));k+=1
    return passos(P,a,p,fps) if a.get('anda') else P

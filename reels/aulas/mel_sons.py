"""Mede na animação os instantes de cada pulo e giro, para os efeitos sonoros. uso: mel_sons.py"""
import json,mel_atua as Z;from filmes import filme
E=[];pl,m=filme('pulo-vivo')
for p in pl:
    for a in p['at']:
        z=0;b=0;k=0;pan=max(-.6,min(.6,a['x']/7));n=int((p['t1']-p['t0'])*120)
        for i in range(n):
            t=p['t0']+i/120;P=a['fn'](t);h=P.get('z',0);c=P.get('baixa',0);v=P.get('estica',1)!=1 or c>.1
            if h>0 and z<=0 and i:E.append(('sai',t,int(k),pan))
            if h<=0 and z>0:E.append(('cai',t,int(k),pan))
            if c>.10 and b<=.10 and h==0 and i and P.get('estica',1)>.9:E.append(('agacha',t,1,pan))
            k=v or k;z,b=h,c
    E+=[('gira',t,1,0) for t in p.get('giros',[]) if t<p['t1']]
json.dump([(a,round(t,3),k,round(q,2)) for a,t,k,q in sorted(E,key=lambda e:e[1])],open('voz/pulo-vivo.som.json','w'));print(len(E),'sons');print([round(p['t1']-p['t0'],2) for p in pl])

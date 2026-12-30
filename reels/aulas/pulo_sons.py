"""Mede na animação os instantes de cada pulo e parada, para os efeitos sonoros. uso: pulo_sons.py"""
import json;from filmes import filme
E=[];pl,m=filme('pulo-vivo')
for p in pl:
    for a in p['at']:
        if not a.get('pose') or p.get('giros'):continue
        z=b=0;vivo=int(not a.get('duro'));pan=max(-.6,min(.6,a['x']/7))
        for i in range(int((p['t1']-p['t0'])*120)):
            t=p['t0']+i/120;P=a['pose'](t);h=P['z'];c=P['bacia'][1]
            if h>0 and z<=0 and i:E.append(('sai',t,vivo,pan))
            if h<=0 and z>0:E.append(('cai',t,vivo,pan))
            if c>28 and b<=28 and h==0 and i and P['estica']>.9:E.append(('agacha',t,1,pan))
            z,b=h,c
    E+=[('gira',t,1,0) for t in p.get('giros',[]) if t<p['t1']]
json.dump([(a,round(t,3),k,round(q,2)) for a,t,k,q in sorted(E,key=lambda e:e[1])],open('voz/pulo-vivo.som.json','w'));print(len(E),'sons')

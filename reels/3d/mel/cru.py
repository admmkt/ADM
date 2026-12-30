# lê o glb e grava a malha crua (z para cima, frente em -y)
import json,struct,numpy as np,sys
b=open('p.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
T={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32};N=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def ac(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];k=N[a['type']];return np.frombuffer(B,T[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
for i,x in enumerate(j['nodes']):print(i,x.get('name'),x.get('translation'),x.get('rotation'),x.get('children'))
s=j['skins'][0];I=ac(s['inverseBindMatrices']);print(I[0],I[5]);J=[j['nodes'][k]['name'] for k in s['joints']]
P=[];F=[];M=[];G=[];W=[];o=0
for p in j['meshes'][0]['primitives']:
    v=ac(p['attributes']['POSITION']);f=ac(p['indices']).reshape(-1,3);P.append(v);F.append(f+o);M+=[p['material']]*len(f);G.append(ac(p['attributes']['JOINTS_0']));W.append(ac(p['attributes']['WEIGHTS_0']));o+=len(v)
W=np.concatenate(W);print('pesos misturados',(np.sort(W,1)[:,-2]>.02).sum(),'de',len(W))
np.savez('p.npz',v=np.concatenate(P),f=np.concatenate(F),m=M,g=np.concatenate(G),w=W,j=J,mn=[m['name'] for m in j['materials']],mc=[m['pbrMetallicRoughness']['baseColorFactor'] for m in j['materials']])

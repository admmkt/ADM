"""Escultura por função de distância (numpy) -> malha do Blender. Unidade: 1 = meia altura do rosto."""
import numpy as np, bpy
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,float)
def norm(a,ax=-1):return np.sqrt((a*a).sum(ax))
def elip(P,c,r,R=None):
    q=P-V(*c)
    if R is not None:q=q@R
    r=V(*r);k=norm(q/r);g=norm(q/(r*r));return k*(k-1)/np.maximum(g,1e-9)
def caps(P,a,b,ra,rb=None):
    a,b=V(*a),V(*b);rb=ra if rb is None else rb;u=b-a;h=np.clip(((P-a)@u)/(u@u),0,1);return norm(P-a-h[...,None]*u)-(ra+(rb-ra)*h)
def fio(P,pts,rs):
    d=np.full(P.shape[:-1],9.)
    for i in range(len(pts)-1):d=np.minimum(d,caps(P,pts[i],pts[i+1],rs[i],rs[i+1]))
    return d
def un(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def sub(a,b,k):return -un(-a,b,k)
def inter(a,b,k):return -un(-a,-b,k)
def rot(x=0,y=0,z=0):
    c,s=np.cos,np.sin;X=np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]);Y=np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]);Z=np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]]);return Z@Y@X
def malha(f,a,b,h):
    """superfície f=0 na caixa a..b com passo h; avalia grosso primeiro e refina só perto da superfície"""
    a,b=V(*a),V(*b);n=np.ceil((b-a)/h).astype(int)+1;m=6
    ax=[a[i]+np.arange(n[i])*h for i in range(3)];cx=[x[::m] for x in ax];G=np.stack(np.meshgrid(*cx,indexing='ij'),-1);g=f(G)
    vol=np.kron(g,np.ones((m,m,m)))[:n[0],:n[1],:n[2]];perto=np.kron(np.abs(g)<h*m*2.6,np.ones((m,m,m),bool))[:n[0],:n[1],:n[2]];I=np.argwhere(perto)
    for j in range(0,len(I),400000):
        q=I[j:j+400000];vol[q[:,0],q[:,1],q[:,2]]=f(a+q*h)
    v,F,_,_=marching_cubes(vol,0,spacing=(h,)*3);return v+a,F[:,::-1]
def grad(f,P,e=.004):return np.stack([f(P+V(*d)*e)-f(P-V(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],-1)/(2*e)
def pousa(f,P,D,dist=2.):
    """anda de fora para dentro até tocar a superfície"""
    P=np.atleast_2d(np.array(P,float));D=np.broadcast_to(V(*D)/np.linalg.norm(D),P.shape);p=P+D*dist
    for _ in range(80):p=p-D*np.maximum(f(p),0)[:,None]*.8
    return p
# mundo do Blender: x direita, y para trás, z para cima. Esculpimos em x, y cima, z frente.
def B(P):P=np.asarray(P);return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def objeto(nome,v,F,mat,cor=None,suave=2,pai=None):
    me=bpy.data.meshes.new(nome);me.from_pydata(B(v).tolist(),[],np.asarray(F).tolist());me.update()
    me.shade_smooth()
    if cor is not None:
        a=me.color_attributes.new('cor','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[cor,np.ones(len(cor))].astype('f').ravel())
    me.materials.append(mat);o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o)
    if suave:
        m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=suave
    if pai:o.parent=pai
    return o
def tubo(nome,pts,rs,mat,lados=12,achata=None,pai=None):
    """tubo de raio variável ao longo de pontos"""
    pts=np.array(pts,float);t=np.gradient(pts,axis=0);t/=norm(t)[:,None];up=V(0,0,1);v=[];F=[];n=len(pts)
    for i in range(n):
        s=np.cross(t[i],up);s/=np.linalg.norm(s)+1e-9;w=np.cross(s,t[i]);a=np.arange(lados)/lados*2*np.pi;k=achata or 1
        v.append(pts[i]+rs[i]*(np.cos(a)[:,None]*s+np.sin(a)[:,None]*w*k))
    v=np.concatenate(v+[pts[:1],pts[-1:]])
    for i in range(n-1):
        for j in range(lados):p=i*lados+j;q=i*lados+(j+1)%lados;F.append([p,q,q+lados,p+lados])
    for j in range(lados):F.append([(j+1)%lados,j,n*lados]);F.append([(n-1)*lados+j,(n-1)*lados+(j+1)%lados,n*lados+1])
    me=bpy.data.meshes.new(nome);me.from_pydata(B(v).tolist(),[],F);me.update();me.shade_smooth();me.materials.append(mat);o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o);o.parent=pai;return o
def cachos(nome,fios,raios,mat,pai=None):
    """fios: lista de arrays (n,3) -> objeto Curves do Cycles"""
    c=bpy.data.hair_curves.new(nome);c.add_curves([len(f) for f in fios]);P=B(np.concatenate(fios));c.attributes['position'].data.foreach_set('vector',P.astype('f').ravel())
    r=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',np.concatenate(raios).astype('f'));c.materials.append(mat);o=bpy.data.objects.new(nome,c);bpy.context.scene.collection.objects.link(o);o.parent=pai;return o

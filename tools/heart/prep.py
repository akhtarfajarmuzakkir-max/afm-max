import numpy as np,json,struct,sys
D='/tmp/dl/yakkun-shinchian_yakubon-3d-heart/source/bodyparts3d/selected/'
def load(fj):
    V=[];N=[];F=[]
    for line in open(D+fj+'.obj'):
        if line.startswith('v '):V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('vn '):N.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('f '):
            p=[t.split('/') for t in line.split()[1:]]
            vi=[int(a[0])-1 for a in p];ni=[int(a[-1])-1 for a in p]
            assert vi==ni
            for k in range(1,len(vi)-1):F.append([vi[0],vi[k],vi[k+1]])
    V=np.array(V);N=np.array(N) if N else None
    W=np.stack([V[:,0],V[:,2],-V[:,1]],1)  # x=left, y=sup, z=ant
    if N is not None:N=np.stack([N[:,0],N[:,2],-N[:,1]],1)
    return W,N,np.array(F)
parts={'VW':['FJ2428'],'LA':['FJ2438'],'RA':['FJ2439'],'AO':['FJ3413','FJ3411'],'PA':['FJ2966','FJ2924','FJ3019'],
 'VN':['FJ3645','FJ3441','FJ2944','FJ2950','FJ2955','FJ2925','FJ2933','FJ3040','FJ3020'],
 'LM':['FJ2737'],'LAD':['FJ2631'],'LCx':['FJ2649','FJ2650','FJ2651','FJ2652','FJ2653','FJ2654'],'RCA':['FJ2723']}
cav={k:load(f)[0] for k,f in [('LV','FJ2422'),('RV','FJ2423'),('RA','FJ2424'),('LA','FJ2425')]}
meshes=[]
for g,fs in parts.items():
    for f in fs:
        W,N,F=load(f)
        if f=='FJ3441':
            ra=load('FJ2439')[0];thr=ra[:,1].min()-25
            keep=(W[F][:,:,1]>thr).all(1);F=F[keep]
        if N is None or len(N)!=len(W):
            N=np.zeros_like(W);t=W[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
            for k in range(3):np.add.at(N,F[:,k],fn)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        meshes.append((g,f,W,N,F))
allW=np.concatenate([m[2] for m in meshes if m[0] in('VW','LA','RA')])
C0=(allW.min(0)+allW.max(0))/2;S=1/40.0
for k in cav:cav[k]=(cav[k]-C0)*S
def nearest(P,Q,chunk=2000):
    out=np.empty(len(P))
    for i in range(0,len(P),chunk):
        d=((P[i:i+chunk,None,:]-Q[None,:,:])**2).sum(-1);out[i:i+chunk]=np.sqrt(d.min(1))
    return out
# LV axis
L=cav['LV'];cL=L.mean(0);w,vec=np.linalg.eigh(np.cov((L-cL).T));u=vec[:,-1]
if u[1]>0:u=-u
cR=cav['RV'].mean(0);es=cR-cL;es-=u*es.dot(u);es/=np.linalg.norm(es);e1=-es;e2=np.cross(u,e1)
if e2[2]<0:e2=-e2
print('axis u',u,'e1(lat)',e1,'e2(ant)',e2)
vertsW=[];vertsN=[];grp=[];idx=[];off=0;GID={'LV':0,'RV':1,'RA':2,'LA':3,'AO':4,'PA':5,'VN':6,'LM':7,'LAD':8,'LCx':9,'RCA':10}
ranges={}
for g,f,W,N,F in meshes:
    W=(W-C0)*S
    if g=='VW':
        dl=nearest(W,cav['LV']);dr=nearest(W,cav['RV']);gg=np.where(dl<=dr,0,1)
    else:gg=np.full(len(W),GID[g])
    vertsW.append(W);vertsN.append(N);grp.append(gg);idx.append(F+off);ranges.setdefault(g,[]).append([off,off+len(W)]);off+=len(W)
P=np.concatenate(vertsW);N=np.concatenate(vertsN);G=np.concatenate(grp);I=np.concatenate(idx)
print('verts',len(P),'tris',len(I))
lvm=G==0;pr=(P-cL)@u;p0=pr[lvm].min();p1=pr[lvm].max()
B=cL+u*p0;Lh=p1-p0
s=np.clip((pr-p0)/Lh,0,1)
r=P-cL-np.outer(pr,u);th=np.degrees(np.arctan2(r@e1,r@e2))
rad=np.linalg.norm(r,axis=1)
prof=[]
for k in range(20):
    m=lvm&(s>=k/20)&(s<(k+1)/20)
    prof.append(float(np.median(rad[m])) if m.sum()>5 else 0)
def terr(g,s,th):
    if g==1:return 3
    if g!=0:return 0
    if s>0.9:return 1
    if -30<=th<30:sec='ant'
    elif 30<=th<90:sec='al'
    elif 90<=th<150:sec='il'
    elif th>=150 or th<-150:sec='inf'
    elif -150<=th<-90:sec='is'
    else:sec='as'
    if s>0.66:return {'ant':1,'as':1,'is':1,'inf':3,'al':2,'il':2}[sec]
    return {'ant':1,'as':1,'al':2,'il':2,'inf':3,'is':3}[sec]
T=np.array([terr(g,a,b) for g,a,b in zip(G,s,th)],np.uint8)
# chamber for contraction
ch=np.full(len(P),4,np.uint8);ch[G==0]=0;ch[G==1]=1;ch[G==2]=2;ch[G==3]=3
wallm=G<=3;wi=np.where(wallm)[0]
art=np.where((G>=7))[0]
for i0 in range(0,len(art),1000):
    a=art[i0:i0+1000];d=((P[a,None,:]-P[None,wi,:])**2).sum(-1);ch[a]=ch[wi[d.argmin(1)]]
# quantize
lo=P.min(0);hi=P.max(0);q=np.round((P-lo)/(hi-lo)*65535).astype(np.uint16)
nq=np.round(N*127).astype(np.int8)
s8=np.round(s*255).astype(np.uint8);t8=np.round(th/180*127).astype(np.int8)
cent={k:(cav[k].mean(0)).tolist() for k in cav}
meta={'n':int(len(P)),'t':int(len(I)),'lo':lo.tolist(),'hi':hi.tolist(),'u':u.tolist(),'e1':e1.tolist(),'e2':e2.tolist(),'B':B.tolist(),'L':float(Lh),'prof':prof,'cent':cent,
 'groups':list(GID.keys()),'credit':'BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International'}
buf=b''.join([q.tobytes(),nq.tobytes(),G.astype(np.uint8).tobytes(),T.tobytes(),s8.tobytes(),t8.tobytes(),ch.tobytes()])
buf+=b'\0'*((4-len(buf)%4)%4);buf+=I.astype(np.uint16).tobytes()
mj=json.dumps(meta).encode();mj+=b' '*((4-len(mj)%4)%4)
open('/tmp/h3/heart.bin','wb').write(b'MHB1'+struct.pack('<I',len(mj))+mj+buf)
print('size',len(buf)+len(mj),'prof',[round(x,2) for x in prof],'L',Lh,'groups LV/RV',(G==0).sum(),(G==1).sum())

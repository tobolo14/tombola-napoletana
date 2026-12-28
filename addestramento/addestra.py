import os,numpy as np,jax,jax.numpy as jnp,time,cv2,sys,base64
from jax import lax
def init(k):
    ks=jax.random.split(k,6);he=lambda k,s,f:jax.random.normal(k,s)*np.sqrt(2/f)
    return dict(a=he(ks[0],(3,3,1,16),9),ab=jnp.zeros(16),b=he(ks[1],(3,3,16,32),144),bb=jnp.zeros(32),c=he(ks[2],(3,3,32,48),288),cb=jnp.zeros(48),d=he(ks[3],(960,96),960),db=jnp.zeros(96),e=he(ks[4],(96,21),96)*.3,eb=jnp.zeros(21))
def norm(x):
    x=x.astype(jnp.float32);m=x.mean((1,2),keepdims=True);s=x.std((1,2),keepdims=True);return (x-m)/(s+6)
def net(p,x,key=None):
    x=norm(x)[...,None]
    for w,b in(('a','ab'),('b','bb'),('c','cb')):
        x=jax.nn.relu(lax.conv_general_dilated(x,p[w],(1,1),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+p[b])
        x=lax.reduce_window(x,-jnp.inf,lax.max,(1,2,2,1),(1,2,2,1),'VALID')
    x=x.reshape(x.shape[0],-1)
    if key is not None:x=x*jax.random.bernoulli(key,.8,x.shape)/.8
    return jax.nn.relu(x@p['d']+p['db'])@p['e']+p['eb']
def loss(p,x,y,k):
    o=net(p,x,k);t=jax.nn.log_softmax(o[:,:10]);u=jax.nn.log_softmax(o[:,10:]);bl=y==0
    ut=jnp.where(bl,10,y%10);r=jnp.arange(len(y))
    return -(u[r,ut]+jnp.where(bl,0,t[r,y//10])).mean()
if __name__=='__main__':
    ds=[np.load(f'd{i}.npz') for i in range(1,5)];X=np.concatenate([d['x'] for d in ds]).reshape(-1,40,32);Y=np.concatenate([d['y'] for d in ds]).reshape(-1);print(X.shape,flush=True)
    n=len(X);V=n-27*300;p=init(jax.random.PRNGKey(0));m=jax.tree.map(jnp.zeros_like,p);v=m;EP=int(sys.argv[1]);B=256;T=EP*(V//B)
    @jax.jit
    def step(p,m,v,x,y,k,i):
        l,g=jax.value_and_grad(loss)(p,x,y,k);lr=2.5e-3*jnp.minimum(1,i/300)*(.5+.5*jnp.cos(jnp.pi*i/T))
        m=jax.tree.map(lambda a,b:.9*a+.1*b,m,g);v=jax.tree.map(lambda a,b:.999*a+.001*b*b,v,g)
        p=jax.tree.map(lambda p,a,b:p-lr*(a/(1-.9**i)/(jnp.sqrt(b/(1-.999**i))+1e-8)+1e-3*p),p,m,v);return p,m,v,l
    f=jax.jit(net);i=0;t0=time.time();key=jax.random.PRNGKey(1)
    for ep in range(EP):
        o=np.random.permutation(V);L=0
        for s in range(V//B):
            i+=1;ix=o[s*B:s*B+B];key,k=jax.random.split(key);p,m,v,l=step(p,m,v,X[ix],Y[ix],k,i);L=.99*L+.01*float(l)
        q=np.concatenate([np.asarray(f(p,X[V+a:V+a+900])) for a in range(0,n-V,900)]);u=q[:,10:].argmax(1);pr=np.where(u==10,0,q[:,:10].argmax(1)*10+u);print(ep,round(L,4),'cella ok',(pr==Y[V:]).mean(),int(time.time()-t0),flush=True)
        np.savez('net.npz',**p)

// Lettore di cartelle: gira tutto sul telefono, la foto non viene inviata a nessuno.
// Una piccola rete neurale legge ognuna delle 27 caselle; poi valgono le regole della cartella
// (5 numeri per riga, decina giusta per colonna, nessun doppione).
{
const H=40,W=32,M=.12,S=2;
let P;
function weights(){
  if(P)return P;P={};
  for(const k in NET){const b=atob(NET[k][1]),a=new Float32Array(b.length);for(let i=0;i<b.length;i++)a[i]=(b.charCodeAt(i)<<24>>24)*NET[k][0];P[k]=a}
  return P;
}
// Convoluzione 3x3 + ReLU + massimo 2x2
function conv(x,h,w,ci,k,b,co){
  const o=new Float32Array(h*w*co);
  for(let y=0;y<h;y++)for(let z=0;z<w;z++){
    const at=(y*w+z)*co;for(let c=0;c<co;c++)o[at+c]=b[c];
    for(let dy=0;dy<3;dy++){const yy=y+dy-1;if(yy<0||yy>=h)continue;
      for(let dx=0;dx<3;dx++){const xx=z+dx-1;if(xx<0||xx>=w)continue;
        const s=(yy*w+xx)*ci,q=(dy*3+dx)*ci*co;
        for(let i=0;i<ci;i++){const v=x[s+i];if(v===0)continue;const r=q+i*co;for(let c=0;c<co;c++)o[at+c]+=v*k[r+c]}}}
  }
  const h2=h>>1,w2=w>>1,m=new Float32Array(h2*w2*co);
  for(let y=0;y<h2;y++)for(let z=0;z<w2;z++)for(let c=0;c<co;c++){
    const i=(2*y*w+2*z)*co+c;m[(y*w2+z)*co+c]=Math.max(0,o[i],o[i+co],o[i+w*co],o[i+w*co+co]);
  }
  return m;
}
function dense(x,k,b,relu){const n=b.length,o=Float32Array.from(b);for(let i=0;i<x.length;i++){const v=x[i];if(v)for(let j=0;j<n;j++)o[j]+=v*k[i*n+j]}if(relu)for(let j=0;j<n;j++)if(o[j]<0)o[j]=0;return o}
const logs=a=>{const m=Math.max(...a),t=a.map(v=>Math.exp(v-m)),s=Math.log(t.reduce((p,c)=>p+c));return a.map(v=>v-m-s)};
function cell(px){
  const p=weights(),n=px.length;let m=0,s=0;for(const v of px)m+=v;m/=n;for(const v of px)s+=(v-m)**2;s=Math.sqrt(s/n)+6;
  let x=px.map(v=>(v-m)/s);
  x=conv(x,40,32,1,p.a,p.ab,16);x=conv(x,20,16,16,p.b,p.bb,32);x=conv(x,10,8,32,p.c,p.cb,48);
  const o=[...dense(dense(x,p.d,p.db,true),p.e,p.eb)];
  return{t:logs(o.slice(0,10)),u:logs(o.slice(10))};
}
// Prospettiva: dal rettangolo 9x3 delle caselle ai quattro angoli nella foto
function homo(q){
  const A=[],B=[];[[0,0],[9,0],[9,3],[0,3]].forEach(([x,y],i)=>{const[X,Y]=q[i];A.push([x,y,1,0,0,0,-x*X,-y*X],[0,0,0,x,y,1,-x*Y,-y*Y]);B.push(X,Y)});
  for(let i=0;i<8;i++){let p=i;for(let r=i;r<8;r++)if(Math.abs(A[r][i])>Math.abs(A[p][i]))p=r;[A[i],A[p]]=[A[p],A[i]];[B[i],B[p]]=[B[p],B[i]];
    for(let r=0;r<8;r++)if(r!==i){const f=A[r][i]/A[i][i];for(let c=i;c<8;c++)A[r][c]-=f*A[i][c];B[r]-=f*B[i]}}
  const h=B.map((v,i)=>v/A[i][i]);
  return(x,y)=>{const d=h[6]*x+h[7]*y+1;return[(h[0]*x+h[1]*y+h[2])/d,(h[3]*x+h[4]*y+h[5])/d]};
}
function sample(g,w,h,f,x,y){let[a,b]=f(x,y);a=Math.min(w-1.001,Math.max(0,a-.5));b=Math.min(h-1.001,Math.max(0,b-.5));const i=a|0,j=b|0,u=a-i,v=b-j,k=j*w+i;return(g[k]*(1-u)+g[k+1]*u)*(1-v)+(g[k+w]*(1-u)+g[k+w+1]*u)*v}
const opts=(c,alt)=>{const o=[];for(let n=c*10+(alt?1:0);n<=c*10+(alt||c===8?10:9);n++)if(n)o.push(n);return o};
function grid(im,q){
  const f=homo(q),cells=[];
  for(let r=0;r<3;r++)for(let c=0;c<9;c++){
    const px=new Float32Array(H*W);
    for(let y=0;y<H*S;y++)for(let x=0;x<W*S;x++)px[(y>>1)*W+(x>>1)]+=sample(im.g,im.w,im.h,f,c+(x+.5)/(W*S)*(1+2*M)-M,r+(y+.5)/(H*S)*(1+2*M)-M)/4;
    cells.push(cell(px));
  }
  const solve=alt=>{
    const info=cells.map((k,i)=>{const cand=opts(i%9,alt).map(n=>({n,s:k.t[Math.floor(n/10)]+k.u[n%10]})).sort((a,b)=>b.s-a.s);return{cand,blank:k.u[10]}});
    let total=0;const pick=Array(27).fill(null);
    for(let r=0;r<3;r++){
      const ord=[0,1,2,3,4,5,6,7,8].map(c=>r*9+c).sort((a,b)=>info[b].cand[0].s-info[b].blank-info[a].cand[0].s+info[a].blank);
      ord.forEach((i,j)=>{if(j<5)pick[i]=info[i].cand[0];else total+=info[i].blank});
    }
    for(let c=0;c<9;c++){
      const at=[c,c+9,c+18].filter(i=>pick[i]);let best=-1e9,set=[];
      const go=(j,l,s)=>{if(j===at.length){for(let i=1;i<l.length;i++)if(l[i].n<l[i-1].n)s-=2;if(s>best){best=s;set=l}return}for(const x of info[at[j]].cand.slice(0,4))if(!l.some(y=>y.n===x.n))go(j+1,[...l,x],s+x.s)};
      go(0,[],0);at.forEach((i,j)=>pick[i]=set[j]);if(at.length)total+=best;
    }
    return{total,pick,sure:pick.map((p,i)=>{if(!p)return 1;const s=info[i];let z=Math.exp(s.blank);for(const x of s.cand)z+=Math.exp(x.s);return Math.exp(p.s)/z*Math.min(1,z*1.6)})};
  };
  const a=solve(false),b=solve(true);return b.total>a.total+4?b:a;
}
const turn=q=>[q[2],q[3],q[0],q[1]];
self.Lettore={homo,
  read(data,q){ // data: ImageData, q: angoli in alto a sinistra, in alto a destra, in basso a destra, in basso a sinistra
    const w=data.width,h=data.height,g=new Float32Array(w*h);for(let i=0;i<g.length;i++)g[i]=.299*data.data[4*i]+.587*data.data[4*i+1]+.114*data.data[4*i+2];
    const im={g,w,h};let best={...grid(im,q),q};
    if(best.total<-12){const t=turn(q),r=grid(im,t);if(r.total>best.total)best={...r,q:t}}
    // Se gli angoli sono un po' fuori, provo a spostare la griglia
    for(let step=.12;step>.05&&best.total<-4;step/=2){
      for(const[dx,dy,sx,sy]of[[1,0,0,0],[-1,0,0,0],[0,1,0,0],[0,-1,0,0],[0,0,1,0],[0,0,-1,0],[0,0,0,1],[0,0,0,-1]]){
        const f=homo(best.q),nq=[[0,0],[9,0],[9,3],[0,3]].map(([x,y])=>f(x+dx*step+(x?1:-1)*sx*step,y+dy*step+(y?1:-1)*sy*step));
        const r=grid(im,nq);if(r.total>best.total+.5)best={...r,q:nq};
      }
    }
    const v=[],unsure=[];for(let r=0;r<3;r++)for(let c=0;c<9;c++){const p=best.pick[r*9+c];if(p){v.push(p.n);unsure.push(best.sure[r*9+c]<.8)}}
    return{v,unsure,total:best.total,q:best.q};
  }};
}

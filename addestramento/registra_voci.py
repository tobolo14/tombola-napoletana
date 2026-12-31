"""Registra con ElevenLabs i 90 numeri in napoletano e i 90 nomi della smorfia, urlati, e li taglia in voci/n1.mp3 (numero) e voci/s1.mp3 (nome).
Uso: python3 registra_voci.py ID_VOCE [prova]. I lotti già pagati restano in lotti/ e non si ripagano.
La chiave va nella variabile ELEVENLABS_API_KEY, oppure la aggiunge il proxy. Mai scriverla nei file."""
import sys,json,subprocess,base64,os,re,hashlib
from concurrent.futures import ThreadPoolExecutor
QUI=os.path.dirname(os.path.abspath(__file__));HTML=os.environ.get('PAGINA',QUI+'/../index.html');OUT=os.environ.get('USCITA',QUI+'/../voci')
U='uno duje tre quatto cinche seje sette otto nove'.split()
N=U+'diece unnece dudece tridece quattuordece quinnece sidece diciassette diciotto diciannove'.split()
for d in 'vinte trenta quaranta cinquanta sissanta sittanta ottanta'.split():
    N.append(d)
    for u in U:N.append((d[:-1] if u in('uno','otto') else 'vinti' if d=='vinte' else d)+('tré' if u=='tre' else u))
N.append('nuvanta')
# numeri che si confondono (21 e 31, 67 e 77, 13 e 16): si scandiscono cifra per cifra, voci/d67.mp3 = «sei, sette»
SIMILI=[13,16,*range(20,40),*range(60,80)]
CIFRE=[(n,', '.join((['zero']+U)[int(c)].replace('seje','sei') for c in str(n))) for n in SIMILI] # «sei» si capisce meglio di «seje»
def nomi():return re.search(r'const SM="([^"]+)"',open(HTML).read()).group(1).split('|')
TAG='[shouting loudly in a crowded Naples market, thick Neapolitan accent, cheerful]'
TAGD='[loud announcer, spelling out each digit slowly and very clearly, crisp consonants, Neapolitan accent]'
def chiedi(vid,k,v,seme=None):
    t=(TAGD if k=='d' else TAG)+' ';pos=[]
    for i,(n,q) in enumerate(v):
        if i:t+='\n\n'
        a=len(t);t+=q[0].upper()+q[1:]+'!' if q[0].isalpha() else q+'!';pos.append([n,a,len(t)])
    o=f"{QUI}/lotti/{k}_{hashlib.md5((vid+t+(str(seme) if seme else '')).encode()).hexdigest()[:10]}"
    if not os.path.exists(o+'.mp3'):
        c=json.dumps({'text':t,'model_id':'eleven_v4','language_code':'it',**({'seed':seme} if seme else {}),'voice_settings':{'stability':0.5 if k=='d' else 0.0,'similarity_boost':.75}})
        h=['-H','xi-api-key: '+os.environ['ELEVENLABS_API_KEY']] if 'ELEVENLABS_API_KEY' in os.environ else []
        r=subprocess.run(['curl','-s','-m','170','-D',o+'.h','-H','Content-Type: application/json',*h,'--data-binary','@-',f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128'],input=c,capture_output=True,text=True).stdout
        try:j=json.loads(r);m=base64.b64decode(j['audio_base64'])
        except Exception:print('NO',k,r[:300]);return None
        json.dump({'pos':pos,'da':j['alignment']['character_start_times_seconds'],'a':j['alignment']['character_end_times_seconds'],'costo':[l.split(':')[1].strip() for l in open(o+'.h') if l.lower().startswith('character-cost')]},open(o+'.json','w'));open(o+'.mp3','wb').write(m)
    return o
def lotti(k,L):
    b=[];r=[]
    for x in L+[None]:
        if b and(x is None or sum(len(q)+3 for _,q in b)+len(x[1])>130):r.append((k,b));b=[]
        if x:b.append(x)
    return r
def taglia(k,o):
    J=json.load(open(o+'.json'));os.makedirs(OUT,exist_ok=True);T=[(J['da'][a],J['a'][b-1]) for _,a,b in J['pos']]
    if len(T)==1:T=[(0,T[0][1]+9)] # registrazione singola: tutta intera, i silenzi si tolgono sotto
    for i,(x,y) in enumerate(T):
        x=max(0,x-.15) if i==0 else (T[i-1][1]+x)/2;y=y+.6 if i==len(T)-1 else (y+T[i+1][0])/2
        tr='silenceremove=start_periods=1:start_threshold=-52dB:start_silence=0.05'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{x:.3f}','-to',f'{y:.3f}','-i',o+'.mp3','-af',f'highpass=f=80,{tr},areverse,{tr.replace("0.05","0.08").replace("-52dB","-40dB")},areverse,loudnorm=I=-13:TP=-1:LRA=7,aresample=44100','-ac','1','-b:a','64k','-map_metadata','-1',f'{OUT}/{k}{J["pos"][i][0]}.mp3'])
if __name__=='__main__':
    vid=sys.argv[1];S=nomi();assert len(N)==len(S)==90,(len(N),len(S))
    A=lotti('n',list(enumerate(N,1)))+lotti('s',list(enumerate(S,1))) # le cifre scandite le fa registra_cifre.py
    if len(sys.argv)>2:A=[lotti('n',[(i,N[i-1]) for i in(2,25,45,66,88,90)])[0],lotti('s',[(i,S[i-1]) for i in(1,22,48,57,66,90)])[0]]
    with ThreadPoolExecutor(2) as x:
        for (k,b),o in zip(A,x.map(lambda l:chiedi(vid,*l),A)):
            if o:taglia(k,o);print(k,[n for n,_ in b],json.load(open(o+'.json'))['costo'],flush=True)

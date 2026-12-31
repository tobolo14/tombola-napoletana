'''Registra le cifre scandite (d13, d67...), le riascolta con Whisper e rifa quelle poco chiare. Dopo registra_voci.py. Serve: pip install faster-whisper'''
import registra_voci as voci,re,json,sys,os,subprocess,numpy as np
from faster_whisper import WhisperModel
V=sys.argv[1];m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
W={'zero':0,'uno':1,'una':1,'due':2,'duje':2,'duie':2,'duia':2,'duya':2,'dui':2,'tre':3,'trei':3,'tri':3,'quattro':4,'quatto':4,'quatro':4,'cinque':5,'cinche':5,'cinca':5,'cinghe':5,'ginga':5,'sinche':5,'sei':6,'sette':7,'set':7,'otto':8,'ootto':8,'nove':9,'nuove':9}
def ode(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    S=list(m.transcribe(x,language='it',beam_size=3,condition_on_previous_text=False,initial_prompt='Tombola, cifre dettate: sette, due. sei, quattro. tre, cinque. uno, sei.',word_timestamps=True)[0]);t=' '.join(s.text for s in S)
    global P;P=[w for s in S for w in s.words if re.search(r'\w',w.word)]
    return t.strip(),''.join(str(W[w]) if w in W else w if w.isdigit() else '' for w in re.findall(r'[a-zèé]+|\d',t.lower()))
OK=json.load(open('ok.json')) if os.path.exists('ok.json') else {}
for n,t in voci.CIFRE:
    if str(n) in OK:continue
    for seme in(None,11,12,13):
        o=voci.chiedi(V,'d',[(n,t)],seme)
        if not o:continue
        voci.taglia('d',o);h,c=ode(f'{voci.OUT}/d{n}.mp3')
        if c==str(n):OK[str(n)]=seme;json.dump(OK,open('ok.json','w'));print(n,'ok',seme or '',flush=True);break
        if c==str(n)*2 and len(P)==4 and P[2].start-P[1].end>.1:
            f=f'{voci.OUT}/d{n}.mp3';e=(P[1].end+P[2].start)/2;subprocess.run(['ffmpeg','-v','error','-y','-t',f'{e:.3f}','-i',f,'-af','areverse,silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.08,areverse','-b:a','64k','t.mp3']);h2,c2=ode('t.mp3')
            if c2==str(n):os.replace('t.mp3',f);OK[str(n)]=[seme,round(e,3)];json.dump(OK,open('ok.json','w'));print(n,'ok, prima metà',flush=True);break
        print(n,'?',seme or '',h,flush=True)
print('buoni',len(OK),'mancano',[n for n,_ in voci.CIFRE if str(n) not in OK])

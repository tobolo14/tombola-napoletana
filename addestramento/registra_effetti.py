"""Crea con ElevenLabs gli effetti delle vincite (voci/e_PREMIO.mp3) e le grida dei premi (voci/v_PREMIO.mp3).
Uso: python3 registra_effetti.py ID_VOCE. I grezzi già pagati restano in lotti/."""
import sys,json,subprocess,os,hashlib
from concurrent.futures import ThreadPoolExecutor
try:import voci as V
except ImportError:import registra_voci as V
E={'ambo':(2.0,.4,'Short cheerful party horn toot and a tambourine shake, festive game win, dry, no speech'),
'terno':(2.8,.4,'Bright mandolin flourish with tambourine and a small group of people cheering happily, short game win, no speech'),
'quaterna':(3.6,.4,'Festive brass band fanfare with trumpets and snare roll, people clapping and cheering, no speech'),
'cinquina':(4.8,.4,'Triumphant Italian street band fanfare, excited family crowd cheering, whistling and applauding, party horns, no speech'),
'tombola':(9.0,.4,'Huge jackpot celebration: explosive triumphant brass fanfare, large crowd roaring with joy, fireworks bursting, joyful tarantella with tambourine and mandolin, no speech'),
'tombolino':(5.0,.4,'Funny playful trombone and trumpet fanfare, laughing cheering crowd, tambourine and party blowers, no speech')}
def fx(k):
    d,p,t=E[k];o=f"{V.QUI}/lotti/e_{k}_{hashlib.md5((t+str(d)).encode()).hexdigest()[:8]}.mp3"
    if not os.path.exists(o):
        h=['-H','xi-api-key: '+os.environ['ELEVENLABS_API_KEY']] if 'ELEVENLABS_API_KEY' in os.environ else []
        c=subprocess.run(['curl','-s','-m','120','-D',o+'.h','-o',o+'.t','-w','%{http_code}','-H','Content-Type: application/json',*h,'--data-binary','@-','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128'],input=json.dumps({'text':t,'duration_seconds':d,'prompt_influence':p}),capture_output=True,text=True).stdout
        if c!='200':print('NO',k,c,open(o+'.t').read()[:200]);return
        os.replace(o+'.t',o)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',o,'-af',f'silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-16:TP=-1.5,afade=t=out:st={d-.7:.2f}:d=0.6,aresample=44100','-ac','1','-b:a','96k','-map_metadata','-1',f'{V.OUT}/e_{k}.mp3'])
    print(k,[l.strip() for l in open(o+'.h') if 'cost' in l.lower()],flush=True)
if __name__=='__main__':
    os.makedirs(V.OUT,exist_ok=True)
    with ThreadPoolExecutor(2) as x:list(x.map(fx,E))
    g=[('_ambo','ambo'),('_terno','terno'),('_quaterna','quaterna'),('_cinquina','cinquina'),('_tombola','tombola, tombola'),('_tombolino','’o tumbulino')]
    o=V.chiedi(sys.argv[1],'v',g)
    if o:V.taglia('v',o)
    # delusione: premio già preso da un altro
    V.TAG='[deeply disappointed, whining and groaning, thick Neapolitan accent, slowly dragging the words]'
    o=V.chiedi(sys.argv[1],'o',[('_1','oh nooooo'),('_2','oh nooo, maronna mia'),('_3','uh nooo, nun è possibile')])
    if o:V.taglia('o',o)

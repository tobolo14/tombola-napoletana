"""Raccoglie voci/*.mp3 in tre file: voci/numeri.json, voci/smorfia.json, voci/premi.json (nome -> mp3 in base64)."""
import base64,json,glob,os,sys
D=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../voci';O=sys.argv[2] if len(sys.argv)>2 else D
P={'numeri':{},'smorfia':{},'premi':{}}
for f in sorted(glob.glob(D+'/*.mp3')):
    k=os.path.basename(f)[:-4];P['numeri' if k[0] in 'nd' else 'smorfia' if k[0]=='s' else 'premi'][k]=base64.b64encode(open(f,'rb').read()).decode()
assert [len(v) for v in P.values()]==[132,90,15],{k:len(v) for k,v in P.items()}
for n,v in P.items():json.dump(v,open(f'{O}/{n}.json','w'),indent=0)

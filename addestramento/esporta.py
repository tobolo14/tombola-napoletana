import numpy as np,base64,json
d=np.load('net.npz');o={}
for k in d.files:
    a=d[k].reshape(-1);s=float(np.abs(a).max()/127) or 1.;o[k]=[round(s,8),base64.b64encode(np.round(a/s).astype(np.int8).tobytes()).decode()]
open('../lettore.js','w').write('// Pesi della rete, generati in addestramento: scala e valori int8 in base64\nconst NET='+json.dumps(o).replace('], ','],\n')+';\n'+open('lettore.src.js').read())

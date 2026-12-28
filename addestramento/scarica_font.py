import subprocess,json,time
import os;os.makedirs("fonts",exist_ok=True)
from concurrent.futures import ThreadPoolExecutor as T
b="https://raw.githubusercontent.com/google/fonts/main/"
fs="""ofl/oswald/Oswald[wght].ttf ofl/archivonarrow/ArchivoNarrow[wght].ttf ofl/archivo/Archivo[wdth,wght].ttf ofl/robotocondensed/RobotoCondensed[wght].ttf ofl/barlowcondensed/BarlowCondensed-Medium.ttf ofl/barlowcondensed/BarlowCondensed-Bold.ttf ofl/bebasneue/BebasNeue-Regular.ttf ofl/anton/Anton-Regular.ttf ofl/lato/Lato-Bold.ttf ofl/lato/Lato-Regular.ttf ofl/montserrat/Montserrat[wght].ttf ofl/opensans/OpenSans[wdth,wght].ttf ofl/francoisone/FrancoisOne-Regular.ttf ofl/pathwaygothicone/PathwayGothicOne-Regular.ttf ofl/leaguegothic/LeagueGothic[wdth].ttf ofl/ptserif/PT_Serif-Web-Bold.ttf ofl/playfairdisplay/PlayfairDisplay[wght].ttf ofl/oldstandardtt/OldStandardTT-Bold.ttf ofl/oldstandardtt/OldStandardTT-Regular.ttf ofl/robotoslab/RobotoSlab[wght].ttf ofl/librefranklin/LibreFranklin[wght].ttf ofl/poppins/Poppins-SemiBold.ttf ofl/josefinsans/JosefinSans[wght].ttf ofl/dmsans/DMSans[opsz,wght].ttf ofl/ptsansnarrow/PT_Sans-Narrow-Web-Bold.ttf ofl/figtree/Figtree[wght].ttf ofl/bodonimoda/BodoniModa[opsz,wght].ttf ofl/ultra/Ultra-Regular.ttf ofl/arvo/Arvo-Bold.ttf ofl/baloo2/Baloo2[wght].ttf ofl/fredoka/Fredoka[wdth,wght].ttf ofl/abrilfatface/AbrilFatface-Regular.ttf""".split()
def g(f):
    u=b+f.replace('[','%5B').replace(']','%5D').replace(',','%2C')
    return f if subprocess.run(["curl","-sfL","-o","fonts/"+f.split('/')[-1],u]).returncode else None
print('mancanti',[x for x in T(8).map(g,fs) if x])

# solo nomi e prima data dei fondi europei: nessun numero dopo il taglio
import json, sys
from forex.ricerca.prova_087 import flussi as f
for p in range(int(sys.argv[1]),int(sys.argv[2])):
    try:
        j=json.loads(f._prendi(f.UK+str(p),1)); h=j["componentsByNameMap"]["fundDownload"]["containersByNameMap"]["historical"]["dataPointsByNameMap"]
        r=[a for a in h["asof"]["value"] if a<=f.ULTIMO]; print(p,j["fundName"][:70],(h["currency"]["value"] or [""])[:1],min(r) if r else "-",len(r),flush=True)
    except Exception as e: print(p,"ERR",str(e)[:40],flush=True); import time; time.sleep(2)

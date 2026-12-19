"""Revisione della prova 109: quota dei fondi quotati (a leva, inversi, sulla volatilità, chiusi) e conto con le sole società.
Elenco dei fondi fatto a mano dal revisore (simboli della V3 nei due periodi). Misure, non varianti: non si registrano.
Lancio: python3 -m stock.revisioni.repro_prova109_fondi   (dopo repro_prova109 sviluppo e chiuso). Esiti: repro_prova109_fondi_esito.json,
repro_prova109_societa_esito.json."""
import pandas as pd, numpy as np, json
from stock.revisioni import repro_prova109 as R
from stock.ricerca.prova_109 import prova as P
ETP = set("""UGAZ BRZU EDC GASL GUSH INDL LABU RUSL YMLP DUST ERUS EWI EWJ EWM EWS EWT EWU PICK REM SDS UVXY VIXY PBW UNG BOIL EDZ ERY BZQ DOG DXD FXP TVIX SVXY
UGLD USLV EMLC HYD ITM DGAZ SQQQ USOD ERX GREK NRGU HIBS SPXS QID SKF HDGE FAZ NRGD BBAX BBCA VXX DRV TECS FNGD DUG KOLD USFR DRIP SOXS GLDI UVIX NVDS
DSU GER BRW SABA IWMY BITI BTC MSTZ HYBI CNBS CRCA ZSL APPX CRDU EOSU OXLC""".split())
inv = set("SDS EDZ ERY BZQ DOG DXD FXP SQQQ HIBS SPXS QID SKF HDGE FAZ DRV TECS FNGD DUG SOXS DRIP DUST NVDS KOLD DGAZ BITI MSTZ ZSL".split())
vol = set("UVXY VIXY TVIX SVXY VXX UVIX".split())
out={}
for p in ("sviluppo","chiuso"):
    t=pd.read_csv(f"stock/revisioni/repro_prova109_{p}_eventi.csv",parse_dates=["uscita"])
    if p=="chiuso": t=t[t.uscita>="2025-01-02"]
    t["tipo"]=np.where(t.symbol.isin(inv),"inversi",np.where(t.symbol.isin(vol),"volatilita",np.where(t.symbol.isin(ETP),"altri fondi","societa")))
    out[p]={k:dict(n=int(len(g)),netto_medio=round(float(g.netto.mean()),3),somma_netti=round(float(g.netto.sum()),2)) for k,g in t.groupby("tipo")}
d,ev,cs=R.carica("sviluppo"); cont=cs.to_numpy()
cand=[c for c in P.cand_da(ev,d) if c["symbol"] not in ETP]
sc,_=P.seleziona(d,cand,126,tetto=20)
x,_=P.simula(d,sc,"SPY",cont=cont); xf,_,_,_=R.conto(d,sc,cont,forzata=True)
a,b=R.mis(x,cs),R.mis(xf,cs)
out["sviluppo_solo_societa"]=dict(eventi=len(sc),sharpe=a["sharpe_oltre_contanti"],anni=a["anni"],discesa=a["discesa"],sharpe_forzata=b["sharpe_oltre_contanti"],anni_forzata=b["anni"])
json.dump(out,open("/home/user/agentic_trading_system/stock/revisioni/repro_prova109_fondi_esito.json","w"),indent=1,ensure_ascii=False)
print({k:v for k,v in out.items() if k!="sviluppo_solo_societa"})
print("solo societa", out["sviluppo_solo_societa"]["sharpe"], out["sviluppo_solo_societa"]["sharpe_forzata"])
cand=[c for c in P.cand_da(ev,d) if c["symbol"] not in ETP]
res={}
for H in (101,113,126,139,151):
    for pr in (0.20,0.40,0.60):
        if H!=126 and pr!=0.20: continue
        sc,_=P.seleziona(d,cand,H,tetto=20)
        xf,_,_,fz=R.conto(d,sc,cont,prestito=pr,forzata=True); m=R.mis(xf,cs)
        res[f"H{H}_p{pr}"]=(m["sharpe_oltre_contanti"],m["discesa"],[k for k,v in m["anni"].items() if v<=0],len(fz))
for t in (16,24):
    sc,_=P.seleziona(d,cand,126,tetto=t); xf,_,_,fz=R.conto(d,sc,cont,forzata=True); m=R.mis(xf,cs)
    res[f"tetto{t}"]=(m["sharpe_oltre_contanti"],m["discesa"],[k for k,v in m["anni"].items() if v<=0],len(fz))
json.dump(res,open("/home/user/agentic_trading_system/stock/revisioni/repro_prova109_societa_esito.json","w"),indent=1)
for k,v in res.items(): print(k,v)

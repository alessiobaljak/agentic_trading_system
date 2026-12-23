"""Barre da 5 minuti di SPY e SSO nei soli ultimi giorni del mese 2016-2024 (Alpaca, chiavi messe dal proxy: qui non compaiono)."""
from base import *
import requests, time
NY="America/New_York"; righe=[]; t0=time.time(); S=requests.Session()
gg=[CAL[i] for i in FM if pd.Timestamp("2016-01-01")<=CAL[i]<=pd.Timestamp("2024-12-30")]
assert max(gg)<=FINE
for g in gg:
    par={"symbols":"SPY,SSO","timeframe":"5Min","start":pd.Timestamp(f"{g.date()} 12:30",tz=NY).isoformat(),"end":pd.Timestamp(f"{g.date()} 16:04",tz=NY).isoformat(),"limit":10000,"adjustment":"raw","feed":"sip"}
    for _ in range(4):
        r=S.get("https://data.alpaca.markets/v2/stocks/bars",params=par,timeout=20)
        if r.status_code in (429,500,502,503): time.sleep(2); continue
        break
    if r.status_code!=200: print("errore",g.date(),r.status_code); break
    for s,b in (r.json().get("bars") or {}).items():
        righe+=[(g.date(),s,pd.Timestamp(x["t"]).tz_convert(NY).strftime("%H:%M"),x["o"],x["c"],x["v"]) for x in b]
d=pd.DataFrame(righe,columns=["g","s","ora","o","c","v"]); d.to_csv("/tmp/claude-0/s/783908924507/scratchpad/rev155/b5.csv",index=False)
print(len(d),d.g.nunique() if len(d) else 0,round(time.time()-t0,1),"s")

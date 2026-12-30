"""Candidati di ogni fine mese (i primi 700 per scambi in dollari di 63 sedute) con il CUSIP dai «fails»; la scelta finale è in finale.py."""
import re, sys, glob
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
import numpy as np, pandas as pd
from stock.ricerca.dati_comuni import elenco_titoli

FONDI = re.compile(r"\bETF\b|\bETN\b|\bETP\b|\bFUNDS?\b|\bFDS?\b|ISHARES|\bSPDR|PROSHARES|PRO SHARES|DIREXION|POWERSHARES|INVESCO (QQQ|EXCH|DB)|VANGUARD|WISDOMTREE|VANECK|MARKET VECTORS|IPATH|VELOCITYSHARES|SELECT SECTOR|X-TRACKERS|DBX|\bINDEX\b|GLOBAL X|FIRST TR(UST)? (EXCH|ETF|NASDAQ|DOW|VALUE|LARGE|ALPHADEX)|SPROTT PHYSICAL|GOLD (TR|SHS|SHARES|TRUST)|SILVER TR|BITCOIN|UNITED STATES (OIL|NAT)|UNITED STS", re.I)
ESTERI = re.compile(r"\bADR\b|\bADS\b|\bADRS\b|SPONSORED|\bSPON\b|\bSPNSRD\b|DEPOSITARY|DEPOSITORY|AMERICAN DEP|\bSPADR\b|N ?Y REG", re.I)

def norma(s): return s.replace(".", "")

def calendario():
    s = pd.read_csv(RADICE / "stock/ricerca/dati/SPY.csv", parse_dates=["Date"]); s = s[(s.Date >= "2016-01-01") & (s.Date <= "2024-12-31")]
    return pd.DatetimeIndex(s.Date)

def segnali(G): return [x for x in pd.Series(G).groupby([G.year, G.month]).max() if x <= pd.Timestamp("2024-11-30")]

def main():
    G = calendario(); S = segnali(G); F = pd.read_parquet(DATI / "ftd.parquet"); F["k"] = F.sim.map(norma); F["nome"] = F.nome.fillna("")
    nomi = dict(zip(elenco_titoli().simbolo, elenco_titoli().nome))
    FK = {k: x for k, x in F.sort_values("g").groupby("k")}; righe = []; Y0 = None
    for s in S:
        if s.year != Y0:
            d = pd.read_parquet(DATI / "barre" / f"{s.year}.parquet"); d["dol"] = d.v.astype(float) * d.vw.fillna(d.c).astype(float); Y0 = s.year
        i = G.get_loc(s); g63 = G[max(0, i - 62):i + 1]; x = d[d.g.isin(g63)]; a = x.groupby("sim").agg(dol=("dol", "sum"), n=("g", "size"))
        oggi = x[x.g == s].set_index("sim"); a = a.join(oggi[["c", "v"]], how="inner"); a = a[(a.c >= 5) & (a.n >= min(40, len(g63)))].sort_values("dol", ascending=False).head(1400)
        # la stessa serie sotto due simboli (cambio di nome) conta una volta
        a["chiave"] = list(zip(a.c.round(4), a.v, a.n, (a.dol / 1e3).round(0)))
        presi = 0; mappa = {}
        for _, g in a.groupby("chiave", sort=False):
            alias = list(g.index); scelto = None
            for t in alias:                                                     # CUSIP: ultimo visto nei 12 mesi fino al segnale, poi il primo nei 3 mesi dopo
                y = FK.get(norma(t))
                if y is None: continue
                p = y[(y.g <= s) & (y.g > s - pd.Timedelta(days=365))]
                q = p.iloc[-1] if len(p) else None
                if q is None:
                    p = y[(y.g > s) & (y.g <= s + pd.Timedelta(days=92))]; q = p.iloc[0] if len(p) else None
                if q is not None and (scelto is None or q.g > scelto[1].g): scelto = (t, q)
            t = scelto[0] if scelto else sorted(alias, key=lambda x: (len(x), x))[0]
            nome = (scelto[1].nome if scelto else "") + " | " + " | ".join(str(nomi.get(u, "")) for u in alias)
            descr = scelto[1].nome if scelto else str(nomi.get(t, ""))
            if FONDI.search(descr) or ESTERI.search(descr) or (not scelto and (FONDI.search(nome) or ESTERI.search(nome))): continue
            righe.append(dict(s=s, sim=t, alias=",".join(alias), cusip=scelto[1].cusip.upper() if scelto else None, nome=descr, dol=float(g.dol.iloc[0]), c=float(g.c.iloc[0])))
            presi += 1
            if presi >= 700: break
    U = pd.DataFrame(righe); U.to_parquet(DATI / "candidati.parquet", index=False)
    print("mesi", U.s.nunique(), "righe", len(U), "simboli", U.sim.nunique(), "cusip", U.cusip.nunique(), "quota con CUSIP", round(U.cusip.notna().mean(), 4))

if __name__ == "__main__":
    main()

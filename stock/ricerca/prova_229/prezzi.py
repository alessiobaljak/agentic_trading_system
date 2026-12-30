"""Prova 229: l'universo dei titoli e i prezzi giornalieri (grezzi e corretti) 2016-2024. Nessun rendimento.
Si riusano i file già in casa; quelli che mancano si scaricano in dati/p229. Uso: python3 -m stock.ricerca.prova_229.prezzi universo"""
import glob, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

from stock.ricerca.legame import legame
from stock.ricerca.simboli import simboli_noti
from stock.ricerca.dati_comuni import elenco_titoli

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
D = DATI / "p229"
B = D / "barre"
FINE = pd.Timestamp("2024-12-31")
FONDI = r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Leveraged|Select Sector|VelocityShares|Depositary|\bADR\b|\bADS\b|Preferred|Warrant|\bUnits?\b|\bRights?\b|\bNotes? due"


def sic_noti():
    a = pd.concat([pd.read_parquet(f, columns=["cik", "sic", "filed"]) for f in glob.glob(str(DATI / "conti" / "*.parquet"))]).dropna()
    a = a.sort_values("filed").drop_duplicates("cik", keep="last")
    s = dict(zip(a.cik.astype(int), pd.to_numeric(a.sic, errors="coerce")))
    b = pd.read_csv(DATI / "sec_sic.csv")
    for c, v in zip(b.cik, b.sic):
        if pd.notna(v): s.setdefault(int(c), float(v))
    return s


def escluso(sic): return 4900 <= sic <= 4999 or 6000 <= sic <= 6999


def fondi_per_nome():
    t = elenco_titoli()
    return set(t.simbolo[t.nome.astype(str).str.contains(FONDI, case=False, regex=True)])


def chiedi(sim, inizio, fine, tipo, tf, asof=None):
    righe, pagina = {}, None
    while True:
        par = {"symbols": ",".join(sim), "timeframe": tf, "start": inizio, "end": fine, "limit": 10000, "adjustment": tipo, "feed": "sip"}
        if asof: par["asof"] = asof
        if pagina: par["page_token"] = pagina
        time.sleep(.32)
        for k in range(5):
            try: r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90); break
            except requests.RequestException: time.sleep(10)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(20); continue
        if r.status_code in (400, 404, 422):
            if len(sim) == 1: return {}
            m = len(sim) // 2
            return {**chiedi(sim[:m], inizio, fine, tipo, tf, asof), **chiedi(sim[m:], inizio, fine, tipo, tf, asof)}
        r.raise_for_status(); j = r.json()
        for s, bb in (j.get("bars") or {}).items(): righe.setdefault(s, []).extend(bb)
        pagina = j.get("next_page_token")
        if not pagina: return righe


def una(sim, asof, tipo):
    """g, o, c, v; senza volume zero. asof None = file in casa o scarico di oggi."""
    casa = DATI / f"alpaca_{sim}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"
    f = B / f"{sim}_{asof or 'oggi'}_{tipo}.csv.gz"
    if asof is None and casa.exists():
        d = pd.read_csv(casa, usecols=["ora", "Open", "Close", "Volume"])
        d = pd.DataFrame({"g": pd.to_datetime(d.ora.str[:10]), "o": d.Open, "c": d.Close, "v": d.Volume})
    elif f.exists(): d = pd.read_csv(f, parse_dates=["g"])
    else:
        x = chiedi([sim], "2016-01-01", "2024-12-31", tipo, "1Day", asof).get(sim, [])
        d = pd.DataFrame(x, columns=["t", "o", "c", "v"]); d["g"] = pd.to_datetime(d.t.astype(str).str[:10]); d = d[["g", "o", "c", "v"]]
        d.to_csv(f, index=False)
    d = d[(d.g <= FINE) & (d.v > 0) & (d.c > 0) & (d.o > 0)]
    return d.drop_duplicates("g").set_index("g")


def universo():
    B.mkdir(parents=True, exist_ok=True)
    L = legame(); L = L[(L.da <= FINE) & (L.a >= "2016-01-01")]
    S, sic, fondi = set(simboli_noti()), sic_noti(), fondi_per_nome()
    ok = L[L.cik.map(lambda c: c in sic and not escluso(sic[c]))]
    nomi = sorted((set(ok.sim) & S) - fondi)
    in_casa = [s for s in nomi if all((DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{t}.csv.gz").exists() for t in ("raw", "all"))]
    mancano = sorted(set(nomi) - set(in_casa))
    print("serie candidate", len(nomi), "in casa", len(in_casa), "mancano", len(mancano), flush=True)
    fm = D / "vaglio_mensile.csv"
    if fm.exists(): V = pd.read_csv(fm, keep_default_na=False).sim.tolist()
    else:
        V = []
        for i in range(0, len(mancano), 200):
            for s, bb in chiedi(mancano[i:i + 200], "2016-01-01", "2024-12-31", "raw", "1Month").items():
                if any(b["c"] >= 5 and b["v"] * b.get("vw", b["c"]) >= 5e7 for b in bb): V.append(s)
            print("vaglio", i, len(V), flush=True)
        pd.DataFrame({"sim": sorted(V)}).to_csv(fm, index=False)
    print("da scaricare", len(V), flush=True)
    for tipo in ("raw", "all"):
        V2 = [s for s in V if not (B / f"{s}_oggi_{tipo}.csv.gz").exists() and not (DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz").exists()]
        for i in range(0, len(V2), 40):
            x = chiedi(V2[i:i + 40], "2016-01-01", "2024-12-31", tipo, "1Day")
            for s in V2[i:i + 40]:
                d = pd.DataFrame(x.get(s, []), columns=["t", "o", "c", "v"]); d["g"] = d.t.astype(str).str[:10]
                d[["g", "o", "c", "v"]].to_csv(B / f"{s}_oggi_{tipo}.csv.gz", index=False)
            print(tipo, i, len(V2), flush=True)
    pd.DataFrame({"sim": sorted(set(in_casa) | set(V))}).to_csv(D / "serie.csv", index=False)
    print("serie", len(set(in_casa) | set(V)))


if __name__ == "__main__": {"universo": universo}[sys.argv[1]]()

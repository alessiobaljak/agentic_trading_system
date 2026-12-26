"""Prova 190: dagli esiti di classifica.py agli eventi (ora di accettazione, simbolo, prezzi, universo). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_190.eventi ore | prezzi | eventi"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_070.bis_dati import scegli_simbolo
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_190.scarica import D, prendi

NY = "America/New_York"; BARRE = D / "barre"; CASA = dc.DATI
CORTE = pd.to_datetime(["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24",
                        "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"])
SEDUTE_MEDIANA, MIN_PREZZO, MIN_SCAMBI, DISTANZA = 20, 5.0, 10e6, 5


def validi() -> pd.DataFrame:
    d = pd.read_csv(D / "classificati.csv", dtype={"ciks": str})
    return d[d.esito == "valido"].reset_index(drop=True)


def ore():
    """Ora di accettazione (UTC): dal file della 184; per le altre società dall'elenco dei depositi di data.sec.gov."""
    v = validi(); dep = pd.read_parquet(dc.DATI / "p184" / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc")
    note = dict(zip(dep.acc, dep.utc.astype(str))); manca = v[~v.acc.isin(set(note))]
    for k, (cik, g) in enumerate(manca.groupby(manca.ciks.str.split().str[0])):
        servono = set(g.acc); r = prendi(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
        if r is None: continue
        j = r.json(); blocchi = [j["filings"]["recent"]]; altri = [f["name"] for f in j["filings"].get("files", []) if f["filingTo"] >= "2016-01-01" and f["filingFrom"] <= "2024-12-31"]
        while True:
            for b in blocchi:
                for a, t in zip(b["accessionNumber"], b["acceptanceDateTime"]):
                    if a in servono and t: note[a] = t[:19]; servono.discard(a)
            if not servono or not altri: break
            x = prendi(f"https://data.sec.gov/submissions/{altri.pop()}"); blocchi = [x.json()] if x is not None else []
    o = v[["acc"]].assign(utc=v.acc.map(note)); o.to_csv(D / "ore.csv", index=False)
    print("validi", len(v), "senza ora", int(o.utc.isna().sum()), "presi da data.sec.gov", len(manca))


def con_ora() -> pd.DataFrame:
    v = validi().merge(pd.read_csv(D / "ore.csv"), on="acc", how="left"); v = v[v.utc.notna()].copy()
    v["accettato"] = pd.to_datetime(v.utc, format="mixed").dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    m = moduli(); m = m[m.cik.isin({int(c) for x in v.ciks for c in x.split()})]; per = {c: g for c, g in m.groupby("cik")}; vuoto = m.iloc[:0]
    cik, sim = [], []
    for x, t in zip(v.ciks, v.accettato):
        ris = [(int(c), scegli_simbolo(per.get(int(c), vuoto), t.normalize())[0]) for c in x.split()]
        c, s = next((r for r in ris if r[1]), ris[0]); cik.append(c); sim.append(s)
    return v.assign(cik=cik, simbolo=sim).reset_index(drop=True)


def file_barre(s, t):
    nome = f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{t}.csv.gz"
    return CASA / nome if (CASA / nome).exists() else BARRE / nome


def scarica_barre(s, t):
    righe, pagina = [], None
    while True:
        par = {"symbols": s, "timeframe": "1Day", "start": "2015-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": t, "feed": "sip"}
        if pagina: par["page_token"] = pagina
        time.sleep(0.75)                                   # al massimo 80 richieste al minuto
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429: time.sleep(10); continue
        if r.status_code == 400: break
        r.raise_for_status(); j = r.json(); righe += (j.get("bars") or {}).get(s, []); pagina = j.get("next_page_token")
        if not pagina: break
    d = pd.DataFrame(righe).rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})
    if len(d):
        d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NY); d = d[d.ora.dt.tz_localize(None).dt.normalize() <= vault.FINE_SVILUPPO]
    else:
        d = pd.DataFrame(columns=["ora", "Open", "High", "Low", "Close", "Volume"])
    d[["ora", "Open", "High", "Low", "Close", "Volume"]].to_csv(BARRE / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{t}.csv.gz", index=False)


def prezzi():
    BARRE.mkdir(parents=True, exist_ok=True); v = con_ora()
    serve = [(s, t) for s in sorted(set(v.simbolo) - {""}) for t in ("raw", "all") if not file_barre(s, t).exists()]
    print("richieste", len(serve), flush=True)
    for s, t in serve: scarica_barre(s, t)
    print("FINITO")


def leggi(s, t):
    """Barre di un titolo con indice di data, fino al 31/12/2024."""
    f = file_barre(s, t)
    if not f.exists(): return None
    d = pd.read_csv(f, usecols=["ora", "Open", "Close", "Volume"])
    if not len(d): return None
    d.index = pd.DatetimeIndex(pd.to_datetime(d.ora.str[:10])); d = d[~d.index.duplicated()]
    return vault.taglia(d[["Open", "Close", "Volume"]])


def calendario():
    return leggi("SPY", "all").loc["2016-01-01":].index


def seduta_di_entrata(t: pd.Timestamp, cal) -> int:
    """Indice della seduta alla cui chiusura si entra (len(cal) se è dopo l'ultima)."""
    g = t.normalize(); i = int(cal.searchsorted(g))
    if i < len(cal) and cal[i] == g:
        limite = g + pd.Timedelta(hours=12.5 if g in CORTE else 15.5)
        return i if t <= limite else i + 1
    return i


def chiusura_ora(g):
    return g + pd.Timedelta(hours=13 if g in CORTE else 16)


def misura_universo(raw, giorno, cal):
    """(ultima chiusura, mediana degli scambi) sulle 20 sedute prima di `giorno`; None se mancano sedute."""
    i = int(cal.searchsorted(giorno))
    if i < SEDUTE_MEDIANA: return None
    x = raw.reindex(cal[i - SEDUTE_MEDIANA:i])
    if x.Close.isna().any() or x.Volume.isna().any(): return None
    return float(x.Close.iloc[-1]), float((x.Close * x.Volume).median())


def raggruppa(v: pd.DataFrame) -> pd.DataFrame:
    """Un evento per società ogni 5 sedute: tiene il primo documento (colonne cik, accettato, e)."""
    ultimo, tieni = {}, []
    for r in v.sort_values(["accettato", "acc"]).itertuples():
        if r.cik not in ultimo or r.e - ultimo[r.cik] >= DISTANZA:
            ultimo[r.cik] = r.e; tieni.append(r.Index)
    return v.loc[tieni].reset_index(drop=True)


def eventi():
    cal = calendario(); v = con_ora(); v["e"] = [seduta_di_entrata(t, cal) for t in v.accettato]; n0 = len(v)
    v = raggruppa(v[v.accettato <= vault.FINE_SVILUPPO + pd.Timedelta(days=1)]); barre = {}; R = []
    for r in v.to_dict("records"):
        s = r["simbolo"] if isinstance(r["simbolo"], str) else ""
        r.update(stato="", chiusura_prima=np.nan, mediana=np.nan, rapporto=np.nan, entrata="")
        if s and s not in barre: barre[s] = (leggi(s, "raw"), leggi(s, "all"))
        if not s: r["stato"] = "senza simbolo"
        elif barre[s][0] is None or barre[s][1] is None: r["stato"] = "senza prezzi"
        else:
            u = misura_universo(barre[s][0], r["accettato"].normalize(), cal)
            if u is None: r["stato"] = "senza prezzi"
            else:
                r["chiusura_prima"], r["mediana"] = u
                if u[0] < MIN_PREZZO: r["stato"] = "prezzo sotto 5"
                elif u[1] < MIN_SCAMBI: r["stato"] = "scambi sotto 10 milioni"
                elif r["e"] >= len(cal): r["stato"] = "entrata dopo il 31/12/2024"
                elif cal[r["e"]] not in barre[s][1].index: r["stato"] = "senza barra di entrata"
                else: r["stato"] = "ok"
        if r["e"] < len(cal): r["entrata"] = str(cal[r["e"]].date())
        if r["stato"] == "ok" and r["quote"] > 0: r["rapporto"] = r["quote"] * r["prezzo"] / r["mediana"]
        R.append(r)
    d = pd.DataFrame(R); d.to_csv(D / "eventi.csv", index=False)
    print("documenti validi", n0, "dopo il raggruppamento", len(d)); print(d.stato.value_counts().to_string())


if __name__ == "__main__":
    {"ore": ore, "prezzi": prezzi, "eventi": eventi}[sys.argv[1]]()

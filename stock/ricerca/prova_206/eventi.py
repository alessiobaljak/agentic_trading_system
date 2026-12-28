"""Prova 206 (REGOLE.md, AMBIGUITA.md): gli eventi, l'identità del titolo, i prezzi. Nessun rendimento. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_206.eventi classi | prezzi | universo"""
import glob, re, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc, vault, legame as LG
from stock.ricerca.prova_067 import scarica as S5, tabella as T5
from stock.ricerca.prova_078 import scarica as S46, tabella as T46, eventi as V78

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p206"; RIS = QUI / "risultati"
CLASSI = ["pura", "migrazione_basso"]


def flat(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())


def parola(nome):
    p = [x for x in re.sub(r"\s+", " ", str(nome)).strip().split(" ") if x]
    if p and p[0].lower() == "the" and len(p) > 1: p = p[1:]
    return flat(p[0]) if p else ""


def tre_indici():
    t = T5.leggi(S5.pagina()); t = t[t.effettiva.notna()]
    R = [dict(indice="500", E=pd.Timestamp(r.effettiva), entra=r.entra, esce=r.esce, nome_esce=r.nome_esce, motivo=r.motivo, riferimenti=r.riferimenti) for r in t.itertuples()]
    for i in ("400", "600"):
        for r in T46.leggi(S46.pagina(i)).itertuples():
            if r.n_celle != 6 or r.E is None or pd.isna(r.E): continue
            R.append(dict(indice=i, E=pd.Timestamp(r.E), entra=r.entra, esce=r.esce, nome_esce=r.nome_esce, motivo=r.motivo, riferimenti=r.riferimenti))
    return pd.DataFrame(R)


def classi():
    RIS.mkdir(exist_ok=True); tutte = tre_indici()
    v = pd.read_csv(V78.__file__.replace("eventi.py", "risultati/eventi.csv"), dtype={"indice": str}, keep_default_na=False); v["E"] = pd.to_datetime(v.E)
    vuote = 0; diverse = []; R = []
    for r in v.itertuples():
        c, arr = r.classe, r.indice_arrivo
        x = tutte[(tutte.indice == r.indice) & (tutte.E == r.E) & (tutte.esce == r.esce)]
        refs = x.riferimenti.iloc[0] if len(x) else []
        if c == "":
            vuote += 1; assert len(x), (r.indice, r.E, r.esce); c, arr = V78.classe(x.iloc[0], tutte)
        R.append(dict(indice=r.indice, E=r.E, esce=r.esce, nome=r.nome_esce, classe=c, arrivo=str(arr), era_vuota=r.classe == "", motivo=x.motivo.iloc[0] if len(x) else r.motivo, url=" ".join(z["url"] for z in refs)))
    e = pd.DataFrame(R); e = e[e.classe.isin(CLASSI) & e.E.between("2016-01-04", "2024-12-31")]
    n = len(e); e = e.drop_duplicates(["E", "esce"]).sort_values(["E", "indice", "esce"]).reset_index(drop=True)
    e.to_csv(RIS / "eventi_classificati.csv", index=False)
    print("vuote classificate", vuote, "| eventi", len(e), "doppioni tolti", n - len(e)); print(e.groupby(e.E.dt.year).size().to_dict()); print(e[e.era_vuota].groupby(e.E.dt.year).size().to_dict(), e.groupby(["indice", "classe"]).size().to_dict())


def percorso(s, adj):
    f = DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{adj}.csv.gz"
    return f if f.exists() else D / f.name


def scarica(s):
    """Scaricatore di sempre, ma ciò che manca si salva in dati/p206."""
    for adj in ("all", "raw"):
        if percorso(s, adj).exists(): continue
        vecchio = dc.DATI; dc.DATI = D
        try: dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", adj)
        except Exception as ex: print("errore", s, adj, type(ex).__name__, str(ex)[:80])
        finally: dc.DATI = vecchio


def leggi(s, adj):
    f = percorso(s, adj)
    if not f.exists(): return None
    d = pd.read_csv(f, usecols=["ora", "Close", "Volume"])
    d.index = pd.to_datetime(d.ora.str[:10]); d = d[~d.index.duplicated()].sort_index()
    return vault.taglia(d[(d.Close > 0) & (d.Volume > 0)])[["Close", "Volume"]]          # Alpaca riempie con barre piatte a volume zero i titoli tolti dalla borsa: non sono barre


@lru_cache(maxsize=1)
def calendario():
    g = leggi("SPY", "all").index
    return g[g >= "2015-01-01"]


def nomi_alpaca():
    out = {}
    for f in ("titoli_alpaca.csv", "p64_elenco.csv"):
        d = pd.read_csv(DATI / f, dtype=str, keep_default_na=False)
        for s, n in zip(d.simbolo, d.nome):
            if n.strip(): out.setdefault(s, set()).add(n)
    return out


def nomi_sec(ciks):
    out = {}
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        d = pd.read_parquet(f, columns=["cik", "name", "accettato"]); d = d[d.cik.isin(ciks) & (d.accettato < vault.FINE_SVILUPPO + pd.Timedelta(days=1))]
        for c, n in d[["cik", "name"]].drop_duplicates().itertuples(index=False): out.setdefault(int(c), set()).add(n)
    return out


def filtri(corretto, grezzo, volume, i):
    """(barra a E, chiusura grezza di E-1, controvalore mediano delle 20 sedute fino a E-1). Di E si guarda solo se c'è la barra; niente dopo."""
    w = (grezzo * volume).iloc[max(i - 20, 0):i]
    return bool(corretto.iat[i] > 0 and grezzo.iat[i] > 0), float(grezzo.iat[i - 1]), float(w.median()) if w.notna().sum() == 20 else np.nan


def prezzi():
    D.mkdir(parents=True, exist_ok=True); e = pd.read_csv(RIS / "eventi_classificati.csv", dtype={"indice": str, "arrivo": str}, keep_default_na=False, parse_dates=["E"])
    manca = sorted({s for s in e.esce if not percorso(s, "all").exists() or not percorso(s, "raw").exists()})
    print("simboli senza file:", len(manca), flush=True)
    for s in manca: scarica(s)
    cal = calendario(); e["iE"] = cal.searchsorted(e.E)
    e["g"] = cal[e.iE]; e = LG.attacca(e.assign(sim=e.esce), g="g")
    na, ns = nomi_alpaca(), nomi_sec(set(e.cik.dropna().astype(int)))
    R = []
    for r in e.itertuples():
        p = parola(r.nome); i = int(r.iE); o = dict(nome_alpaca=" | ".join(sorted(na.get(r.esce, []))), nome_sec=" | ".join(sorted(ns.get(int(r.cik), []))) if pd.notna(r.cik) else "", legame="", barra_E=False, prezzo=np.nan, mediana=np.nan, stato="ok")
        conc = None
        if pd.notna(r.cik) and int(r.cik) in ns: conc = any(p in flat(n) for n in ns[int(r.cik)])
        o["legame"] = {None: "non sa", True: "concorda", False: "diverso"}[conc]
        a, g = leggi(r.esce, "all"), leggi(r.esce, "raw")
        if a is None or g is None or len(a) == 0 or len(g) == 0: o["stato"] = "senza prezzi"; R.append(o); continue
        a, g = a.reindex(cal), g.reindex(cal)
        o["barra_E"], o["prezzo"], o["mediana"] = filtri(a.Close, g.Close, g.Volume, i)
        nomi = na.get(r.esce, set())
        if not o["barra_E"]: o["stato"] = "senza barra a E"
        elif nomi and not all(p in flat(n) for n in nomi): o["stato"] = "nome Alpaca diverso"
        elif conc is False: o["stato"] = "legame diverso"
        elif not nomi and conc is not True: o["stato"] = "senza nome Alpaca e senza conferma"
        elif not o["prezzo"] >= 1: o["stato"] = "prezzo sotto 1 $" if o["prezzo"] == o["prezzo"] else "senza barra a E-1"
        elif not o["mediana"] >= 1e6: o["stato"] = "controvalore sotto 1 milione" if o["mediana"] == o["mediana"] else "meno di 20 sedute prima"
        R.append(o)
    e = pd.concat([e.reset_index(drop=True), pd.DataFrame(R)], axis=1).drop(columns=["g"])
    e.to_csv(RIS / "eventi_prezzi.csv", index=False)
    print(e.stato.value_counts().to_dict()); print(e.legame.value_counts().to_dict())
    giusti = ~e.stato.isin(["senza prezzi", "senza barra a E", "nome Alpaca diverso", "legame diverso", "senza nome Alpaca e senza conferma"])
    t = pd.DataFrame(dict(anno=e.E.dt.year, eventi=1, barra=e.barra_E.astype(int), giusti=giusti.astype(int), ammessi=(e.stato == "ok").astype(int))).groupby("anno").sum()
    t["copertura"] = (t.giusti / t.eventi).round(3); t["copertura_senza_identita"] = (t.barra / t.eventi).round(3); t.to_csv(RIS / "copertura.csv"); print(t.to_string())


if __name__ == "__main__":
    {"classi": classi, "prezzi": prezzi}[sys.argv[1]]()

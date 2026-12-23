"""Prova 159: lista del mese, eventi e calendario. Nessun rendimento qui (servono solo date, dividendi, prezzo grezzo e frazionamenti)."""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault

QUI = Path(__file__).resolve().parent
DATI = dc.DATI
INIZIO, FINE = pd.Timestamp("2020-04-01"), vault.FINE_SVILUPPO
KW = dict(dtype={"simbolo": str}, keep_default_na=False)


def spy() -> pd.DataFrame:
    s = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    s = vault.taglia(s)
    s = s[s.index >= "2016-01-04"]
    vault.controlla_serie(s)
    return s


def dividendi() -> pd.DataFrame:
    d = pd.read_csv(DATI / "p15_dividendi_alpaca.csv.gz", parse_dates=["ex_date", "process_date"], dtype={"symbol": str},
                    keep_default_na=False, na_values={"rate": [""]})
    d = d[(d["ex_date"] <= FINE) & (d["process_date"] <= FINE)]
    for c in ("special", "foreign"):
        d[c] = d[c].astype(str).str.lower().isin(("true", "1"))
    d = d[~d["special"] & ~d["foreign"] & (d["rate"] > 0)]
    d = d.drop_duplicates(["symbol", "ex_date", "process_date", "rate"])
    return d.groupby(["symbol", "ex_date"], as_index=False).agg(rate=("rate", "sum"), process_date=("process_date", "max"))


def pannello(nome: str, cal) -> pd.DataFrame:
    d = pd.read_csv(DATI / nome, usecols=["simbolo", "ora", "Close"], parse_dates=["ora"], **KW)
    d = d[d["ora"] <= FINE]
    return d.pivot(index="ora", columns="simbolo", values="Close").reindex(cal)


def universo() -> pd.DataFrame:
    u = dc.universo_mensile(500)
    return u[u["mese"] <= FINE]


def rendimenti_da_dividendo(cal, div, u) -> pd.DataFrame:
    """Per ogni mese M dal 2020-04: titoli dell'universo con stacchi negli ultimi 365 giorni e il loro rendimento a fine M-1."""
    raw = pannello("p20_raw_universo.csv.gz", cal)
    spl = pannello("p20_split_universo.csv.gz", cal).reindex(columns=raw.columns)
    F = (spl / raw).ffill(limit=10)
    per = cal.to_period("M")
    righe = []
    per_sim = {s: g for s, g in div.groupby("symbol")}
    for mese, g in u[u["mese"] >= "2020-04-01"].groupby("mese"):
        p = mese.to_period("M") - 1
        giorni = cal[per == p]
        D = giorni[-1]
        for s in g["simbolo"]:
            if s not in per_sim or s not in raw.columns:
                continue
            x = per_sim[s]
            x = x[(x["ex_date"] > D - pd.Timedelta(days=365)) & (x["ex_date"] <= D)]
            if not len(x):
                continue
            r = raw.loc[giorni, s].dropna()
            fD = F.at[D, s]
            fex = np.array([F[s].asof(e) for e in x["ex_date"]], float)
            if not (len(r) and r.iloc[-1] > 0 and np.isfinite(fD) and fD > 0 and np.all(np.isfinite(fex))):
                righe.append({"mese": mese, "simbolo": s, "D": D, "rendimento": np.nan})
                continue
            righe.append({"mese": mese, "simbolo": s, "D": D, "rendimento": float((x["rate"].to_numpy() * fex).sum() / (r.iloc[-1] * fD))})
    return pd.DataFrame(righe)


def lista(rend: pd.DataFrame, quota: int) -> set:
    """quota=5: quinto più alto; quota=2: metà più alta."""
    out = set()
    for mese, g in rend.dropna(subset=["rendimento"]).groupby("mese"):
        k = math.ceil(len(g) / quota)
        for s in g.sort_values(["rendimento", "simbolo"], ascending=[False, True]).head(k)["simbolo"]:
            out.add((mese, s))
    return out


def eventi(cal, div, scelti: set, chiusure: pd.DataFrame | None = None) -> pd.DataFrame:
    """Eventi (simbolo, P). i = posizione di P nel calendario. Con `chiusure`: fuori chi non ha il prezzo in P-1."""
    d = div.copy()
    d["i"] = cal.searchsorted(d["process_date"])
    d["i_ex"] = cal.searchsorted(d["ex_date"])
    d = d[d["i"] < len(cal)]
    d["P"] = cal[d["i"].to_numpy()]
    d = d[(d["P"] >= INIZIO) & (d["P"] <= FINE) & (d["i_ex"] <= d["i"] - 2)]
    d = d[[(p.to_period("M").to_timestamp(), s) in scelti for p, s in zip(d["P"], d["symbol"])]]
    d = d.sort_values(["P", "symbol", "process_date"]).drop_duplicates(["symbol", "P"])
    d = d.rename(columns={"symbol": "simbolo"}).reset_index(drop=True)
    if chiusure is not None:
        ok = [s in chiusure.columns and np.isfinite(chiusure[s].iat[i - 1]) for s, i in zip(d["simbolo"], d["i"])]
        d["prezzo_prima"] = ok
    return d


def chiusure(cal) -> pd.DataFrame:
    return pannello("giornalieri_universo_500.csv.gz", cal)


ESCLUSI_SIMBOLI = ("B", "COR", "AMTD")          # simboli riusati (REGOLE.md, modifica del 23 dicembre)


def pulisci(div: pd.DataFrame) -> pd.DataFrame:
    fuori = div.symbol.isin(ESCLUSI_SIMBOLI) | ((div.symbol == "LMT") & (div.process_date == "2021-03-24"))
    return div[~fuori].reset_index(drop=True)


def fattori(cal) -> pd.DataFrame:
    raw = pannello("p20_raw_universo.csv.gz", cal)
    spl = pannello("p20_split_universo.csv.gz", cal).reindex(columns=raw.columns)
    return (spl / raw).ffill().bfill()


def anomali(ev: pd.DataFrame, div: pd.DataFrame, cal, F: pd.DataFrame, con_frazionamenti: bool = True) -> pd.DataFrame:
    """Per ogni evento: dividendo / mediana dei 4 dividendi regolari precedenti (NaN se sono meno di 4). Si sa gia' all'ordine."""
    d = div.copy()
    d["i"] = cal.searchsorted(d["process_date"])
    d["i_ex"] = cal.searchsorted(d["ex_date"])
    f = []
    for s, e in zip(d.symbol, d.ex_date):
        v = F[s].asof(e) if con_frazionamenti and s in F.columns else 1.0
        if not np.isfinite(v):
            v = F[s].iloc[0] if s in F.columns and np.isfinite(F[s].iloc[0]) else 1.0
        f.append(v)
    d["agg"] = d["rate"] * np.array(f)
    per = {s: g.sort_values("ex_date") for s, g in d.groupby("symbol")}
    rapporti, medie = [], []
    for s, i in zip(ev.simbolo, ev.i):
        g = per[s]
        suoi = g[(g.i == i) & (g.i_ex <= i - 2)]
        prima = g[g.ex_date < suoi.ex_date.min()].tail(4)
        m = float(prima["agg"].median()) if len(prima) == 4 else np.nan
        medie.append(m)
        rapporti.append(float(suoi["agg"].sum()) / m if m > 0 else np.nan)
    return ev.assign(mediana4=medie, rapporto=rapporti)


def prepara_puliti(rifai: bool = False):
    """Come prepara(), con le esclusioni della modifica del 23 dicembre. Restituisce anche gli eventi tolti. Copia in dati/preparato.pkl."""
    copia = QUI / "dati" / "preparato.pkl"
    if copia.exists() and not rifai:
        return pd.read_pickle(copia)
    s = spy(); cal = s.index
    tutto, u = dividendi(), universo()
    div = pulisci(tutto)
    rend = rendimenti_da_dividendo(cal, div, u)
    C = chiusure(cal)
    F = fattori(cal)
    ev, tolti = {}, []
    for q in (5, 2):
        scelti = lista(rend, q)
        e = eventi(cal, div, scelti, C)
        e = anomali(e[e.prezzo_prima].reset_index(drop=True), div, cal, F)
        brutto = (e.rapporto > 3) | (e.rapporto < 1 / 3)
        tolti.append(e[brutto].assign(versione="V1" if q == 5 else "V2", motivo="dividendo fuori da 1/3-3 volte la mediana dei 4 prima"))
        ev[q] = e[~brutto].reset_index(drop=True)
        # quelli tolti per nome, contati sulla lista calcolata con tutti i dividendi
        rt = rendimenti_da_dividendo(cal, tutto, u)
        o = eventi(cal, tutto, lista(rt, q), C)
        o = o[o.prezzo_prima & (o.simbolo.isin(ESCLUSI_SIMBOLI) | ((o.simbolo == "LMT") & (o.process_date == "2021-03-24")))]
        tolti.append(o.assign(versione="V1" if q == 5 else "V2", motivo="simbolo riusato o dividendo di un'altra societa'"))
    out = (s, cal, div, u, rend, C, ev, pd.concat(tolti, ignore_index=True))
    pd.to_pickle(out, copia)
    return out


def prepara():
    s = spy(); cal = s.index
    div, u = dividendi(), universo()
    rend = rendimenti_da_dividendo(cal, div, u)
    C = chiusure(cal)
    ev = {q: eventi(cal, div, lista(rend, q), C) for q in (5, 2)}
    return s, cal, div, u, rend, C, ev

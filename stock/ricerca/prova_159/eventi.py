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


def prepara():
    s = spy(); cal = s.index
    div, u = dividendi(), universo()
    rend = rendimenti_da_dividendo(cal, div, u)
    C = chiusure(cal)
    ev = {q: eventi(cal, div, lista(rend, q), C) for q in (5, 2)}
    return s, cal, div, u, rend, C, ev

"""Prova 227: calendario, ribilanci, elenco dei membri a ogni segnale con il numero SEC. Nessun rendimento.
    python3 -m stock.ricerca.prova_227.comune"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from stock.ricerca import legame as LG
from stock.ricerca import vault
from stock.ricerca.prova_227 import membri as M

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
D = DATI / "p227"


def calendario() -> pd.DatetimeIndex:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return s.index[s.index >= "2015-01-02"]


def ribilanci() -> pd.DataFrame:
    """Terzo venerdì (o la seduta prima, se festa); segnale 6 sedute prima, entrata 5 prima, fine del rovescio 5 dopo."""
    cal = calendario(); R = []
    for a in range(2016, 2025):
        for m in (3, 6, 9, 12):
            v = pd.date_range(f"{a}-{m:02d}-01", periods=31, freq="W-FRI")[2]
            i = int(cal.searchsorted(v, side="right")) - 1
            R.append(dict(venerdi=v, scadenza=cal[i], segnale=cal[i - 6], entrata=cal[i - 5], fine=cal[min(i + 5, len(cal) - 1)]))
    return pd.DataFrame(R)


# cambi di nome: simbolo del membro -> serie di oggi nel legame; a mano le società comprate che il legame non ha (controllate col nome SEC in AMBIGUITA.md)
ALIAS = {"DPS": "KDP", "GPS": "GAP", "WLTW": "WTW", "FBHS": "FBIN", "ADS": "BFH", "HFC": "DINO", "WYN": "TNL", "DWDP": "DD", "CTRA": "CTRA", "DAY": "DAY", "UAA": "UAA"}
A_MANO = {"CTRA": 858470, "DAY": 1725057, "UAA": 1336917, "DWDP": 1666700, "AET": 1122304, "MON": 1110783, "TFCF": 1308161, "TFCFA": 1308161, "TYC": 833444, "ADS": 1101215, "FRC": 0, "SBNY": 0}


def tavola() -> pd.DataFrame:
    """Una riga per (ribilancio, membro): sim, asof (None = simbolo di oggi), cik e da dove viene."""
    f = D / "membri.parquet"
    if f.exists():
        return pd.read_parquet(f)
    c, o = M.cambi(), M.oggi(); wiki = dict(zip(o.sim, o.cik)); righe = []
    for r in ribilanci().itertuples():
        S, _ = M.membri(r.segnale, c, o)
        assert 495 <= len(S) <= 510, (r.segnale, len(S))
        for s, u in S.items():
            righe.append((r.segnale, s, "" if u is None else str((u - pd.Timedelta(1, "D")).date())))
    T = pd.DataFrame(righe, columns=["g", "sim", "asof"])
    T = LG.attacca(T)
    T["da_dove"] = T.cik.notna().map({True: "legame", False: ""})
    sec = {v["ticker"].upper().replace("-", "."): int(v["cik_str"]) for v in json.loads((DATI / "sec_company_tickers.json").read_text()).values()}
    for i in T.index[T.cik.isna()]:
        s, asof = T.at[i, "sim"], T.at[i, "asof"]
        if not asof and wiki.get(s):
            T.at[i, "cik"], T.at[i, "da_dove"] = wiki[s], "wikipedia oggi"
    for i in T.index[T.cik.isna()]:
        s = T.at[i, "sim"]
        if s in ALIAS:
            a = LG.attacca(pd.DataFrame({"g": [T.at[i, "g"]], "sim": [ALIAS[s]]})).cik.iloc[0]
            if pd.notna(a): T.at[i, "cik"], T.at[i, "da_dove"] = a, "legame del nome di oggi"
        if pd.isna(T.at[i, "cik"]) and s in A_MANO:
            T.at[i, "cik"], T.at[i, "da_dove"] = A_MANO[s], "a mano"
    D.mkdir(parents=True, exist_ok=True)
    T.to_parquet(f)
    return T


if __name__ == "__main__":
    R = ribilanci(); print(len(R), "ribilanci", R.segnale.min().date(), R.fine.max().date(), "feste:", [str(x.date()) for x in R.venerdi[R.venerdi != R.scadenza]])
    T = tavola(); o = M.oggi(); wiki = dict(zip(o.sim, o.cik))
    print("righe", len(T), "per segnale min/max", T.groupby("g").size().min(), T.groupby("g").size().max(), "senza cik", int(T.cik.isna().sum()), T.da_dove.value_counts().to_dict())
    x = T[(T.asof == "") & T.cik.notna()]; div = x[x.cik != x.sim.map(wiki)]
    print("legame diverso da wikipedia (membri di oggi):", len(div), sorted(div.sim.unique())[:30])
    print("senza cik:", T[T.cik.isna()].sim.nunique(), sorted(T[T.cik.isna()].sim.unique()))

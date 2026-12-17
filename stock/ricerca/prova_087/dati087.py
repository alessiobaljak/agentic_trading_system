"""Prova 87: dati e segnale (nessun rendimento). Letture chiuse in VERIFICA.md.

Tutto passa da vault.taglia(): niente dopo il 31 dicembre 2024. Il file dei dividendi (`chiuso_p15_dividendi_alpaca.csv.gz`) va fino al 2026:
si legge e si taglia sull'ex_date prima di ogni altro uso.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault

DATI = dc.DATI
PRIMA_DECISIONE = pd.Timestamp("2017-06-30")
GIORNI_PRIMA = 330            # rate_prima: ultimo stacco regolare con ex_date <= decisione - 330 giorni
MESI_FINESTRA = 13            # almeno 2 stacchi regolari negli ultimi 13 mesi
MIN_STACCHI = 2
SOGLIA_CAMBIO = 0.10          # d >= +10% o d <= -10%
MESE_DECISIONE = (3, 6, 9, 12)


def carica_dividendi() -> pd.DataFrame:
    """Dividendi regolari (non speciali, non esteri) con ex_date fino al 31/12/2024, taglio dal file chiuso."""
    d = pd.read_csv(DATI / "chiuso_p15_dividendi_alpaca.csv.gz", parse_dates=["ex_date", "process_date"], dtype={"symbol": str},
                    keep_default_na=False, na_values={"rate": [""]})
    d = d.set_index("ex_date", drop=False)
    d = vault.taglia(d).reset_index(drop=True)
    for c in ("special", "foreign"):
        d[c] = d[c].astype(str).str.lower().isin(("true", "1"))
    vault.controlla_serie(d.set_index("ex_date"))
    return d


def carica_prezzi():
    """SPY (calendario), pannelli Open e Close aggiustati (totale: dividendi dentro), fattore dei frazionamenti, universo del mese."""
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy)
    spy = vault.taglia(spy)
    spy = spy[spy.index >= "2016-01-04"]
    cal = spy.index
    kw = dict(dtype={"simbolo": str}, keep_default_na=False, parse_dates=["ora"])
    g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close"], **kw)
    g = vault.taglia(g.set_index("ora")).reset_index()
    C = g.pivot(index="ora", columns="simbolo", values="Close").reindex(cal)
    O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(cal, columns=C.columns)
    r = pd.read_csv(DATI / "p20_raw_universo.csv.gz", usecols=["simbolo", "ora", "Close"], **kw)
    s = pd.read_csv(DATI / "p20_split_universo.csv.gz", usecols=["simbolo", "ora", "Close"], **kw)
    r, s = [vault.taglia(x.set_index("ora")).reset_index() for x in (r, s)]
    raw = r.pivot(index="ora", columns="simbolo", values="Close").reindex(cal, columns=C.columns)
    spl = s.pivot(index="ora", columns="simbolo", values="Close").reindex(cal, columns=C.columns)
    F = (spl / raw)                       # fattore dei frazionamenti futuri (prezzo con frazionamenti = prezzo vero × F)
    adj = spy["Adj Close"]
    spy_O = spy["Open"] * adj / spy["Close"]
    vault.controlla_serie(C)
    vault.controlla_serie(F)
    return cal, O, C, raw, F, spy_O, adj


def universo() -> pd.DataFrame:
    u = dc.universo_mensile(500)
    return u[u["mese"] <= vault.FINE_SVILUPPO]


def titoli() -> pd.DataFrame:
    return dc.elenco_titoli().set_index("simbolo")


def giorni_decisione(cal: pd.DatetimeIndex) -> list[pd.Timestamp]:
    """Ultimo giorno di borsa di marzo, giugno, settembre e dicembre, dal 30/6/2017. L'ordine e' all'apertura del giorno dopo: l'ultima decisione
    possibile e' quella con un giorno dopo dentro il 31/12/2024 (quella del 31/12/2024 non c'e': il giorno dopo e' nel periodo chiuso)."""
    per = cal.to_period("M")
    out = []
    for p in pd.unique(per):
        if p.month in MESE_DECISIONE:
            g = cal[per == p][-1]
            if g >= PRIMA_DECISIONE and g < cal[-1]:
                out.append(g)
    return out


def segnali(div: pd.DataFrame, cal, F: pd.DataFrame, decisioni, raw: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per ogni decisione e simbolo con almeno 2 stacchi regolari negli ultimi 13 mesi: rate_ora, rate_prima (aggiustati per i frazionamenti), d.
    Un solo stacco per simbolo e ex_date: righe uguali una volta, tassi diversi sommati (VERIFICA.md punto 4)."""
    reg = div[~div["special"] & ~div["foreign"] & (div["rate"] > 0)].copy()
    reg = reg.drop_duplicates(["symbol", "ex_date", "rate"])                       # righe uguali: una volta
    reg = reg.groupby(["symbol", "ex_date"], as_index=False)["rate"].sum()         # tassi diversi lo stesso giorno: somma, uno stacco
    reg = reg.sort_values(["symbol", "ex_date"])
    Fp = F.ffill(limit=10)
    righe = []
    for D in decisioni:
        ini = D - pd.DateOffset(months=MESI_FINESTRA)
        lim_prima = D - pd.Timedelta(days=GIORNI_PRIMA)
        nota = reg[reg["ex_date"] <= D]
        for s, g in nota.groupby("symbol"):
            if s not in Fp.columns:
                continue
            ult = g[g["ex_date"] > ini]
            if len(ult) < MIN_STACCHI:
                continue
            ora = g.iloc[-1]
            pr = g[g["ex_date"] <= lim_prima]
            riga = {"decisione": D, "simbolo": s, "n_stacchi_13m": len(ult), "ex_ora": ora["ex_date"], "rate_ora": float(ora["rate"]),
                    "ex_prima": pd.NaT, "rate_prima": np.nan, "d": np.nan, "motivo": ""}
            if len(pr) == 0:
                riga["motivo"] = "senza rate_prima"
                righe.append(riga)
                continue
            p = pr.iloc[-1]
            riga["ex_prima"], riga["rate_prima"] = p["ex_date"], float(p["rate"])
            f_ora = Fp.at[ora["ex_date"], s] if ora["ex_date"] in Fp.index else Fp[s].reindex([ora["ex_date"]], method="ffill").iloc[0]
            f_pr = Fp.at[p["ex_date"], s] if p["ex_date"] in Fp.index else Fp[s].reindex([p["ex_date"]], method="ffill").iloc[0]
            riga["F_ora"], riga["F_prima"] = f_ora, f_pr
            if not (np.isfinite(f_ora) and np.isfinite(f_pr) and f_ora > 0 and f_pr > 0):
                riga["motivo"] = "senza prezzi per i frazionamenti"
                righe.append(riga)
                continue
            riga["d_grezzo"] = riga["rate_ora"] / riga["rate_prima"] - 1.0
            riga["d"] = riga["rate_ora"] * f_ora / (riga["rate_prima"] * f_pr) - 1.0
            righe.append(riga)
    return pd.DataFrame(righe)

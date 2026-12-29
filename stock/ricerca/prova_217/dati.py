"""Prova 217: le 12 serie (REGOLE.md sezione 2, AMBIGUITA.md), le tre rigenerazioni con i costi del README e il controllo dei dati."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri

QUI = Path(__file__).resolve().parent
RIC = QUI.parent
USCITA = RIC / "dati" / "p217"
DEBITO, CORTI = 0.0675, 0.03
R_ = "risultati/rendimenti_giornalieri.csv"
# nome: (file, colonna, L, accredita interessi)
SERIE = {
    "13": ("p217:13", "netto", 1.0, False),
    "20": ("prova_020/risultati/serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo", 1.0, False),
    "35": ("prova_035/risultati/serie_nette.csv.gz", "A IBS|QQQ|soglia=0.1|uscita=t+2", 1.0, False),
    "50": ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori", 1.0, False),
    "56": ("prova_056/" + R_, "4", 1.0, False),
    "60": ("p217:60", "V1", 1.5, True),
    "61": ("p217:61", "V1", 2.5, False),
    "88": ("prova_088/" + R_, "V3_sul_conto", 1.0, True),
    "96": ("prova_096/" + R_, "V4", 1.0, True),
    "116": ("p217:116", "V5", 1.25, True),
    "153": ("prova_153/" + R_, "V1_sul_conto", 2.0, True),
    "176": ("p217:176", "elenco completo, +1 pb per lato", 1.0, False),
}
# le serie della 13 e della 176 senza la commissione per azione (commissione.py le rifa e la toglie)
SERIE_ORIGINE_13 = ("prova_013/risultati/serie_1.csv", "netto")
SERIE_ORIGINE_176 = ("prova_176/risultati/serie_completo_sviluppo.csv", "elenco completo, +1 pb per lato")


def leggi(f: Path, colonna: str) -> pd.Series:
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    d = vault.taglia(d)                                   # niente dopo il 31/12/2024
    vault.controlla_serie(d)
    return d[colonna].astype(float).dropna().sort_index()


def _confronta(nome: str, nuovo: pd.Series, salvato: pd.Series) -> float:
    nuovo = nuovo.dropna()
    if not salvato.index.equals(nuovo.index):
        raise SystemExit(f"{nome}: rifatta con date diverse dal file ({len(nuovo)} contro {len(salvato)}): mi fermo")
    d = float((nuovo - salvato).abs().max())
    if d > 1e-6:
        raise SystemExit(f"{nome}: rifatta con i costi originali non coincide col file (scarto massimo {d:.2e}): mi fermo")
    return d


def rigenera() -> dict:
    """Rifa 60, 61, 116: prima con i costi originali (controllo), poi con debito 6,75%/360 e corti 3%."""
    from stock.ricerca.prova_060 import prova as P60
    from stock.ricerca.prova_061 import prova as P61
    from stock.ricerca.prova_116 import prova as P116
    USCITA.mkdir(parents=True, exist_ok=True)
    nuove, scarti = {}, {}

    d = P60.carica()
    v = P60.VARIANTI[1]
    orig = P60.conto(v, d["SPY"], d["DFF"], d["DTB3"])["netto"]
    scarti["60"] = _confronta("60", orig, leggi(RIC / "prova_060" / R_, "V1"))
    vecchio = P60.SPREAD_PRESTITO
    P60.SPREAD_PRESTITO = DEBITO * 365 / 360              # (0 + questo) x giorni/365 = 6,75% x giorni/360
    nuove["60"] = P60.conto(v, d["SPY"], d["DFF"] * 0.0, d["DTB3"])["netto"]
    P60.SPREAD_PRESTITO = vecchio

    d = P61.carica()
    spy_ret = d["SPY"]["AdjClose"].pct_change()

    def insieme():
        df = P61.serie_variante(d, 1)[0].loc[P61.INIZIO_GIUDIZIO:]
        return spy_ret.reindex(df.index) + df["netto"]

    scarti["61"] = _confronta("61", insieme(), leggi(RIC / "prova_061" / R_, P61.VARIANTI[1]["nome"] + "_insieme"))
    vecchi = P61.SPREAD_LUNGO, P61.PRESTITO_CORTO, d["DFF"]
    P61.SPREAD_LUNGO, P61.PRESTITO_CORTO, d["DFF"] = DEBITO * 365 / 360, CORTI, d["DFF"] * 0.0
    nuove["61"] = insieme()
    P61.SPREAD_LUNGO, P61.PRESTITO_CORTO, d["DFF"] = vecchi

    dix, spy_b = P116.carica_dix(), P116.carica_spy()
    cal_all = spy_b.index
    o, cl = spy_b["Open"].to_numpy(float), spy_b["Close"].to_numpy(float)
    j0 = int(np.flatnonzero(cal_all >= P116.INIZIO)[0])
    cal = cal_all[j0:]
    rn, ri = np.r_[0.0, o[1:] / cl[:-1] - 1][j0:], (cl / o - 1)[j0:]
    cv = contanti_giornalieri(cal).to_numpy(float)
    s = P116.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    s.index = dix.index
    w = P116.sul_calendario(P116.bersagli(s)["V5"], cal).fillna(0.0).to_numpy(float)
    orig = pd.Series(P116.simula(w, rn, ri, cv)["x"], index=cal)
    scarti["116"] = _confronta("116", orig, leggi(RIC / "prova_116" / R_, "V5"))
    vecchio = P116.PRESTITO
    P116.PRESTITO = 0.0
    x0 = P116.simula(w, rn, ri, cv)["x"]
    P116.PRESTITO = vecchio
    gap = pd.Series(cal, index=cal).diff().dt.days.fillna(0).to_numpy(float)
    debito = np.maximum(np.r_[0.0, w[:-1]] - 1.0, 0.0) * DEBITO / 360 * gap      # debito tenuto dalla chiusura di t-1 a quella di t
    nuove["116"] = pd.Series(x0 - debito, index=cal)

    for k, x in nuove.items():
        x = vault.taglia(x.dropna())
        x.rename(SERIE[k][1]).to_csv(USCITA / f"serie_{k}.csv", index_label="data")
    return scarti


def calendario_spy() -> tuple[pd.DatetimeIndex, pd.Series]:
    d = vault.taglia(pd.read_csv(RIC / "dati" / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    return d.index, d["Adj Close"].astype(float).pct_change()


def carica() -> dict:
    """Pannello sui giorni di borsa di SPY. R = rendimenti (0 nelle date mancanti e prima del primo giorno), primo = indice del primo giorno."""
    cal, spy = calendario_spy()
    grezze = {k: leggi(USCITA / f"serie_{k}.csv" if f.startswith("p217:") else RIC / f, col) for k, (f, col, _, _) in SERIE.items()}
    cal = cal[cal >= min(s.index[0] for s in grezze.values())]
    R = np.zeros((len(cal), len(SERIE)))
    primo, controllo = [], []
    for j, (k, s) in enumerate(grezze.items()):
        p = int(cal.searchsorted(s.index[0]))
        atteso = cal[p:]
        mancanti, fuori = atteso.difference(s.index), s.index.difference(cal)
        R[:, j] = s.reindex(cal).fillna(0.0).to_numpy()
        primo.append(p)
        controllo.append({"strategia": k, "primo_giorno": str(s.index[0].date()), "ultimo_giorno": str(s.index[-1].date()), "giorni_attesi": len(atteso),
                          "mancanti": len(mancanti), "quota_mancanti": len(mancanti) / len(atteso), "date_fuori_calendario": len(fuori),
                          "rendimento_max_assoluto": float(s.abs().max())})
    s0 = spy.reindex(cal)
    if s0.isna().any():
        raise SystemExit("SPY con buchi: mi fermo")
    return {"cal": cal, "R": R, "primo": np.array(primo), "nomi": list(SERIE), "L": np.array([v[2] for v in SERIE.values()]),
            "cassa": np.array([v[3] for v in SERIE.values()]), "spy": s0.to_numpy(), "c": contanti_giornalieri(cal).to_numpy(float),
            "controllo": pd.DataFrame(controllo)}

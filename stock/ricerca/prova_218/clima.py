"""Prova 218: il clima (REGOLE.md sezione 2), i suoi conti e le quote. Prima di ogni rendimento:  python3 -W ignore -m stock.ricerca.prova_218.clima"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_217 import dati
from stock.ricerca.prova_217 import motore as M

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
DATI = QUI.parent / "dati" / "p218"
MEDIA, STORIA, TETTO, STORIA_CLIMA = 200, 63, 1 / 3, 63
NOMI_CLIMA = ["C1 salita e calma", "C2 salita e agitata", "C3 discesa e calma", "C4 discesa e agitata"]
CORTI_CLIMA = ["C1", "C2", "C3", "C4"]
TABELLA = {"13": (1, 2, 3), "20": (0, 2), "35": (1,), "50": (1,), "56": (1,), "60": (0,), "61": (0,), "88": (2, 3), "96": (1,), "116": (0,), "153": (0,), "176": (1, 2, 3)}


def tabella(nomi: list) -> np.ndarray:
    """Matrice 4 climi x strategie."""
    return np.array([[c in TABELLA[n] for n in nomi] for c in range(4)])


def clima_in_chiusura(spy: pd.Series, vix: pd.Series) -> pd.DataFrame:
    """Clima calcolato con i dati fino alla chiusura del giorno t (t = giorni di SPY). -1 se manca storia."""
    media = spy.rolling(MEDIA, min_periods=MEDIA).mean()
    vix = vix.dropna().sort_index()
    mediana = vix.expanding().median()
    v, md = vix.reindex(spy.index, method="ffill"), mediana.reindex(spy.index, method="ffill")
    ok = media.notna() & v.notna()
    salita, calma = spy > media, v <= md
    k = np.where(salita, np.where(calma, 0, 1), np.where(calma, 2, 3))
    return pd.DataFrame({"spy": spy, "media200": media, "vix": v, "mediana_vix": md, "salita": salita, "calma": calma, "clima": np.where(ok, k, -1)}, index=spy.index)


def sfasa(clima: np.ndarray, k: int) -> np.ndarray:
    """Il clima di k giorni di borsa prima (-1 dove non c'e')."""
    return np.r_[np.full(k, -1), clima[:-k]].astype(int)


def leggi_mercato() -> tuple[pd.Series, pd.Series]:
    s = vault.taglia(pd.read_csv(dati.RIC / "dati" / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    v = pd.read_csv(DATI / "VIXCLS.csv", index_col=0, parse_dates=True)
    v = vault.taglia(pd.to_numeric(v["VIXCLS"], errors="coerce")).dropna()
    vault.controlla_serie(s)
    vault.controlla_serie(v)
    if v.index[0] != pd.Timestamp("1990-01-02"):
        raise SystemExit("VIX che non parte dal 2 gennaio 1990: mi fermo")
    return s["Adj Close"].astype(float), v


def carica() -> dict:
    """Pannello della 217 (13 e 176 con la commissione), piu' la tassa FINRA su 13 e 176 (AMBIGUITA.md), piu' il clima."""
    p = dati.carica()
    for k, f in (("13", "serie_13.csv"), ("176", "serie_176.csv")):
        s = dati.leggi(DATI / f, dati.SERIE[k][1])
        p["R"][:, p["nomi"].index(k)] = s.reindex(p["cal"]).fillna(0.0).to_numpy()
    spy, vix = leggi_mercato()
    cc = clima_in_chiusura(spy, vix)
    k = cc["clima"].to_numpy()
    p["clima_noto"] = pd.Series(sfasa(k, 1), index=cc.index).reindex(p["cal"]).to_numpy()          # per decidere in D: dati di D-1
    p["clima_giorno"] = pd.Series(sfasa(k, 2), index=cc.index).reindex(p["cal"]).to_numpy()        # clima che ha governato il giorno t
    p["cc"] = cc
    return p


def disponibili(D: int, primo: np.ndarray, minimo: int = STORIA) -> np.ndarray:
    return (D - primo) >= minimo


def decisioni(p: dict, frequenza: str) -> list:
    """Dalla prima decisione mensile (non prima di dicembre 2015, almeno 8 disponibili) in poi, settimanale (W) o mensile (M)."""
    cal = p["cal"]
    mensili = [D for D in M.decisioni(cal) if cal[D] >= pd.Timestamp("2015-12-01") and disponibili(D, p["primo"]).sum() >= 8]
    if frequenza == "M":
        return mensili
    w = cal.to_period("W")
    return [mensili[0]] + [i for i in range(mensili[0] + 1, len(cal) - 2) if w[i] != w[i + 1] and w[i] != w[mensili[0]]]


def conti(p: dict) -> pd.DataFrame:
    cal = p["cal"]
    giorni = pd.Series(p["clima_noto"], index=cal)
    giorni = giorni[giorni.index >= "2015-12-01"].astype(int)
    out = []
    set_ = [("giorni (noti per decidere)", giorni)]
    dec = {f: decisioni(p, f) for f in ("W", "M")}
    for nome, f in (("decisioni settimanali", "W"), ("decisioni mensili", "M")):
        set_.append((nome, pd.Series([int(p["clima_noto"][D]) for D in dec[f]], index=cal[dec[f]])))
    t0 = dec["M"][0] + 2
    gov = np.full(len(cal), -1)
    for D in dec["W"]:
        gov[D + 2:] = int(p["clima_noto"][D])
    set_.append(("giorni giudicati per clima della decisione in vigore (A)", pd.Series(gov[t0:], index=cal[t0:])))
    for nome, s in set_:
        t = pd.crosstab(s.index.year, s.to_numpy()).reindex(columns=range(4), fill_value=0)
        t.loc["totale"] = t.sum()
        for anno, r in t.iterrows():
            out.append({"cosa": nome, "anno": anno, **{CORTI_CLIMA[i]: int(r[i]) for i in range(4)}})
    return pd.DataFrame(out)


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    p = carica()
    d = p["cc"].shift(1)
    d["dati_fino_a"] = pd.Series(p["cc"].index, index=p["cc"].index).shift(1)
    d = d[d.index >= "2015-12-01"]
    pd.DataFrame({"dati_fino_a": d.dati_fino_a.dt.date, "spy_corretto": d.spy, "media200": d.media200, "vix": d.vix, "mediana_vix": d.mediana_vix,
                  "tendenza": np.where(d.salita.astype(bool), "salita", "discesa"), "agitazione": np.where(d.calma.astype(bool), "calma", "agitata"),
                  "clima": [CORTI_CLIMA[int(k)] for k in d.clima]}, index=d.index).to_csv(RIS / "clima.csv", index_label="giorno")
    t = conti(p)
    t.to_csv(RIS / "clima_conti.csv", index=False)
    print(t[t.anno.astype(str) == "totale"].drop(columns="anno").to_string(index=False))
    print("prima decisione", p["cal"][decisioni(p, "M")[0]].date(), "| giorni dal 2015-12:", len(d))

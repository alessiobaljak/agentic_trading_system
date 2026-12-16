"""Prova 73: SPY sempre tenuto piu' una gamba di tendenza su venti fondi (media di 4 orizzonti), lunghi pagati vendendo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_073.prova --controllo   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_073.prova               # le 6 varianti, registrate in risultati/varianti.csv (solo aggiunta), le 5 condizioni, per_fondo.csv
    python3 -m stock.ricerca.prova_073.prova --prova       # come sopra ma senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import warnings
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI as DATI_COMUNI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_073 import scarica

warnings.filterwarnings("ignore", category=DeprecationWarning)
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "36342fc"
FONDI = scarica.FONDI
QUATTRO = ["TLT", "GLD", "DBC", "UUP"]
TETTO_FONDO, RISCHIO, VOL_GIORNI = 0.15, 0.015, 63
TETTO_SOMMA, TETTO_LUNGHI, TETTO_CORTI = 1.0, 0.60, 0.50
SOGLIA_CAMBIO = 0.05
COSTO_LATO, SCARTO_BUONI, SCARTO_ALTRI = 0.0005, 0.0002, 0.0005
BUONI = {"SHY", "IEF", "TLT", "LQD", "HYG", "EFA", "EEM", "VNQ", "GLD", "UUP"}
SCARTO_SPY = 0.0002
SEC = 20.60 / 1e6
PRESTITO_TITOLI, SPREAD_PRESTITO_LUNGO = 0.005, 0.010
INIZIO_GIUDIZIO = "2016-01-04"
ULTIMO_GIORNO = "2024-12-30"                 # ultimo giorno con tutti i fondi (le regole fissano period2 = 31/12/2024 00:00 UTC)
N_PROVE = 27
N_ALTRI = {"N=6 (solo questa prova)": 6, "N=107 (tutta la griglia 28 + questa)": 107}
SCALA = "mensile: segnale alla chiusura dell'ultimo giorno di borsa del mese, ordine all'apertura del giorno dopo; conto su giorni di borsa, 252 l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "giorni_con_gamba",
           "sharpe_oltre_contanti", "sharpe_lordo", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto27", "prob_senza_sconto", "prob_battere_spy",
           "sharpe_spy_oltre_contanti", "annuo_composto_spy", "anni_non_positivi", "gamba_annua_netta", "rotazione_annua", "costo_gamba_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_base", "fondi": FONDI, "L": [63, 126, 189, 252], "corti": True, "finanz": "spy", "assoluto": False, "regola": "venti fondi, media di 4 orizzonti, lunghi pagati con SPY, corti con margine"},
    2: {"nome": "V2_solo_lunghe", "fondi": FONDI, "L": [63, 126, 189, 252], "corti": False, "finanz": "spy", "assoluto": False, "regola": "come V1, s<0 vale 0"},
    3: {"nome": "V3_finanz_della_61", "fondi": FONDI, "L": [63, 126, 189, 252], "corti": True, "finanz": "prestito", "assoluto": False, "regola": "come V1, SPY sempre 100%, lunghi con prestito DFF+1%"},
    4: {"nome": "V4_quattro_fondi", "fondi": QUATTRO, "L": [63, 126, 189, 252], "corti": True, "finanz": "spy", "assoluto": False, "regola": "solo TLT, GLD, DBC, UUP, resto come V1"},
    5: {"nome": "V5_solo_126", "fondi": FONDI, "L": [126], "corti": True, "finanz": "spy", "assoluto": False, "regola": "come V1 con il solo orizzonte 126"},
    6: {"nome": "V6_controllo_sempre_lunghi", "fondi": FONDI, "L": [63, 126, 189, 252], "corti": True, "finanz": "spy", "assoluto": True, "regola": "venti fondi sempre lunghi con le quote |q| della V1, pagati con SPY, stessi tetti"},
}
ALTRI_COSTI = {"scarto_altri_0.10%": {"scarto_altri": 0.0010}, "prestito_titoli_0.3%": {"prestito": 0.003}, "prestito_titoli_1.0%": {"prestito": 0.010}}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI_COMUNI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy)
    spy = spy.loc["2007-01-03":ULTIMO_GIORNO].rename(columns={"Adj Close": "AdjClose"}).copy()
    spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
    f = {s: scarica.fondo(s) for s in FONDI}
    return {"SPY": spy, "fondi": f, "DFF": scarica.fred("DFF"), "DTB3": scarica.fred("DTB3")}


def fine_mese(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Ultimo giorno di borsa (riga del calendario) di ogni mese."""
    s = pd.Series(idx, index=idx)
    return pd.DatetimeIndex(s.groupby([idx.year, idx.month]).max().values)


def controllo_dati(d: dict) -> str:
    spy = d["SPY"]; idx = spy.index
    R = ["# Prova 73: controllo dei dati (16 dicembre 2026, fatto prima di ogni rendimento della strategia)", ""]
    R.append(f"SPY: {len(spy)} giorni dal {idx[0].date()} al {idx[-1].date()} (`dati/SPY.csv`, AdjOpen = Open x AdjClose / Close). Calendario della prova: giorni dello SPY fino al {ULTIMO_GIORNO} "
             "(l'ultimo giorno con tutti i fondi: Yahoo con period2 = 31/12/2024 00:00 UTC non da' il 31/12/2024; il 31/12/2024 dello SPY non entra).")
    R.append("Salti: giorno = AdjClose/AdjClose(prima) - 1; notte = AdjOpen/AdjClose(prima) - 1 (soglia di segnalazione +-15%, regole).")
    tot = 0
    for s in FONDI:
        x = d["fondi"][s]
        dentro = idx[idx >= x.index[0]]
        mancano, extra = dentro.difference(x.index), x.index.difference(idx)
        gc = x["AdjClose"].pct_change(fill_method=None).dropna()
        notte = (x["AdjOpen"] / x["AdjClose"].shift(1) - 1).dropna()
        gap_r, gap_a = x["Open"].shift(-1) / x["Close"] - 1, x["AdjOpen"].shift(-1) / x["AdjClose"] - 1
        stacchi = (gap_r - gap_a).dropna(); stacchi = stacchi[stacchi.abs() > 0.0005]
        grandi = pd.concat([gc[gc.abs() > 0.15], notte[notte.abs() > 0.15]])
        tot += len(grandi)
        R.append(f"* **{s}** ({scarica.CLASSE_DI[s]}): {len(x)} righe {x.index[0].date()} - {x.index[-1].date()}; giorni dello SPY (nel calendario) senza {s} dal suo inizio: {len(mancano)}; "
                 f"giorni di {s} fuori dal calendario: {len(extra)}; vuoti in Open/Close/AdjClose: {int(x[['Open','Close','AdjClose']].isna().sum().sum())}; non positivi: {int((x[['Open','Close','AdjClose']] <= 0).sum().sum())}; "
                 f"stacchi di dividendo: {len(stacchi)}; giorno min/max {gc.min()*100:.2f}%/{gc.max()*100:.2f}%; notte min/max {notte.min()*100:.2f}%/{notte.max()*100:.2f}%; "
                 f"salti oltre 15%: {len(grandi)}" + ("" if not len(grandi) else " -> " + "; ".join(f"{i.date()} {v*100:.1f}%" for i, v in grandi.items())))
    R.append(f"Salti oltre +-15% in tutto: {tot}.")
    for n in ("DFF", "DTB3"):
        x = d[n]
        R.append(f"* **{n}** (FRED, prova_073/dati): {len(x)} righe dal {x.index[0].date()} al {x.index[-1].date()}, vuote {int(x.isna().sum())}.")
    try:
        mio = d["DTB3"].dropna(); altro = pd.read_csv(DATI_COMUNI / "fred_DTB3.csv", index_col=0, parse_dates=True).iloc[:, 0].dropna() if (DATI_COMUNI / "fred_DTB3.csv").exists() else pd.read_csv(DATI_COMUNI / "p61_fred_DTB3.csv", index_col=0, parse_dates=True).iloc[:, 0].dropna()
        comuni = mio.index.intersection(altro.index)
        R.append(f"DTB3 scaricato ora contro quello usato da `contanti.py`: {len(comuni)} date in comune, differenza massima {float((mio.reindex(comuni)-altro.reindex(comuni)).abs().max()):.6f}.")
    except Exception as ex:   # pragma: no cover
        R.append(f"Confronto DTB3 non riuscito: {ex!r}")
    R += ["", "Non e' stato calcolato nessun rendimento della strategia. Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`)."]
    return "\n".join(R) + "\n"


# ------------------------------------------------------------------ segnale e posizioni (solo righe fino a t compreso)
def limita(p: pd.Series) -> pd.Series:
    """In quest'ordine: (a) somma dei valori assoluti <= 1,0 (tutte in proporzione); (b) lunghi <= 0,60; (c) corti <= 0,50 (in proporzione dentro il lato)."""
    p = p.copy()
    s = float(p.abs().sum())
    if s > TETTO_SOMMA:
        p = p * (TETTO_SOMMA / s)
    lun = float(p.clip(lower=0).sum())
    if lun > TETTO_LUNGHI:
        p = p.where(p <= 0, p * (TETTO_LUNGHI / lun))
    cor = float((-p).clip(lower=0).sum())
    if cor > TETTO_CORTI:
        p = p.where(p >= 0, p * (TETTO_CORTI / cor))
    return p


def quote_grezze(adj: pd.DataFrame, cash_cum: pd.Series, v: dict) -> pd.DataFrame:
    """q_i = s_i * min(0,15; 0,015/sigma_i) a ogni giorno, con SOLE righe fino a quel giorno. NaN se il fondo non ha 252 giorni di storia o 63 rendimenti."""
    ret = adj.pct_change(fill_method=None)
    sigma = ret.rolling(VOL_GIORNI).std() * np.sqrt(252)
    idoneo = adj.shift(252).notna() & sigma.notna()
    segni = []
    for L in v["L"]:
        R = adj / adj.shift(L) - 1
        eccesso = R.sub(cash_cum / cash_cum.shift(L) - 1, axis=0)           # rendimento totale su L giorni meno i contanti sugli stessi giorni
        segni.append(pd.DataFrame(np.where(eccesso > 0, 1.0, -1.0), index=adj.index, columns=adj.columns).where(R.notna()))
    s = sum(segni) / len(segni)
    if not v["corti"]:
        s = s.clip(lower=0.0)
    q = s * (RISCHIO / sigma).clip(upper=TETTO_FONDO)
    if v["assoluto"]:
        q = q.abs()                                                         # controllo: nessun segnale, segno +1, stesse quote assolute
    return q.where(idoneo)


def bersagli(q: pd.DataFrame, date_t: pd.DatetimeIndex) -> pd.DataFrame:
    p = q.loc[date_t].fillna(0.0)                                           # un fondo senza 252 giorni vale 0
    return p.apply(limita, axis=1)


def ordini(bers: pd.DataFrame) -> pd.DataFrame:
    """Posizione dopo l'ordine di ogni fine mese t (effettiva all'apertura del giorno dopo): un fondo cambia solo se il segno cambia o |dq| >= 0,05. Tetti riapplicati."""
    cur = pd.Series(0.0, index=bers.columns)
    out = {}
    for t, tg in bers.iterrows():
        nuovo = cur.copy()
        for c in bers.columns:
            if np.sign(tg[c]) != np.sign(cur[c]) or abs(tg[c] - cur[c]) >= SOGLIA_CAMBIO - 1e-12:
                nuovo[c] = tg[c]
        nuovo = limita(nuovo)
        out[t] = nuovo
        cur = nuovo
    return pd.DataFrame(out).T


def scarti(cl, scarto_altri=SCARTO_ALTRI) -> pd.Series:
    return pd.Series({c: (SCARTO_BUONI if c in BUONI else scarto_altri) for c in cl})


def simula(fondi: dict, spy: pd.DataFrame, ordine: pd.DataFrame, idx: pd.DatetimeIndex, dff: pd.Series, finanz: str = "spy",
           scarto_altri: float = SCARTO_ALTRI, prestito: float = PRESTITO_TITOLI):
    """Conto giornaliero della sola gamba (differenza rispetto allo SPY 100% tenuto). p_old = posizione dalla chiusura del giorno prima; p_new = dopo l'ordine all'apertura.
    Giorno u: p_old*(AdjOpen_u/AdjClose_{u-1}-1) + p_new*(AdjClose_u/AdjOpen_u-1) per ogni fondo; con finanz='spy' lo SPY vale 1 - lunghi e la sua quota venduta
    (lunghi_old*notte + lunghi_new*giorno dello SPY) si toglie dalla gamba. Costi: 0,05% + scarto per lato su |dp| di ogni fondo e dello SPY (se scambiato), SEC su ogni vendita,
    prestito titoli sul valore corto (nessun interesse sul ricavato), con finanz='prestito' DFF+1% sui lunghi (SPY sempre 100%)."""
    cl = list(ordine.columns)
    pos = pd.DataFrame(0.0, index=idx, columns=cl)
    for t, riga in ordine.iterrows():
        i = idx.get_loc(t)
        if i + 1 < len(idx):
            pos.iloc[i + 1:] = riga.values
    p_new, p_old = pos, pos.shift(1).fillna(0.0)
    notte = pd.DataFrame({c: fondi[c]["AdjOpen"].reindex(idx) / fondi[c]["AdjClose"].reindex(idx).shift(1) - 1 for c in cl}).fillna(0.0)
    giorno = pd.DataFrame({c: fondi[c]["AdjClose"].reindex(idx) / fondi[c]["AdjOpen"].reindex(idx) - 1 for c in cl}).fillna(0.0)
    n_spy = spy["AdjOpen"] / spy["AdjClose"].shift(1) - 1
    g_spy = spy["AdjClose"] / spy["AdjOpen"] - 1
    n_spy, g_spy = n_spy.fillna(0.0), g_spy.fillna(0.0)
    contr = p_old * notte + p_new * giorno
    if finanz == "spy":
        contr = contr.sub(p_old.clip(lower=0).mul(n_spy, axis=0) + p_new.clip(lower=0).mul(g_spy, axis=0))   # ogni fondo lungo meno la quota di SPY venduta per pagarlo
    lun_old, lun_new = p_old.clip(lower=0).sum(axis=1), p_new.clip(lower=0).sum(axis=1)
    delta = p_new - p_old
    sc = scarti(cl, scarto_altri)
    c_scambi = (delta.abs() * (COSTO_LATO + sc)).sum(axis=1)
    vendite = (-delta).clip(lower=0).sum(axis=1)
    d_spy = pd.Series(0.0, index=idx)
    if finanz == "spy":
        d_spy = -(lun_new - lun_old)                                       # variazione della quota SPY
        c_scambi = c_scambi + d_spy.abs() * (COSTO_LATO + SCARTO_SPY)
        vendite = vendite + (-d_spy).clip(lower=0)
    c_sec = SEC * vendite
    giorni_cal = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
    dff_prec = pd.Series(dff.reindex(pd.date_range(dff.index[0], idx[-1])).ffill().reindex(idx - pd.Timedelta(days=1)).values / 100, index=idx).bfill()
    corto_old = (-p_old).clip(lower=0).sum(axis=1)
    c_corto = corto_old * prestito * giorni_cal / 365
    c_lungo = lun_old * (dff_prec + SPREAD_PRESTITO_LUNGO) * giorni_cal / 365 if finanz == "prestito" else pd.Series(0.0, index=idx)
    df = pd.DataFrame({"lordo": contr.sum(axis=1), "c_scambi": c_scambi, "c_sec": c_sec, "c_corto": c_corto, "c_lungo": c_lungo,
                       "rotazione": delta.abs().sum(axis=1), "rotazione_spy": d_spy.abs(), "somma_assoluta": p_new.abs().sum(axis=1),
                       "lunghi": lun_new, "corti": (-p_new).clip(lower=0).sum(axis=1)})
    df["costo"] = df[["c_scambi", "c_sec", "c_corto", "c_lungo"]].sum(axis=1)
    df["netto"] = df["lordo"] - df["costo"]
    return df, contr, p_new


def corri(d: dict, v: dict, escludi=(), **kw):
    spy = d["SPY"]; idx = spy.index
    fondi = [f for f in v["fondi"] if f not in escludi]
    adj = pd.DataFrame({c: d["fondi"][c]["AdjClose"].reindex(idx) for c in fondi})
    cc = (1 + contanti_giornalieri(idx)).cumprod()
    q = quote_grezze(adj, cc, v)
    od = ordini(bersagli(q, fine_mese(idx)))
    df, contr, pos = simula(d["fondi"], spy, od, idx, d["DFF"], finanz=v["finanz"], **kw)
    return df, contr, pos, od


# ------------------------------------------------------------------ esame
def per_anno_composto(x: pd.Series) -> dict:
    return {int(a): float((1 + z).prod() - 1) for a, z in x.groupby(x.index.year)}


def composto_annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def analizza(v: int, df: pd.DataFrame, contr: pd.DataFrame, pos: pd.DataFrame, spy_ret: pd.Series, cont: pd.Series, tutti_sharpe: list) -> dict:
    g = df.loc[INIZIO_GIUDIZIO:]
    s = spy_ret.reindex(g.index)
    x = s + g["netto"]
    ex = E.esame(x, s, contanti=cont)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    lista = C.v_simmetrica(tutti_sharpe)
    usate_tutte = len(lista) < 2
    sr_prove = [t["sharpe"] for t in tutti_sharpe] if usate_tutte else lista
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte_sharpe = bool(cs["sharpe_piu_alto"])
    neg = ex["esame"]["anni_non_positivi"]
    anni_spy, _ = E.per_anno(s - cont.reindex(s.index).fillna(0.0))
    neg_spy = [a for a, z in sorted(anni_spy.items()) if not z > 0]
    anni_ins, _ = ex["per_anno"], None
    compagne_ok = all(anni_ins[a] > anni_spy[a] for a in neg)               # lettura piu' larga (accanto, non decide): anno negativo ammesso se si perde meno dello SPY
    anni = len(x) / 252
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte_prob: motivi.append(f"non batte lo SPY con probabilita' 0,80 ({cs['probabilita_di_battere_lo_spy']:.2f}; Sharpe {'piu alto' if batte_sharpe else 'piu basso'})")
    pa_ins, pa_spy = per_anno_composto(x), per_anno_composto(s)
    gl, gn = g["lordo"], g["netto"]
    crollo = s < -0.02
    mesi = {}
    for nome, (a, b) in {"marzo_2020": ("2020-03-01", "2020-03-31"), "2018": ("2018-01-01", "2018-12-31"), "2022": ("2022-01-01", "2022-12-31"),
                         "2020": ("2020-01-01", "2020-12-31"), "2021": ("2021-01-01", "2021-12-31")}.items():
        xs, ss = x.loc[a:b], s.loc[a:b]
        mesi[nome] = {"insieme": float((1 + xs).prod() - 1), "spy": float((1 + ss).prod() - 1), "gamba_netta": float((1 + gn.loc[a:b]).prod() - 1)}
    pre = df.loc[:"2015-12-31"]
    att = pos.abs().sum(axis=1) > 0
    pre = pre.loc[att[att].index[0]:"2015-12-31"] if att.any() else pre.iloc[0:0]
    x_pre = spy_ret.reindex(pre.index) + pre["netto"]
    s_pre = spy_ret.reindex(pre.index)
    ctr_g = contr.loc[INIZIO_GIUDIZIO:]
    return {"variante": v, "nome": VARIANTI[v]["nome"], "regola": VARIANTI[v]["regola"], "giorni": len(x), "giorni_con_gamba": int((g["somma_assoluta"] > 0).sum()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(s + gl - 0) , "annuo_somma": m["annuo_somma"],
            "annuo_composto": composto_annuo(x), "annuo_composto_spy": composto_annuo(s), "annuo_composto_oltre_contanti": m["annuo_composto"],
            "discesa_max": E.misure(x)["discesa_max"], "discesa_spy": E.misure(s)["discesa_max"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"],
            "prob_sconto27": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "v_con_tutte": usate_tutte,
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "batte_con_probabilita": bool(batte_prob), "sharpe_piu_alto_dello_spy": batte_sharpe,
            "sharpe_spy": cs["misure"]["sharpe"], "anni_non_positivi": neg, "anni_non_positivi_spy": neg_spy, "compagne_ok": bool(compagne_ok),
            "per_anno_insieme_composto": pa_ins, "per_anno_spy_composto": pa_spy, "per_anno_eccesso_insieme": anni_ins, "per_anno_eccesso_spy": anni_spy,
            "anni_in_cui_batte_lo_spy": [a for a in pa_ins if pa_ins[a] > pa_spy[a]], "anni_speciali": mesi,
            "gamba": {"lordo_annuo": float(gl.mean() * 252), "netto_annuo": float(gn.mean() * 252), "sharpe_lordo": E.sharpe(gl), "sharpe_netto": E.sharpe(gn),
                      "per_anno_netto": {int(a): float(z.mean() * 252) for a, z in gn.groupby(gn.index.year)},
                      "per_anno_lordo": {int(a): float(z.mean() * 252) for a, z in gl.groupby(gl.index.year)},
                      "giorni_spy_sotto_2pct": int(crollo.sum()), "rend_medio_giorni_spy_sotto_2pct_bp": float(gn[crollo].mean() * 1e4) if crollo.any() else float("nan"),
                      "correlazione_con_spy": float(np.corrcoef(gn, s)[0, 1]),
                      "rotazione_annua": float(g["rotazione"].sum() / anni), "rotazione_spy_annua": float(g["rotazione_spy"].sum() / anni),
                      "costo_annuo": float(g["costo"].sum() / anni), "costo_per_anno": {int(a): float(z.sum()) for a, z in g["costo"].groupby(g.index.year)},
                      "costo_scambi_annuo": float(g["c_scambi"].sum() / anni), "costo_sec_annuo": float(g["c_sec"].sum() / anni),
                      "costo_prestito_titoli_annuo": float(g["c_corto"].sum() / anni), "costo_prestito_lungo_annuo": float(g["c_lungo"].sum() / anni),
                      "lunghi_medi": float(g["lunghi"].mean()), "corti_medi": float(g["corti"].mean()), "somma_assoluta_media": float(g["somma_assoluta"].mean())},
            "sharpe_2016_2019": E.sharpe(x[x.index.year <= 2019] - cont.reindex(x[x.index.year <= 2019].index)),
            "sharpe_2020_2024": E.sharpe(x[x.index.year >= 2020] - cont.reindex(x[x.index.year >= 2020].index)),
            "vantaggio_composto_2016_2019": composto_annuo(x[x.index.year <= 2019]) - composto_annuo(s[s.index.year <= 2019]),
            "vantaggio_composto_2020_2024": composto_annuo(x[x.index.year >= 2020]) - composto_annuo(s[s.index.year >= 2020]),
            "vantaggio_somma_2016_2019": float((x - s)[x.index.year <= 2019].mean() * 252), "vantaggio_somma_2020_2024": float((x - s)[x.index.year >= 2020].mean() * 252),
            "colonna_2008_2015_senza_giudizio": ({"inizio": str(pre.index[0].date()), "fine": str(pre.index[-1].date()), "insieme_annuo_composto": composto_annuo(x_pre),
                                                  "spy_annuo_composto": composto_annuo(s_pre), "sharpe_insieme_oltre_contanti": E.sharpe(x_pre - cont.reindex(pre.index)),
                                                  "sharpe_spy_oltre_contanti": E.sharpe(s_pre - cont.reindex(pre.index)), "gamba_netta_annua": float(pre["netto"].mean() * 252)} if len(pre) else {}),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi,
            "_x": x, "_s": s, "_g": g, "_contr": ctr_g}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 73, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "giorni_con_gamba", "sharpe_lordo", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto27", "prob_senza_sconto",
                                              "prob_battere_spy", "annuo_composto_spy")}}
    riga["sharpe_oltre_contanti"] = _f(r["sharpe"]); riga["sharpe_spy_oltre_contanti"] = _f(r["sharpe_spy"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["gamba_annua_netta"] = _f(r["gamba"]["netto_annuo"]); riga["rotazione_annua"] = _f(r["gamba"]["rotazione_annua"]); riga["costo_gamba_annuo"] = _f(r["gamba"]["costo_annuo"])
    riga["esito"] = "passa esame" if r["passa"] else "non promettente"
    riga["note"] = "; ".join(r["motivi"])
    return riga


def pubblico(r: dict) -> dict:
    return {k: val for k, val in r.items() if not k.startswith("_")}


def condizioni(d, spy_ret, cont, R: dict, sim: dict) -> dict:
    """Le cinque condizioni dell'«effetto generale», sulla variante 1, come scritte nelle regole."""
    r1, r4, r6 = R[1], R[4], R[6]
    sh_spy = r1["sharpe_spy"]
    # (a) venti rifacimenti senza un fondo
    loo = {}
    for f in FONDI:
        df, _, _, _ = corri(d, VARIANTI[1], escludi=(f,))
        g = df.loc[INIZIO_GIUDIZIO:]
        x = spy_ret.reindex(g.index) + g["netto"]
        loo[f] = E.sharpe(x - cont.reindex(x.index))
    n_sopra = sum(1 for z in loo.values() if z > sh_spy)
    a = {"vera": n_sopra >= 18, "sopra_lo_spy": n_sopra, "di": len(FONDI), "sharpe_spy": sh_spy, "senza_fondo": loo}
    # (b) quota di classe sul guadagno lordo della gamba (lordo rispetto allo SPY: fondo meno la quota di SPY venduta per pagarlo)
    ctr = r1["_contr"]
    per_fondo = ctr.sum()
    tot = float(per_fondo.sum())
    per_classe = {c: float(per_fondo[fs].sum()) for c, fs in scarica.CLASSI.items()}
    quote = {c: (z / tot if tot > 0 else float("nan")) for c, z in per_classe.items()}
    b = {"vera": bool(tot > 0 and all(q <= 0.5 for q in quote.values())), "guadagno_lordo_totale_somma_giornaliera": tot, "per_classe": per_classe, "quote": quote}
    # (c) V1 non inferiore a V4 di piu' di 0,10
    c = {"vera": bool(r1["sharpe"] >= r4["sharpe"] - 0.10), "sharpe_V1": r1["sharpe"], "sharpe_V4": r4["sharpe"], "differenza": r1["sharpe"] - r4["sharpe"]}
    # (d) V1 batte il controllo V6 con probabilita' >= 0,80 (stessa formula del confronto con lo SPY, soglia = Sharpe del controllo)
    p = E.prob_non_fortuna(r1["sharpe"], r1["giorni_efficaci"], E.misure(r1["_x"] - cont.reindex(r1["_x"].index))["asimmetria"],
                           E.misure(r1["_x"] - cont.reindex(r1["_x"].index))["curtosi"], soglia_annua=r6["sharpe"])
    dd = {"vera": bool(p >= 0.80), "prob": p, "sharpe_V1": r1["sharpe"], "sharpe_V6": r6["sharpe"]}
    # (e) stesso segno del vantaggio sullo SPY nei due sottoperiodi (composto annuo; accanto la differenza delle medie)
    v1, v2 = r1["vantaggio_composto_2016_2019"], r1["vantaggio_composto_2020_2024"]
    e = {"vera": bool(np.sign(v1) == np.sign(v2) and v1 != 0), "vantaggio_2016_2019": v1, "vantaggio_2020_2024": v2,
         "accanto_differenza_medie": [r1["vantaggio_somma_2016_2019"], r1["vantaggio_somma_2020_2024"]]}
    return {"a": a, "b": b, "c": c, "d": dd, "e": e}, per_fondo


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    idx = d["SPY"].index
    spy_ret = d["SPY"]["AdjClose"].pct_change()
    cont = contanti_giornalieri(idx)
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            df, contr, pos, od = corri(d, VARIANTI[v])
            vault.controlla_serie(df)
            sim[v] = (df, contr, pos, od)
        except Exception as ex:
            falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = []
    for v in sim:
        g = sim[v][0].loc[INIZIO_GIUDIZIO:]
        x = spy_ret.reindex(g.index) + g["netto"]
        tutti.append({"sharpe": E.sharpe(x - cont.reindex(x.index)), "giorni": len(x)})
    R, out = {}, []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare: registra(riga_da(v, None, falliti[v]))
            continue
        try:
            r = analizza(v, sim[v][0], sim[v][1], sim[v][2], spy_ret, cont, tutti)
        except Exception as ex:
            e = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
            out.append({"variante": v, "errore": e})
            if registrare: registra(riga_da(v, None, e))
            continue
        R[v] = r
        out.append(r)
        if registrare: registra(riga_da(v, r))
    # costi accanto (senza giudicare), sulla variante 1
    accanto = {}
    for nome, kw in ALTRI_COSTI.items():
        df, _, _, _ = corri(d, VARIANTI[1], **kw)
        g = df.loc[INIZIO_GIUDIZIO:]
        x = spy_ret.reindex(g.index) + g["netto"]
        ex = E.esame(x, spy_ret.reindex(g.index), contanti=cont)
        accanto[nome] = {"sharpe": ex["misure"]["sharpe"], "annuo_composto": composto_annuo(x), "t_robusto": ex["in_vigore"]["t_robusto"],
                         "prob_battere_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"]}
    cond, per_fondo = condizioni(d, spy_ret, cont, R, sim) if all(k in R for k in (1, 4, 6)) else ({}, None)
    # riferimento 61-V2 sugli stessi giorni (solo come numero di riferimento)
    rif = {}
    try:
        f61 = pd.read_csv(Path(__file__).resolve().parent.parent / "prova_061" / "rendimenti_giornalieri.csv" if False else Path(__file__).resolve().parent.parent / "prova_061" / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
        f61 = vault.taglia(f61)
        col = [c for c in f61.columns if c.startswith("V2_") and c.endswith("_insieme")][0]
        z = f61[col].reindex(R[1]["_x"].index).dropna()
        ex61 = E.esame(z, R[1]["_s"].reindex(z.index), contanti=cont)
        rif = {"giorni": len(z), "sharpe_oltre_contanti": ex61["misure"]["sharpe"], "annuo_composto": composto_annuo(z), "t_robusto": ex61["in_vigore"]["t_robusto"],
               "sharpe_V1_73_stessi_giorni": E.sharpe(R[1]["_x"].reindex(z.index) - cont.reindex(z.index)),
               "correlazione_giornaliera_gamba_con_73V1": float(np.corrcoef((z - R[1]["_s"].reindex(z.index)), R[1]["_g"]["netto"].reindex(z.index))[0, 1])}
    except Exception as ex:
        rif = {"errore": repr(ex)}
    # per_fondo.csv
    if per_fondo is not None:
        g1 = sim[1][0].loc[INIZIO_GIUDIZIO:]
        riga_fondi = []
        for f in FONDI:
            riga_fondi.append({"fondo": f, "classe": scarica.CLASSE_DI[f], "contributo_lordo_annuo_vs_spy": float(per_fondo[f] / (len(g1) / 252)),
                               "quota_sul_totale": float(per_fondo[f] / per_fondo.sum()) if per_fondo.sum() > 0 else float("nan"),
                               "sharpe_V1_senza_il_fondo": cond["a"]["senza_fondo"][f], "differenza_dallo_sharpe_V1": cond["a"]["senza_fondo"][f] - R[1]["sharpe"],
                               "sopra_lo_spy": bool(cond["a"]["senza_fondo"][f] > cond["a"]["sharpe_spy"]),
                               "posizione_media_assoluta": float(sim[1][2][f].loc[INIZIO_GIUDIZIO:].abs().mean())})
        pd.DataFrame(riga_fondi).to_csv(RIS / "per_fondo.csv", index=False, float_format="%.6f")
    (RIS / "varianti.json").write_text(json.dumps({"varianti": [pubblico(r) if "errore" not in r else r for r in out], "condizioni": cond, "costi_accanto": accanto,
                                                    "riferimento_61_V2": rif}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = list(R)
    tab = {"SPY": R[ok[0]]["_s"]}
    for v in ok:
        tab[VARIANTI[v]["nome"] + "_insieme"] = R[v]["_x"]; tab[VARIANTI[v]["nome"] + "_gamba_netta"] = R[v]["_g"]["netto"]; tab[VARIANTI[v]["nome"] + "_gamba_lorda"] = R[v]["_g"]["lordo"]
    pd.DataFrame(tab).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    pd.concat({VARIANTI[v]["nome"]: sim[v][3] for v in ok}, axis=1).to_csv(RIS / "ordini_di_fine_mese.csv")
    print("giudizio dal", R[ok[0]]["inizio"], "al", R[ok[0]]["fine"], "giorni", R[ok[0]]["giorni"], "falliti", list(falliti))
    for v in ok:
        r = R[v]; gm = r["gamba"]
        print(f"V{v}: Sharpe {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% (SPY {r['annuo_composto_spy']*100:.1f}%) t {r['t_robusto']:.2f} "
              f"p27 {r['prob_sconto27']:.2f} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} gamba {gm['netto_annuo']*100:.1f}% costo {gm['costo_annuo']*1e4:.0f}bp -> {'PASSA' if r['passa'] else 'no'}")
    for k, z in cond.items():
        print("cond", k, "VERA" if z["vera"] else "falsa")
    return out, cond


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:6000])
    else:
        principale(registrare="--prova" not in sys.argv)

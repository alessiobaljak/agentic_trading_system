"""Prova 65: fondi di fattore (SPLV, SPHB, USMV, MTUM, QUAL, VLUE) coperti con lo SPY: bassa contro alta volatilita' e rotazione dei fattori.
Regole: REGOLE.md; letture dichiarate: VERIFICA.md.

    python3 -m stock.ricerca.prova_065.prova --controllo   # solo controllo dei dati (nessun rendimento della strategia), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_065.prova               # esegue le 6 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_065.prova --prova       # come sopra ma senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_065 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "386da2f"
FONDI = scarica.FONDI
FONDI5 = ["USMV", "MTUM", "QUAL", "VLUE", "SPLV"]         # la gamba B
STRUMENTI = FONDI + ["SPY"]
BETA_GIORNI, BETA_MIN, BETA_MAX = 252, 0.3, 2.0
BANDA = 0.05
COSTO_FONDO, COSTO_SPY, TASSA_SEC, PRESTITO = 0.0005, 0.0001, 0.0000206, 0.005
INIZIO_GIUDIZIO = "2016-01-04"
N_PROVE = 10        # 6 + 4 famiglie vicine gia' contate (46, 47, 11, 28): VERIFICA.md 9
N_PROVE_ALTRI = {"6 (solo questa prova)": 6, "6+10 (le 10 famiglie della prova 28 al posto di una sola)": 16}
SCALA = "mensile: segnale alla chiusura dell'ultimo giorno di borsa del mese, ordine all'apertura del giorno dopo; conto su giorni di borsa, 252 l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "mesi_con_posizione",
           "sharpe_netto", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto_N", "prob_senza_sconto", "prob_battere_gamba_lunga",
           "prob_battere_spy", "sharpe_gamba_lunga", "annuo_composto_gamba_lunga", "composto_2018", "composto_2022", "anni_non_positivi", "rotazione_annua",
           "costo_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_alta_contro_bassa_pari_beta", "gamba": "A", "regola": "lungo SPLV 1, corto SPHB beta_SPLV/beta_SPHB"},
    2: {"nome": "V2_alta_contro_bassa_pari_dollari", "gamba": "A", "regola": "lungo SPLV 1, corto SPHB 1"},
    3: {"nome": "V3_tendenza_fattori_12m", "gamba": "B", "L": 12, "modo": "segno", "regola": "ogni fondo 20%, lungo se x>0 corto se x<0, L=12 mesi, copertura SPY"},
    4: {"nome": "V4_tendenza_fattori_6m", "gamba": "B", "L": 6, "modo": "segno", "regola": "come V3 con L=6"},
    5: {"nome": "V5_classifica_12m", "gamba": "B", "L": 12, "modo": "classifica", "regola": "2 migliori lunghi 50%, 2 peggiori corti 50%, copertura SPY"},
    6: {"nome": "V6_miscela_V1_V3", "gamba": "M", "regola": "50/50 dei rendimenti netti di V1 e V3"},
}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy)
    spy = spy.loc["2011-01-03":].rename(columns={"Adj Close": "AdjClose"}).copy()
    spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
    strum = {s: scarica.fondo(s) for s in FONDI}
    strum["SPY"] = spy
    return {"SPY": spy, "strum": strum, "DFF": scarica.fred("DFF"), "DTB3": scarica.fred("DTB3")}


def fine_mese(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Ultimo giorno di borsa (riga del calendario) di ogni mese."""
    s = pd.Series(idx, index=idx)
    return pd.DatetimeIndex(s.groupby([idx.year, idx.month]).max().values)


def controllo_dati(d: dict) -> str:
    spy = d["SPY"]
    R = ["# Prova 65: controllo dei dati (15 dicembre 2026, fatto prima di ogni rendimento della strategia)", ""]
    R.append(f"SPY: {len(spy)} giorni dal {spy.index[0].date()} al {spy.index[-1].date()} (`dati/SPY.csv`, AdjOpen = Open x AdjClose / Close).")
    for s in FONDI:
        x = d["strum"][s]
        dentro = spy.index[spy.index >= x.index[0]]
        mancano, extra = dentro.difference(x.index), x.index.difference(spy.index)
        gap_r, gap_a = x["Open"].shift(-1) / x["Close"] - 1, x["AdjOpen"].shift(-1) / x["AdjClose"] - 1
        stacchi = (gap_r - gap_a).dropna()
        stacchi = stacchi[stacchi.abs() > 0.0005]
        salti = gap_a.dropna()
        R.append(f"* **{s}**: {len(x)} giorni {x.index[0].date()} - {x.index[-1].date()}; giorni dello SPY senza {s} dal suo inizio: {len(mancano)}; giorni di {s} non nel calendario dello SPY: {len(extra)}; "
                 f"vuoti in Open/Close/AdjClose: {int(x[['Open','Close','AdjClose']].isna().sum().sum())}; non positivi: {int((x[['Open','Close','AdjClose']] <= 0).sum().sum())}.")
        R.append(f"  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): {len(stacchi)}; salto notturno corretto: minimo {salti.min()*100:.2f}%, massimo {salti.max()*100:.2f}%, "
                 f"giorni con |salto| sopra 8%: {int((salti.abs()>0.08).sum())}.")
        if len(mancano):
            R.append("  Giorni mancanti (primi 10): " + ", ".join(str(i.date()) for i in mancano[:10]))
        # primo giorno utile per il beta (252 rendimenti) e primi segnali a 6 e 12 mesi (solo date)
        r = x["AdjClose"].reindex(spy.index).pct_change(fill_method=None)
        prima = r.notna().rolling(BETA_GIORNI).sum().eq(BETA_GIORNI)
        R.append(f"  Primo giorno con 252 rendimenti per il beta: {prima[prima].index[0].date()}.")
    for n in ("DFF", "DTB3"):
        x = d[n]
        R.append(f"* **{n}** (FRED): {len(x)} righe dal {x.index[0].date()} al {x.index[-1].date()}, vuote {int(x.isna().sum())}. Usati: DTB3 (contanti) e DFF (solo se la copertura obbligasse a un prestito di contanti).")
    R += ["", "Non e' stato calcolato nessun rendimento della strategia. Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`)."]
    return "\n".join(R) + "\n"


# ------------------------------------------------------------------ segnali (solo righe fino a t compreso)
def beta_serie(ret_fondi: pd.DataFrame, ret_spy: pd.Series) -> pd.DataFrame:
    """Beta del fondo sullo SPY con i 252 rendimenti giornalieri che finiscono in t (t compreso), tagliato fra 0,3 e 2,0. NaN se manca un rendimento nella finestra."""
    var = ret_spy.rolling(BETA_GIORNI).var()
    b = pd.DataFrame({c: ret_fondi[c].rolling(BETA_GIORNI).cov(ret_spy) / var for c in ret_fondi.columns})
    return b.clip(lower=BETA_MIN, upper=BETA_MAX)


def eccesso(adj: pd.DataFrame, beta: pd.DataFrame, me: pd.DatetimeIndex, L: int) -> pd.DataFrame:
    """x_i(t) = R_i - beta_i(t) * R_SPY su L mesi fino alla fine mese t (fine mese t-L -> fine mese t). Righe indicizzate per fine mese."""
    out = {}
    for k in range(L, len(me)):
        t, t0 = me[k], me[k - L]
        R = adj.loc[t] / adj.loc[t0] - 1
        out[t] = R[FONDI5] - beta.loc[t, FONDI5] * R["SPY"]
    return pd.DataFrame(out).T


def bersagli(v: dict, adj: pd.DataFrame, beta: pd.DataFrame, me: pd.DatetimeIndex) -> pd.DataFrame:
    """Pesi obiettivo (frazione del capitale) di ogni strumento a ogni fine mese t, calcolati SOLO con righe fino a t. Righe senza segnale completo: assenti."""
    righe = {}
    if v["gamba"] == "A":
        for t in me:
            bl, bh = beta.loc[t, "SPLV"], beta.loc[t, "SPHB"]
            if not (np.isfinite(bl) and np.isfinite(bh)):
                continue
            w = pd.Series(0.0, index=STRUMENTI)
            w["SPLV"] = 1.0
            w["SPHB"] = -(bl / bh) if v["regola"].endswith("SPHB beta_SPLV/beta_SPHB") else -1.0
            righe[t] = w
    else:
        x = eccesso(adj, beta, me, v["L"])
        for t, xi in x.iterrows():
            b = beta.loc[t, FONDI5]
            if not (xi.notna().all() and b.notna().all()):
                continue
            w = pd.Series(0.0, index=STRUMENTI)
            if v["modo"] == "segno":
                w[FONDI5] = 0.2 * np.sign(xi)
            else:
                ordine = xi.sort_values(kind="stable")
                w[ordine.index[-2:]] = 0.5
                w[ordine.index[:2]] = -0.5
            w["SPY"] = -float((w[FONDI5] * b).sum())            # pari beta: nessuna esposizione di mercato
            righe[t] = w
    return pd.DataFrame(righe).T


def ordini(bers: pd.DataFrame) -> pd.DataFrame:
    """Posizione dopo l'ordine di ogni fine mese t (effettiva all'apertura del giorno dopo): si cambia uno strumento solo se |peso nuovo - peso tenuto| >= 0,05."""
    cur = pd.Series(0.0, index=bers.columns)
    out = {}
    for t, tg in bers.iterrows():
        nuovo = cur.copy()
        for c in bers.columns:
            if abs(tg[c] - cur[c]) >= BANDA - 1e-12:
                nuovo[c] = tg[c]
        out[t] = nuovo
        cur = nuovo
    return pd.DataFrame(out).T


def simula(strum: dict, ordine: pd.DataFrame, idx: pd.DatetimeIndex, dff: pd.Series, dtb3: pd.Series) -> tuple:
    """Conto giornaliero (frazione del capitale 1). p_old = posizione tenuta dalla chiusura del giorno prima; p_new = dopo l'ordine all'apertura del giorno.
    Rendimento lordo del giorno u: p_old * (AdjOpen_u/AdjClose_{u-1} - 1) + p_new * (AdjClose_u/AdjOpen_u - 1) (dividendi dei lunghi incassati e dei corti pagati).
    Costi: 0,05% per lato sui fondi e 0,01% sullo SPY su |p_new - p_old| all'apertura; tassa SEC 0,00206% sul venduto (riduzioni del peso: vendita del lungo o corto nuovo);
    prestito 0,5% l'anno sul valore dei corti (p_old), per giorni di calendario fra chiusura e chiusura; nessun interesse sul ricavato; contanti = 1 - somma dei lunghi (se positivi)
    a DTB3 del giorno prima; l'eventuale mancanza di contanti (somma dei lunghi sopra 1) costa DFF."""
    cl = list(ordine.columns)
    p_new = pd.DataFrame(0.0, index=idx, columns=cl)
    for t, riga in ordine.iterrows():                           # l'ordine di t vale dall'apertura del giorno dopo e resta fino al prossimo ordine
        i = idx.get_loc(t)
        if i + 1 < len(idx):
            p_new.iloc[i + 1:] = riga.values
    p_old = p_new.shift(1).fillna(0.0)
    notte = pd.DataFrame({c: strum[c]["AdjOpen"].reindex(idx) / strum[c]["AdjClose"].reindex(idx).shift(1) - 1 for c in cl}).fillna(0.0)
    giorno = pd.DataFrame({c: strum[c]["AdjClose"].reindex(idx) / strum[c]["AdjOpen"].reindex(idx) - 1 for c in cl}).fillna(0.0)
    contr = p_old * notte + p_new * giorno
    delta = p_new - p_old
    costo_lato = pd.Series({c: (COSTO_SPY if c == "SPY" else COSTO_FONDO) for c in cl})
    giorni_cal = pd.Series(idx, index=idx).diff().dt.days.fillna(1)

    def tasso(s):
        g = s.reindex(pd.date_range(s.index[0], idx[-1])).ffill()
        return pd.Series(g.reindex(idx - pd.Timedelta(days=1)).values / 100, index=idx).bfill()
    dtb3_prec, dff_prec = tasso(dtb3), tasso(dff)
    lungo = p_old.clip(lower=0).sum(axis=1)
    corto = (-p_old).clip(lower=0).sum(axis=1)
    c_scambi = (delta.abs() * costo_lato).sum(axis=1)
    c_sec = TASSA_SEC * (-delta).clip(lower=0).sum(axis=1)
    c_prestito = corto * PRESTITO * giorni_cal / 365
    contanti = (1.0 - lungo).clip(lower=0)
    mancanti = (lungo - 1.0).clip(lower=0)
    interessi = contanti * dtb3_prec * giorni_cal / 365
    c_mancanti = mancanti * dff_prec * giorni_cal / 365
    df = pd.DataFrame({"lordo": contr.sum(axis=1), "c_scambi": c_scambi, "c_sec": c_sec, "c_prestito": c_prestito, "c_mancanti": c_mancanti, "interessi": interessi,
                       "rotazione": delta.abs().sum(axis=1), "somma_assoluta": p_new.abs().sum(axis=1), "lungo": lungo, "mancanti": mancanti})
    df["costo"] = df[["c_scambi", "c_sec", "c_prestito", "c_mancanti"]].sum(axis=1)
    df["netto"] = df["lordo"] - df["costo"] + df["interessi"]
    return df, contr, p_new


# ------------------------------------------------------------------ esame
def anni_neg(x: pd.Series) -> list:
    return [int(a) for a, g in x.groupby(x.index.year) if not g.mean() > 0]


def composto(x: pd.Series, anno: int) -> float:
    z = x[x.index.year == anno]
    return float((1 + z).prod() - 1)


def valuta(v: int, df: pd.DataFrame, p_new: pd.DataFrame, bench: pd.Series, spy: pd.Series, tutti: list, p11: dict) -> dict:
    g = df.loc[INIZIO_GIUDIZIO:]
    x = g["netto"]
    b = bench.reindex(x.index)
    s = spy.reindex(x.index)
    ex = E.esame(x, b)
    m, iv, cb = ex["misure"], ex["in_vigore"], ex["confronto_spy"]          # confronto_spy = la gamba lunga (qui il confronto e' quella)
    cs = E.misure(s)
    prob_spy = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=cs["sharpe"])
    v_lista = C.v_simmetrica(tutti["gruppi"])
    usate_tutte = len(v_lista) < 2
    sr_prove = [t["sharpe"] for t in tutti["serie"]] if usate_tutte else v_lista
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_PROVE_ALTRI.items()}
    batte_prob = cb["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte_sharpe = bool(cb["sharpe_piu_alto"])
    neg = anni_neg(x)
    anni = len(x) / 252
    motivi = list(ex["esame"]["motivi"])
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not (batte_prob and batte_sharpe):
        motivi.append(f"non batte la gamba lunga tenuta con probabilita' 0,80 ({cb['probabilita_di_battere_lo_spy']:.2f}; Sharpe {'piu alto' if batte_sharpe else 'piu basso'})")
    mensile = pd.DataFrame({"x": x}).groupby(x.index.to_period("M")).size()
    pos_mese = p_new.loc[INIZIO_GIUDIZIO:].abs().sum(axis=1).groupby(x.index.to_period("M")).max() > 0
    corr11 = {}
    for k, ser in p11.items():
        j = pd.concat([x, ser], axis=1, join="inner").dropna()
        corr11[k] = float(np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1]) if len(j) > 50 else None
    return {"variante": v, "nome": VARIANTI[v]["nome"], "regola": VARIANTI[v]["regola"], "giorni": len(x), "mesi_con_posizione": int(pos_mese.sum()), "mesi_totali": int(len(mensile)),
            "quota_mesi_con_posizione": float(pos_mese.mean()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(g["lordo"]), "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "volatilita": m["volatilita"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"],
            "prob_sconto_N": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "v_con_tutte": usate_tutte,
            "prob_battere_gamba_lunga": cb["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_della_gamba_lunga": batte_sharpe,
            "sharpe_gamba_lunga": cb["misure"]["sharpe"], "annuo_composto_gamba_lunga": cb["misure"]["annuo_composto"], "discesa_gamba_lunga": cb["misure"]["discesa_max"],
            "prob_battere_spy": prob_spy, "sharpe_spy": cs["sharpe"], "annuo_composto_spy": cs["annuo_composto"],
            "anni_non_positivi": neg, "per_anno_composto": {int(a): float((1 + z).prod() - 1) for a, z in x.groupby(x.index.year)},
            "per_anno_gamba_lunga": {int(a): float((1 + z).prod() - 1) for a, z in b.groupby(b.index.year)},
            "per_anno_spy": {int(a): float((1 + z).prod() - 1) for a, z in s.groupby(s.index.year)},
            "composto_2018": composto(x, 2018), "composto_2020": composto(x, 2020), "composto_2022": composto(x, 2022),
            "composto_2018_gl": composto(b, 2018), "composto_2020_gl": composto(b, 2020), "composto_2022_gl": composto(b, 2022),
            "composto_2018_spy": composto(s, 2018), "composto_2020_spy": composto(s, 2020), "composto_2022_spy": composto(s, 2022),
            "rotazione_annua": float(g["rotazione"].sum() / anni), "rotazione_per_anno": {int(a): float(z.sum()) for a, z in g["rotazione"].groupby(g.index.year)},
            "costo_annuo": float(g["costo"].sum() / anni), "costo_per_anno": {int(a): float(z.sum()) for a, z in g["costo"].groupby(g.index.year)},
            "costo_scambi_annuo": float(g["c_scambi"].sum() / anni), "costo_sec_annuo": float(g["c_sec"].sum() / anni), "costo_prestito_annuo": float(g["c_prestito"].sum() / anni),
            "costo_contanti_mancanti_annuo": float(g["c_mancanti"].sum() / anni), "interessi_contanti_annui": float(g["interessi"].sum() / anni),
            "giorni_con_contanti_mancanti": int((g["mancanti"] > 1e-9).sum()), "mancanti_massimo": float(g["mancanti"].max()),
            "correlazione_con_spy": float(np.corrcoef(x, s)[0, 1]), "correlazione_con_prova11": corr11,
            "somma_assoluta_media": float(g["somma_assoluta"].mean()), "somma_assoluta_massima": float(df["somma_assoluta"].max()),
            "inizio_serie": str(df.index[df["somma_assoluta"] > 0][0].date()) if (df["somma_assoluta"] > 0).any() else None,
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "sconosciuto"
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 65, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "mesi_con_posizione", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto_N",
                                              "prob_senza_sconto", "prob_battere_gamba_lunga", "prob_battere_spy", "sharpe_gamba_lunga", "annuo_composto_gamba_lunga",
                                              "composto_2018", "composto_2022", "rotazione_annua", "costo_annuo")}}
    riga["sharpe_netto"] = _f(r["sharpe"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = "promettente" if r["passa"] else "non promettente"
    riga["note"] = "; ".join(r["motivi"])
    return riga


def serie_variante(d: dict, v: int, cache: dict):
    """Conto della variante 1-5 su tutto il periodo (dal primo segnale). La 6 e' la miscela dei conti 1 e 3."""
    idx = d["SPY"].index
    adj = pd.DataFrame({c: d["strum"][c]["AdjClose"].reindex(idx) for c in STRUMENTI})
    ret = adj.pct_change(fill_method=None)
    beta = beta_serie(ret[FONDI], ret["SPY"])
    me = fine_mese(idx)
    if v == 6:
        a, b = cache[1][0], cache[3][0]
        inizio = max(a.index[a["somma_assoluta"] > 0][0], b.index[b["somma_assoluta"] > 0][0])
        df = (0.5 * a + 0.5 * b).loc[inizio:]
        df = df.reindex(idx).fillna(0.0)
        df["mancanti"] = df["mancanti"]
        p_new = 0.5 * cache[1][2] + 0.5 * cache[3][2]
        return df, None, p_new, None
    bers = bersagli(VARIANTI[v], adj, beta, me)
    od = ordini(bers)
    df, contr, pos = simula(d["strum"], od, idx, d["DFF"], d["DTB3"])
    return df, contr, pos, od


def gamba_lunga(d: dict, v: int, cache: dict, idx: pd.DatetimeIndex) -> pd.Series:
    """Il confronto: la gamba lunga comprata e tenuta (VERIFICA.md 7)."""
    r = {c: d["strum"][c]["AdjClose"].reindex(idx).pct_change(fill_method=None) for c in FONDI}
    panier = sum(0.2 * r[c] for c in FONDI5).where(pd.concat([r[c] for c in FONDI5], axis=1).notna().all(axis=1))
    if v in (1, 2):
        return r["SPLV"]
    if v in (3, 4):
        return panier
    if v == 6:
        return 0.5 * r["SPLV"] + 0.5 * panier
    # variante 5: i due fondi lunghi (pesi fissi 50%) cosi' come il conto li tiene, senza costi, senza copertura
    pos = cache[5][2][FONDI5].clip(lower=0)
    old = pos.shift(1).fillna(0.0)
    notte = pd.DataFrame({c: d["strum"][c]["AdjOpen"].reindex(idx) / d["strum"][c]["AdjClose"].reindex(idx).shift(1) - 1 for c in FONDI5}).fillna(0.0)
    giorno = pd.DataFrame({c: d["strum"][c]["AdjClose"].reindex(idx) / d["strum"][c]["AdjOpen"].reindex(idx) - 1 for c in FONDI5}).fillna(0.0)
    return (old * notte + pos * giorno).sum(axis=1)


def prova11() -> dict:
    out = {}
    for k in (1, 2, 3):
        f = DATI.parent / "prova_011" / "risultati" / f"serie_variante_{k}.csv"
        s = pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0]
        out[f"V{k}"] = vault.taglia(s)
    return out


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    idx = d["SPY"].index
    spy_ret = d["SPY"]["AdjClose"].pct_change()
    sim, falliti, cache = {}, {}, {}
    for v in VARIANTI:
        try:
            df, contr, pos, od = serie_variante(d, v, cache)
            vault.controlla_serie(df)
            sim[v] = (df, contr, pos, od)
            cache[v] = (df, contr, pos)
        except Exception as ex:
            falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    serie, nome_serie = [], {}
    for v in sim:
        x = sim[v][0].loc[INIZIO_GIUDIZIO:, "netto"]
        serie.append({"sharpe": E.sharpe(x), "giorni": len(x)})
        nome_serie[VARIANTI[v]["nome"]] = x
    gr = C.gruppi(nome_serie)
    tutti = {"serie": serie, "gruppi": gr}
    p11 = prova11()
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare: registra(riga_da(v, None, falliti[v]))
            continue
        try:
            bench = gamba_lunga(d, v, cache, idx)
            r = valuta(v, sim[v][0], sim[v][2], bench, spy_ret, tutti, p11)
        except Exception as ex:
            e = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
            out.append({"variante": v, "errore": e})
            if registrare: registra(riga_da(v, None, e))
            continue
        out.append(r)
        if registrare: registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps({"gruppi_per_V": [{"membri": g["membri"], "sharpe": g["sharpe"]} for g in gr], "varianti": out}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = list(sim)
    g0 = sim[ok[0]][0].loc[INIZIO_GIUDIZIO:].index
    tab = {"SPY": spy_ret.reindex(g0)}
    for v in ok:
        g = sim[v][0].loc[INIZIO_GIUDIZIO:]
        tab[VARIANTI[v]["nome"] + "_netto"] = g["netto"]
        tab[VARIANTI[v]["nome"] + "_lordo"] = g["lordo"]
        tab[VARIANTI[v]["nome"] + "_gamba_lunga"] = gamba_lunga(d, v, cache, idx).reindex(g.index)
    pd.DataFrame(tab).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    pd.concat({VARIANTI[v]["nome"]: sim[v][3] for v in ok if sim[v][3] is not None}, axis=1).to_csv(RIS / "ordini_di_fine_mese.csv")
    print("giudizio dal", g0[0].date(), "al", g0[-1].date(), "giorni", len(g0), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"V{r['variante']}: Sharpe {r['sharpe']:.2f} (gamba lunga {r['sharpe_gamba_lunga']:.2f}, SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} "
              f"pN {r['prob_sconto_N']:.2f} vsGL {r['prob_battere_gamba_lunga']:.2f} 2018 {r['composto_2018']*100:.1f}% 2022 {r['composto_2022']*100:.1f}% neg {r['anni_non_positivi']} -> {'promettente' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:3500])
    else:
        principale(registrare="--prova" not in sys.argv)

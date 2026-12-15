"""Prova 61: lo SPY sempre tenuto piu' una gamba di tendenza (12 mesi) su TLT, GLD, DBC, UUP, lunga o corta. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_061.prova --controllo   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_061.prova               # esegue le 5 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_061.prova --prova       # come sopra ma senza registrare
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
from stock.ricerca.prova_061 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "096bedc"
CLASSI = scarica.FONDI                      # TLT, GLD, DBC, UUP
TETTO_CLASSE, TETTO_SOMMA, SOGLIA_CAMBIO = 0.5, 1.5, 0.10
VOL_GIORNI = 63
COSTO_LATO = 0.0005
SPREAD_LUNGO, PRESTITO_CORTO = 0.010, 0.003
INIZIO_GIUDIZIO = "2016-01-04"
N_PROVE = 21                                 # 5 + 16 della famiglia B della prova 28 (VERIFICA.md 3)
N_PROVE_ALTRI = {"5+16+8 (con le 8 miscele G con tendenza o rendimento a 252 giorni)": 29, "5+102 (tutta la griglia 28)": 107}
SCALA = "mensile: segnale alla chiusura dell'ultimo giorno di borsa del mese, ordine all'apertura del giorno dopo; conto su giorni di borsa, 252 l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "giorni_con_gamba",
           "sharpe_netto", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto21", "prob_senza_sconto", "prob_battere_spy",
           "sharpe_spy", "annuo_composto_spy", "anni_non_positivi", "gamba_annua_netta", "rotazione_annua", "costo_gamba_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_252_lunghe_e_corte_r4", "L": [252], "corto": True, "r": 0.04, "regola": "s=+1 se R252>0 altrimenti -1; r=4%"},
    2: {"nome": "V2_126_lunghe_e_corte_r4", "L": [126], "corto": True, "r": 0.04, "regola": "come V1 con L=126"},
    3: {"nome": "V3_media_21_63_252", "L": [21, 63, 252], "corto": True, "r": 0.04, "regola": "s=media dei segni a 21, 63, 252; r=4%"},
    4: {"nome": "V4_252_solo_lunghe_r4", "L": [252], "corto": False, "r": 0.04, "regola": "come V1, s=-1 vale 0"},
    5: {"nome": "V5_252_lunghe_e_corte_r8", "L": [252], "corto": True, "r": 0.08, "regola": "come V1 con r=8%"},
}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy)
    spy = spy.loc["2007-01-03":].rename(columns={"Adj Close": "AdjClose"}).copy()
    spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
    f = {s: scarica.fondo(s) for s in CLASSI + scarica.CONFRONTO}
    return {"SPY": spy, "fondi": f, "DFF": scarica.fred("DFF"), "DTB3": scarica.fred("DTB3")}


def fine_mese(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Ultimo giorno di borsa (riga del calendario) di ogni mese."""
    s = pd.Series(idx, index=idx)
    return pd.DatetimeIndex(s.groupby([idx.year, idx.month]).max().values)


def controllo_dati(d: dict) -> str:
    spy = d["SPY"]
    R = ["# Prova 61: controllo dei dati (15 dicembre 2026, fatto prima di ogni rendimento della strategia)", ""]
    R.append(f"SPY: {len(spy)} giorni dal {spy.index[0].date()} al {spy.index[-1].date()} (`dati/SPY.csv`, AdjOpen = Open x AdjClose / Close).")
    for s, x in d["fondi"].items():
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
        if s in ("TLT", "DBC") and len(stacchi):
            R.append("  Elenco stacchi (data t, differenza grezzo-corretto in %): " + "; ".join(f"{i.date()} {v*100:.2f}" for i, v in stacchi.items()))
            R.append(f"  Controllo: sugli stessi giorni il salto corretto e' fra {salti.reindex(stacchi.index).min()*100:.2f}% e {salti.reindex(stacchi.index).max()*100:.2f}% (nessun salto falso del valore del dividendo).")
    for n in ("DFF", "DTB3"):
        x = d[n]
        R.append(f"* **{n}** (FRED): {len(x)} righe dal {x.index[0].date()} al {x.index[-1].date()}, vuote {int(x.isna().sum())}; dal 2007-01-01: {len(x.loc['2007':])} righe. Usato: solo DFF (DTB3 solo controllo).")
    R += ["", "Non e' stato calcolato nessun rendimento della strategia. Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`)."]
    return "\n".join(R) + "\n"


# ------------------------------------------------------------------ segnale e posizioni (solo righe fino a t compreso)
def limita(p: pd.Series) -> pd.Series:
    """Mai somma dei valori assoluti sopra 1,5: scala tutte le quote insieme."""
    s = float(p.abs().sum())
    return p * (TETTO_SOMMA / s) if s > TETTO_SOMMA else p


def bersagli(adj: pd.DataFrame, v: dict, date_t: pd.DatetimeIndex) -> pd.DataFrame:
    """Posizione obiettivo p_i a ogni fine mese t, calcolata SOLO con le righe fino a t compreso (chiusura di t). NaN se un dato manca."""
    ret = adj.pct_change(fill_method=None)
    sigma = ret.rolling(VOL_GIORNI).std() * np.sqrt(252)
    segni = []
    for L in v["L"]:
        R = adj / adj.shift(L) - 1
        segni.append(pd.DataFrame(np.where(R > 0, 1.0, -1.0), index=adj.index, columns=adj.columns).where(R.notna()))
    s = sum(segni) / len(segni)
    if not v["corto"]:
        s = s.clip(lower=0.0)
    p = s * (v["r"] / sigma).clip(upper=TETTO_CLASSE)
    p = p.loc[date_t]
    ok = p.notna().all(axis=1)
    return p[ok].apply(limita, axis=1)


def ordini(bers: pd.DataFrame) -> pd.DataFrame:
    """Posizione dopo l'ordine di ogni fine mese t (effettiva all'apertura del giorno dopo): si cambia una classe solo se il segno cambia o |Δp| >= 0,10."""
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


def simula(fondi: dict, ordine: pd.DataFrame, idx: pd.DatetimeIndex, dff: pd.Series) -> pd.DataFrame:
    """Conto giornaliero della sola gamba (frazione del capitale). p_old = posizione tenuta dalla chiusura del giorno prima; p_new = dopo l'ordine all'apertura del giorno.
    Rendimento del giorno u: p_old * (AdjOpen_u/AdjClose_{u-1} - 1) + p_new * (AdjClose_u/AdjOpen_u - 1). Costi: 0,05% per lato su |p_new - p_old| all'apertura;
    sul lungo DFF + 1% l'anno, sul corto 0,3% l'anno (nessun interesse sul ricavato), per giorni di calendario fra chiusura e chiusura, sulla posizione p_old."""
    cl = list(ordine.columns)
    pos_chiusura = pd.DataFrame(0.0, index=idx, columns=cl)
    for t, riga in ordine.iterrows():                           # l'ordine di t vale dall'apertura del giorno dopo e resta fino al prossimo ordine
        i = idx.get_loc(t)
        if i + 1 < len(idx):
            pos_chiusura.iloc[i + 1:] = riga.values
    p_new = pos_chiusura
    p_old = pos_chiusura.shift(1).fillna(0.0)
    notte = pd.DataFrame({c: fondi[c]["AdjOpen"].reindex(idx) / fondi[c]["AdjClose"].reindex(idx).shift(1) - 1 for c in cl}).fillna(0.0)
    giorno = pd.DataFrame({c: fondi[c]["AdjClose"].reindex(idx) / fondi[c]["AdjOpen"].reindex(idx) - 1 for c in cl}).fillna(0.0)
    contr = p_old * notte + p_new * giorno                      # contributo lordo per classe
    delta = (p_new - p_old).abs().sum(axis=1)
    giorni_cal = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
    dff_prec = (dff.reindex(pd.date_range(dff.index[0], idx[-1])).ffill().reindex(idx - pd.Timedelta(days=1)).values / 100)
    dff_prec = pd.Series(dff_prec, index=idx).bfill()
    lungo = p_old.clip(lower=0).sum(axis=1)
    corto = (-p_old).clip(lower=0).sum(axis=1)
    c_scambi = COSTO_LATO * delta
    c_lungo = lungo * (dff_prec + SPREAD_LUNGO) * giorni_cal / 365
    c_corto = corto * PRESTITO_CORTO * giorni_cal / 365
    df = pd.DataFrame({"lordo": contr.sum(axis=1), "c_scambi": c_scambi, "c_lungo": c_lungo, "c_corto": c_corto,
                       "rotazione": delta, "somma_assoluta": p_new.abs().sum(axis=1)})
    df["costo"] = df[["c_scambi", "c_lungo", "c_corto"]].sum(axis=1)
    df["netto"] = df["lordo"] - df["costo"]
    return df, contr, p_new


# ------------------------------------------------------------------ esame
def anni_neg(x: pd.Series) -> list:
    return [int(a) for a, g in x.groupby(x.index.year) if not g.mean() > 0]


def blocco(x: pd.Series) -> dict:
    m = E.misure(x)
    return {k: m[k] for k in ("giorni", "annuo_composto", "sharpe", "discesa_max")}


def valuta(v: int, df: pd.DataFrame, contr: pd.DataFrame, pos: pd.DataFrame, spy: pd.Series, tutti: list) -> dict:
    """df: conto della gamba dal 2008; spy: rendimento giornaliero SPY corretto. Giudizio sul 2016-2024; la colonna 2008-2015 senza giudizio."""
    g = df.loc[INIZIO_GIUDIZIO:]
    s = spy.reindex(g.index)
    x = s + g["netto"]                                          # l'insieme: SPY al 100% piu' la gamba
    ex = E.esame(x, s)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [t["sharpe"] for t in tutti] if usate_tutte else v_lista
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_PROVE_ALTRI.items()}
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte_sharpe = bool(cs["sharpe_piu_alto"])
    neg = anni_neg(x)
    neg_spy = anni_neg(s)
    anni = len(x) / 252
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte_prob: motivi.append(f"non batte lo SPY con probabilita' 0,80 ({cs['probabilita_di_battere_lo_spy']:.2f}; Sharpe {'piu alto' if batte_sharpe else 'piu basso'})")
    per_anno_ins = {int(a): float((1 + z).prod() - 1) for a, z in x.groupby(x.index.year)}
    per_anno_spy = {int(a): float((1 + z).prod() - 1) for a, z in s.groupby(s.index.year)}
    gl = g["lordo"]; gn = g["netto"]
    crollo = s < -0.02
    anni_speciali = {a: float((1 + gn[gn.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
    per_classe = {c: {int(a): float(z.mean() * 252) for a, z in contr[c].loc[INIZIO_GIUDIZIO:].groupby(contr.loc[INIZIO_GIUDIZIO:].index.year)} for c in contr.columns}
    pre = df.loc[:"2015-12-31"]
    pre = pre.loc[pos.index[pos.abs().sum(axis=1) > 0][0]:] if (pos.abs().sum(axis=1) > 0).any() else pre
    sp_pre = spy.reindex(pre.index)
    x_pre = sp_pre + pre["netto"]
    return {"variante": v, **{k: VARIANTI[v][k] for k in ("nome", "regola")}, "giorni": len(x), "giorni_con_gamba": int((g["somma_assoluta"] > 0).sum()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(s + gl), "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"], "prob_sconto21": pN,
            "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "v_con_tutte": usate_tutte,
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "batte_con_probabilita": batte_prob, "sharpe_piu_alto_dello_spy": batte_sharpe,
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "discesa_spy": cs["misure"]["discesa_max"],
            "anni_non_positivi": neg, "anni_non_positivi_spy": neg_spy, "per_anno_insieme_composto": per_anno_ins, "per_anno_spy_composto": per_anno_spy,
            "anni_in_cui_batte_lo_spy": [a for a in per_anno_ins if per_anno_ins[a] > per_anno_spy[a]],
            "gamba": {"lordo_annuo": float(gl.mean() * 252), "netto_annuo": float(gn.mean() * 252), "sharpe_lordo": E.sharpe(gl), "sharpe_netto": E.sharpe(gn),
                      "per_anno_netto": {int(a): float(z.mean() * 252) for a, z in gn.groupby(gn.index.year)},
                      "per_anno_lordo": {int(a): float(z.mean() * 252) for a, z in gl.groupby(gl.index.year)},
                      "per_classe_lordo_annuo": per_classe, "anni_2018_2020_2022_composto": anni_speciali,
                      "giorni_spy_sotto_2pct": int(crollo.sum()), "rend_medio_giorni_spy_sotto_2pct_bp": float(gn[crollo].mean() * 1e4) if crollo.any() else float("nan"),
                      "correlazione_con_spy": float(np.corrcoef(gn, s)[0, 1]),
                      "rotazione_annua": float(g["rotazione"].sum() / anni), "rotazione_per_anno": {int(a): float(z.sum()) for a, z in g["rotazione"].groupby(g.index.year)},
                      "costo_annuo": float(g["costo"].sum() / anni), "costo_per_anno": {int(a): float(z.sum()) for a, z in g["costo"].groupby(g.index.year)},
                      "costo_scambi_annuo": float(g["c_scambi"].sum() / anni), "costo_lungo_annuo": float(g["c_lungo"].sum() / anni), "costo_corto_annuo": float(g["c_corto"].sum() / anni),
                      "somma_assoluta_massima": float(df["somma_assoluta"].max()), "somma_assoluta_media": float(g["somma_assoluta"].mean())},
            "sharpe_2016_2019": E.sharpe(x[x.index.year <= 2019]), "sharpe_2020_2024": E.sharpe(x[x.index.year >= 2020]),
            "sharpe_spy_2016_2019": E.sharpe(s[s.index.year <= 2019]), "sharpe_spy_2020_2024": E.sharpe(s[s.index.year >= 2020]),
            "colonna_2008_2015_senza_giudizio": {"inizio": str(pre.index[0].date()), "fine": str(pre.index[-1].date()), "insieme": blocco(x_pre), "spy": blocco(sp_pre),
                                                 "gamba_netta_annua": float(pre["netto"].mean() * 252)},
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi,
            "passa_con_oppure": bool(not [mm for mm in motivi if not mm.startswith("non batte")] and (batte_prob or batte_sharpe))}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 61, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "giorni_con_gamba", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto21",
                                              "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "annuo_composto_spy")}}
    riga["sharpe_netto"] = _f(r["sharpe"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["gamba_annua_netta"] = _f(r["gamba"]["netto_annuo"]); riga["rotazione_annua"] = _f(r["gamba"]["rotazione_annua"]); riga["costo_gamba_annuo"] = _f(r["gamba"]["costo_annuo"])
    riga["esito"] = "passa esame" if r["passa"] else "non promettente"
    riga["note"] = "; ".join(r["motivi"])
    return riga


def serie_variante(d: dict, v: int):
    spy = d["SPY"]
    idx = spy.index
    adj = pd.DataFrame({c: d["fondi"][c]["AdjClose"].reindex(idx) for c in CLASSI})
    bers = bersagli(adj, VARIANTI[v], fine_mese(idx))
    od = ordini(bers)
    df, contr, pos = simula(d["fondi"], od, idx, d["DFF"])
    return df, contr, pos, od


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    spy_ret = d["SPY"]["AdjClose"].pct_change()
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            df, contr, pos, od = serie_variante(d, v)
            vault.controlla_serie(df)
            sim[v] = (df, contr, pos, od)
        except Exception as ex:
            falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = []
    for v in sim:
        g = sim[v][0].loc[INIZIO_GIUDIZIO:]
        x = spy_ret.reindex(g.index) + g["netto"]
        tutti.append({"sharpe": E.sharpe(x), "giorni": len(x)})
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare: registra(riga_da(v, None, falliti[v]))
            continue
        try:
            r = valuta(v, sim[v][0], sim[v][1], sim[v][2], spy_ret, tutti)
        except Exception as ex:
            e = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
            out.append({"variante": v, "errore": e})
            if registrare: registra(riga_da(v, None, e))
            continue
        out.append(r)
        if registrare: registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = list(sim)
    g0 = sim[ok[0]][0].loc[INIZIO_GIUDIZIO:].index
    tab = {"SPY": spy_ret.reindex(g0)}
    for v in ok:
        g = sim[v][0].loc[INIZIO_GIUDIZIO:]
        tab[VARIANTI[v]["nome"] + "_insieme"] = spy_ret.reindex(g.index) + g["netto"]
        tab[VARIANTI[v]["nome"] + "_gamba_netta"] = g["netto"]
        tab[VARIANTI[v]["nome"] + "_gamba_lorda"] = g["lordo"]
    pd.DataFrame(tab).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    pd.concat({VARIANTI[v]["nome"]: sim[v][3] for v in ok}, axis=1).to_csv(RIS / "ordini_di_fine_mese.csv")
    print("giudizio dal", g0[0].date(), "al", g0[-1].date(), "giorni", len(g0), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        gm = r["gamba"]
        print(f"V{r['variante']}: Sharpe {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% (SPY {r['annuo_composto_spy']*100:.1f}%) t {r['t_robusto']:.2f} "
              f"p21 {r['prob_sconto21']:.2f} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} gamba netta {gm['netto_annuo']*100:.1f}% costo {gm['costo_annuo']*1e4:.0f}bp -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:3500])
    else:
        principale(registrare="--prova" not in sys.argv)

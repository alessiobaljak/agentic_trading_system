"""Prova 75: lo SPY secondo la direzione della politica della Fed (tassi in rialzo = fuori contanti). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_075.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_075.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p75"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "36342fc"
INIZIO = "2016-01-04"
FINE = "2024-12-31"
SOGLIA = 0.10
FINESTRA = 21
COSTO_LATO = 0.0005 + 0.0002            # commissione + scarto per lato, sul valore scambiato
PRESTITO_EXTRA = 0.01                    # sopra 100%: DFF + 1,0% l'anno
GIORNI = 252
SFASAMENTO = 252
N_SCONTO, N_ALTRI = 8, {"N=6": 6, "N=75": 75}
SCALA = "giorni di borsa; segnale all'ultimo giorno di borsa del mese (DFF fino al giorno prima), ordine all'apertura del giorno dopo; conto su 252 giorni"
VARIANTI = {"V1": "base L=126", "V2": "orizzonte corto L=63", "V3": "tre quote e leva L=126", "V4": "fuori in IEF L=126",
            "V5": "media di tre orizzonti 63/126/252", "V6": "placebo: regime sfasato di 252 giorni"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto8", "prob_N6", "prob_N75",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ segnale
def medie21(dff: pd.Series) -> pd.Series:
    """A[i] = media di DFF sui 21 giorni di borsa che finiscono a i-1 (il valore di i non entra)."""
    return dff.shift(1).rolling(FINESTRA).mean()


def D_serie(dff: pd.Series, L: int) -> pd.Series:
    """D(L)[i] = A[i] meno la media dei 21 giorni che finiscono L giorni prima (= A[i-L]), in punti percentuali."""
    a = medie21(dff)
    return a - a.shift(L)


def rialzo(D: pd.Series | float):
    """Rialzo se D > +0,10 (stretto; D = 0,10 e' non rialzo)."""
    return (np.round(D, 10) > SOGLIA)


def fine_mese(cal: pd.DatetimeIndex) -> np.ndarray:
    """Indici dell'ultimo giorno di borsa di ogni mese."""
    s = pd.Series(np.arange(len(cal)), index=cal)
    return s.groupby([cal.year, cal.month]).last().to_numpy()


def quote_decisioni(nome: str, dff: pd.Series, L_base: int = 126) -> pd.DataFrame:
    """Per ogni giorno i (da usare solo ai fine mese): quota SPY q e quota IEF w obiettivo; NaN se il segnale non e' calcolabile."""
    n = len(dff)
    if nome in ("V1", "V4"):
        D = D_serie(dff, L_base)
        q = pd.Series(np.where(D.isna(), np.nan, np.where(rialzo(D), 0.0, 1.0)), index=dff.index)
    elif nome == "V2":
        D = D_serie(dff, 63)
        q = pd.Series(np.where(D.isna(), np.nan, np.where(rialzo(D), 0.0, 1.0)), index=dff.index)
    elif nome == "V3":
        D = np.round(D_serie(dff, 126), 10)
        q = pd.Series(np.where(D.isna(), np.nan, np.where(D <= -0.25, 1.5, np.where(D > 0.25, 0.5, 1.0))), index=dff.index)
    elif nome == "V5":
        Ds = [D_serie(dff, L) for L in (63, 126, 252)]
        ok = pd.concat(Ds, axis=1).notna().all(axis=1)
        non_rialzo = sum((~rialzo(d)).astype(float) for d in Ds) / 3.0
        q = pd.Series(np.where(ok, non_rialzo, np.nan), index=dff.index)
    elif nome == "V6":
        D = D_serie(dff, 126)
        stato = pd.Series(np.where(D.isna(), np.nan, np.where(rialzo(D), 0.0, 1.0)), index=dff.index)
        q = stato.shift(SFASAMENTO)           # la decisione di 252 giorni prima
    else:
        raise ValueError(nome)
    w = (1.0 - q) if nome == "V4" else pd.Series(0.0, index=dff.index).where(q.notna())
    return pd.DataFrame({"q": q, "w": w})


# ------------------------------------------------------------------ simulazione
def simula(cal, spy: pd.DataFrame, ief: pd.DataFrame | None, dff: pd.Series, c: pd.Series, quote: pd.DataFrame, inizio_i: int | None = None) -> dict:
    """spy/ief: colonne Open, Close, AdjClose. Le quote decise al fine mese i valgono dall'apertura di i+1.
    Giorno j: parte notturna (chiusura j-1 -> apertura j) con la quota vecchia, parte di giornata con la quota nuova; contanti e prestito sulla
    quota di fine giornata; costi sul valore scambiato all'apertura."""
    n = len(cal)
    fm = [i for i in fine_mese(cal) if i + 1 < n and np.isfinite(quote["q"].iloc[i])]
    if inizio_i is not None:
        fm = [i for i in fm if i >= inizio_i]
    if not fm:
        raise ValueError("nessuna decisione calcolabile")
    ao = spy["Open"] * spy["AdjClose"] / spy["Close"]
    s_on = (ao / spy["AdjClose"].shift(1) - 1).to_numpy(float)
    s_id = (spy["AdjClose"] / ao - 1).to_numpy(float)
    if ief is not None:
        io = ief["Open"] * ief["AdjClose"] / ief["Close"]
        i_on = (io / ief["AdjClose"].shift(1) - 1).to_numpy(float)
        i_id = (ief["AdjClose"] / io - 1).to_numpy(float)
    else:
        i_on = i_id = np.zeros(n)
    dff_prec = dff.shift(1).to_numpy(float)
    cc = c.to_numpy(float)
    ordini = {i + 1: (float(quote["q"].iloc[i]), float(quote["w"].iloc[i]), cal[i]) for i in fm}
    j0 = fm[0] + 1
    q = w = None
    rend = np.full(n, np.nan); qq = np.full(n, np.nan); ww = np.full(n, np.nan)
    cambi = []
    for j in range(j0, n):
        q_prev, w_prev = (q, w) if q is not None else (None, None)
        if j in ordini:
            qn, wn, d_dec = ordini[j]
            if q is None:
                q_prev, w_prev = qn, wn            # partenza: nessun costo
            if (qn, wn) != (q_prev, w_prev):
                cambi.append(j)
            q, w = qn, wn
        if q is None:
            continue
        if q_prev is None:
            q_prev, w_prev = q, w
        r = q_prev * s_on[j] + q * s_id[j] + w_prev * i_on[j] + w * i_id[j]
        cash = max(1.0 - q - w, 0.0)
        r += cash * cc[j]
        if q > 1.0:
            r -= (q - 1.0) * (dff_prec[j] / 100.0 / GIORNI + PRESTITO_EXTRA / GIORNI)
        r -= COSTO_LATO * (abs(q - q_prev) + abs(w - w_prev))
        rend[j], qq[j], ww[j] = r, q, w
    idx = pd.DatetimeIndex(cal)
    return {"rend": pd.Series(rend, index=idx).dropna(), "q": pd.Series(qq, index=idx).dropna(), "w": pd.Series(ww, index=idx).dropna(),
            "cambi": [idx[j] for j in cambi], "ordini": {idx[j]: (v[0], v[1]) for j, v in ordini.items()}}


# ------------------------------------------------------------------ dati
def carica():
    spy = pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True).rename(columns={"Adj Close": "AdjClose"})
    spy = vault.taglia(spy[(spy.index >= "2006-01-01")])[["Open", "Close", "AdjClose"]]
    ief = vault.taglia(pd.read_csv(DATI / "yahoo_IEF.csv", index_col=0, parse_dates=True))[["Open", "Close", "AdjClose"]]
    f = pd.read_csv(DATI / "fred_DFF.csv")
    f.columns = ["data", "v"]
    f = pd.Series(pd.to_numeric(f["v"], errors="coerce").to_numpy(), index=pd.to_datetime(f["data"]))
    vault.controlla_serie(f)
    cal = spy.index
    dff = f.reindex(f.index.union(cal)).ffill().reindex(cal)
    return cal, spy, ief, dff


# ------------------------------------------------------------------ misure
def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def mensili(x: pd.Series, anno: int) -> dict:
    s = x[x.index.year == anno]
    return {int(m): composto(g) for m, g in s.groupby(s.index.month)}


def statistiche_cambi(sim: dict, spy_r: pd.Series, ini: str, fin: str) -> dict:
    x = sim["rend"]
    cambi = [d for d in sim["cambi"] if ini <= str(d.date()) <= fin]
    anni = (pd.Timestamp(fin) - pd.Timestamp(ini)).days / 365.25
    fuori = float((sim["q"][(sim["q"].index >= ini) & (sim["q"].index <= fin)] < 1.0).mean())
    gu, tenute = [], []
    tutti = list(sim["cambi"]) + [pd.Timestamp("2100-01-01")]
    for a, b in zip(tutti[:-1], tutti[1:]):
        if not (ini <= str(a.date()) <= fin):
            continue
        seg = x[(x.index >= a) & (x.index < b)]
        if len(seg) == 0:
            continue
        gu.append(composto(seg) - composto(spy_r.reindex(seg.index).fillna(0.0)))
        tenute.append(len(seg))
    return {"cambi": len(cambi), "cambi_l_anno": len(cambi) / anni, "tenuta_media_giorni": float(np.mean(tenute)) if tenute else float("nan"),
            "guadagno_medio_per_cambio_vs_spy": float(np.mean(gu)) if gu else float("nan"), "quota_giorni_sotto_100": fuori}


def valuta(nome, x, c, spy_r, tutti, placebo_x) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p8 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sharpe_sopra = m["sharpe"] > msp["sharpe"]
    dd_meno = discesa(x - c.reindex(x.index)) >= discesa(spy_r - c.reindex(spy_r.index)) + 0.08
    batte_spy = bool(p_spy >= E.SOGLIA_PROBABILITA or (sharpe_sopra and dd_meno))
    xp = placebo_x
    mp = E.misure(xp - c.reindex(xp.index)) if xp is not None else None
    p_pla = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mp["sharpe"]) if mp else float("nan")
    neg = ex["esame"]["anni_non_positivi"]
    spy_anni = E.per_anno(spy_r - c.reindex(spy_r.index))[0]
    neg_senza_scusa = [a for a in neg if not ex["per_anno"][a] > spy_anni.get(a, -9)]
    controllo = nome == "V6"
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p8 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=8 {p8:.2f} sotto 0,80")
    if not controllo:
        if not batte_spy:
            motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; Sharpe sopra {sharpe_sopra}, discesa 8 punti meno {dd_meno})")
        if not p_pla >= E.SOGLIA_PROBABILITA:
            motivi.append(f"non batte il placebo (probabilita' {p_pla:.2f})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto8": p8, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy, "batte_spy": batte_spy,
            "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "prob_battere_placebo": p_pla, "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
            "anni_negativi_lettura_larga_senza_scusa": neg_senza_scusa, "motivi": motivi, "passa": (not motivi) and not controllo, "controllo": controllo}


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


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


def riga_da(nome, par, r, ops, errore=None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 75, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto8": _f(r["prob_sconto8"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N75": _f(r["prob_altri_N"]["N=75"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non conta fra le varianti da giudicare)" if r["controllo"] else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, spy, ief, dff = carica()
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    spy_r = spy["AdjClose"].pct_change()
    quote = {n: quote_decisioni(n, dff) for n in VARIANTI}
    # prima decisione comune a tutte le varianti (placebo compreso)
    fm = fine_mese(cal)
    prima = min(i for i in fm if all(np.isfinite(q["q"].iloc[i]) for q in quote.values()))
    sims, fall = {}, {}
    for n in VARIANTI:
        try:
            sims[n] = simula(cal, spy, ief if n == "V4" else None, dff, c, quote[n], inizio_i=prima)
            vault.controlla_serie(sims[n]["rend"])
        except Exception as e:
            fall[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    ok = [n for n in VARIANTI if n in sims]
    xi = {n: sims[n]["rend"][sims[n]["rend"].index >= INIZIO] for n in ok}
    spy_i = spy_r[spy_r.index >= INIZIO]
    c_i = c[c.index >= INIZIO]
    tutti = [{"sharpe": E.sharpe(xi[n] - c_i.reindex(xi[n].index)), "giorni": len(xi[n])} for n in ok]
    ris, errori = {}, dict(fall)
    for n in ok:
        try:
            ris[n] = valuta(n, xi[n], c_i, spy_i, tutti, xi.get("V6") if n != "V6" else None)
        except Exception as e:
            errori[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    accanto = {}
    for n in ok:
        s = sims[n]
        x = s["rend"]
        accanto[n] = {"cambi_2016_2024": statistiche_cambi(s, spy_r, INIZIO, FINE), "cambi_2008_2015": statistiche_cambi(s, spy_r, "2008-01-01", "2015-12-31")}
        a, b = x[(x.index >= "2008-01-01") & (x.index <= "2015-12-31")], c[(c.index >= "2008-01-01") & (c.index <= "2015-12-31")]
        xs = a - b.reindex(a.index)
        sp = spy_r[(spy_r.index >= a.index[0]) & (spy_r.index <= "2015-12-31")]
        sps = sp - c.reindex(sp.index)
        accanto[n]["2008_2015"] = {"sharpe_oltre": E.sharpe(xs), "annuo_composto_oltre": E.misure(xs)["annuo_composto"], "discesa": E.misure(xs)["discesa_max"],
                                   "spy_sharpe_oltre": E.sharpe(sps), "spy_annuo_composto_oltre": E.misure(sps)["annuo_composto"], "spy_discesa": E.misure(sps)["discesa_max"]}
        accanto[n]["anni"] = {int(y): composto(x[x.index.year == y]) for y in (2018, 2020, 2021, 2022, 2023)}
    accanto["SPY"] = {"anni": {int(y): composto(spy_i[spy_i.index.year == y]) for y in (2018, 2020, 2021, 2022, 2023)}}
    righe_mesi = []
    for y in (2018, 2020, 2021, 2022, 2023):
        for n in ok + ["SPY"]:
            mm = mensili(spy_i if n == "SPY" else xi[n], y)
            righe_mesi.append({"variante": n, "anno": y, **{f"m{m:02d}": round(v, 5) for m, v in mm.items()}})
    pd.DataFrame(righe_mesi).to_csv(RIS / "mesi.csv", index=False)
    # sensibilita' (non giudicata, non registrata fra le varianti): L = 84 e 168
    sens = []
    for L in (84, 168):
        q = quote_decisioni("V1", dff, L_base=L)
        fmv = fine_mese(cal)
        ini = max(prima, min(i for i in fmv if np.isfinite(q["q"].iloc[i])))
        sm = simula(cal, spy, None, dff, c, q, inizio_i=ini)
        xs = sm["rend"][sm["rend"].index >= INIZIO]
        ex = E.esame(xs, spy_i, contanti=c_i)
        sens.append({"L": L, "sharpe": ex["misure"]["sharpe"], "annuo_composto_oltre": ex["misure"]["annuo_composto"], "discesa": ex["misure"]["discesa_max"],
                     "t_robusto": ex["in_vigore"]["t_robusto"], "anni_non_positivi": ",".join(map(str, ex["esame"]["anni_non_positivi"])), "cambi": len(sm["cambi"])})
    pd.DataFrame(sens).to_csv(RIS / "sensibilita.csv", index=False)
    # regime.csv: D(126) e regime di ogni giorno (le decisioni sono i fine mese)
    D126 = D_serie(dff, 126)
    em = pd.Series(False, index=cal); em.iloc[fine_mese(cal)] = True
    pd.DataFrame({"data": cal, "D126": D126.to_numpy(), "regime": np.where(D126.isna(), "", np.where(rialzo(D126), "rialzo", "non rialzo")), "decisione_fine_mese": em.to_numpy()}
                 ).dropna(subset=["D126"]).to_csv(RIS / "regime.csv", index=False)
    pd.DataFrame({n: xi[n] for n in ok}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "accanto": accanto, "sensibilita": sens, "errori": errori, "prima_decisione": str(cal[prima].date())},
                                                  indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for n in VARIANTI:
        par = {"descrizione": VARIANTI[n], "soglia": SOGLIA, "commissione_scarto_per_lato": COSTO_LATO, "prestito": "DFF+1% sopra 1", "N_sconto": N_SCONTO}
        if n in ris:
            ops = len(sims[n]["cambi"])
            if registrare:
                registra(riga_da(n, par, ris[n], ops))
        elif registrare:
            registra(riga_da(n, par, None, 0, errori.get(n, "?")))
    for n, r in ris.items():
        print(f"{n}: sharpe {r['sharpe']:.2f} annuo oltre {r['annuo_composto_oltre']*100:.1f}% (conto {r['annuo_composto_conto']*100:.1f}%) dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
              f"p8 {r['prob_sconto8']:.2f} spy {r['prob_battere_spy']:.2f} placebo {r['prob_battere_placebo']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")
    if ris:
        r0 = next(iter(ris.values()))
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% (conto {r0['annuo_composto_spy_conto']*100:.1f}%) dd {r0['discesa_spy']*100:.0f}%")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)

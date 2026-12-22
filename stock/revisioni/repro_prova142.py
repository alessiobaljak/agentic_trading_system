"""Revisione della prova 142 (22/12/2026): riproduzione e controlli del revisore. Non scrive nella cartella della prova e non apre il
periodo chiuso (solo `prova_142/dati/`, fino al 31/12/2024).
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 /home/user/agentic_trading_system/stock/revisioni/repro_prova142.py
Prima, per le 15:45: repro_prova142_scarica.py (scrive repro_prova142_1545.csv). Scrive repro_prova142_esito.json.

Contenuto: (1) il programma della prova rilanciato in memoria contro `risultati/rendimenti_giornalieri.csv`; (2) segnali e conto
riscritti da zero dal revisore (RSI con ewm di pandas, medie con rolling, conto a prezzo d'ordine generico) per V1 e V3; (3) esame
ufficiale, anni sul composto, t con il tetto ai giorni efficaci; (4) sensibilità di ogni parametro a ±10% e ±20%; (5) ora dell'ordine
(apertura t+1, 15:45 t+1, chiusura t+1, apertura t+2); (6) costi ×2, ×3, ×5 e pareggio; (7) Alpaca come fonte dei rendimenti;
(8) concentrazione, operazioni, fondi, clima, discesa e sua durata; (9) controllo a caso riletto."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca.prova_142 import prova as P  # noqa: E402
from stock.ricerca.prova_001 import esame as E  # noqa: E402
from stock.ricerca.contanti import contanti_giornalieri  # noqa: E402

QUI = RADICE / "stock" / "revisioni"
ESITO = QUI / "repro_prova142_esito.json"
F1545 = QUI / "repro_prova142_1545.csv"
DATI = P.DATI
RIS = P.RIS
FONDI = ["SPY", "QQQ", "TQQQ", "SPXL", "TECL", "SQQQ", "UVXY", "TLT", "XLK", "PSQ"]
SEC = 20.6e-6
CASSA = "CASSA"
BASE = dict(n=10, alto_t=79.0, alto_s=80.0, basso_t=31.0, basso_spy=30.0, lunga=200, corta=20)


# ------------------------------------------------------------------ dati (letti dai file della prova, scritto a parte)
def leggi_yahoo():
    d = {s: pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in FONDI}
    cal = d["SPY"].index
    C = pd.DataFrame({s: d[s]["AdjClose"] for s in FONDI}).reindex(cal)
    fatt = pd.DataFrame({s: d[s]["AdjClose"] / d[s]["Close"] for s in FONDI}).reindex(cal)
    O = pd.DataFrame({s: d[s]["Open"] for s in FONDI}).reindex(cal) * fatt
    grezzo = pd.DataFrame({s: d[s]["Close"] for s in FONDI}).reindex(cal)
    return C, O, grezzo, fatt


def leggi_alpaca(cal):
    A = {s: pd.read_csv(DATI / f"alpaca_{s}_all.csv", index_col=0, parse_dates=True) for s in FONDI}
    i = cal[cal >= "2016-01-01"]
    return (pd.DataFrame({s: A[s]["Close"] for s in FONDI}).reindex(i), pd.DataFrame({s: A[s]["Open"] for s in FONDI}).reindex(i))


# ------------------------------------------------------------------ segnali (scritti a parte)
def rsi(serie: pd.Series, n: int) -> pd.Series:
    x = serie.dropna()
    d = x.diff().iloc[1:]

    def media(v):
        seme = pd.Series([v.iloc[:n].mean()], index=[v.index[n - 1]])
        r = pd.concat([seme, v.iloc[n:]]).ewm(alpha=1.0 / n, adjust=False).mean()
        return r

    a, b = media(d.clip(lower=0)), media((-d).clip(lower=0))
    out = (100 * a / (a + b)).where(a + b > 0, 50.0)
    return out.reindex(serie.index)


def segnali(C: pd.DataFrame, par=None, regole="base") -> np.ndarray:
    p = dict(BASE, **(par or {}))
    lev = regole != "senza_leva"
    T, S, L, K = ("TQQQ", "SPXL", "TECL", "SQQQ") if lev else ("QQQ", "SPY", "XLK", "PSQ")
    paura = "UVXY" if regole == "base" else CASSA
    n = int(p["n"])
    rT, rS, rSPY, rK, rTLT = (rsi(C[s], n) for s in (T, S, "SPY", K, "TLT"))
    s200 = C["SPY"].rolling(int(p["lunga"])).mean()
    t20 = C[T].rolling(int(p["corta"])).mean()
    validi = pd.concat([rT, rS, rSPY, rK, rTLT, s200, t20, C["SPY"], C[T]], axis=1).notna().all(axis=1).to_numpy()
    rT, rS, rSPY, rK, rTLT, s200, t20 = (z.to_numpy(float) for z in (rT, rS, rSPY, rK, rTLT, s200, t20))
    spy, t = C["SPY"].to_numpy(float), C[T].to_numpy(float)
    ramo2 = np.where(rT < p["basso_t"], L, np.where(rSPY < p["basso_spy"], S, np.where(t < t20, np.where(rK >= rTLT, K, "TLT"), T)))
    ramo1 = np.where((rT > p["alto_t"]) | (rS > p["alto_s"]), paura, T)
    out = np.where(spy > s200, ramo1, ramo2).astype(object)
    out[~validi] = None
    return out


# ------------------------------------------------------------------ conto (scritto a parte): ordine al prezzo X del giorno d + ritardo - 1
def conto(cal, C, X, scelti, inizio, w=0.0, ritardo=1, molt_costi=1.0, cont=None):
    """scelti[t] = fondo deciso alla chiusura di t; l'ordine si esegue al giorno t + ritardo al prezzo X (apertura, 15:45 o chiusura).
    Rendimento del giorno d: dalla chiusura di d-1 a X[d] col fondo vecchio, da X[d] alla chiusura col nuovo. w = quota SPY, riportata a w
    al primo ordine di ogni mese. Costi: 0,02% SPY e QQQ, 0,05% gli altri (× molt_costi), tassa SEC sulle vendite."""
    costo = lambda s: 0.0 if s == CASSA else (0.0002 if s in ("SPY", "QQQ") else 0.0005 * molt_costi)
    Cn, Xn = {s: C[s].to_numpy(float) for s in C}, {s: X[s].to_numpy(float) for s in X}
    c = np.zeros(len(cal)) if cont is None else np.asarray(cont, float)
    S, B, f = w, 1.0 - w, CASSA
    out, tenuto, costi_giorno = {}, {}, {}
    for d in range(inizio, len(cal)):
        e0 = S + B
        k_tot = 0.0
        if d == inizio:
            k = S * costo("SPY")
            S -= k
            k_tot += k
            B *= 1 + c[d]
        else:
            S *= Xn["SPY"][d] / Cn["SPY"][d - 1]
            B *= (1 + c[d]) if f == CASSA else Xn[f][d] / Cn[f][d - 1]
        nuovo = scelti[d - ritardo]
        mese = d > inizio and cal[d].month != cal[d - 1].month
        if nuovo != f or (w > 0 and mese):
            tot, k = S + B, 0.0
            for _ in range(50):
                S2 = w * (tot - k) if (w > 0 and mese) else S
                B2 = tot - k - S2
                mov = [("SPY", S2 - S)] + ([(f, B2 - B)] if nuovo == f else [(f, -B), (nuovo, B2)])
                k2 = sum(abs(v) * costo(s) + (max(0.0, -v) * SEC if s != CASSA else 0.0) for s, v in mov)
                if abs(k2 - k) < 1e-16:
                    k = k2
                    break
                k = k2
            S2 = w * (tot - k) if (w > 0 and mese) else S
            S, B = S2, tot - k - S2
            k_tot += k
            f = nuovo
        S *= Cn["SPY"][d] / Xn["SPY"][d]
        if f != CASSA:
            B *= Cn[f][d] / Xn[f][d]
        out[cal[d]] = (S + B) / e0 - 1
        tenuto[cal[d]] = f
        costi_giorno[cal[d]] = k_tot / e0
    return pd.Series(out), pd.Series(tenuto), pd.Series(costi_giorno)


# ------------------------------------------------------------------ misure
def annuo(x):
    x = np.asarray(x, float)
    return float(np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x, float))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def durata_discesa(x: pd.Series):
    eq = pd.Series(np.cumprod(1 + x.to_numpy(float)), index=x.index)
    picco = eq.cummax()
    sotto = eq < picco * (1 - 1e-12)
    lungo, cur, ini, best = 0, 0, None, (None, None)
    for g, s in sotto.items():
        if s:
            cur += 1
            ini = ini or g
            if cur > lungo:
                lungo, best = cur, (ini, g)
        else:
            cur, ini = 0, None
    fondo = (eq / picco - 1).idxmin()
    inizio = eq.loc[:fondo].idxmax()
    dopo = eq.loc[fondo:]
    rec = dopo[dopo >= eq.loc[inizio]].index
    return {"giorni_sotto_il_massimo_piu_lungo": int(lungo), "da": str(best[0].date()) if best[0] is not None else None,
            "a": str(best[1].date()) if best[1] is not None else None, "picco_della_discesa_max": str(inizio.date()),
            "fondo": str(fondo.date()), "recupero": str(rec[0].date()) if len(rec) else "non recuperata nel periodo"}


def esame(x: pd.Series, spy: pd.Series, c: pd.Series) -> dict:
    e = E.esame(x, spy.reindex(x.index), contanti=c.reindex(x.index))
    iv = e["in_vigore"]
    z = x - c.reindex(x.index)
    comp = {int(a): float((1 + g).prod() - 1) for a, g in z.groupby(z.index.year)}
    t_tetto = e["misure"]["sharpe"] * math.sqrt(len(z) * min(1.0, iv["rapporto"]) / 252)
    return {"annuo": round(annuo(x), 4), "discesa": round(discesa(x), 4), "sharpe_oltre_contanti": round(e["misure"]["sharpe"], 3),
            "t_robusto": round(iv["t_robusto"], 2), "t_col_tetto": round(t_tetto, 2), "rapporto": round(iv["rapporto"], 3),
            "prob_batte_spy": round(e["confronto_spy"]["probabilita_di_battere_lo_spy"], 3),
            "sharpe_spy": round(e["confronto_spy"]["misure"]["sharpe"], 3),
            "anni_non_positivi_somma": e["esame"]["anni_non_positivi"],
            "anni_non_positivi_composto": [a for a, v in sorted(comp.items()) if not v > 0],
            "anno_2018_composto_oltre_contanti": round(comp.get(2018, float("nan")), 4),
            "passa_esame": e["esame"]["passa_esame_e_confronto"],
            "criterio": bool(annuo(x) > annuo(spy.reindex(x.index)) and discesa(x) >= discesa(spy.reindex(x.index)))}


def fetta(x, a=2016, b=2024):
    return x[(x.index.year >= a) & (x.index.year <= b)]


# ------------------------------------------------------------------ principale
def principale():
    R = {}
    C, O, grezzo, fatt = leggi_yahoo()
    cal = C.index
    c = contanti_giornalieri(cal)
    cn = c.to_numpy()
    spy = C["SPY"].pct_change()
    i2012, i2016 = int(cal.searchsorted(pd.Timestamp("2012-01-01"))), int(cal.searchsorted(pd.Timestamp("2016-01-01")))
    salvati = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    seg_salvati = pd.read_csv(RIS / "segnali.csv", index_col=0, parse_dates=True)

    # (1) programma della prova rilanciato in memoria
    Cp, Op, sc = P.prepara()
    notte, giorno = P.rendimenti(Cp, Op)
    rif = {}
    for nome, (w, regole, tardi) in P.VARIANTI.items():
        x = P.simula(cal, notte, giorno, cn, sc["1545" if tardi else regole], i2016 if tardi else i2012, w, tardi)[0]
        rif[nome] = float(np.nanmax(np.abs(x.to_numpy() - salvati[nome].reindex(x.index).to_numpy())))
    R["1_rilancio_programma_max_scarto"] = rif

    # (2) segnali e conto del revisore
    mie = {r: segnali(C, regole=r) for r in ("base", "senza_uvxy", "senza_leva")}
    R["2_segnali_diversi_dal_salvato_dal_2012"] = {r: int((pd.Series(mie[r], index=cal).loc["2012":] != seg_salvati[r]).sum()) for r in mie}
    serie = {}
    for nome, w, reg in (("V1", 0.0, "base"), ("V3", 0.5, "base"), ("V4", 0.0, "senza_uvxy"), ("V5", 0.75, "base"), ("V6", 0.0, "senza_leva")):
        x, ten, kk = conto(cal, C, O, mie[reg], i2012, w, cont=cn)
        serie[nome] = (x, ten, kk)
    R["2_conto_revisore_max_scarto_2016_2024"] = {n: float(np.abs(fetta(serie[n][0]) - fetta(salvati[n])).max()) for n in serie}
    v1, ten1, k1 = serie["V1"]
    v3, ten3, k3 = serie["V3"]
    R["2_esame"] = {n: esame(fetta(serie[n][0]), spy, c) for n in serie}
    R["2_esame_fette_V3"] = {f"{a}-{b}": esame(fetta(v3, a, b), spy, c) for a, b in ((2016, 2021), (2022, 2024), (2012, 2015))}
    R["2_esame_fette_V1"] = {f"{a}-{b}": esame(fetta(v1, a, b), spy, c) for a, b in ((2016, 2021), (2022, 2024))}
    R["2_spy"] = {"annuo": round(annuo(fetta(spy)), 4), "discesa": round(discesa(fetta(spy)), 4)}

    # (4) sensibilità ±10% e ±20%, un parametro alla volta (V1 e V3, 2016-2024)
    sens = {}
    for k, v0 in BASE.items():
        for m in (0.8, 0.9, 1.1, 1.2):
            v = v0 * m
            if k in ("n", "lunga", "corta"):
                v = int(round(v))
            s = segnali(C, {k: v})
            r3 = esame(fetta(conto(cal, C, O, s, i2012, 0.5, cont=cn)[0]), spy, c)
            r1 = esame(fetta(conto(cal, C, O, s, i2012, 0.0, cont=cn)[0]), spy, c)
            sens[f"{k}={v}"] = {"V3": {q: r3[q] for q in ("annuo", "discesa", "sharpe_oltre_contanti", "t_robusto", "prob_batte_spy",
                                                          "anni_non_positivi_somma", "passa_esame", "criterio")},
                                "V1": {q: r1[q] for q in ("annuo", "discesa", "sharpe_oltre_contanti", "passa_esame")}}
    # tutte le soglie dell'RSI insieme (alte e basse spostate dello stesso numero di punti) e le due medie insieme
    for dp in (-8, -4, 4, 8):
        s = segnali(C, {"alto_t": 79 + dp, "alto_s": 80 + dp, "basso_t": 31 + dp, "basso_spy": 30 + dp})
        r3 = esame(fetta(conto(cal, C, O, s, i2012, 0.5, cont=cn)[0]), spy, c)
        sens[f"soglie_rsi_{dp:+d}_punti"] = {"V3": {q: r3[q] for q in ("annuo", "discesa", "sharpe_oltre_contanti", "t_robusto",
                                                                     "prob_batte_spy", "anni_non_positivi_somma", "passa_esame", "criterio")}}
    for m in (0.8, 0.9, 1.1, 1.2):
        s = segnali(C, {"lunga": int(round(200 * m)), "corta": int(round(20 * m)), "n": int(round(10 * m))})
        r3 = esame(fetta(conto(cal, C, O, s, i2012, 0.5, cont=cn)[0]), spy, c)
        sens[f"finestre_tutte_x{m}"] = {"V3": {q: r3[q] for q in ("annuo", "discesa", "sharpe_oltre_contanti", "t_robusto", "prob_batte_spy",
                                                                   "anni_non_positivi_somma", "passa_esame", "criterio")}}
    R["4_sensibilita"] = sens

    # (5) ora dell'ordine
    ore = {}
    sb = mie["base"]
    for nome, X, rit in (("apertura_t+1", O, 1), ("chiusura_t+1", C, 1), ("apertura_t+2", O, 2)):
        for v, w in (("V1", 0.0), ("V3", 0.5)):
            ore[f"{v}_{nome}"] = esame(fetta(conto(cal, C, X, sb, i2012, w, rit, cont=cn)[0]), spy, c)
    if F1545.exists():
        m = pd.read_csv(F1545, parse_dates=["data"])
        p = m.pivot(index="data", columns="simbolo", values="prezzo").reindex(cal)
        mancano = {s: int(p[s].loc["2016":].isna().sum()) for s in p.columns}
        X15 = C.copy()
        for s in p.columns:
            X15[s] = (p[s] * fatt[s]).fillna(C[s])      # giorno senza barra: ordine alla chiusura (contato in `mancano`)
        for v, w in (("V1", 0.0), ("V3", 0.5)):
            ore[f"{v}_15:45_t+1"] = esame(fetta(conto(cal, C, X15, sb, i2016, w, 1, cont=cn)[0]), spy, c)
        ore["giorni_2016_2024_senza_barra_15_30"] = mancano
        # controllo del file della prova (5 fondi) contro lo scarico del revisore
        mp = pd.read_csv(DATI / "alpaca_1545.csv", parse_dates=["data"]).pivot(index="data", columns="simbolo", values="prezzo")
        com = [s for s in mp.columns if s in p.columns]
        diff = (mp[com] / p[com].reindex(mp.index) - 1).abs()
        ore["file_prova_1545_contro_revisore"] = {"max_scarto": float(np.nanmax(diff.to_numpy())),
                                                   "giorni_diversi_oltre_1e-6": int((diff > 1e-6).sum().sum())}
    R["5_ora_ordine"] = ore

    # (6) costi
    cs = {}
    for mlt in (2.0, 3.0, 5.0, 10.0):
        cs[f"x{mlt:g}"] = {v: esame(fetta(conto(cal, C, O, sb, i2012, w, 1, mlt, cont=cn)[0]), spy, c) for v, w in (("V1", 0.0), ("V3", 0.5))}
    # pareggio: costo per lato sui fondi della base al quale V3 ha la stessa probabilità 0,80 contro lo SPY
    lo, hi = 1.0, 200.0
    for _ in range(25):
        mid = (lo + hi) / 2
        pr = esame(fetta(conto(cal, C, O, sb, i2012, 0.5, 1, mid, cont=cn)[0]), spy, c)["prob_batte_spy"]
        lo, hi = (mid, hi) if pr >= 0.80 else (lo, mid)
    cs["V3_pareggio_prob_0_80_costo_per_lato"] = round(0.0005 * lo, 5)
    cs["V3_costi_anno_regole"] = round(float(fetta(k3).sum() / (len(fetta(k3)) / 252)), 5)
    R["6_costi"] = cs

    # (7) Alpaca come fonte dei rendimenti (segnali di Yahoo; poi anche segnali di Alpaca dal 2017)
    Ca, Oa = leggi_alpaca(cal)
    j = cal.get_loc(Ca.index[0])
    Cm, Om = C.copy(), O.copy()
    Cm.loc[Ca.index] = Ca.values
    Om.loc[Oa.index] = Oa.values
    al = {}
    for v, w in (("V1", 0.0), ("V3", 0.5)):
        al[f"{v}_rendimenti_alpaca"] = esame(fetta(conto(cal, Cm, Om, sb, j, w, cont=cn)[0]), Cm["SPY"].pct_change(), c)
    sa = segnali(Ca)
    sm = sb.copy()
    k17 = cal.get_loc(Ca.index[Ca.index >= "2017-01-01"][0])
    sm[k17:] = sa[k17 - j:]
    al["segnali_alpaca_diversi_dal_2017"] = int((sm[k17:] != sb[k17:]).sum())
    al["V3_segnali_e_rendimenti_alpaca"] = esame(fetta(conto(cal, Cm, Om, sm, j, 0.5, cont=cn)[0]), Cm["SPY"].pct_change(), c)
    R["7_alpaca"] = al

    # (8) concentrazione, operazioni, fondi, clima, discesa
    x3 = fetta(v3)
    lg = np.log1p(x3)
    mesi = (1 + x3).groupby(x3.index.to_period("M")).prod() - 1
    top5 = lg.nlargest(5)
    top3m = np.log1p(mesi).nlargest(3)
    conc = {"V3_quota_guadagno_5_giorni_migliori": round(float(top5.sum() / lg.sum()), 3),
            "V3_5_giorni_migliori": {str(g.date()): round(float(np.expm1(v)), 4) for g, v in top5.items()},
            "V3_annuo_senza_5_giorni_migliori": round(annuo(x3.drop(top5.index)), 4),
            "V3_quota_guadagno_3_mesi_migliori": round(float(top3m.sum() / lg.sum()), 3),
            "V3_3_mesi_migliori": {str(k): round(float(np.expm1(v)), 4) for k, v in top3m.items()},
            "V3_annuo_senza_3_mesi_migliori": round(float(np.prod(1 + mesi.drop(top3m.index)) ** (12 / (len(mesi) - 3)) - 1), 4),
            "SPY_annuo_stessi_giorni": round(annuo(fetta(spy)), 4)}
    x1 = fetta(v1)
    lg1 = np.log1p(x1)
    conc["V1_quota_guadagno_5_giorni_migliori"] = round(float(lg1.nlargest(5).sum() / lg1.sum()), 3)
    R["8_concentrazione"] = conc
    # operazioni della base (V1): entrata e uscita all'apertura, costi compresi
    t1 = fetta(ten1)
    cambi = t1.index[(t1 != t1.shift(1))]
    ops = []
    for a, b in zip(cambi, list(cambi[1:]) + [None]):
        f = t1.loc[a]
        ia, ib = cal.get_loc(a), (cal.get_loc(b) if b is not None else None)
        prezzo_fine = O[f].iloc[ib] if ib is not None else C[f].iloc[-1]
        lordo = prezzo_fine / O[f].iloc[ia] - 1
        cst = 0.0002 if f in ("SPY", "QQQ") else 0.0005
        netto = (1 + lordo) * (1 - cst - SEC) / (1 + cst) - 1
        ops.append({"fondo": f, "entrata": str(a.date()), "giorni": (ib if ib is not None else len(cal)) - ia, "netto": netto})
    ops = pd.DataFrame(ops)
    vinc, perd = ops.loc[ops.netto > 0, "netto"].sum(), -ops.loc[ops.netto <= 0, "netto"].sum()
    per_fondo = ops.groupby("fondo").agg(operazioni=("netto", "size"), vinte=("netto", lambda s: int((s > 0).sum())),
                                         somma_log=("netto", lambda s: float(np.log1p(s).sum())), media=("netto", "mean"))
    uvxy = ops[ops.fondo == "UVXY"].sort_values("netto", ascending=False)
    R["8_operazioni_V1"] = {"numero": int(len(ops)), "per_anno": round(len(ops) / 9, 1), "vinte": round(float((ops.netto > 0).mean()), 3),
                            "profit_factor": round(float(vinc / perd), 2), "media_per_operazione": round(float(ops.netto.mean()), 4),
                            "costo_per_operazione_andata_ritorno": round(2 * 0.0005 + SEC, 5),
                            "per_fondo": {f: {k: (round(v, 4) if isinstance(v, float) else int(v)) for k, v in r.items()} for f, r in per_fondo.iterrows()},
                            "uvxy_migliori_5": uvxy.head(5).assign(netto=lambda d: d.netto.round(4)).to_dict("records"),
                            "uvxy_peggiori_3": uvxy.tail(3).assign(netto=lambda d: d.netto.round(4)).to_dict("records"),
                            "uvxy_somma_log_senza_le_2_migliori": round(float(np.log1p(uvxy.netto.iloc[2:]).sum()), 3),
                            "tecl_migliori_3": ops[ops.fondo == "TECL"].nlargest(3, "netto").assign(netto=lambda d: d.netto.round(4)).to_dict("records")}
    # V3 senza i due episodi migliori di UVXY: al loro posto TQQQ (lettura, non variante)
    sb2 = sb.copy()
    tolti = []
    for _, r in uvxy.head(2).iterrows():
        ia = cal.get_loc(pd.Timestamp(r["entrata"]))
        for q in range(ia - 1, ia - 1 + r["giorni"]):
            if sb2[q] == "UVXY":
                sb2[q] = "TQQQ"
        tolti.append(r["entrata"])
    R["8_V3_due_migliori_uvxy_in_tqqq"] = {"episodi": tolti, **{k: v for k, v in esame(fetta(conto(cal, C, O, sb2, i2012, 0.5, cont=cn)[0]), spy, c).items()
                                                                 if k in ("annuo", "discesa", "sharpe_oltre_contanti", "t_robusto", "prob_batte_spy",
                                                                          "anni_non_positivi_somma", "passa_esame")}}
    # clima: mese con SPY sopra +2% = rialzo, sotto -2% = ribasso, il resto laterale (definizione del revisore)
    sm_ = (1 + fetta(spy)).groupby(fetta(spy).index.to_period("M")).prod() - 1
    clima = pd.cut(sm_, [-np.inf, -0.02, 0.02, np.inf], labels=["ribasso", "laterale", "rialzo"])
    R["8_clima_V3_mensile"] = {str(k): {"mesi": int((clima == k).sum()), "V3_media_mese": round(float(mesi[clima == k].mean()), 4),
                                        "SPY_media_mese": round(float(sm_[clima == k].mean()), 4),
                                        "V3_mesi_positivi": round(float((mesi[clima == k] > 0).mean()), 3)} for k in ("rialzo", "laterale", "ribasso")}
    R["8_per_anno_V3_conto"] = {int(a): round(float((1 + g).prod() - 1), 4) for a, g in x3.groupby(x3.index.year)}
    R["8_discesa_V3"] = durata_discesa(x3)
    R["8_discesa_V1"] = durata_discesa(x1)
    R["8_giorno_peggiore"] = {"V1": [str(x1.idxmin().date()), round(float(x1.min()), 4)], "V3": [str(x3.idxmin().date()), round(float(x3.min()), 4)]}
    R["8_quote_giorni_V3_base"] = {k: round(float(v), 4) for k, v in fetta(ten3).value_counts(normalize=True).items()}

    # (8b) senza il 2020 (l'anno che domina secondo la pagina della fonte citata nelle regole): giorni del 2020 tolti
    for v, x in (("V1", fetta(v1)), ("V3", x3)):
        y = x[x.index.year != 2020]
        R[f"8_{v}_senza_2020"] = {q: w for q, w in esame(y, spy, c).items() if q in ("annuo", "discesa", "sharpe_oltre_contanti", "t_robusto",
                                                                                   "prob_batte_spy", "sharpe_spy", "passa_esame")}

    # (9) controllo a caso riletto
    cc = {}
    for v in ("V1", "V3"):
        d = pd.read_csv(RIS / f"controllo_a_caso_{v}.csv")
        cc[v] = {"casi": len(d), "sharpe_mediana": round(float(d.sharpe.median()), 3), "sharpe_p95": round(float(d.sharpe.quantile(0.95)), 3),
                 "discesa_mediana": round(float(d.discesa.median()), 3)}
    R["9_controllo_a_caso"] = cc
    ESITO.write_text(json.dumps(R, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return R


if __name__ == "__main__":
    R = principale()
    print("rilancio", {k: f"{v:.1e}" for k, v in R["1_rilancio_programma_max_scarto"].items()})
    print("conto revisore", {k: f"{v:.1e}" for k, v in R["2_conto_revisore_max_scarto_2016_2024"].items()}, "segnali diversi",
          R["2_segnali_diversi_dal_salvato_dal_2012"])
    for n in ("V1", "V3"):
        e = R["2_esame"][n]
        print(n, e["annuo"], e["discesa"], e["sharpe_oltre_contanti"], e["t_robusto"], e["t_col_tetto"], e["prob_batte_spy"],
              e["anni_non_positivi_somma"], e["anni_non_positivi_composto"], e["passa_esame"], e["criterio"])
    print("ore", {k: (v["sharpe_oltre_contanti"], v["annuo"], v["passa_esame"]) for k, v in R["5_ora_ordine"].items() if isinstance(v, dict) and "annuo" in v})

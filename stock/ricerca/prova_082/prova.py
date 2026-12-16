"""Prova 82: i settori che anticipano il mercato decidono la quota di SPY ogni mese. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_082.prova --controllo  # solo date e righe dei dati (risultati/controllo_dati.md): nessun rendimento di strategia
    python3 -m stock.ricerca.prova_082.prova              # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_082.prova --prova      # come sopra senza registrare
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
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p82"
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "0ec221d"
INIZIO, FINE = "2016-01-04", "2024-12-31"
GIORNI = 252
COMM, SCARTO, SCARTO_BASSO, SEC = 0.0005, 0.0002, 0.0001, 0.0000206     # SEC = tassa sulle vendite come nella prova 67
PREST, PREST_ALTI = 0.01, (0.0, 0.03)
SFASAMENTO = 252
N_SCONTO = 8
N_REGISTRATE = 4973                                    # righe di tutti i varianti.csv delle prove 1-79 (conto del 16/12/2026, VERIFICA.md)
N_ALTRI = {"N=6": 6, "N=79": 79, f"N={N_REGISTRATE}": N_REGISTRATE}
SCALA = "giorni di borsa; segnale all'ultimo giorno di borsa del mese (chiusure fino a quel giorno), ordine all'apertura del giorno dopo; conto su 252 giorni"
SETTORI = ["XLE", "KBE", "IYR", "IYT", "XRT", "XME"]
DUE = ["XLE", "XME"]
DIFENSIVI = ["XLP", "XLU", "XLV"]
VARIANTI = {"V1": "base dentro o fuori (6 settori, 21 giorni)", "V2": "lungo e corto: quota = voto V da -1 a +1", "V3": "solo petrolio e metalli (XLE, XME)",
            "V4": "orizzonte 42 giorni", "V5": "controllo: settori difensivi XLP, XLU, XLV", "V6": "placebo: voto di 252 giorni di borsa prima"}
CONTROLLI = ("V5", "V6")
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto8", "prob_N6", "prob_N79",
           "prob_battere_spy", "prob_battere_placebo", "prob_battere_controllo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ segnale
def rendimento_settore(adj: pd.Series, L: int) -> pd.Series:
    """Chiusura aggiustata di oggi su quella di L giorni di borsa prima, meno 1 (solo dati fino a oggi)."""
    return adj / adj.shift(L) - 1.0


def segni(adj: pd.DataFrame, L: int) -> pd.DataFrame:
    """+1 se il rendimento a L giorni e' > 0 (stretto), -1 altrimenti; NaN se non calcolabile."""
    r = adj.apply(lambda s: rendimento_settore(s, L))
    return pd.DataFrame(np.where(r.isna(), np.nan, np.where(r > 0, 1.0, -1.0)), index=adj.index, columns=adj.columns)


def quota_positivi(adj: pd.DataFrame, cols: list[str], L: int) -> pd.Series:
    s = segni(adj[cols], L)
    q = (s > 0).mean(axis=1).astype(float)
    return q.where(s.notna().all(axis=1))


def quota_voto(adj: pd.DataFrame, cols: list[str], L: int) -> pd.Series:
    s = segni(adj[cols], L)
    return s.mean(axis=1).where(s.notna().all(axis=1))


def quote_variante(nome: str, adj: pd.DataFrame) -> pd.Series:
    """Quota di SPY decisa ogni giorno (si usa solo agli ultimi giorni di borsa del mese)."""
    if nome == "V1":
        return quota_positivi(adj, SETTORI, 21)
    if nome == "V2":
        return quota_voto(adj, SETTORI, 21)
    if nome == "V3":
        return quota_positivi(adj, DUE, 21)
    if nome == "V4":
        return quota_positivi(adj, SETTORI, 42)
    if nome == "V5":
        return quota_positivi(adj, DIFENSIVI, 21)
    if nome == "V6":
        return quota_positivi(adj, SETTORI, 21).shift(SFASAMENTO)       # il voto di 252 giorni di borsa prima
    raise ValueError(nome)


def fine_mese(cal: pd.DatetimeIndex) -> np.ndarray:
    s = pd.Series(np.arange(len(cal)), index=cal)
    return s.groupby([cal.year, cal.month]).last().to_numpy()


# ------------------------------------------------------------------ simulazione
def simula(cal, spy: pd.DataFrame, c: pd.Series, q_dec: pd.Series, inizio_i: int | None = None, scarto: float = SCARTO, prestito: float = PREST) -> dict:
    """Le quote decise al fine mese i valgono dall'apertura di i+1. Giorno j: parte notturna (chiusura j-1 -> apertura j) con la quota vecchia, parte di giornata
    con la quota nuova; contanti sulla quota non investita (1 - q, anche con il corto: il ricavato rende i contanti) a fine giornata, prestito sul corto;
    costi (commissione + scarto per lato, tassa SEC sul venduto) sul valore scambiato all'apertura."""
    n = len(cal)
    fm = [i for i in fine_mese(cal) if i + 1 < n and np.isfinite(q_dec.iloc[i])]
    if inizio_i is not None:
        fm = [i for i in fm if i >= inizio_i]
    if not fm:
        raise ValueError("nessuna decisione calcolabile")
    ao = spy["Open"] * spy["AdjClose"] / spy["Close"]
    s_on = (ao / spy["AdjClose"].shift(1) - 1).to_numpy(float)
    s_id = (spy["AdjClose"] / ao - 1).to_numpy(float)
    cc = c.to_numpy(float)
    ordini = {i + 1: (float(q_dec.iloc[i]), cal[i]) for i in fm}
    q = None
    rend = np.full(n, np.nan); qq = np.full(n, np.nan)
    cambi = []
    for j in range(fm[0] + 1, n):
        q_prev = q
        if j in ordini:
            qn, _ = ordini[j]
            if q is None:
                q_prev = qn                                      # partenza: nessun costo
            if qn != q_prev:
                cambi.append(j)
            q = qn
        if q is None:
            continue
        if q_prev is None:
            q_prev = q
        r = q_prev * s_on[j] + q * s_id[j]
        r += (1.0 - q) * cc[j]
        r -= max(-q, 0.0) * prestito / GIORNI
        d = q - q_prev
        r -= (COMM + scarto) * abs(d) + SEC * max(-d, 0.0)
        rend[j], qq[j] = r, q
    idx = pd.DatetimeIndex(cal)
    return {"rend": pd.Series(rend, index=idx).dropna(), "q": pd.Series(qq, index=idx).dropna(), "cambi": [idx[j] for j in cambi],
            "ordini": {idx[j]: v[0] for j, v in ordini.items()}}


# ------------------------------------------------------------------ dati
def leggi_fondo(s: str) -> pd.DataFrame:
    return vault.taglia(pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True))


def carica():
    spy = pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True).rename(columns={"Adj Close": "AdjClose"})
    spy = vault.taglia(spy[spy.index >= "2005-01-01"])[["Open", "Close", "AdjClose"]]
    cal = spy.index
    adj = pd.DataFrame({s: leggi_fondo(s)["AdjClose"].reindex(cal) for s in SETTORI + DIFENSIVI})
    return cal, spy, adj


# ------------------------------------------------------------------ misure
def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (GIORNI / len(x)) - 1) if len(x) else float("nan")


def mensili(x: pd.Series, anno: int) -> dict:
    s = x[x.index.year == anno]
    return {int(m): composto(g) for m, g in s.groupby(s.index.month)}


def statistiche_cambi(sim: dict, spy_r: pd.Series, ini: str, fin: str) -> dict:
    x = sim["rend"]
    cambi = [d for d in sim["cambi"] if ini <= str(d.date()) <= fin]
    anni = (pd.Timestamp(fin) - pd.Timestamp(ini)).days / 365.25
    qs = sim["q"][(sim["q"].index >= ini) & (sim["q"].index <= fin)]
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
            "guadagno_medio_per_cambio_vs_spy": float(np.mean(gu)) if gu else float("nan"), "quota_giorni_sotto_100": float((qs < 1.0).mean())}


def settore_da_solo(adj: pd.DataFrame, spy: pd.DataFrame, cal, s: str, ini: str, fin: str) -> dict:
    """Quanto predice un settore: media del rendimento dello SPY (aperture aggiustate, dall'ordine al successivo) dopo un segno + meno dopo un segno -."""
    sg = segni(adj[[s]], 21)[s]
    ao = (spy["Open"] * spy["AdjClose"] / spy["Close"]).to_numpy(float)
    ac = spy["AdjClose"].to_numpy(float)
    n = len(cal)
    fm = [i for i in fine_mese(cal) if i + 1 < n and np.isfinite(sg.iloc[i]) and ini <= str(cal[i].date()) <= fin]
    su, giu = [], []
    for k, i in enumerate(fm):
        fine_i = (fm[k + 1] + 1) if k + 1 < len(fm) else None
        if fine_i is None:
            nxt = [m for m in fine_mese(cal) if m > i]
            fine_i = (nxt[0] + 1) if nxt and nxt[0] + 1 < n else None
        if fine_i is None:
            continue
        (su if sg.iloc[i] > 0 else giu).append(ao[fine_i] / ao[i + 1] - 1)
    d = (np.mean(su) - np.mean(giu)) if su and giu else float("nan")
    return {"mesi_segno_piu": len(su), "mesi_segno_meno": len(giu), "spy_dopo_piu": float(np.mean(su)) if su else float("nan"),
            "spy_dopo_meno": float(np.mean(giu)) if giu else float("nan"), "differenza": float(d), "predice_con_segno_positivo": bool(d > 0)}


def valuta(nome, x, c, spy_r, tutti, placebo_x, controllo_x) -> dict:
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
    prob = lambda xs: E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=E.misure(xs - c.reindex(xs.index))["sharpe"]) if xs is not None else float("nan")
    p_pla, p_ctl = prob(placebo_x), prob(controllo_x)
    neg = ex["esame"]["anni_non_positivi"]
    spy_anni = E.per_anno(spy_r - c.reindex(spy_r.index))[0]
    neg_senza_scusa = [a for a in neg if not ex["per_anno"][a] > spy_anni.get(a, -9)]
    controllo = nome in CONTROLLI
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
        if not p_spy >= E.SOGLIA_PROBABILITA:
            motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
        if not p_pla >= E.SOGLIA_PROBABILITA:
            motivi.append(f"non batte il placebo V6 ({p_pla:.2f})")
        if not p_ctl >= E.SOGLIA_PROBABILITA:
            motivi.append(f"non batte il controllo V5 ({p_ctl:.2f})")
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": annuo(x), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto8": p8, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy, "lettura_larga_sharpe_e_discesa": bool(sharpe_sopra and dd_meno),
            "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": annuo(spy_r), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "prob_battere_placebo": p_pla, "prob_battere_controllo": p_ctl, "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"],
            "anni_non_positivi": neg, "anni_negativi_lettura_larga_senza_scusa": neg_senza_scusa, "motivi": motivi, "passa": (not motivi) and not controllo, "controllo": controllo}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 82, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto8": _f(r["prob_sconto8"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N79": _f(r["prob_altri_N"]["N=79"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "prob_battere_controllo": _f(r["prob_battere_controllo"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non conta fra le varianti da giudicare)" if r["controllo"] else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    return riga


# ------------------------------------------------------------------ controllo dei dati e corsa
def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, spy, adj = carica()
    righe = ["# Prova 82: controllo dei dati (solo date, righe, buchi; nessun rendimento di strategia)", "",
             f"SPY (dati/SPY.csv, dal 2005): {len(spy)} giorni, {cal[0].date()} - {cal[-1].date()}, buchi 0 (colonne Open, Close, Adj Close senza valori mancanti: {int(spy.isna().sum().sum())})", "",
             "fondo | prima data | righe Yahoo | giorni di SPY senza prezzo dopo la prima data | valori <= 0 | salto massimo di un giorno (controllo di spezzamenti)"]
    for s in SETTORI + DIFENSIVI:
        d = leggi_fondo(s)
        cal_s = cal[cal >= d.index[0]]
        salto = float(d["AdjClose"].pct_change().abs().max())
        righe.append(f"{s} | {d.index[0].date()} | {len(d)} | {len(cal_s.difference(d.index))} | {int((d['AdjClose'] <= 0).sum())} | {salto*100:.1f}%")
    fm = fine_mese(cal)
    prima = {n: next((cal[i] for i in fm if np.isfinite(quote_variante(n, adj).iloc[i])), None) for n in VARIANTI}
    righe += ["", "Primo fine mese con il voto calcolabile, per variante: " + "; ".join(f"{n} {str(d.date()) if d is not None else '-'}" for n, d in prima.items()),
              "Prima decisione comune a tutte le varianti: " + str(max(d for d in prima.values() if d is not None).date()),
              f"Date: nessun giorno dopo il {FINE} (vault)."]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, spy, adj = carica()
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    spy_r = spy["AdjClose"].pct_change()
    quote = {n: quote_variante(n, adj) for n in VARIANTI}
    fm = fine_mese(cal)
    prima = min(i for i in fm if all(np.isfinite(q.iloc[i]) for q in quote.values()))
    sims, fall = {}, {}
    for n in VARIANTI:
        try:
            sims[n] = simula(cal, spy, c, quote[n], inizio_i=prima)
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
            ris[n] = valuta(n, xi[n], c_i, spy_i, tutti, xi.get("V6") if n != "V6" else None, xi.get("V5") if n != "V5" else None)
        except Exception as e:
            errori[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    accanto = {}
    for n in ok:
        s = sims[n]
        x = s["rend"]
        accanto[n] = {"cambi_2016_2024": statistiche_cambi(s, spy_r, INIZIO, FINE), "cambi_2007_2015": statistiche_cambi(s, spy_r, "2000-01-01", "2015-12-31")}
        a = x[x.index <= "2015-12-31"]
        b = c[c.index <= "2015-12-31"]
        xs = a - b.reindex(a.index)
        sp = spy_r[(spy_r.index >= a.index[0]) & (spy_r.index <= "2015-12-31")]
        sps = sp - c.reindex(sp.index)
        accanto[n]["2006_2015"] = {"da": str(a.index[0].date()), "sharpe_oltre": E.sharpe(xs), "annuo_composto_oltre": E.misure(xs)["annuo_composto"], "discesa": E.misure(xs)["discesa_max"],
                                   "spy_sharpe_oltre": E.sharpe(sps), "spy_annuo_composto_oltre": E.misure(sps)["annuo_composto"], "spy_discesa": E.misure(sps)["discesa_max"]}
        accanto[n]["anni"] = {int(y): composto(x[x.index.year == y]) for y in (2008, 2018, 2020, 2021, 2022)}
    accanto["SPY"] = {"anni": {int(y): composto(spy_r[spy_r.index.year == y]) for y in (2008, 2018, 2020, 2021, 2022)}}
    righe_mesi = []
    for y in (2018, 2020, 2021, 2022):
        for n in ok + ["SPY"]:
            mm = mensili(spy_r[spy_r.index >= INIZIO] if n == "SPY" else xi[n], y)
            righe_mesi.append({"variante": n, "anno": y, **{f"m{m:02d}": round(v, 5) for m, v in mm.items()}})
    pd.DataFrame(righe_mesi).to_csv(RIS / "mesi.csv", index=False)
    # i costi e il prestito accanto (non giudicati, non registrati fra le varianti)
    cost = []
    for n in ok:
        for etich, kw in (("scarto 0,01%", {"scarto": SCARTO_BASSO}), ("prestito 0%", {"prestito": 0.0}), ("prestito 3%", {"prestito": 0.03})):
            sm = simula(cal, spy, c, quote[n], inizio_i=prima, **kw)
            xs = sm["rend"][sm["rend"].index >= INIZIO]
            cost.append({"variante": n, "caso": etich, "sharpe": E.sharpe(xs - c_i.reindex(xs.index)), "annuo_composto_oltre": E.misure(xs - c_i.reindex(xs.index))["annuo_composto"]})
    pd.DataFrame(cost).to_csv(RIS / "costi_accanto.csv", index=False)
    # ogni settore da solo
    soli = []
    for s in SETTORI:
        for ini, fin, nm in ((INIZIO, FINE, "2016-2024"), ("2000-01-01", "2015-12-31", "2006-2015")):
            soli.append({"settore": s, "periodo": nm, **settore_da_solo(adj, spy, cal, s, ini, fin)})
    pd.DataFrame(soli).to_csv(RIS / "settori_da_soli.csv", index=False)
    pd.DataFrame({n: xi[n] for n in ok}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "accanto": accanto, "errori": errori, "prima_decisione": str(cal[prima].date())}, indent=1, ensure_ascii=False, default=str),
                                       encoding="utf-8")
    for n in VARIANTI:
        par = {"descrizione": VARIANTI[n], "commissione": COMM, "scarto": SCARTO, "prestito_corto": PREST, "N_sconto": N_SCONTO}
        if n in ris:
            if registrare:
                registra(riga_da(n, par, ris[n], len(sims[n]["cambi"])))
        elif registrare:
            registra(riga_da(n, par, None, 0, errori.get(n, "?")))
    for n, r in ris.items():
        print(f"{n}: sharpe {r['sharpe']:.2f} annuo oltre {r['annuo_composto_oltre']*100:.1f}% (conto {r['annuo_composto_conto']*100:.1f}%) dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
              f"p8 {r['prob_sconto8']:.2f} spy {r['prob_battere_spy']:.2f} placebo {r['prob_battere_placebo']:.2f} ctl {r['prob_battere_controllo']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")
    if ris:
        r0 = next(iter(ris.values()))
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% (conto {r0['annuo_composto_spy_conto']*100:.1f}%) dd {r0['discesa_spy']*100:.0f}%")
    print("errori", errori)


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)

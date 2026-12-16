"""Prova 83: il ciclo della Fed in settimane, SPY solo nelle settimane pari dopo la riunione. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_083.prova --controllo  # solo date e righe dei dati (risultati/controllo_dati.md): nessun rendimento
    python3 -m stock.ricerca.prova_083.prova              # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_083.prova --prova      # come sopra senza registrare
Seme del controllo a caso: 7. Dati fino al 31/12/2024 (vault).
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
from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
FILE_FOMC = QUI.parent / "prova_017" / "date_fomc.csv"
COMMIT_REGOLE = "3c7b824"
INIZIO, FINE = "2016-01-28", "2024-12-31"
GIORNI = 252
COSTO, SEC, PREST = 0.0001, 0.0000206, 0.01
SEME, N_SPOSTATI = 7, 1000
N_SCONTO = 7
N_ALTRI = {"N=6": 6, "N=82": 82, "N=4991": 4991}
SCALA = ("giorni di borsa; settimana k = giorni di calendario da A+7k-1 a A+7k+5 dalla riunione A; ordine alla chiusura dell'ultimo giorno di borsa "
         "prima della settimana, rendimento chiusura su chiusura; conto su 252 giorni")
VARIANTI = {"V1": "base: SPY nelle settimane pari, contanti nelle dispari", "V2": "lungo e corto: SPY +1 nelle pari, -1 nelle dispari",
            "V3": "QQQ come la base", "V4": "IWM come la base", "V5": "contrario (controllo): SPY solo nelle settimane dispari",
            "V6": "controllo a caso: 1.000 calendari spostati di 1-13 giorni (seme 7)"}
CONTROLLI = ("V5", "V6")
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto7", "prob_N6", "prob_N82",
           "prob_N4991", "prob_battere_spy", "percentile_spostati", "quota_a_mercato", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ calendario e quote
def settimana_del_ciclo(giorni, annunci) -> pd.Series:
    """k della settimana di ogni giorno di calendario: riunione piu' recente A con A-1 <= giorno, k = (giorno - (A-1)) // 7.
    Prima della prima riunione il conteggio continua all'indietro (k negativo, // arrotonda in basso)."""
    giorni = pd.DatetimeIndex(giorni)
    partenze = pd.DatetimeIndex(annunci).sort_values() - pd.Timedelta(days=1)
    pos = np.searchsorted(partenze.values, giorni.values, side="right") - 1
    pos = np.maximum(pos, 0)
    delta = (giorni.values.astype("datetime64[D]") - partenze.values[pos].astype("datetime64[D]")).astype(int)
    return pd.Series(delta // 7, index=giorni)


def quote(giorni, annunci, modo: str) -> pd.Series:
    """Quota SPY di ogni giorno: 'pari' = 1 nelle pari, 0 nelle dispari; 'lc' = +1 / -1; 'dispari' = 0 nelle pari, 1 nelle dispari."""
    k = settimana_del_ciclo(giorni, annunci)
    pari = (k % 2 == 0)
    if modo == "pari":
        return pari.astype(float)
    if modo == "lc":
        return pari.map({True: 1.0, False: -1.0})
    if modo == "dispari":
        return (~pari).astype(float)
    raise ValueError(modo)


def simula(ret: pd.Series, c: pd.Series, q: pd.Series, prestito: float = PREST) -> dict:
    """Giorno d: quota q_d; r = q*ret + (1-q)*contanti - prestito sul corto - costi del cambio q_d - q_{d-1} (ordine alla chiusura di d-1, costo scritto sul giorno d).
    Il primo giorno usa come quota prima quella del suo stesso calendario (nessun costo di partenza)."""
    idx = ret.index
    qv = q.reindex(idx).to_numpy(float)
    q_prev = np.concatenate([[qv[0]], qv[:-1]])
    d = qv - q_prev
    r = qv * ret.to_numpy(float) + (1.0 - qv) * c.reindex(idx).to_numpy(float)
    r = r - np.maximum(-qv, 0.0) * prestito / GIORNI
    r = r - COSTO * np.abs(d) - SEC * np.maximum(-d, 0.0)
    return {"rend": pd.Series(r, index=idx), "q": pd.Series(qv, index=idx), "cambi": int((np.abs(d) > 1e-12).sum())}


def spostamenti() -> np.ndarray:
    return np.random.default_rng(SEME).integers(1, 14, size=N_SPOSTATI)


# ------------------------------------------------------------------ dati
def annunci() -> pd.DatetimeIndex:
    d = pd.read_csv(FILE_FOMC, parse_dates=["annuncio"])
    return pd.DatetimeIndex(d.loc[d["tipo"] == "programmata", "annuncio"])


def fondo(s: str) -> pd.DataFrame:
    d = barre_alpaca(s, "1Day", "2016-01-01", FINE)
    d.index = d.index.tz_localize(None).normalize()
    d = vault.taglia(d)
    vault.controlla_serie(d)
    return d


def carica():
    f = {s: fondo(s) for s in ("SPY", "QQQ", "IWM")}
    cal = f["SPY"].index
    adj = pd.DataFrame({s: f[s]["Close"].reindex(cal) for s in f})
    ret = adj.pct_change()
    return cal, f, adj, ret


# ------------------------------------------------------------------ misure
def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (GIORNI / len(x)) - 1)


def valuta(nome, x, c, spy_r, tutti, v5, spostati) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sharpe_sopra = m["sharpe"] > msp["sharpe"]
    dd_meno = discesa(x - c.reindex(x.index)) >= discesa(spy_r - c.reindex(spy_r.index)) + 0.08
    neg = ex["esame"]["anni_non_positivi"]
    spy_anni = E.per_anno(spy_r - c.reindex(spy_r.index))[0]
    neg_senza_scusa = [a for a in neg if not ex["per_anno"][a] > spy_anni.get(a, -9)]
    sh_v5 = E.misure(v5 - c.reindex(v5.index))["sharpe"] if v5 is not None else float("nan")
    p_v5 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=sh_v5) if v5 is not None else float("nan")
    perc = float((spostati["sharpe"] <= m["sharpe"]).mean()) if spostati is not None else float("nan")
    controllo = nome in CONTROLLI
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p7 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1":
        if not perc > 0.90:
            motivi.append(f"sotto il 90° percentile dei calendari spostati ({perc:.2f})")
        if not m["sharpe"] > sh_v5:
            motivi.append(f"non sopra la variante 5 (Sharpe {m['sharpe']:.2f} contro {sh_v5:.2f})")
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": annuo(x), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": n_eff,
            "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy,
            "lettura_larga_sharpe_e_discesa": bool(sharpe_sopra and dd_meno), "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": annuo(spy_r),
            "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"], "percentile_spostati": perc, "sharpe_v5": sh_v5,
            "prob_battere_v5": p_v5, "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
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


def riga_da(nome, par, r, ops, quota, errore=None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 83, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME if nome == "V6" else "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto7": _f(r["prob_sconto7"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N82": _f(r["prob_altri_N"]["N=82"]), "prob_N4991": _f(r["prob_altri_N"]["N=4991"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "percentile_spostati": _f(r["percentile_spostati"]), "quota_a_mercato": _f(quota),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non conta fra le varianti da giudicare)" if r["controllo"] else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    return riga


# ------------------------------------------------------------------ controllo dei dati
def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, f, adj, ret = carica()
    a = annunci()
    righe = ["# Prova 83: controllo dei dati (solo date, righe, buchi; nessun rendimento di strategia)", "",
             f"Riunioni: {len(a)} programmate, {a.min().date()} - {a.max().date()}, giorni della settimana {a.dayofweek.value_counts().to_dict()} (2 = mercoledi'), "
             f"doppioni {int(a.duplicated().sum())}, prima del 28/1/2016: {int((a < '2016-01-28').sum())} (solo quella del 27/1).",
             "Fuori programma: assenti per costruzione (il file ha solo la colonna tipo = programmata; 15/3/2020 e 3/3/2020 non ci sono: "
             f"{[str(d.date()) for d in a if d in pd.to_datetime(['2020-03-03', '2020-03-15', '2019-10-04', '2008-10-08'])]}).", "",
             "fondo | prima data | ultima data | giorni | giorni di SPY che mancano | valori <= 0 o vuoti | salto massimo di un giorno (spezzamenti)"]
    for s in ("SPY", "QQQ", "IWM"):
        d = f[s]
        righe.append(f"{s} | {d.index[0].date()} | {d.index[-1].date()} | {len(d)} | {len(cal.difference(d.index))} | {int((d['Close'] <= 0).sum() + d['Close'].isna().sum())} | "
                     f"{float(d['Close'].pct_change().abs().max())*100:.1f}%")
    c = contanti_giornalieri(cal)
    righe += ["", f"Contanti: {len(c)} giorni, vuoti {int(c.isna().sum())}, ultimo giorno {c.index[-1].date()}.",
              f"Calendario di SPY dal {INIZIO}: {int((cal >= INIZIO).sum())} giorni di borsa fino al {cal[-1].date()}.",
              f"Prima settimana: k del 27/1/2016 = {int(settimana_del_ciclo([pd.Timestamp('2016-01-27')], a).iloc[0])}, k del 26/1/2016 = "
              f"{int(settimana_del_ciclo([pd.Timestamp('2016-01-26')], a).iloc[0])}, k del 25/1/2016 (prima della prima settimana 0, calendario spostato) = "
              f"{int(settimana_del_ciclo([pd.Timestamp('2016-01-25')], a).iloc[0])}.",
              f"Date: nessun giorno dopo il {FINE} (vault)."]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


# ------------------------------------------------------------------ corsa
def sim_variante(nome, cal, ret, c, a, shift=0):
    modo = {"V1": "pari", "V2": "lc", "V3": "pari", "V4": "pari", "V5": "dispari"}[nome]
    fondo_ = {"V3": "QQQ", "V4": "IWM"}.get(nome, "SPY")
    q = quote(cal, a + pd.Timedelta(days=shift) if shift else a, modo)
    r = ret[fondo_].dropna()
    return simula(r, c, q)


def settimane_accanto(spy_r, c, a) -> pd.DataFrame:
    """Per ogni gruppo (riunione, k) il rendimento composto dello SPY, grezzo e oltre i contanti, solo giorni dal 28/1/2016."""
    k = settimana_del_ciclo(spy_r.index, a)
    cic = pd.Series(np.searchsorted((a - pd.Timedelta(days=1)).values, spy_r.index.values, side="right") - 1, index=spy_r.index)
    righe = []
    for (ci, kk), g in spy_r.groupby([cic, k]):
        righe.append({"ciclo": int(ci), "k": int(kk), "parita": "pari" if kk % 2 == 0 else "dispari", "primo_giorno": g.index[0].date(), "giorni": len(g),
                      "spy": composto(g), "spy_oltre_contanti": composto(g - c.reindex(g.index))})
    return pd.DataFrame(righe)


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, f, adj, ret = carica()
    a = annunci()
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    sims, fall = {}, {}
    for n in ("V1", "V2", "V3", "V4", "V5"):
        try:
            s = sim_variante(n, cal, ret, c, a)
            s["rend"] = s["rend"][s["rend"].index >= INIZIO]; s["q"] = s["q"][s["q"].index >= INIZIO]
            vault.controlla_serie(s["rend"])
            sims[n] = s
        except Exception as e:
            fall[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    spy_r = ret["SPY"].dropna(); spy_r = spy_r[spy_r.index >= INIZIO]
    c_i = c[c.index >= INIZIO]
    ok = [n for n in sims]
    tutti = [{"sharpe": E.sharpe(sims[n]["rend"] - c_i.reindex(sims[n]["rend"].index)), "giorni": len(sims[n]["rend"])} for n in ok]
    # controllo a caso: 13 spostamenti diversi calcolati una volta, 1.000 estrazioni
    sp = spostamenti()
    per_spost = {}
    for s in range(1, 14):
        rr = sim_variante("V1", cal, ret, c, a, shift=s)["rend"]
        rr = rr[rr.index >= INIZIO]
        mm = E.misure(rr - c_i.reindex(rr.index))
        per_spost[s] = {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "discesa": mm["discesa_max"]}
    estr = pd.DataFrame({"spostamento": sp}); estr["sharpe"] = estr["spostamento"].map(lambda s: per_spost[int(s)]["sharpe"])
    estr["annuo_composto_oltre"] = estr["spostamento"].map(lambda s: per_spost[int(s)]["annuo_composto_oltre"])
    estr.to_csv(RIS / "calendari_spostati.csv", index=False)
    ris, errori = {}, dict(fall)
    for n in ok:
        try:
            ris[n] = valuta(n, sims[n]["rend"], c_i, spy_r, tutti, sims["V5"]["rend"] if "V5" in sims else None, estr if n == "V1" else None)
        except Exception as e:
            errori[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # V6: riga di sintesi della distribuzione
    q = estr["sharpe"].quantile([0.5, 0.9, 0.95]).to_dict()
    v1 = ris.get("V1")
    v6 = None
    if v1 is not None:
        med_ann = float(estr["annuo_composto_oltre"].median())
        v6 = {"variante": "V6", "giorni": v1["giorni"], "sharpe": float(q[0.5]), "annuo_composto_conto": float("nan"), "annuo_composto_oltre": med_ann,
              "discesa_max": float(np.median([per_spost[int(s)]["discesa"] for s in sp])), "t_robusto": float("nan"), "prob_sconto7": float("nan"),
              "prob_altri_N": {"N=6": float("nan"), "N=82": float("nan"), "N=4991": float("nan")}, "prob_battere_spy": float("nan"),
              "percentile_spostati": v1["percentile_spostati"], "anni_non_positivi": [], "motivi": [
                  f"V1 sopra il {v1['percentile_spostati']*100:.0f}% dei calendari spostati (serve > 90%); Sharpe spostati: mediana {q[0.5]:.2f}, 90° {q[0.9]:.2f}, 95° {q[0.95]:.2f}, "
                  f"massimo {estr['sharpe'].max():.2f}, minimo {estr['sharpe'].min():.2f}; V1 {v1['sharpe']:.2f}"], "passa": False, "controllo": True}
        ris["V6"] = v6
    # accanto
    accanto = {}
    k_giorno = settimana_del_ciclo(spy_r.index, a)
    sp_oltre = spy_r - c_i.reindex(spy_r.index)
    pari_m = (k_giorno % 2 == 0)
    accanto["spy_sharpe_pari_dispari_per_anno"] = {int(y): {"pari": E.sharpe(sp_oltre[(sp_oltre.index.year == y) & pari_m]), "dispari": E.sharpe(sp_oltre[(sp_oltre.index.year == y) & ~pari_m]),
                                                            "giorni_pari": int(((sp_oltre.index.year == y) & pari_m).sum()), "giorni_dispari": int(((sp_oltre.index.year == y) & ~pari_m).sum())}
                                                   for y in sorted(set(sp_oltre.index.year))}
    accanto["spy_sharpe_pari_dispari_totale"] = {"pari": E.sharpe(sp_oltre[pari_m]), "dispari": E.sharpe(sp_oltre[~pari_m]),
                                                 "media_giorno_pari_bp": float(sp_oltre[pari_m].mean() * 1e4), "media_giorno_dispari_bp": float(sp_oltre[~pari_m].mean() * 1e4)}
    sett = settimane_accanto(spy_r, c_i, a)
    sett.to_csv(RIS / "settimane.csv", index=False)
    accanto["settimane"] = {p: {"numero": int((sett["parita"] == p).sum()), "spy_medio": float(sett.loc[sett["parita"] == p, "spy"].mean()),
                                "spy_oltre_contanti_medio": float(sett.loc[sett["parita"] == p, "spy_oltre_contanti"].mean())} for p in ("pari", "dispari")}
    accanto["settimane_per_k"] = {int(kk): {"numero": int(len(g)), "spy_oltre_contanti_medio": float(g["spy_oltre_contanti"].mean())} for kk, g in sett.groupby("k") if kk <= 7}
    for n in ok:
        x = sims[n]["rend"]
        accanto[n] = {"quota_a_mercato": float((sims[n]["q"].abs() > 0).mean()), "quota_media": float(sims[n]["q"].mean()),
                      "anni": {int(y): composto(x[x.index.year == y]) for y in (2018, 2020, 2022)}}
    accanto["SPY"] = {"anni": {int(y): composto(spy_r[spy_r.index.year == y]) for y in (2018, 2020, 2022)}}
    for fz in ("QQQ", "IWM"):
        rr = ret[fz].dropna(); rr = rr[rr.index >= INIZIO]
        mm = E.misure(rr - c_i.reindex(rr.index))
        accanto[f"{fz}_tenuto"] = {"sharpe_oltre": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "discesa": mm["discesa_max"],
                                   "anni": {int(y): composto(rr[rr.index.year == y]) for y in (2018, 2020, 2022)}}
    accanto["spostamento_7_giorni"] = per_spost[7]
    accanto["spostamenti_tutti"] = per_spost
    accanto["spostati_quantili"] = {"mediana": float(q[0.5]), "p90": float(q[0.9]), "p95": float(q[0.95]), "massimo": float(estr["sharpe"].max()), "minimo": float(estr["sharpe"].min())}
    cost = []
    for etich, pr in (("prestito 0%", 0.0), ("prestito 3%", 0.03)):
        s2 = simula(ret["SPY"].dropna(), c, quote(cal, a, "lc"), prestito=pr)["rend"]
        s2 = s2[s2.index >= INIZIO]
        mm = E.misure(s2 - c_i.reindex(s2.index))
        cost.append({"variante": "V2", "caso": etich, "sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"]})
    pd.DataFrame(cost).to_csv(RIS / "costi_accanto.csv", index=False)
    pd.DataFrame({n: sims[n]["rend"] for n in ok}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "accanto": accanto, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for n in VARIANTI:
        par = {"descrizione": VARIANTI[n], "costo_per_lato": COSTO, "sec": SEC, "prestito_corto": PREST, "N_sconto": N_SCONTO, "inizio": INIZIO, "fine": FINE}
        if n == "V6":
            par.update({"seme": SEME, "estrazioni": N_SPOSTATI, "spostamento_giorni": "1-13"})
        if n in ris:
            if registrare:
                registra(riga_da(n, par, ris[n], sims[n]["cambi"] if n in sims else "", accanto.get(n, {}).get("quota_a_mercato", "")))
        elif registrare:
            registra(riga_da(n, par, None, 0, "", errori.get(n, "?")))
    for n, r in ris.items():
        if n == "V6":
            print(f"V6: Sharpe spostati mediana {q[0.5]:.2f} p90 {q[0.9]:.2f} max {estr['sharpe'].max():.2f}; V1 al percentile {r['percentile_spostati']:.3f}")
            continue
        print(f"{n}: sharpe {r['sharpe']:.2f} annuo oltre {r['annuo_composto_oltre']*100:.1f}% (conto {r['annuo_composto_conto']*100:.1f}%) dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
              f"p7 {r['prob_sconto7']:.2f} spy {r['prob_battere_spy']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")
    if "V1" in ris:
        r0 = ris["V1"]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% (conto {r0['annuo_composto_spy_conto']*100:.1f}%) dd {r0['discesa_spy']*100:.0f}%")
    print("errori", errori)


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)

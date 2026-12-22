"""Prova 150: XLU come spia del rischio. Regole: REGOLE.md; letture: AMBIGUITA.md. Nessun dato dal 2025.
Lancio dalla radice (dopo scarica.py e controllo_dati.py): PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_150.prova"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_120.serie import S20, leggi

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, GIORNI = 150, 252
SEC, DEBITO, MARGINE = 20.6e-6, 0.0675, 0.25
COSTI = {"SPY": 0.0002, "XLU": 0.0005, "SSO": 0.0005}
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
INIZIO, GIUDIZIO = pd.Timestamp("2015-01-01"), pd.Timestamp("2016-01-01")
SCALA = "giorni di borsa; segnale all'ultima seduta della settimana, ordine all'apertura dopo; conto su 252 giorni"
# nome: (pesi se R > 0, pesi se R <= 0, sedute di R)
VARIANTI = {"V1": ({"XLU": 1.0}, {"SPY": 1.0}, 20), "V2": ({"XLU": 1.0}, {"SSO": 0.75}, 20), "V3": ({"XLU": 1.5}, {"SPY": 1.5}, 20),
            "V4": ({"SPY": 0.5, "XLU": 0.5}, {"SPY": 1.0}, 20), "V5": ({"XLU": 1.0}, {"SPY": 1.0}, 13), "V6": ({"SPY": 1.0}, {"XLU": 1.0}, 20)}
# solo informazione: nome: (variante, fonte, ora dell'ordine, contanti che rendono)
ACCANTO = {"I_V1_alpaca": ("V1", "alpaca", "apertura", True), "O_V1_chiusura_t1": ("V1", "yahoo", "chiusura", True),
           "O_V1_apertura_t2": ("V1", "yahoo", "apertura_t2", True), "I_V2_contanti_zero": ("V2", "yahoo", "apertura", False)}


def prezzi(simbolo, fonte, cartella=DATI):
    """(chiusura rettificata, apertura rettificata). Alpaca: prima del 2016 si usa Yahoo, riportato sul livello di Alpaca."""
    d = pd.read_csv(cartella / f"yahoo_{simbolo}.csv", index_col=0, parse_dates=True)
    C, O = d["AdjClose"].astype(float), (d["Open"] * d["AdjClose"] / d["Close"]).astype(float)
    if fonte == "alpaca":
        a = pd.read_csv(cartella / f"alpaca_{simbolo}_all.csv", index_col=0, parse_dates=True)
        k = a["Close"].iloc[0] / C.loc[a.index[0]]
        prima = C.index < a.index[0]
        C = pd.concat([C[prima] * k, a["Close"].astype(float)])
        O = pd.concat([O[prima] * k, a["Open"].astype(float)])
    return C, O


def dati(fonte="yahoo"):
    P = {s: prezzi(s, fonte) for s in COSTI}
    return pd.DataFrame({s: P[s][0] for s in P}), pd.DataFrame({s: P[s][1] for s in P})


def segnale(C, sedute):
    """{giorno d'ordine: R > 0}. R si misura alla chiusura dell'ultima seduta della settimana prima (dati noti prima dell'ordine)."""
    r = C["XLU"] / C["SPY"]
    R = r / r.shift(sedute) - 1
    sett = [tuple(g.isocalendar())[:2] for g in C.index]
    return {t: bool(R.iloc[t - 1] > 0) for t in range(1, len(C)) if sett[t] != sett[t - 1] and pd.notna(R.iloc[t - 1])
            and C.index[t] >= INIZIO}


def simula(nome, C, O, c, ora="apertura", interessi=True, costi=True):
    su, giu, sedute = VARIANTI[nome]
    nomi = sorted(set(su) | set(giu))
    ordini_t = segnale(C, sedute)
    ritardo = 1 if ora == "apertura_t2" else 0
    piano = {t + ritardo: (su if pos else giu) for t, pos in ordini_t.items() if t + ritardo < len(C)}
    stato = {t + ritardo: pos for t, pos in ordini_t.items() if t + ritardo < len(C)}
    Cv, Ov = C[nomi].to_numpy(), O[nomi].to_numpy()
    gc = np.r_[1, np.diff(C.index.values).astype("timedelta64[D]").astype(int)]
    start = min(piano)
    v, cassa = {s: 0.0 for s in nomi}, 1.0
    righe = []
    for t in range(start, len(C)):
        e0 = sum(v.values()) + cassa
        debito = 0.0
        if cassa >= 0:
            cassa *= 1 + (c[t] if interessi else 0.0)
        else:
            d = -cassa * DEBITO * gc[t] / 360
            cassa -= d
            debito = d / e0
        for j, s in enumerate(nomi):
            v[s] *= Ov[t, j] / Cv[t - 1, j]
        costo, scambiato, n_ord = 0.0, 0.0, 0

        def ordina(pesi):
            nonlocal cassa, costo, scambiato, n_ord
            eq = sum(v.values()) + cassa
            k = 0.0
            for _ in range(8):
                delta = {s: pesi.get(s, 0.0) * (eq - k) - v[s] for s in nomi}
                k = sum(abs(x) * COSTI[s] + max(0.0, -x) * SEC for s, x in delta.items()) if costi else 0.0
            for s in nomi:
                v[s] += delta[s]
            cassa = eq - k - sum(v.values())
            costo = k / e0
            scambiato = sum(abs(x) for x in delta.values()) / eq
            n_ord = sum(abs(x) > 1e-7 * eq for x in delta.values())

        if t in piano and ora != "chiusura":
            ordina(piano[t])
        for j, s in enumerate(nomi):
            v[s] *= Cv[t, j] / Ov[t, j]
        if t in piano and ora == "chiusura":
            ordina(piano[t])
        e1 = sum(v.values()) + cassa
        lunghi = sum(v.values())
        righe.append((e1 / e0 - 1, costo, debito, scambiato, n_ord, e1 / lunghi if lunghi > 0 else np.nan, stato.get(t, np.nan)))
    d = pd.DataFrame(righe, index=C.index[start:], columns=["x", "costo", "debito", "scambiato", "ordini", "conto_su_posizioni", "pos"])
    d["pos"] = d["pos"].astype(float).ffill()
    return d


def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


def misure(d, spy, c):
    x = d["x"]
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    brutti = spy < -0.02
    anni = len(x) / GIORNI
    cambi = d["pos"].diff().abs().sum()
    m = {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
         "sharpe": e["misure"]["sharpe"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "t": iv["t_robusto"],
         "t_65": e["controllo_65_ritardi"]["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "p_fortuna": iv["probabilita"],
         "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])),
         "anni_neg_composto": ",".join(str(a) for a, v in per_anno(x - c).items() if v <= 0),
         "esame": e["esame"]["passa_esame_e_confronto"], "motivi": "; ".join(e["esame"]["motivi"]),
         "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
         "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "giorni_spy_sotto_2": int(brutti.sum()),
         "media_quei_giorni": float(x[brutti].mean()), "media_spy_quei_giorni": float(spy[brutti].mean()),
         "costi_anno": float(d["costo"].sum() / anni), "debito_anno": float(d["debito"].sum() / anni),
         "rotazione_anno": float(d["scambiato"].sum() / anni), "ordini_anno": float(d["ordini"].sum() / anni),
         "cambi_anno": float(cambi / anni), "quota_tempo_R_positivo": float(d["pos"].mean()),
         "conto_su_posizioni_min": float(d["conto_su_posizioni"].min())}
    return m


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
       "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
       "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 150, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "operazioni": round(m["ordini_anno"], 1), "annuo_conto": round(m["annuo"], 5),
                  "discesa": round(m["discesa"], 5), "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "prob_batte_spy": round(m["p_spy"], 3), "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def principale():
    RIS.mkdir(exist_ok=True)
    D = {f: dati(f) for f in ("yahoo", "alpaca")}
    cal = D["yahoo"][0].index
    assert D["alpaca"][0].index.equals(cal) and not D["yahoo"][0].isna().any().any() and not D["yahoo"][1].isna().any().any()
    c = contanti_giornalieri(cal)
    spy = {f: D[f][0]["SPY"].pct_change() for f in D}
    tutte = [(n, n, "yahoo", "apertura", True, "variante dichiarata") for n in VARIANTI]
    tutte += [(k, v, f, o, i, "solo informazione (accanto), non sceglibile") for k, (v, f, o, i) in ACCANTO.items()]
    righe, serie, anni = [], {}, []
    for nome, var, fonte, ora, interessi, nota in tutte:
        su, giu, sedute = VARIANTI[var]
        par = {"v": nome, "R_positivo": su, "R_non_positivo": giu, "sedute": sedute, "fonte": fonte, "ora_ordine": ora, "interessi": interessi}
        try:
            C, O = D[fonte]
            d = simula(var, C, O, c.to_numpy(), ora, interessi)
            d = d[d.index >= GIUDIZIO]
            vault.controlla_serie(d, prova=150)
            s, cc = spy[fonte].reindex(d.index), c.reindex(d.index)
            m = misure(d, s, cc)
        except Exception as ex:
            registra(nome, par, note=repr(ex)[:200], esito="errore")
            raise
        registra(nome, par, m, nota)
        serie[nome] = d["x"]
        righe.append({"nome": nome, **m})
        a_spy, a_x, a_ecc = per_anno(s), per_anno(d["x"]), per_anno(d["x"] - cc)
        sm = (d["x"] - cc).groupby(d.index.year).mean() * GIORNI
        anni += [{"nome": nome, "anno": a, "conto": a_x[a], "spy": a_spy[a], "oltre_contanti_composto": a_ecc[a],
                  "oltre_contanti_somma": float(sm[a])} for a in a_x]
    corr = {}
    for n in PROMOSSE:
        f, col, tipo = S20[n]
        s = vault.taglia(leggi(f, col)).dropna()
        if tipo != "E":
            s = s - contanti_giornalieri(s.index)
        for v in VARIANTI:
            a = serie[v] - contanti_giornalieri(serie[v].index)
            com = a.index.intersection(s.index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(anni).to_csv(RIS / "per_anno.csv", index=False)
    pd.DataFrame(corr).to_csv(RIS / "correlazioni.csv", index_label="promossa")
    idx = serie["V1"].index
    pd.DataFrame({**serie, "SPY": spy["yahoo"].reindex(idx), "contanti": c.reindex(idx)}).to_csv(
        RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    return pd.DataFrame(righe), pd.DataFrame(anni), pd.DataFrame(corr)


if __name__ == "__main__":
    r, a, k = principale()
    col = ["nome", "giorni", "annuo", "discesa", "annuo_spy", "discesa_spy", "sharpe", "t", "p_spy", "anni_neg", "criterio", "esame"]
    print(r[col].round(3).to_string(index=False))

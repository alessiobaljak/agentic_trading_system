"""Prova 141: SSO (o UPRO, SPY) più un fondo di tendenza. Regole: REGOLE.md (con il chiarimento); letture: AMBIGUITA.md. Nessun dato dal 2025.
Lancio dalla radice (dopo scarica.py): PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_141.prova"""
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
SEME, GIORNI = 141, 252
SEC, DEBITO = 20.6e-6, 0.0675
SC_SPY, SC_ALTRI = 0.0002, 0.0005
COMUNI = ("AQMIX", "PQTIX")
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
SCALA = "giorni di borsa; ribilancio a fine mese, ordine all'apertura dopo; conto su 252 giorni"
VARIANTI = {"V1": {"SSO": 0.50, "DBMF": 0.50}, "V2": {"SSO": 0.50, "DBMF": 0.25, "GLD": 0.25}, "V3": {"SSO": 0.67, "DBMF": 0.33},
            "V4": {"UPRO": 0.33, "DBMF": 0.67}, "V5": {"SSO": 0.50, "DBMF": 0.25, "BTAL": 0.25}, "V6": {"SPY": 1.00, "DBMF": 0.50}}
# nome: (pesi, fonte, primo anno giudicato)
CONTROLLI = {"C_contanti": ({"SSO": 0.50}, "yahoo", 2020), "C_AQMIX": ({"SSO": 0.50, "AQMIX": 0.50}, "yahoo", 2011),
             "C_PQTIX": ({"SSO": 0.50, "PQTIX": 0.50}, "yahoo", 2015), "I_V1_alpaca": (VARIANTI["V1"], "alpaca", 2020)}


def prezzi(simbolo, fonte, cartella=DATI):
    """(chiusura rettificata, apertura rettificata). Fondi comuni: l'«apertura» è la quota del giorno (ordine alla chiusura)."""
    if fonte == "alpaca":
        d = pd.read_csv(cartella / f"alpaca_{simbolo}_all.csv", index_col=0, parse_dates=True)
        return d["Close"].astype(float), d["Open"].astype(float)
    d = pd.read_csv(cartella / f"yahoo_{simbolo}.csv", index_col=0, parse_dates=True)
    C = d["AdjClose"].astype(float)
    return C, C if simbolo in COMUNI else (d["Open"] * d["AdjClose"] / d["Close"]).astype(float)


def tabella(pesi, fonte, cartella=DATI):
    """Calendario = giorni di SPY da quando tutti i fondi esistono. Torna date, notte, giorno (rendimenti), spy, mancanti."""
    nomi = list(pesi)
    P = {s: prezzi(s, fonte, cartella) for s in set(nomi) | {"SPY"}}
    cal = P["SPY"][0].index
    cal = cal[cal >= max(P[s][0].index[0] for s in nomi)]
    mancanti = {s: int(P[s][0].reindex(cal).isna().sum() + P[s][1].reindex(cal).isna().sum()) for s in nomi}
    notte, giorno = {}, {}
    for s in nomi:
        C, O = P[s][0].reindex(cal).ffill(), P[s][1].reindex(cal)
        O = O.fillna(C)
        notte[s] = (O / C.shift(1) - 1).fillna(0.0).to_numpy()
        giorno[s] = (C / O - 1).fillna(0.0).to_numpy()
    spy = P["SPY"][0].reindex(cal).pct_change().fillna(0.0).to_numpy()
    return cal, notte, giorno, spy, mancanti


def simula(pesi, cal, notte, giorno, c, costi=True):
    """Conto giornaliero dal primo ordine (apertura della prima seduta dopo la prima fine mese)."""
    n = len(cal)
    mese = cal.year * 12 + cal.month
    eseguo = np.r_[False, mese[1:] != mese[:-1]]
    gc = np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    start = int(np.flatnonzero(eseguo)[0])
    v = {s: 0.0 for s in pesi}
    cassa = 1.0
    x, costo, debito, scambi = np.full(n, np.nan), np.zeros(n), np.zeros(n), np.zeros(n)
    lorda_max, coperto_min, ordini = 0.0, 9.0, 0
    for t in range(start, n):
        e0 = sum(v.values()) + cassa
        if cassa >= 0:
            cassa *= 1 + c[t]
        else:
            d = -cassa * DEBITO * gc[t] / 360
            cassa -= d
            debito[t] = d / e0
        for s in v:
            v[s] *= 1 + notte[s][t]
        if eseguo[t]:
            eq = sum(v.values()) + cassa
            k = 0.0
            for _ in range(6):
                delta = {s: pesi[s] * (eq - k) - v[s] for s in pesi}
                k = sum(abs(d) * (SC_SPY if s == "SPY" else SC_ALTRI) + (0.0 if s in COMUNI else max(0.0, -d) * SEC)
                        for s, d in delta.items()) if costi else 0.0
            scambi[t] = sum(abs(d) for d in delta.values()) / eq
            ordini += sum(abs(d) > 1e-9 for d in delta.values())
            for s in v:
                v[s] += delta[s]
            cassa = eq - k - sum(v.values())
            costo[t] = k / e0
        for s in v:
            v[s] *= 1 + giorno[s][t]
        e1 = sum(v.values()) + cassa
        x[t] = e1 / e0 - 1
        lorda = sum(v.values()) / e1
        lorda_max = max(lorda_max, lorda)
        coperto_min = min(coperto_min, 1 / lorda)
    idx = cal[start:]
    info = {"lorda_max": float(lorda_max), "conto_su_posizioni_min": float(coperto_min), "ordini": ordini}
    return (pd.Series(x[start:], index=idx), pd.Series(costo[start:], index=idx), pd.Series(debito[start:], index=idx),
            pd.Series(scambi[start:], index=idx), info)


def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    brutti = spy < -0.02
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "t": iv["t_robusto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "giorni_spy_sotto_2": int(brutti.sum()),
            "media_quei_giorni": float(x[brutti].mean()), "media_spy_quei_giorni": float(spy[brutti].mean())}


def per_anno(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


def giro(nome, pesi, fonte="yahoo", primo=2020):
    cal, notte, giorno, spy, mancanti = tabella(pesi, fonte)
    c = contanti_giornalieri(cal)
    x, costo, debito, scambi, info = simula(pesi, cal, notte, giorno, c.to_numpy())
    vault.controlla_serie(x, prova=141)
    spy = pd.Series(spy, index=cal).reindex(x.index)
    c = c.reindex(x.index)
    j = x.index.year >= primo
    anni = j.sum() / GIORNI
    m = misure(x[j], spy[j], c[j])
    m.update({"operazioni_anno": round(info["ordini"] / (len(x) / GIORNI), 1), "rotazione_anno": float(scambi[j].sum() / anni),
              "costi_anno": float(costo[j].sum() / anni), "debito_anno": float(debito[j].sum() / anni), "lorda_max": info["lorda_max"],
              "conto_su_posizioni_min": info["conto_su_posizioni_min"], "giorni_mancanti": sum(mancanti.values())})
    return x, spy, c, m


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
       "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
       "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 141, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "operazioni": m["operazioni_anno"], "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                  "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "prob_batte_spy": round(m["p_spy"], 3), "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=COL).writerow({k: r.get(k, "") for k in COL})


def principale():
    RIS.mkdir(exist_ok=True)
    righe, serie, anni = [], {}, []
    tutte = [(n, p, "yahoo", 2020, "variante dichiarata") for n, p in VARIANTI.items()]
    tutte += [(n, p, f, a, "solo informazione: V1 su Alpaca" if f == "alpaca" else "controllo (solo informazione)")
              for n, (p, f, a) in CONTROLLI.items()]
    for nome, pesi, fonte, primo, nota in tutte:
        par = {"v": nome, "pesi": pesi, "fonte": fonte, "giudizio_dal": primo}
        try:
            x, spy, c, m = giro(nome, pesi, fonte, primo)
        except Exception as ex:
            registra(nome, par, note=repr(ex)[:200], esito="errore")
            raise
        registra(nome, par, m, f"{nota}; giudizio dal {primo}")
        serie[nome] = x
        righe.append({"nome": nome, "giudizio_dal": primo, **m})
        sp = per_anno(spy)
        anni += [{"nome": nome, "anno": a, "conto": v, "spy": sp[a]} for a, v in per_anno(x).items()]
        if primo < 2020:   # stessi giorni di V1, stesso conto
            j = x.index.year >= 2020
            righe.append({"nome": nome + "_2020_2024", "giudizio_dal": 2020, **misure(x[j], spy[j], c[j])})
    spy_t = prezzi("SPY", "yahoo")[0].pct_change()
    # correlazione con le promosse, oltre i contanti, giorni comuni 2020-2024
    corr = {}
    for n in PROMOSSE:
        f, col, tipo = S20[n]
        s = vault.taglia(leggi(f, col)).dropna()
        if tipo != "E":
            s = s - contanti_giornalieri(s.index)
        for v in VARIANTI:
            a = serie[v][serie[v].index.year >= 2020]
            a = a - contanti_giornalieri(a.index)
            com = a.index.intersection(s.index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(anni).to_csv(RIS / "per_anno.csv", index=False)
    pd.DataFrame(corr).to_csv(RIS / "correlazioni.csv", index_label="promossa")
    base = serie["C_AQMIX"].index
    pd.DataFrame({**{k: s.reindex(base) for k, s in serie.items()}, "SPY": spy_t.reindex(base),
                  "contanti": contanti_giornalieri(base)}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    return pd.DataFrame(righe), pd.DataFrame(anni), pd.DataFrame(corr)


if __name__ == "__main__":
    r, a, k = principale()
    print(r[["nome", "giorni", "annuo", "discesa", "annuo_spy", "discesa_spy", "sharpe", "t", "p_spy", "anni_neg", "criterio", "esame"]].round(3).to_string(index=False))

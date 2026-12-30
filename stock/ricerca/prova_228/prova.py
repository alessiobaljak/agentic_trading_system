"""Prova 228: segnale dei servizi pubblici (XLU contro VTI). Due versioni (V1 fissata, V2). Solo fino al 31/12/2024."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

import dati
from stock.ricerca import contanti, giudizio as G, vault
from stock.ricerca.prova_001 import esame as E

QUI = dati.QUI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
CONTO, SEME, GIRI, SPOSTAMENTO_MIN, FINESTRA = 10_000.0, 228, 100, 26, 20
SCARTO, SEC, FINRA, FINRA_MAX, ASTA = 0.0002, 20.60 / 1e6, 0.000166, 8.30, 0.0043
VERSIONI = {"V1": {"difesa": {"XLU": 1.0}, "attacco": {"VTI": 1.0}}, "V2": {"difesa": {"XLU": 1.0}, "attacco": {"SPY": 0.5, "SSO": 0.5}}}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "codice", "seme", "giorni", "dal", "al", "cambi", "annuo_composto",
           "discesa_max", "sharpe_oltre_contanti", "t_robusto", "prob_battere_spy", "prob_differenza_con_sconto", "costo_medio_per_cambio", "anni_in_perdita",
           "esame_intero", "condizioni", "esito", "note"]


def calendario(p: dict):
    """(giorni 2016-2024, {primo giorno della settimana: ultima seduta della settimana prima})."""
    tutti = p["SPY"].index
    iso = tutti.isocalendar()
    sett = pd.Series(tutti, index=tutti).groupby([iso.year.values, iso.week.values]).agg(["first", "last"]).sort_values("first")
    decisioni = {r["first"]: prima for r, prima in zip(sett.iloc[1:].to_dict("records"), sett["last"].iloc[:-1]) if r["first"].year >= 2016}
    return tutti[tutti >= "2016-01-01"], decisioni


def segnali(p: dict, decisioni: dict) -> np.ndarray:
    """Vero = difesa. Rendimento totale delle ultime 20 sedute di XLU meno VTI, alla chiusura dell'ultima seduta della settimana prima."""
    diff = p["XLU"]["AdjClose"].pct_change(FINESTRA) - p["VTI"]["AdjClose"].pct_change(FINESTRA)
    s = diff.loc[list(decisioni.values())]
    assert s.notna().all()
    return (s > 0).to_numpy()


def simula(p: dict, giorni, decisioni, difesa: np.ndarray, versione: str, spese: bool = True):
    """Conto in dollari: cambio all'apertura (rettificata) solo se cambia il segnale; valore alla chiusura rettificata."""
    k = 1.0 if spese else 0.0
    apre = {s: p[s]["AdjOpen"].reindex(giorni).to_numpy() for s in p}
    nominale = {s: p[s]["Open"].reindex(giorni).to_numpy() for s in p}
    chiude = {s: p[s]["AdjClose"].reindex(giorni).to_numpy() for s in p}
    nuovo = dict(zip(decisioni, difesa))
    cassa, quote, stato, valori, ordini = CONTO, {}, None, [], []
    for i, g in enumerate(giorni):
        if g in nuovo and nuovo[g] != stato:
            prima = cassa + sum(n * apre[s][i] for s, n in quote.items())
            spesa = 0.0
            for s, n in quote.items():                                   # vendite
                v = n * apre[s][i]; az = v / nominale[s][i]
                f = k * (v * (SCARTO + SEC) + min(az * FINRA, FINRA_MAX) + az * ASTA)
                cassa += v - f; spesa += f
            quote, disponibile = {}, cassa
            stato = nuovo[g]
            for s, w in VERSIONI[versione]["difesa" if stato else "attacco"].items():   # acquisti
                v = disponibile * w; az = v / nominale[s][i]
                f = k * (v * SCARTO + az * ASTA)
                quote[s] = (v - f) / apre[s][i]; cassa -= v; spesa += f
            ordini.append({"giorno": g, "segnale": "difesa" if stato else "attacco", "conto": prima, "spesa": spesa})
        valori.append(cassa + sum(n * chiude[s][i] for s, n in quote.items()))
    valori = pd.Series(valori, index=giorni)
    x = valori / valori.shift(1).fillna(CONTO) - 1
    return x, pd.DataFrame(ordini)


def annuo(x): return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio(x, spy): return bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy))


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({c: riga.get(c, "") for c in COLONNE})


def base_riga(v: str) -> dict:
    par = {**VERSIONI[v], "finestra": FINESTRA, "conto": CONTO, "scarto": SCARTO, "sec": SEC, "finra": FINRA, "asta": ASTA}
    codice = hashlib.sha1((QUI / "dati.py").read_bytes() + (QUI / "prova.py").read_bytes()).hexdigest()[:10]
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 228, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": "settimanale, apertura",
            "codice": f"impronta dei file {codice} (nessun salvataggio in git, per incarico)", "seme": SEME}


def principale() -> dict:
    RIS.mkdir(exist_ok=True)
    p = dati.carica()
    giorni, dec = calendario(p)
    difesa = segnali(p, dec)
    c = contanti.contanti_giornalieri(giorni)
    primo = p["SPY"].loc[giorni[0], "AdjOpen"]
    v_spy = p["SPY"]["AdjClose"].reindex(giorni) / primo
    spy = v_spy / v_spy.shift(1).fillna(1.0) - 1
    serie, ordini = {}, {}
    for v in VERSIONI:
        serie[v], ordini[v] = simula(p, giorni, dec, difesa, v)
        vault.controlla_serie(serie[v])
    S = [E.sharpe(serie[v] - c) for v in VERSIONI]
    Sd = [E.sharpe(serie[v] - spy) for v in VERSIONI]

    # segnale rimescolato (sulla V1)
    n = len(difesa)
    ks = np.random.default_rng(SEME).choice(np.arange(SPOSTAMENTO_MIN, n - SPOSTAMENTO_MIN + 1), GIRI, replace=False)
    giri = []
    for k in ks:
        x, _ = simula(p, giorni, dec, np.roll(difesa, int(k)), "V1")
        giri.append({"spostamento_settimane": int(k), "annuo": annuo(x), "discesa": discesa(x), "passa_criterio": criterio(x, spy)})
    giri = pd.DataFrame(giri); giri.to_csv(RIS / "rimescolato.csv", index=False)
    passati = int(giri["passa_criterio"].sum())

    out = {"periodo": [str(giorni[0].date()), str(giorni[-1].date())], "giorni": len(giorni), "settimane": n, "settimane_in_difesa": int(difesa.sum()),
           "spy": {"annuo": annuo(spy), "discesa": discesa(spy), "sharpe": E.sharpe(spy - c), "finale": float(CONTO * (1 + spy).prod())},
           "contanti_annuo": annuo(c), "rimescolato": {"giri": GIRI, "passano": passati, "annuo_mediano": float(giri.annuo.median()),
                                                       "giri_con_annuo_sopra_V1": int((giri.annuo >= annuo(serie["V1"])).sum())}, "versioni": {}}
    for v, x in serie.items():
        ea = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=2)
        d = x - spy
        ed = E.esame(d, sharpe_versioni=Sd, n_versioni=2)
        gi = G.giudizio(ea)
        o = ordini[v]; cambi = len(o) - 1
        pa = ea["confronto_spy"]["probabilita_di_battere_lo_spy"]; pb = ed["esame"]["sconto"]["probabilita"]
        r = {"annuo": annuo(x), "discesa": discesa(x), "sharpe": E.sharpe(x - c), "finale": float(CONTO * (1 + x).prod()), "cambi": cambi,
             "costo_medio": float((o["spesa"] / o["conto"]).iloc[1:].mean()), "spese_totali_dollari": float(o["spesa"].sum()),
             "p_spy": pa, "p_diff": pb, "p_diff_senza_sconto": ed["esame"]["sconto"]["probabilita_senza"], "sharpe_differenza": E.sharpe(d),
             "p_esame": ea["esame"]["sconto"]["probabilita"], "t_robusto": ea["in_vigore"]["t_robusto"], "esame": gi["scritta"],
             "anni_in_perdita": gi["anni_in_perdita"], "c1": criterio(x, spy), "c2": bool(pa >= 0.80 and pb >= 0.80), "c4": gi["passa"],
             "annuo_senza_spese": annuo(simula(p, giorni, dec, difesa, v, spese=False)[0])}
        r["c3"] = bool(passati <= 5) if v == "V1" else None
        out["versioni"][v] = r
        o.to_csv(RIS / f"ordini_{v}.csv", index=False)
        cond = f"1={r['c1']} 2={r['c2']} 3={r['c3']} 4={r['c4']}"
        esito = ("passa" if r["c1"] and r["c2"] and r["c3"] and r["c4"] else "non passa") if v == "V1" else "informazione (la lettura è sulla V1)"
        registra({**base_riga(v), "giorni": len(giorni), "dal": out["periodo"][0], "al": out["periodo"][1], "cambi": cambi, "annuo_composto": round(r["annuo"], 5),
                  "discesa_max": round(r["discesa"], 5), "sharpe_oltre_contanti": round(r["sharpe"], 4), "t_robusto": round(r["t_robusto"], 3),
                  "prob_battere_spy": round(pa, 4), "prob_differenza_con_sconto": round(pb, 4), "costo_medio_per_cambio": round(r["costo_medio"], 6),
                  "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])), "esame_intero": r["esame"], "condizioni": cond, "esito": esito,
                  "note": f"segnale rimescolato: criterio passato {passati}/100" if v == "V1" else "nel registro condizioni 3 solo per la V1"})
    tutte = pd.DataFrame({**serie, "SPY": spy, "contanti": c})
    tutte.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    anni = (1 + tutte).groupby(tutte.index.year).prod() - 1
    anni.to_csv(RIS / "per_anno.csv", index_label="anno")
    disc = pd.DataFrame({k: tutte[k].groupby(tutte.index.year).apply(discesa) for k in ["V1", "V2", "SPY"]})
    disc.to_csv(RIS / "discesa_per_anno.csv", index_label="anno")
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = principale()
    print(o["periodo"], o["giorni"], "sett", o["settimane"], "difesa", o["settimane_in_difesa"])
    print("SPY", {k: round(v, 4) for k, v in o["spy"].items()}, "contanti", round(o["contanti_annuo"], 4))
    for v, r in o["versioni"].items():
        print(v, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items()})
    print("rimescolato", o["rimescolato"])

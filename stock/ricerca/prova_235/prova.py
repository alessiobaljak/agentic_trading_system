"""Prova 235: il conto, la lettura scritta prima, l'esame e il segnale rimescolato. Solo 2016-2024.
Uso: python3 -m stock.ricerca.prova_235.prova   (dopo dati.py e segnale.py)"""
from __future__ import annotations
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from .dati import DATI, FINE

QUI = Path(__file__).resolve().parent
BASE, SEME, GIRI = 10_000.0, 235, 100
TITOLI = ["SPY", "VIXY", "SVXY"]
VERSIONI = {  # pesi (p >= 0, p < 0); il resto in contanti
    "V1": ({"SPY": 1.0}, {"SPY": 0.9, "VIXY": 0.1}),
    "V2": ({"SPY": 1.0}, {"SPY": 0.8, "VIXY": 0.2}),
    "V3": ({"SVXY": 0.3}, {"VIXY": 0.3}),
}


def mercato() -> dict:
    spy = pd.read_csv(DATI.parent / "SPY.csv", parse_dates=["Date"]).set_index("Date").loc[:FINE]
    g = spy.loc["2016-01-01":].index
    leggi = lambda f: pd.read_csv(DATI / f, parse_dates=["g"])
    a, grezze, corrette = leggi("aste.csv.gz"), leggi("barre_raw.csv.gz"), leggi("barre_split.csv.gz")
    piv = lambda d, col: d.pivot(index="g", columns="sim", values=col)[TITOLI]
    o, c = piv(grezze, "o"), piv(grezze, "c")
    apertura = piv(a, "ap").reindex(g).fillna(o.reindex(g))
    chiusura = piv(a, "ch").reindex(g).fillna(c.reindex(g))
    chiusura_barre = c.reindex(g).copy()
    chiusura["SPY"] = chiusura_barre["SPY"] = spy.Close.reindex(g)
    f = piv(corrette, "c") / c
    k = (f / f.shift(1)).reindex(g)
    k = k.where((k - 1).abs() > 0.01, 1.0).fillna(1.0)
    adj = spy["Adj Close"] / spy.Close
    div = (spy.Close.shift(1) * (1 - adj.shift(1) / adj)).reindex(g)
    div = div.where(div > 0.05, 0.0)
    assert not (apertura.isna().any().any() or chiusura.isna().any().any())
    confronto = spy["Adj Close"].pct_change().reindex(g)
    confronto.iloc[0] = spy.Close[g[0]] / apertura.SPY.iloc[0] - 1
    return {"g": g, "ap": apertura, "ch": chiusura, "ch_barre": chiusura_barre, "k": k, "div": div, "spy": confronto}


def costi(azioni: int, prezzo: float, vendita: bool) -> float:
    c = 0.0043 * azioni                                                          # asta, per lato
    if vendita:
        c += 20.60e-6 * azioni * prezzo + min(0.000166 * azioni, 8.30)          # SEC e FINRA
    return c


def conto(M: dict, pesi: tuple, sotto: np.ndarray, scarto: float = 0.0, chiusure: str = "ch") -> tuple[pd.Series, dict]:
    """sotto[i] = True se la sera prima della seduta i il premio era negativo."""
    g = M["g"]; ap = M["ap"].to_numpy(float); ch = M[chiusure].to_numpy(float); k = M["k"].to_numpy(float); div = M["div"].to_numpy(float)
    mesi = g.to_period("M")
    q = [0, 0, 0]; cassa = BASE; ieri = BASE; rend = np.zeros(len(g))
    info = {"ordini": 0, "giorni_con_ordini": 0, "costi": 0.0, "costi_su_conto": 0.0, "cassa_minima": BASE, "dividendi": 0.0}
    for i in range(len(g)):
        for j in range(3):
            if q[j] and k[i, j] != 1.0:
                nuove = q[j] * k[i, j]; q[j] = int(math.floor(nuove + 1e-9)); cassa += (nuove - q[j]) * ap[i, j]
        if q[0] and div[i] > 0:
            cassa += q[0] * div[i]; info["dividendi"] += q[0] * div[i]
        if i == 0 or sotto[i] != sotto[i - 1] or mesi[i] != mesi[i - 1]:
            w = pesi[1] if sotto[i] else pesi[0]
            valore = cassa + sum(q[j] * ap[i, j] for j in range(3))
            vuole = [int(math.floor(w.get(s, 0.0) * valore / (ap[i, j] * (1 + scarto) + 0.0043))) for j, s in enumerate(TITOLI)]
            fatti = 0
            for j in sorted(range(3), key=lambda j: vuole[j] - q[j]):          # prima le vendite
                d = vuole[j] - q[j]
                if d == 0:
                    continue
                prezzo = ap[i, j] * (1 + scarto if d > 0 else 1 - scarto)
                if d > 0:
                    while d > 0 and d * prezzo + costi(d, prezzo, False) > cassa + 1e-9:
                        d -= 1
                    if d == 0:
                        continue
                spesa = costi(abs(d), prezzo, d < 0)
                cassa -= d * prezzo + spesa; q[j] += d; fatti += 1
                attrito = spesa + abs(d) * ap[i, j] * scarto
                info["costi"] += attrito; info["costi_su_conto"] += attrito / valore
            info["ordini"] += fatti; info["giorni_con_ordini"] += fatti > 0
        info["cassa_minima"] = min(info["cassa_minima"], cassa)
        oggi = cassa + sum(q[j] * ch[i, j] for j in range(3))
        rend[i] = oggi / ieri - 1; ieri = oggi
    info["valore_finale"] = ieri
    return pd.Series(rend, index=g), info


def numeri(x: pd.Series) -> dict:
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy(float))]
    return {"totale": float(eq[-1] - 1), "annuo": float(eq[-1] ** (252 / len(x)) - 1), "discesa": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "sharpe": sharpe(x)}


def anni_composti(x: pd.Series, c: pd.Series) -> dict:
    return {int(a): float((1 + x[x.index.year == a]).prod() - (1 + c[c.index.year == a]).prod()) for a in sorted(set(x.index.year))}


def lettura(serie: dict, spy: pd.Series, c: pd.Series) -> dict:
    """Condizioni 1, 2 e 4 per ogni versione (lo sconto conta le tre versioni di questa prova)."""
    sh_c = [sharpe(serie[v] - c) for v in VERSIONI]
    diff = {v: serie[v] - spy for v in VERSIONI}; sh_d = [sharpe(diff[v]) for v in VERSIONI]
    m_spy = numeri(spy); fuori = {}
    for v in VERSIONI:
        r = esame(serie[v], confronto=spy, contanti=c, sharpe_versioni=sh_c, n_versioni=3)
        d = esame(diff[v], sharpe_versioni=sh_d, n_versioni=3)
        m = numeri(serie[v]); gz = giudizio(r)
        p1 = r["confronto_spy"]["probabilita_di_battere_lo_spy"]; p2 = d["esame"]["sconto"]["probabilita"]
        c1 = bool(m["totale"] > m_spy["totale"] and m["discesa"] >= m_spy["discesa"]); c2 = bool(p1 >= 0.80 and p2 >= 0.80)
        fuori[v] = {"numeri": m, "cond1": c1, "prob_battere_spy": p1, "prob_differenza_scontata": p2, "cond2": c2, "esame": r, "giudizio": gz,
                    "anni_composti": anni_composti(serie[v], c), "diff": d}
    return fuori


def rimescola(sotto: np.ndarray, rng) -> np.ndarray:
    """Stessi episodi (numero e lunghezze) messi a caso, senza sovrapporsi ne' toccarsi."""
    n = len(sotto)
    inizi = np.flatnonzero(sotto & ~np.r_[False, sotto[:-1]]); fini = np.flatnonzero(sotto & ~np.r_[sotto[1:], False])
    lun = rng.permutation(fini - inizi + 1); E = len(lun)
    liberi = n - int(lun.sum()) - (E - 1)
    barre = np.sort(rng.choice(liberi + E, size=E, replace=False))
    spazi = np.diff(np.r_[-1, barre]) - 1                                       # giorni liberi prima di ogni episodio
    fuori = np.zeros(n, bool); i = 0
    for e in range(E):
        i += int(spazi[e]) + (1 if e else 0); fuori[i:i + int(lun[e])] = True; i += int(lun[e])
    assert fuori.sum() == sotto.sum() and (fuori & ~np.r_[False, fuori[:-1]]).sum() == E
    return fuori


def registra(righe: list) -> None:
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)


def riga(versione: str, parametri: dict, x: pd.Series, c: pd.Series, esito: str, note: str, ordini=None) -> dict:
    m = numeri(x); testo = json.dumps(parametri, sort_keys=True)
    return {"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "prova": 235, "variante": versione, "parametri": testo,
            "impronta": hashlib.sha256(testo.encode()).hexdigest()[:12], "scala": "giornaliera", "codice": impronta_codice(), "seme": SEME,
            "giorni": len(x), "ordini": ordini, "totale": round(m["totale"], 5), "annuo": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
            "sharpe": round(m["sharpe"], 4), "sharpe_oltre_contanti": round(sharpe(x - c), 4), "esito": esito, "note": note}


def impronta_codice() -> str:
    return hashlib.sha256(b"".join((QUI / f).read_bytes() for f in ("dati.py", "segnale.py", "prova.py"))).hexdigest()[:12]


def main():
    M = mercato(); g, spy = M["g"], M["spy"]; c = contanti_giornalieri(g)
    s = pd.read_csv(QUI / "segnale.csv", parse_dates=["g"]).set_index("g")
    sera = (s.p < 0).shift(1)                                                   # stato noto la sera prima
    sotto = sera.reindex(g).astype(bool).to_numpy()
    serie, info = {}, {}
    for v, pesi in VERSIONI.items():
        serie[v], info[v] = conto(M, pesi, sotto)
    L = lettura(serie, spy, c)
    extra = {"V1 scarto 0,05%": conto(M, VERSIONI["V1"], sotto, scarto=0.0005)[0],
             "V1 chiusure delle barre": conto(M, VERSIONI["V1"], sotto, chiusure="ch_barre")[0]}
    # condizione 3: segnale rimescolato
    rng = np.random.default_rng(SEME); giri = []
    for n in range(GIRI):
        finto = rimescola(sotto, rng)
        R = lettura({v: conto(M, p, finto)[0] for v, p in VERSIONI.items()}, spy, c)["V1"]
        giri.append({"giro": n, "totale": R["numeri"]["totale"], "discesa": R["numeri"]["discesa"], "sharpe": R["numeri"]["sharpe"],
                     "cond1": R["cond1"], "prob_battere_spy": R["prob_battere_spy"], "prob_differenza": R["prob_differenza_scontata"],
                     "criterio": R["cond1"] and R["cond2"]})
    giri = pd.DataFrame(giri); giri.to_csv(QUI / "rimescolati.csv", index=False)
    passati = int(giri.criterio.sum()); v1 = L["V1"]["numeri"]
    # guadagno nei giorni di forte discesa e senza marzo 2020
    giu = spy < -0.02; marzo = (g >= "2020-03-01") & (g <= "2020-03-31")
    x = serie["V1"]
    giorni_giu = {"giorni": int(giu.sum()), "V1_somma": float(x[giu].sum()), "SPY_somma": float(spy[giu].sum()), "differenza_somma": float((x - spy)[giu].sum()),
                  "giorni_con_VIXY": int((giu & sotto).sum()), "differenza_somma_con_VIXY": float((x - spy)[giu & sotto].sum())}
    senza = {"V1": numeri(x[~marzo])["totale"], "SPY": numeri(spy[~marzo])["totale"], "marzo_V1": numeri(x[marzo])["totale"], "marzo_SPY": numeri(spy[marzo])["totale"]}
    pd.DataFrame({**serie, **extra, "SPY": spy, "contanti": c, "premio_negativo_la_sera_prima": sotto.astype(int)}).to_csv(QUI / "serie_giornaliere.csv", index_label="data")
    tutti = {"spy": numeri(spy), "spy_anni_composti": anni_composti(spy, c), "versioni": {v: {**L[v], "info": info[v]} for v in VERSIONI},
             "accanto": {n: {**numeri(y), "anni_in_perdita_composti": [a for a, q in anni_composti(y, c).items() if q <= 0]} for n, y in extra.items()},
             "rimescolati": {"passano_criterio": passati, "passano_cond1": int(giri.cond1.sum()), "con_totale_sopra_V1": int((giri.totale >= v1["totale"]).sum()),
                             "totale_mediano": float(giri.totale.median())},
             "giorni_giu": giorni_giu, "senza_marzo_2020": senza, "codice": impronta_codice()}
    (QUI / "risultati.json").write_text(json.dumps(tutti, indent=1, default=float))
    righe = []
    for v, p in VERSIONI.items():
        note = f"cond1={L[v]['cond1']} P_spy={L[v]['prob_battere_spy']:.3f} P_diff={L[v]['prob_differenza_scontata']:.3f}" + (" (fissata)" if v == "V1" else "")
        righe.append(riga(v, {"pesi": p, "base": BASE}, serie[v], c, L[v]["giudizio"]["scritta"], note, info[v]["ordini"]))
    for n, y in extra.items():
        righe.append(riga(n, {"pesi": VERSIONI["V1"], "base": BASE, "informazione": n}, y, c, "solo informazione", "fuori dall'esame"))
    righe.append(riga("V1 rimescolata (100 giri)", {"giri": GIRI, "seme": SEME}, x, c, f"criterio passa in {passati} giri su {GIRI}", "le misure della riga sono quelle di V1 vera"))
    registra(righe)
    print("giorni", len(g), "| SPY tot %.1f%% discesa %.1f%% sharpe %.2f" % (100 * tutti['spy']['totale'], 100 * tutti['spy']['discesa'], tutti['spy']['sharpe']))
    for v in VERSIONI:
        m = L[v]["numeri"]; e = L[v]["esame"]
        print(f"{v} tot {100*m['totale']:.1f}% ann {100*m['annuo']:.2f}% disc {100*m['discesa']:.1f}% sh {m['sharpe']:.2f} c1 {L[v]['cond1']} P {L[v]['prob_battere_spy']:.3f}/{L[v]['prob_differenza_scontata']:.3f} t {e['in_vigore']['t_robusto']:.2f} Pesame {e['esame']['sconto']['probabilita']:.3f}")
        print("   ", L[v]["giudizio"]["scritta"], "| composti in perdita", [a for a, q in L[v]["anni_composti"].items() if q <= 0])
    print("rimescolati", tutti["rimescolati"])
    print("giù", {k: round(v, 4) for k, v in giorni_giu.items()}); print("marzo", {k: round(v, 4) for k, v in senza.items()})
    for n, m in tutti["accanto"].items():
        print(n, "tot %.1f%% disc %.1f%%" % (100 * m["totale"], 100 * m["discesa"]))
    print("info V1", {k: round(v, 3) for k, v in info["V1"].items()})


if __name__ == "__main__":
    main()

"""Prova 257: conto giorno per giorno, spese, lettura ed esame. NON va lanciato prima che il controllo a mano dei 20 casi sia superato:
senza il file CONTROLLO_SUPERATO.txt si ferma subito. Uso: python3 -m stock.ricerca.prova_257.conto  (dopo dati.py, che scrive il pannello di passaggio).
`python3 -m stock.ricerca.prova_257.conto prova` gira su prezzi inventati, per controllare solo il codice."""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import GIORNI, esame, misure, prob_non_fortuna

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_257")
PASSAGGIO = Path("/tmp/claude-0/s/783908924507/scratchpad/p257_pannello.pkl")

BASE = 10000.0
SCARTO_PANIERE, SCARTO_FONDI, ASTA = 0.0005, 0.0002, 0.0043
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
DEBITO = 0.0675
VERSIONI = {"V1": {"mesi": 12, "nomi": 25, "peso": 0.012, "iwm": 0.30},
            "V2": {"mesi": 24, "nomi": 50, "peso": 0.006, "iwm": 0.30},
            "V3": {"mesi": 12, "nomi": 25, "peso": 0.020, "iwm": 0.50}}


def spese(valore, prezzo, vendita, scarto):
    azioni = valore / prezzo
    s = valore * scarto + azioni * ASTA
    if vendita:
        s += valore * SEC + min(azioni * FINRA, FINRA_MAX)
    return s


def simula(M, fondi, scelte, v, prestito=0.03, compensato=False):
    """M: matrici giorni x serie ro, rc, ao, ac (numpy) e 'giorni', 'col'. fondi: {nome: DataFrame o, c, ao, ac sugli stessi giorni}.
    scelte: {indice del giorno T: [serie]}. Rende (rendimenti giornalieri netti, contatori)."""
    giorni, ro, rc, ao, ac = M["giorni"], M["ro"], M["rc"], M["ao"], M["ac"]
    n = len(giorni)
    F = {k: {c: d[c].to_numpy(float) for c in ("o", "c", "ao", "ac")} for k, d in fondi.items()}
    valide = [np.flatnonzero(np.isfinite(ac[:, j])) for j in range(ac.shape[1])]
    E, lunghi, corti = BASE, {"SPY": 0.0, "IWM": 0.0}, {}  # corti: serie -> [valore, ultima corretta, ultima grezza, indice ultima barra]
    E_chiusura, R = BASE, np.zeros(n)
    k = {"ordini_nuovi_voluti": 0, "non_aperti_prezzo": 0, "non_aperti_senza_barra": 0, "uscite_dalla_borsa": 0, "margine": 0,
         "giorni_con_debito": 0, "spese": 0.0, "prestito": 0.0, "interessi": 0.0, "lunghi_massimo": 0.0}

    def paga(x, voce="spese"):
        nonlocal E
        E -= x
        k[voce] += x

    def chiudi(j):
        val, _, grezzo, _ = corti.pop(j)
        paga(spese(val, grezzo, False, SCARTO_PANIERE))

    for t in range(n):
        prima_E = E
        ricambio = t == 0 or (t - 1) in scelte
        # dalla chiusura di ieri all'apertura
        if t:
            for s in lunghi:
                m = F[s]["ao"][t] / F[s]["ac"][t - 1]
                E += lunghi[s] * (m - 1)
                lunghi[s] *= m
        for j in list(corti):
            p = corti[j]
            if np.isfinite(ac[t, j]):
                m = ao[t, j] / p[1]
                E -= p[0] * (m - 1)
                p[0], p[1], p[2], p[3] = p[0] * m, ao[t, j], ro[t, j], t
            else:
                i = np.searchsorted(valide[j], t)
                if i >= len(valide[j]) or valide[j][i] - p[3] > 10:
                    chiudi(j)
                    k["uscite_dalla_borsa"] += 1
        if ricambio:
            nomi = scelte.get(t - 1, [])
            E_o = E
            nuovi = {}
            for j in nomi:
                if j not in corti:
                    k["ordini_nuovi_voluti"] += 1
                    if not (np.isfinite(ro[t, j]) and np.isfinite(ao[t, j])):
                        k["non_aperti_senza_barra"] += 1
                        continue
                elif not np.isfinite(ac[t, j]):
                    nuovi[j] = corti[j][0]  # senza apertura non si tocca
                    continue
                quote = math.floor(v["peso"] * E_chiusura / rc[t - 1, j])
                if quote < 1:
                    k["non_aperti_prezzo"] += 1
                    continue
                nuovi[j] = quote * ro[t, j]
            for j in list(corti):
                if j not in nuovi:
                    chiudi(j)
            for j, voluto in nuovi.items():
                ora = corti[j][0] if j in corti else 0.0
                d = voluto - ora
                if abs(d) > 1e-9:
                    paga(spese(abs(d), ro[t, j], d > 0, SCARTO_PANIERE))
                if j in corti:
                    corti[j][0] = voluto
                else:
                    corti[j] = [voluto, ao[t, j], ro[t, j], t]
            if t == 0:
                iwm = v["iwm"] * E_o
            else:
                iwm = sum(p[0] for p in corti.values())
            for s, voluto in (("IWM", iwm), ("SPY", E_o - iwm)):
                d = voluto - lunghi[s]
                if abs(d) > 1e-9:
                    paga(spese(abs(d), F[s]["o"][t], d < 0, SCARTO_FONDI))
                lunghi[s] = voluto
        # dall'apertura alla chiusura
        for s in lunghi:
            m = F[s]["ac"][t] / F[s]["ao"][t]
            E += lunghi[s] * (m - 1)
            lunghi[s] *= m
        for j, p in corti.items():
            if np.isfinite(ac[t, j]):
                m = ac[t, j] / p[1]
                E -= p[0] * (m - 1)
                p[0], p[1], p[2], p[3] = p[0] * m, ac[t, j], rc[t, j], t
        # prestito, debito, margine
        dg = (giorni[t] - giorni[t - 1]).days if t else 1
        corto = sum(p[0] for p in corti.values())
        lungo = sum(lunghi.values())
        paga(corto * prestito * dg / 360, "prestito")
        debito = max(0.0, lungo - E - (corto if compensato else 0.0))
        if debito > 0.001 * E:
            k["giorni_con_debito"] += 1
        paga(debito * DEBITO * dg / 360, "interessi")
        k["lunghi_massimo"] = max(k["lunghi_massimo"], lungo / E)
        richiesto = 0.3 * lungo
        for p in corti.values():
            quote = p[0] / p[2]
            richiesto += max(5 * quote, 0.3 * p[0]) if p[2] >= 5 else max(2.5 * quote, p[0])
        if E < richiesto:
            k["margine"] += 1
            f = max(E, 0.0) / richiesto
            for s in lunghi:
                paga(spese(lunghi[s] * (1 - f), F[s]["c"][t], True, SCARTO_FONDI))
                lunghi[s] *= f
            for p in corti.values():
                paga(spese(p[0] * (1 - f), p[2], False, SCARTO_PANIERE))
                p[0] *= f
        R[t] = E / prima_E - 1
        E_chiusura = E
    return pd.Series(R, index=giorni), k


def totale(x):
    return float(np.prod(1 + x.to_numpy()) - 1)


def discesa(x):
    eq = np.cumprod(np.r_[1.0, 1 + x.to_numpy()])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def batte(x, spy):
    return bool(totale(x) > totale(spy) and discesa(x) >= discesa(spy))


def scelte_di(U, M, v):
    S = U[U.mesi < v["mesi"]].sort_values(["g", "mesi", "cik"]).groupby("g").head(v["nomi"])
    ig = M["giorni"].get_indexer
    return {int(ig([g])[0]): [M["col"][s] for s in x.sim] for g, x in S.groupby("g") if ig([g])[0] < len(M["giorni"]) - 1}


def lettura(R, spy, cont):
    """Le condizioni 1, 2 e 4 sulla V1 e gli anni di tutte le versioni."""
    sh = [misure(R[n] - cont)["sharpe"] for n in VERSIONI]
    diff = {n: R[n] - spy for n in VERSIONI}
    shd = [misure(d)["sharpe"] for d in diff.values()]
    x = R["V1"]
    e = esame(x, spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
    ed = esame(diff["V1"], sharpe_versioni=shd, n_versioni=3)
    iv = e["in_vigore"]
    neff = min(iv["giorni_efficaci"], len(x))
    m, mc = e["misure"], e["confronto_spy"]["misure"]
    capati = {"giorni_efficaci": neff, "t": m["sharpe"] * math.sqrt(neff / GIORNI),
              "probabilita": prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"]),
              "probabilita_sopra_spy": prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=mc["sharpe"])}
    composto = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    persi = (composto(x) - composto(cont.reindex(x.index)))
    return {"criterio_1": batte(x, spy), "p_sharpe_sopra_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "p_differenza_scontata": ed["esame"]["sconto"]["probabilita"], "t_robusto": iv["t_robusto"],
            "probabilita": iv["probabilita"], "sconto": e["esame"]["sconto"], "giorni": len(x), "giorni_efficaci": iv["giorni_efficaci"],
            "con_giorni_limitati": capati, "esame_intero": giudizio(e)["scritta"], "anni_in_perdita": giudizio(e)["anni_in_perdita"],
            "anni_in_perdita_composti": [int(a) for a, z in persi.items() if not z > 0]}


def fondi_veri(giorni):
    out = {}
    for s, f, adj, data in (("SPY", "SPY.csv", "Adj Close", "Date"), ("IWM", "yahoo_IWM.csv", "AdjClose", None)):
        d = pd.read_csv(DATI / f)
        d.index = pd.to_datetime(d[data] if data else d.iloc[:, 0])
        d = d.reindex(giorni)
        assert d[["Open", "Close", adj]].notna().all().all(), f"buchi in {s}"
        out[s] = pd.DataFrame({"o": d.Open, "c": d.Close, "ac": d[adj], "ao": d.Open * d[adj] / d.Close})
    return out


def registra(righe):
    with open(QUI / "varianti.csv", "a") as h:
        for variante, parametri, esito, note in righe:
            ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
            h.write(f'{ora},257,{variante},"{parametri}",{esito},"{note}"\n')


def main():
    if not (QUI / "CONTROLLO_SUPERATO.txt").exists():
        raise SystemExit("fermo: il controllo a mano dei 20 casi non risulta superato (manca CONTROLLO_SUPERATO.txt)")
    T = pd.read_pickle(PASSAGGIO)
    giorni = pd.DatetimeIndex(T["rc"].index)
    M = {k: T[k].to_numpy("float64") for k in ("ro", "rc", "ao", "ac")}
    M["giorni"], M["col"] = giorni, {s: j for j, s in enumerate(T["rc"].columns)}
    U = pd.read_parquet(QUI / "universo.parquet")
    fondi = fondi_veri(giorni)
    spy = fondi["SPY"].ac.pct_change()
    spy.iloc[0] = fondi["SPY"].ac.iloc[0] / fondi["SPY"].ao.iloc[0] - 1
    cont = contanti_giornalieri(giorni)
    R, K, info = {}, {}, {}
    for nome, v in VERSIONI.items():
        s = scelte_di(U, M, v)
        R[nome], K[nome] = simula(M, fondi, s, v)
        for etichetta, extra in (("prestito_0", {"prestito": 0.0}), ("prestito_25", {"prestito": 0.25}), ("debito_compensato", {"compensato": True})):
            x = simula(M, fondi, s, v, **extra)[0]
            info[f"{nome}_{etichetta}"] = {"totale": totale(x), "discesa": discesa(x), "batte": batte(x, spy)}
    pd.DataFrame({**R, "SPY": spy, "contanti": cont}).to_csv(QUI / "rendimenti.csv")
    # segnale rimescolato
    s1 = scelte_di(U, M, VERSIONI["V1"])
    pool = {int(giorni.get_indexer([g])[0]): np.array([M["col"][s] for s in x.sim]) for g, x in U.groupby("g")}
    caso = np.random.default_rng(257)
    giri = []
    for i in range(100):
        s = {t: list(caso.choice(pool[t], size=len(x), replace=False)) for t, x in s1.items()}
        x = simula(M, fondi, s, VERSIONI["V1"])[0]
        giri.append({"giro": i, "totale": totale(x), "discesa": discesa(x), "passa": batte(x, spy)})
    giri = pd.DataFrame(giri)
    giri.to_csv(QUI / "rimescolato.csv", index=False)
    E = pd.read_csv(DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False).set_index("simbolo")
    scelti = U[U.mesi < 12].sort_values(["g", "mesi", "cik"]).groupby("g").head(25)
    scelti = scelti[scelti.g < giorni[-1]]
    in_elenco = scelti.sim.isin(E.index)
    facile = E.facile_prestito.reindex(scelti.sim[in_elenco]).astype(str).eq("True")
    anni = pd.DataFrame({**R, "SPY": spy}).pipe(lambda d: (1 + d).groupby(d.index.year).prod() - 1)
    anni.to_csv(QUI / "anni.csv")
    tabella = {n: {"totale": totale(x), "discesa": discesa(x), "sharpe": misure(x - cont)["sharpe"], "batte_spy": batte(x, spy)} for n, x in {**R, "SPY": spy}.items()}
    out = {"versioni": tabella, "lettura_V1": lettura(R, spy, cont), "rimescolato_passa_su_100": int(giri.passa.sum()), "informazione": info,
           "contatori": K, "prestabili_oggi_fra_i_nomi_in_elenco": float(facile.mean()), "quota_nomi_fuori_elenco": float(1 - in_elenco.mean())}
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    registra([(n, f"autonomia<{v['mesi']}; fino a {v['nomi']} nomi a {v['peso']}; IWM {v['iwm']}",
               f"totale {tabella[n]['totale']:.3f} discesa {tabella[n]['discesa']:.3f} sharpe {tabella[n]['sharpe']:.2f}", f"batte SPY {tabella[n]['batte_spy']}")
              for n, v in VERSIONI.items()] + [("V1_rimescolato", "100 giri, seme 257", f"passano {int(giri.passa.sum())} su 100", "")]
             + [(n, "solo informazione", f"totale {d['totale']:.3f} discesa {d['discesa']:.3f}", "") for n, d in info.items()])
    print(pd.DataFrame(tabella).T.to_string())
    print(json.dumps(out["lettura_V1"], default=float))
    print("rimescolato", int(giri.passa.sum()), "su 100")


def prova_codice():
    g = pd.bdate_range("2016-01-04", periods=300)
    caso = np.random.default_rng(1)
    ac = 20 * np.exp(np.cumsum(caso.normal(0, 0.03, (300, 60)), axis=0))
    ac[150:, 0] = np.nan
    M = {"giorni": g, "col": {}, "ac": ac, "ao": ac * 1.001, "rc": ac.copy(), "ro": ac * 1.001}
    p = pd.Series(200 * np.exp(np.cumsum(caso.normal(0, 0.01, 300))), index=g)
    fondi = {k: pd.DataFrame({"o": p, "c": p, "ao": p, "ac": p}) for k in ("SPY", "IWM")}
    scelte = {t: list(range(25)) for t in range(20, 280, 21)}
    x, k = simula(M, fondi, scelte, VERSIONI["V1"])
    # senza nomi il conto deve seguire i fondi (qui identici) al netto delle sole spese
    y, _ = simula(M, fondi, {}, VERSIONI["V1"])
    atteso = p.iloc[-1] / p.iloc[0] - 1
    print("prova del codice: giorni", len(x), "senza nomi", round(totale(y), 4), "fondi", round(float(atteso), 4), "uscite", k["uscite_dalla_borsa"], "margine", k["margine"])


if __name__ == "__main__":
    prova_codice() if sys.argv[1:] == ["prova"] else main()

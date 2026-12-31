"""Prova 270: conto giornaliero delle tre versioni, confronti, segnale rimescolato ed esame. Regole: REGOLE.md e AMBIGUITA.md.
Stampa soltanto: non scrive file."""
import json
import math
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.contanti import contanti_giornalieri                 # noqa: E402
from stock.ricerca.giudizio import giudizio                             # noqa: E402
from stock.ricerca.prova_001 import esame as E                          # noqa: E402
from stock.ricerca.vault import controlla_serie                         # noqa: E402
import tavole as T                                                      # noqa: E402

CAPITALE = 10_000.0
TUTTI = T.FONDI + ["SPY"]
SPY = len(T.FONDI)
DOPO_2024 = {"XLB": 2.0, "XLE": 2.0, "XLK": 2.0, "XLU": 2.0, "ITA": 3.0}     # AMBIGUITA 10


def prezzi():
    fz = json.loads((T.DATI / "frazionamenti.json").read_text())
    ap, ch, vap, vch = {}, {}, {}, {}
    for s in TUTTI:
        d = pd.read_csv(T.DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        fatt = pd.Series(DOPO_2024.get(s, 1.0), index=d.index)
        for data, r in fz[s]:
            fatt[d.index < data] *= r
        ap[s] = d["Open"] * d["Adj"] / d["Close"]
        ch[s] = d["Adj"]
        vap[s] = d["Open"] * fatt
        vch[s] = d["Close"] * fatt
    return tuple(pd.DataFrame(x)[TUTTI] for x in (ap, ch, vap, vch))


AP, CH, VAP, VCH = prezzi()
assert not np.isnan(AP.loc["2015":].to_numpy()).any() and CH.index.max() == pd.Timestamp("2024-12-31")
GIORNI = CH.loc["2016-01-01":"2024-12-31"].index
assert str(GIORNI[0].date()) == "2016-01-04"
ap, ch, vap, vch = (x.loc[GIORNI].to_numpy(float) for x in (AP, CH, VAP, VCH))
PASSI = np.r_[1, np.diff(GIORNI.values).astype("timedelta64[D]").astype(int)]

# decisioni: ultimo giorno di ogni mese da dicembre 2015 a novembre 2024, eseguite il primo giorno del mese dopo
fine_mese = CH.groupby(CH.index.to_period("M")).tail(1)
R = fine_mese[T.FONDI].pct_change().loc["2015-12-01":"2024-11-30"]
assert len(R) == 108
ESEGUI = [int(GIORNI.searchsorted(d, side="right")) for d in R.index]
PESI = {a: T.pesi(a) for a in sorted({d.year - 2 for d in R.index})}


def segnali(solo_clienti=False):
    out = []
    for d, r in R.iterrows():
        c, f = (p.to_numpy() for p in PESI[d.year - 2])
        x = r.to_numpy()
        hc, hf = c.sum(1) > 0, f.sum(1) > 0
        sc, sf = np.where(hc, c @ x, np.nan), np.where(hf, f @ x, np.nan)
        out.append(sc if solo_clienti else np.nanmean(np.vstack([sc, sf]), axis=0))
    return np.array(out)


def scegli(s, n=5, alto=True):
    """I primi n per segnale (alti o bassi); segnali uguali in ordine alfabetico; senza segnale esclusi."""
    validi = [i for i in range(len(s)) if not np.isnan(s[i])]
    return sorted(validi, key=lambda i: (-s[i] if alto else s[i], T.FONDI[i]))[:n]


def pesi_bersaglio(sig, tipo):
    out = []
    for s in sig:
        w = np.zeros(len(TUTTI))
        if tipo == "cinque":
            w[scegli(s)] = 0.2
        elif tipo == "v2":
            w[SPY] = 1.0
            w[scegli(s)] += 0.1
            w[scegli(s, alto=False)] -= 0.1
        out.append(w)
    return out


def conto(bersagli, giorni_esegui, prestito=0.03, compensato=False, lordo=False):
    """Rende (serie dei rendimenti giornalieri, resoconto). Le posizioni u sono in quote rettificate."""
    piano = dict(zip(giorni_esegui, bersagli))
    u, cassa, prima = np.zeros(len(TUTTI)), CAPITALE, CAPITALE
    lun = cor = 0.0
    res = {"commissioni": 0.0, "tasse": 0.0, "interessi": 0.0, "prestito": 0.0, "scambiato": 0.0, "chiusure_forzate": 0,
           "corti_voluti": 0, "corti_non_aperti": 0, "corti_valore": [], "debito_medio": []}
    r = np.empty(len(GIORNI))

    def scambia(nuovo, p, vero):
        nonlocal u, cassa
        d = nuovo - u
        soldi = np.abs(d) * p
        azioni = soldi / vero
        comm = 0.0 if lordo else 0.0043 * azioni.sum()
        v = d < -1e-12
        tasse = 0.0 if lordo else float((20.60e-6 * soldi[v]).sum() + np.minimum(0.000166 * azioni[v], 8.30).sum())
        cassa -= float(d @ p) + comm + tasse
        u = nuovo
        res["commissioni"] += comm / prima
        res["tasse"] += tasse / prima
        res["scambiato"] += soldi.sum() / prima

    for t in range(len(GIORNI)):
        debito = max(0.0, lun - cor - prima) if compensato else max(0.0, lun - prima)
        interessi = 0.0 if lordo else debito * 0.0675 * PASSI[t] / 360
        affitto = 0.0 if lordo else cor * prestito * PASSI[t] / 360
        cassa -= interessi + affitto
        res["interessi"] += interessi / prima
        res["prestito"] += affitto / prima
        if t in piano:
            w = piano[t]
            eq = cassa + float(u @ ap[t])
            valore = w * eq
            for i in np.where(w < 0)[0]:
                n = math.floor(-valore[i] / vap[t, i] + 1e-9)
                res["corti_voluti"] += 1
                res["corti_non_aperti"] += n == 0
                res["corti_valore"].append(n * vap[t, i] / -valore[i])
                valore[i] = -n * vap[t, i]
            scambia(valore / ap[t], ap[t], vap[t])
        pos = u * ch[t]
        eq = cassa + float(pos.sum())
        lun, cor = float(pos[pos > 0].sum()), float(-pos[pos < 0].sum())
        if cor > 0:
            n = np.abs(pos) / vch[t]
            richiesta = 0.30 * lun + sum(max(5 * n[i], 0.30 * -pos[i]) if vch[t, i] >= 5 else max(2.5 * n[i], -pos[i])
                                         for i in np.where(pos < 0)[0])
            if eq < richiesta:
                scambia(np.zeros(len(TUTTI)), ch[t], vch[t])
                eq, lun, cor = cassa, 0.0, 0.0
                res["chiusure_forzate"] += 1
        assert eq > 0
        res["debito_medio"].append(max(0.0, lun - eq) / eq)
        r[t] = eq / prima - 1
        prima = eq
    res["finale"] = prima
    return pd.Series(r, index=GIORNI), res


def numeri(x):
    eq = np.cumprod(1 + x.to_numpy())
    picco = np.maximum.accumulate(np.maximum(eq, 1.0))
    return {"annuo": float(eq[-1] ** (252 / len(x)) - 1), "discesa": float((eq / picco - 1).min()), "sharpe": E.sharpe(x - CASSA),
            "finale": float(eq[-1] * CAPITALE)}


CASSA = contanti_giornalieri(GIORNI)
S = segnali()
VERSIONI = {
    "V1": conto(pesi_bersaglio(S, "cinque"), ESEGUI),
    "V2": conto(pesi_bersaglio(S, "v2"), ESEGUI),
    "V3": conto(pesi_bersaglio(segnali(True), "cinque"), ESEGUI)}
w24 = np.r_[np.full(24, 1 / 24), 0.0]
spy_w = np.r_[np.zeros(24), 1.0]
CONFRONTI = {"SPY": conto([spy_w], [0])[0], "24 uguali": conto([w24] * 108, ESEGUI)[0]}

if __name__ == "__main__":
    spy = CONFRONTI["SPY"]
    for s, _ in VERSIONI.values():
        controlla_serie(s, prova=270)
    print("giorni", len(GIORNI), "| contanti annuo", round(float(CASSA.mean() * 252), 4), "| SPY adj dal 4/1/16 apertura, annuo lordo",
          round(float((CH["SPY"].iloc[-1] / AP["SPY"].loc[GIORNI[0]]) ** (252 / len(GIORNI)) - 1), 4))
    for nome, x in [(k, v[0]) for k, v in VERSIONI.items()] + list(CONFRONTI.items()):
        n = numeri(x)
        print(f"{nome:9s} annuo {n['annuo']*100:6.2f}% discesa {n['discesa']*100:6.2f}% sharpe {n['sharpe']:.3f} finale {n['finale']:.0f}")
    anni = len(GIORNI) / 252
    for nome, (x, c) in VERSIONI.items():
        print(f"{nome} costi %/anno: comm {c['commissioni']/anni*100:.3f} tasse {c['tasse']/anni*100:.3f} debito {c['interessi']/anni*100:.2f}"
              f" prestito {c['prestito']/anni*100:.2f} | giri/anno {c['scambiato']/anni:.1f} | debito medio {np.mean(c['debito_medio']):.3f}"
              f" | chiusure {c['chiusure_forzate']} | corti {c['corti_voluti']} non aperti {c['corti_non_aperti']}"
              + (f" valore aperto {np.mean(c['corti_valore']):.3f}" if c["corti_valore"] else ""))
    # controllo indipendente di V1 senza spese: guadagno mese per mese da apertura ad apertura
    lordo = conto(pesi_bersaglio(S, "cinque"), ESEGUI, lordo=True)[0]
    tot = 1.0
    for k, t in enumerate(ESEGUI):
        fine = ap[ESEGUI[k + 1]] if k + 1 < len(ESEGUI) else ch[-1]
        sc = scegli(S[k])
        tot *= float(np.mean(fine[sc] / ap[t, sc]))
    print("controllo V1 lordo: conto", round(float((1 + lordo).prod()), 6), "mese per mese", round(tot, 6))

    sh = {k: E.sharpe(v[0] - CASSA) for k, v in VERSIONI.items()}
    diff = {k: v[0] - spy for k, v in VERSIONI.items()}
    shd = {k: E.sharpe(d) for k, d in diff.items()}
    for nome, (x, _) in VERSIONI.items():
        es = E.esame(x, confronto=spy, contanti=CASSA, sharpe_versioni=list(sh.values()), n_versioni=3)
        ed = E.esame(diff[nome], sharpe_versioni=list(shd.values()), n_versioni=3)
        iv, m, c = es["in_vigore"], es["misure"], es["confronto_spy"]
        neff = min(iv["giorni_efficaci"], len(x))
        p_cap = E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=c["misure"]["sharpe"])
        print(f"{nome} P(a) {c['probabilita_di_battere_lo_spy']:.3f} (giorni veri {p_cap:.3f}; SPY sharpe {c['misure']['sharpe']:.3f}) "
              f"P(b) {ed['esame']['sconto']['probabilita']:.3f} (sharpe diff {shd[nome]:.3f})")
        print(f"{nome} t {iv['t_robusto']:.2f} (giorni veri {m['sharpe']*math.sqrt(neff/252):.2f}; efficaci {iv['giorni_efficaci']}) "
              f"P sconto {es['esame']['sconto']['probabilita']:.3f} | {giudizio(es)['scritta']}")
        composto = {}
        for a, g in x.groupby(x.index.year):
            composto[a] = float((1 + g).prod() - (1 + CASSA.loc[g.index]).prod())
        print(f"{nome} anni persi somma {es['esame']['anni_non_positivi']} composto-interessi "
              f"{[a for a, v in composto.items() if v <= 0]} prodotto(1+r-c) {[a for a, v in es['per_anno_composto'].items() if v <= 0]}")
    print("per anno V1/SPY/24:", " ".join(
        f"{a}:{((1+VERSIONI['V1'][0][str(a)]).prod()-1)*100:.1f}/{((1+spy[str(a)]).prod()-1)*100:.1f}/{((1+CONFRONTI['24 uguali'][str(a)]).prod()-1)*100:.1f}"
        for a in range(2016, 2025)))

    # informazione, fuori dall'esame
    def riga(nome, x):
        n = numeri(x)
        print(f"info {nome}: annuo {n['annuo']*100:.2f}% discesa {n['discesa']*100:.2f}% sharpe {n['sharpe']:.3f}")

    riga("rendimento proprio", conto(pesi_bersaglio(R.to_numpy(), "cinque"), ESEGUI)[0])
    riga("V2 prestito zero", conto(pesi_bersaglio(S, "v2"), ESEGUI, prestito=0.0)[0])
    riga("V2 debito compensato", conto(pesi_bersaglio(S, "v2"), ESEGUI, compensato=True)[0])

    # segnale rimescolato (punto 4)
    rng = np.random.default_rng(270)
    base = numeri(spy)
    passa, annui = 0, []
    for _ in range(200):
        n = numeri(conto(pesi_bersaglio(np.array([rng.permutation(s) for s in S]), "cinque"), ESEGUI)[0])
        annui.append(n["annuo"])
        passa += n["annuo"] > base["annuo"] and n["discesa"] >= base["discesa"]
    v1 = numeri(VERSIONI["V1"][0])["annuo"]
    print(f"rimescolato: passa il punto 1 in {passa}/200; annuo mediano {np.median(annui)*100:.2f}% 95o {np.percentile(annui,95)*100:.2f}%; "
          f"giri sopra V1 {sum(a >= v1 for a in annui)}")

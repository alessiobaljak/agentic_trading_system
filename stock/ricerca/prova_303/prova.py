"""Prova 303: i settori dentro il mese. Regole in REGOLE.md, letture in AMBIGUITA.md. Uso: python3 -m stock.ricerca.prova_303.prova
Scambi solo alle aste di chiusura; rendimenti di Yahoo con dividendi; chiusure non corrette di Alpaca per quote intere e spese per azione. Seme 303."""
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna, sharpe
from stock.ricerca.vault import controlla_serie, taglia

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p303"
SET = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SIM = SET + ["SPY"]
CAPITALE = 10_000.0
VERSIONI = {"V1": "tre gambe, lunghi 3 corti 3 (fissata)", "V2": "tre gambe, corto SPY", "V3": "solo gambe A e B, lunghi 3 corti 3"}


def dati():
    y = taglia(pd.read_parquet(D / "yahoo.parquet").set_index("g"))
    adj = y.pivot_table(index=y.index, columns="sim", values="adj")[SIM]
    g = pd.read_parquet(D / "alpaca_grezze.parquet").pivot(index="g", columns="sim", values="c")[SIM]
    controlla_serie(adj, prova=303); controlla_serie(g, prova=303)
    r = adj.pct_change()
    assert not adj.isna().any().any() and not g.reindex(adj.loc["2016":].index).isna().any().any()
    return adj, r, g.reindex(adj.index)


def calendario(sedute):
    """Per ogni ciclo (mese m): C entra a D-10 ed esce a D-5 (dati fino a D-11); A entra a D-0 (dati fino a D-1) ed esce a T; B esce alla terza seduta."""
    pos = pd.Series(np.arange(len(sedute)), index=sedute)
    mesi = [v.to_numpy() for _, v in pos.groupby(sedute.to_period("M"))]
    out = []
    for k, m in enumerate(mesi):
        u = m[-1]
        c = dict(entra=u - 10, esce=u - 5, dati=u - 11)
        a = dict(entra=u, dati=u - 1)
        if k + 1 < len(mesi):
            a.update(esce=mesi[k + 1][0], fine_b=mesi[k + 1][2])
        else:
            a = None
        out.append((str(sedute[u].to_period("M")), c, a))
    return out


def ordine(adj, i):
    """Indici (forti, deboli) con i rendimenti totali delle 252 sedute fino alla seduta i; pari merito in ordine alfabetico."""
    tot = adj.iloc[i][SET] / adj.iloc[i - 252][SET] - 1
    ordinati = sorted(SET, key=lambda s: (-tot[s], s))
    return ordinati[:3], ordinati[-3:]


def piano(adj, versione, rimescola=None):
    """Elenco {seduta: (gamba, forti/lunghi, corti)} degli scambi all'asta; gamba None = si chiude. rimescola = {mese: permutazione}."""
    P = {}
    for mese, c, a in calendario(adj.index):
        def scegli(i):
            if rimescola is not None:
                o = rimescola[mese]; return o[:3], o[-3:]
            return ordine(adj, i)
        if versione != "V3" and c["dati"] >= 252:
            f, w = scegli(c["dati"])
            P[c["entra"]] = ("C", f, w); P[c["esce"]] = (None, [], [])
        if a is not None and a["dati"] >= 252:
            f, w = scegli(a["dati"])
            P[a["entra"]] = ("A", f, w); P[a["esce"]] = ("B", w, f); P[a["fine_b"]] = (None, [], [])
    return P


def conto(r, grezzo, cont, P, versione, prestito=0.03, frazioni=False):
    """Simula il conto da 10.000 $ dalla seduta 252. Rende (equity, registro)."""
    R, G, date = r[SIM].to_numpy(), grezzo[SIM].to_numpy(), r.index
    E, v, gamba = CAPITALE, np.zeros(10), None
    eq, gambe = [E], []
    reg = dict(spese=0.0, prestito=0.0, debito=0.0, contanti=0.0, gambe={"A": 0, "B": 0, "C": 0}, ordini=0, chiusure_forzate=0,
               copertura=[], lordo=[], per_gamba={"A": 0.0, "B": 0.0, "C": 0.0, "fuori": 0.0}, non_aperte=0)

    def scambia(i, nuovo):
        nonlocal E, v
        tot = 0.0
        for j in np.flatnonzero(np.abs(nuovo - v) > 1e-9):
            delta = nuovo[j] - v[j]; q = abs(delta) / G[i, j]
            costo = 0.0043 * q
            if delta < 0: costo += -delta * 20.60e-6 + min(0.000166 * q, 8.30)
            tot += costo; reg["ordini"] += 1
        E -= tot; reg["spese"] += tot; v = nuovo
        return tot

    primo = 252
    if primo in P and P[primo][0]: raise RuntimeError("entrata sulla seduta di partenza non prevista")
    for i in range(primo + 1, len(date)):
        giorni = (date[i] - date[i - 1]).days
        lunghi, corti = v[v > 0].sum(), -v[v < 0].sum()
        c_int = cont[i] * max(0.0, E - lunghi)
        c_pre = prestito * corti * giorni / 360
        c_deb = 0.0675 * max(0.0, lunghi - E) * giorni / 360
        pnl = float(v @ np.nan_to_num(R[i])) + c_int - c_pre - c_deb
        prima = E
        E += pnl; v = v * (1 + np.nan_to_num(R[i]))
        reg["contanti"] += c_int; reg["prestito"] += c_pre; reg["debito"] += c_deb
        attuale = gamba or "fuori"
        mant = 0.30 * v[v > 0].sum() + sum(max(5.0 * (-v[j] / G[i, j]), 0.30 * -v[j]) for j in np.flatnonzero(v < 0))
        if E < mant and np.any(v != 0):
            reg["chiusure_forzate"] += 1; scambia(i, np.zeros(10)); gamba = None
        costo = 0.0
        if i in P:
            g, lun, cor = P[i]
            nuovo = np.zeros(10)
            if g:
                for s in lun: nuovo[SIM.index(s)] = E / 3
                vendite = [("SPY", E)] if versione == "V2" else [(s, E / 3) for s in cor]
                for s, imp in vendite:
                    j = SIM.index(s); q = imp / G[i, j]
                    if not frazioni: q = math.floor(q)
                    if q <= 0: reg["non_aperte"] += 1
                    nuovo[j] = -q * G[i, j]
                reg["gambe"][g] += 1
                lu, co = nuovo[nuovo > 0].sum(), -nuovo[nuovo < 0].sum()
                reg["copertura"].append(co / lu); reg["lordo"].append((lu + co) / E)
            costo = scambia(i, nuovo); gamba = g
        # il guadagno del giorno va alla gamba che era aperta; il costo dello scambio alla gamba che si apre (o a quella che si chiude)
        reg["per_gamba"][attuale] += pnl / prima
        if i in P:
            reg["per_gamba"][P[i][0] or attuale] -= costo / prima
        eq.append(E)
        if E <= 0: raise RuntimeError("conto sotto zero")
    return pd.Series(eq, index=date[primo:]), reg


def misura(eq):
    x = eq.pct_change().dropna()
    return dict(annuo=(eq.iloc[-1] / eq.iloc[0]) ** (252 / len(x)) - 1, discesa=float((eq / eq.cummax() - 1).min()),
                sharpe=sharpe(x), finale=float(eq.iloc[-1]))


def registra(riga):
    f = QUI / "varianti.csv"; campi = ["ora_utc", "versione", "tipo", "descrizione", "gambe", "annuo", "spy_annuo", "discesa", "spy_discesa",
                                       "sharpe", "spy_sharpe", "spese_usd", "finale_usd", "anni_in_perdita", "esito", "codice"]
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=campi)
        if nuovo: w.writeheader()
        w.writerow({**{"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "codice": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]}, **riga})


def esegui():
    adj, r, grezzo = dati()
    cont_s = contanti_giornalieri(adj.index); cont = cont_s.to_numpy()
    out, serie = {}, {}
    for ver, desc in VERSIONI.items():
        P = piano(adj, ver)
        eq, reg = conto(r, grezzo, cont, P, ver)
        x = eq.pct_change().dropna(); spy = r.SPY.reindex(x.index)
        spyeq = pd.concat([pd.Series([CAPITALE], index=eq.index[:1]), CAPITALE * (1 + spy).cumprod()])
        serie[ver] = dict(x=x, spy=spy, eq=eq, spyeq=spyeq, reg=reg)
    c = cont_s
    sh = [sharpe(s["x"] - c.reindex(s["x"].index)) for s in serie.values()]
    sh_diff = [sharpe(s["x"] - s["spy"]) for s in serie.values()]
    for (ver, s), _ in zip(serie.items(), sh):
        x, spy, reg = s["x"], s["spy"], s["reg"]
        es = esame(x, confronto=spy, contanti=c.reindex(x.index), sharpe_versioni=sh, n_versioni=3)
        diff = esame(x - spy, sharpe_versioni=sh_diff, n_versioni=3)
        g = giudizio(es)
        m, ms = misura(s["eq"]), misura(s["spyeq"])
        n_vero = len(x); n_cap = min(es["in_vigore"]["giorni_efficaci"], n_vero)
        mm, msp = es["misure"], es["confronto_spy"]["misure"]
        cap = dict(giorni=n_cap, t=mm["sharpe"] * math.sqrt(n_cap / 252),
                   prob_sopra_spy=prob_non_fortuna(mm["sharpe"], n_cap, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"]))
        anni = {}
        for a, q in x.groupby(x.index.year):
            sq, cq = spy.loc[q.index], c.reindex(q.index)
            anni[int(a)] = dict(conto=(1 + q).prod() - 1, spy=(1 + sq).prod() - 1, contanti=(1 + cq).prod() - 1,
                                oltre_somma=es["per_anno"][a] if a in es["per_anno"] else es["per_anno"][int(a)],
                                oltre_composto=es["per_anno_composto"][int(a)],
                                discesa=float(((1 + q).cumprod() / (1 + q).cumprod().cummax().clip(lower=1) - 1).min()))
        out[ver] = dict(descrizione=VERSIONI[ver], inizio=str(s["eq"].index[0].date()), fine=str(s["eq"].index[-1].date()), giorni=n_vero,
                        misura=m, spy=ms, esame=es, differenza=diff, giudizio=g, giorni_veri=cap, anni=anni,
                        reg={**reg, "copertura": [float(np.min(reg["copertura"])), float(np.mean(reg["copertura"]))],
                             "lordo": [float(np.mean(reg["lordo"])), float(np.max(reg["lordo"]))]},
                        criterio1=bool(m["annuo"] > ms["annuo"] and m["discesa"] >= ms["discesa"]))
        registra(dict(versione=ver, tipo="versione", descrizione=VERSIONI[ver], gambe=sum(reg["gambe"].values()), annuo=round(m["annuo"], 5),
                      spy_annuo=round(ms["annuo"], 5), discesa=round(m["discesa"], 5), spy_discesa=round(ms["discesa"], 5),
                      sharpe=round(m["sharpe"], 3), spy_sharpe=round(ms["sharpe"], 3), spese_usd=round(reg["spese"] + reg["prestito"] + reg["debito"], 2),
                      finale_usd=round(m["finale"], 2), anni_in_perdita=" ".join(map(str, g["anni_in_perdita"])), esito=g["scritta"]))
        # informazione, fuori dall'esame: prestito zero; corti con le frazioni
        for nome, kw in (("prestito zero", dict(prestito=0.0)), ("corti con frazioni", dict(frazioni=True))):
            eq2, reg2 = conto(r, grezzo, cont, piano(adj, ver), ver, **kw)
            m2 = misura(eq2); out[ver][nome] = m2
            registra(dict(versione=ver, tipo="informazione", descrizione=nome, gambe=sum(reg2["gambe"].values()), annuo=round(m2["annuo"], 5),
                          discesa=round(m2["discesa"], 5), sharpe=round(m2["sharpe"], 3),
                          spese_usd=round(reg2["spese"] + reg2["prestito"] + reg2["debito"], 2), finale_usd=round(m2["finale"], 2), esito="solo informazione"))

    rng = np.random.default_rng(303)
    mesi = [m for m, _, _ in calendario(adj.index)]
    ms = out["V1"]["spy"]; giri = []
    for _ in range(100):
        perm = {m: list(rng.permutation(SET)) for m in mesi}
        eq, _reg = conto(r, grezzo, cont, piano(adj, "V1", perm), "V1")
        giri.append(misura(eq))
    gi = pd.DataFrame(giri); gi.to_csv(QUI / "rimescolato.csv", index=False)
    passa = int(((gi.annuo > ms["annuo"]) & (gi.discesa >= ms["discesa"])).sum())
    out["rimescolato"] = dict(giri=100, passa_criterio1=passa, annuo_mediano=float(gi.annuo.median()), annuo_95=float(gi.annuo.quantile(0.95)),
                              annuo_max=float(gi.annuo.max()), quanti_sotto_V1=int((gi.annuo < out["V1"]["misura"]["annuo"]).sum()))
    registra(dict(versione="V1", tipo="controllo", descrizione="segnale rimescolato 100 giri seme 303", annuo=round(float(gi.annuo.median()), 5),
                  esito=f"criterio 1 passa {passa} volte su 100 (massimo 5)"))
    pd.DataFrame({k: s["eq"] for k, s in serie.items()} | {"SPY": serie["V1"]["spyeq"]}).to_csv(QUI / "serie.csv", index_label="data")
    (QUI / "esiti.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False), encoding="utf-8")
    return out


def stampa(out):
    for ver in VERSIONI:
        o = out[ver]; m, s, e = o["misura"], o["spy"], o["esame"]
        print(f"{ver} {o['inizio']} gambe {o['reg']['gambe']} annuo {m['annuo']:.2%} spy {s['annuo']:.2%} dd {m['discesa']:.1%} spy {s['discesa']:.1%} "
              f"sh {m['sharpe']:.2f}/{s['sharpe']:.2f} finale {m['finale']:.0f}/{s['finale']:.0f}")
        print(f"  P_sopra {e['confronto_spy']['probabilita_di_battere_lo_spy']:.3f} P_diff {o['differenza']['esame']['sconto']['probabilita']:.3f} "
              f"P_propria {e['esame']['sconto']['probabilita']:.3f} t {e['in_vigore']['t_robusto']:.2f} eff {e['in_vigore']['giorni_efficaci']}/{o['giorni']} cap {o['giorni_veri']}")
        print(f"  {o['giudizio']['scritta']}")
    print(out["rimescolato"])


if __name__ == "__main__":
    try:
        stampa(esegui())
    except Exception as err:
        registra(dict(versione="-", tipo="errore", descrizione=f"{type(err).__name__}: {err}"[:200], esito="interrotta"))
        raise

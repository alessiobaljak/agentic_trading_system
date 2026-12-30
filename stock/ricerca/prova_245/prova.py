"""Prova 245: le tre versioni, l'esame e il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_245.prova"""
import csv, hashlib, json, math, subprocess, sys, warnings
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_245 import gruppi as GR
from stock.ricerca.prova_245.comune import D, QUI
from stock.ricerca.prova_245.motore import Mercato, simula
from stock.ricerca.prova_245.scarica import leggi

warnings.filterwarnings("ignore")
VERSIONI = {"V1": dict(soglia=-0.005, esteri=False), "V2": dict(soglia=-0.01, esteri=False), "V3": dict(soglia=-0.005, esteri=True)}


def prepara():
    C, O, CR, DV, pezzi, G, segnali = GR.tutti()
    Sc = {}
    for (anno, k), d in G.items():
        s, sd, c = GR.scarti(C, pezzi, d["membri"], anno)
        pos = C.index.get_indexer(s.index)
        Sc[(anno, k)] = ({(int(pos[i]), m): v for m in s.columns for i, v in enumerate(s[m].to_numpy()) if v == v}, d["membri"])
    aste = pd.concat([pd.read_parquet(f) for f in sorted((D / "aste").glob("*.parquet"))])
    spy = pd.read_csv(D.parent / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    spy = vault.taglia(spy).pct_change()
    assert spy.reindex(C.index[1:]).notna().all(), "buchi nello SPY"
    f = pd.read_csv(QUI / "fondi.csv", keep_default_na=False)
    difficili = set(f[(f.stato == "active") & (f.facile.astype(str) != "True")].simbolo)
    M = Mercato(C, CR, aste, G, Sc, spy, difficili)
    segnali["t"] = C.index.get_indexer(pd.to_datetime(segnali.g))
    esteri = pd.read_csv(QUI / "esteri.csv", keep_default_na=False)
    return M, G, segnali, set(esteri[esteri.titoli_esteri].fondo)


def filtra(G, segnali, soglia, esteri, lista):
    s = segnali[segnali.scarto < soglia]
    if esteri:
        buoni = {k for k, d in G.items() if all(m in lista for m in d["membri"])}
        s = s[[(a, k) in buoni for a, k in zip(s.anno, s.gruppo)]]
    return s.sort_values(["t", "scarto", "fondo"])


def ordini(G, s, caso=None):
    o = {}
    for r in s.itertuples():
        k = (r.anno, r.gruppo); membri = G[k]["membri"]
        a = r.fondo if caso is None else membri[caso.integers(len(membri))]
        b = next(m for m in membri if m != a)                # membri già in ordine di controvalore
        o.setdefault(r.t, []).append((k, a, b))
    return o


def discesa(r):
    q = np.r_[1.0, np.cumprod(1 + r.to_numpy())]
    return float((q / np.maximum.accumulate(q) - 1).min())


def totale(r): return float(np.prod(1 + r) - 1)


def main():
    M, G, segnali, lista = prepara()
    spy = pd.Series(M.spy, M.giorni)
    R = {v: simula(M, ordini(G, filtra(G, segnali, **p, lista=lista))) for v, p in VERSIONI.items()}
    idx = R["V1"]["r"].index; spy = spy.reindex(idx); cont = contanti_giornalieri(idx)
    vault.controlla_serie(R["V1"]["r"])
    sh = [E.sharpe(R[v]["r"] - cont) for v in VERSIONI]
    shd = [E.sharpe(R[v]["r"] - spy) for v in VERSIONI]
    fuori = {}
    for v, x in R.items():
        r = x["r"]
        es = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        dif = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        r2 = simula(M, ordini(G, filtra(G, segnali, **VERSIONI[v], lista=lista)), spread=False)["r"]
        iv = es["in_vigore"]; n_vero = min(iv["giorni_efficaci"], len(r)); m = es["misure"]
        dv = dif["in_vigore"]; dm = dif["misure"]
        dentro = [s for s in sh if abs(s * math.sqrt(len(r) / 252)) <= 3]
        from stock.ricerca.prova_018 import conto as CO
        p_disc = CO.sharpe_corretto(m["sharpe"], n_vero, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3)
        dd = [s for s in shd if abs(s * math.sqrt(len(r) / 252)) <= 3]
        nd = min(dv["giorni_efficaci"], len(r))
        op = x["op"]
        fuori[v] = dict(
            rendimento_totale=totale(r), annuo=(1 + totale(r)) ** (252 / len(r)) - 1, finale=x["finale"], discesa=discesa(r),
            spy_totale=totale(spy), spy_annuo=(1 + totale(spy)) ** (252 / len(r)) - 1, spy_discesa=discesa(spy),
            punto1=bool(totale(r) > totale(spy) and discesa(r) >= discesa(spy)),
            sharpe_oltre_contanti=m["sharpe"], sharpe=E.sharpe(r), spy_sharpe_oltre_contanti=es["confronto_spy"]["misure"]["sharpe"],
            prob_battere_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_differenza_scontata=dif["esame"]["sconto"]["probabilita"], sharpe_differenza=E.sharpe(r - spy),
            t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(r), prob_scontata=es["esame"]["sconto"]["probabilita"],
            t_con_giorni_veri=m["sharpe"] * math.sqrt(n_vero / 252), prob_scontata_giorni_veri=p_disc,
            prob_battere_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], n_vero, m["asimmetria"], m["curtosi"], es["confronto_spy"]["misure"]["sharpe"]),
            prob_differenza_giorni_veri=CO.sharpe_corretto(dm["sharpe"], nd, dm["asimmetria"], dm["curtosi"], dd if len(dd) >= 2 else shd, 3),
            esame=giudizio(es), anni_somma=es["per_anno"], anni_composto=es["per_anno_composto"],
            anni_composto_meno_contanti={int(a): totale(r[r.index.year == a]) - totale(cont[cont.index.year == a]) for a in range(2017, 2025)},
            anni_conto={int(a): totale(r[r.index.year == a]) for a in range(2017, 2025)},
            anni_spy={int(a): totale(spy[spy.index.year == a]) for a in range(2017, 2025)},
            operazioni=len(op), per_anno_op=op.groupby(pd.to_datetime(op.entrata).dt.year).size().to_dict(),
            media_netta_op=float(op.netto_su_conto.mean()), vinte=float((op.netto > 0).mean()), netto_coppie_dollari=float(op.netto.sum()),
            illiquide=int(op.illiquido.sum()), sedute_medie=float(op.sedute.mean()), conteggi=x["n"], totali=x["tot"],
            senza_spread_totale=totale(r2), compensato_totale=totale(x["compensato"]))
        op.to_csv(QUI / f"operazioni_{v}.csv", index=False)
    pd.DataFrame({**{v: R[v]["r"] for v in R}, "spy": spy, "contanti": cont}).to_csv(QUI / "serie.csv")
    # segnale rimescolato
    s1 = filtra(G, segnali, **VERSIONI["V1"], lista=lista)
    righe = []
    for giro in range(100):
        x = simula(M, ordini(G, s1, np.random.default_rng([245, giro])))
        r = x["r"]
        righe.append(dict(giro=giro, totale=totale(r), discesa=discesa(r), passa=bool(totale(r) > totale(spy) and discesa(r) >= discesa(spy)), operazioni=len(x["op"])))
    g = pd.DataFrame(righe); g.to_csv(QUI / "rimescolato.csv", index=False)
    fuori["rimescolato"] = dict(passano=int(g.passa.sum()), totale_mediano=float(g.totale.median()), totale_max=float(g.totale.max()),
                               sotto_v1=int((g.totale < fuori["V1"]["rendimento_totale"]).sum()), operazioni_mediane=float(g.operazioni.median()))
    (QUI / "risultati.json").write_text(json.dumps(fuori, indent=1, default=float))
    registra(fuori)
    for v in VERSIONI:
        f = fuori[v]
        print(v, f"tot {f['rendimento_totale']:.4f} spy {f['spy_totale']:.4f} dd {f['discesa']:.4f}/{f['spy_discesa']:.4f} op {f['operazioni']} P {f['prob_battere_spy']:.3f}/{f['prob_differenza_scontata']:.3f}", f["esame"]["scritta"])
    print(fuori["rimescolato"])


def registra(F):
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc prova variante parametri impronta scala commit seme operazioni rendimento_totale annuo discesa sharpe costi_dollari esito note".split())
        for v, p in VERSIONI.items():
            par = json.dumps(p, sort_keys=True); x = F[v]
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 245, v, par, hashlib.sha1(par.encode()).hexdigest()[:10], "giornaliera", commit, 245,
                        x["operazioni"], round(x["rendimento_totale"], 5), round(x["annuo"], 5), round(x["discesa"], 5), round(x["sharpe"], 4), round(x["totali"]["costi"], 2),
                        x["esame"]["scritta"], f"punto1={x['punto1']}"])


if __name__ == "__main__":
    main()

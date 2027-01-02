"""Passo 6: le tre versioni, l'esame intero, le informazioni accanto e il segnale rimescolato (200 giri, seme 363). Dopo pannello, serie, casi e minuti.
Scrive dati/p363/esito.json e aggiunge in coda a varianti.csv."""
import datetime, json, math
import numpy as np, pandas as pd
from comune import *
import motore as Mo
from stock.ricerca.prova_001 import esame as Es
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.giudizio import giudizio

REG = Path("/home/user/agentic_trading_system/stock/ricerca/prova_363/varianti.csv")


def semplici(x):
    eq = np.cumprod(1 + x.to_numpy())
    mesi = x.groupby([x.index.year, x.index.month]).agg(["size", lambda s: (1 + s).prod() - 1])
    mesi.columns = ["n", "r"]
    mesi = mesi[mesi.n >= 10]
    return dict(annuo=float(eq[-1] ** (252 / len(x)) - 1), discesa=float((eq / np.maximum.accumulate(np.r_[1.0, eq])[1:] - 1).min()),
                sharpe=Es.sharpe(x), mesi=len(mesi), mesi_su_100=round(float(100 * (mesi.r > 0).mean()), 1),
                anni={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)})


def criterio(x, spy):
    a, b = semplici(x), semplici(spy)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def esame_intero(x, spy, c, sharpe_v, sharpe_d):
    r = Es.esame(x, spy, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    d = Es.esame(x - spy, sharpe_versioni=sharpe_d, n_versioni=3)
    m, iv = r["misure"], r["in_vigore"]
    n = min(iv["giorni_efficaci"], len(x))
    dentro = [v for v in sharpe_v if abs(v * math.sqrt(len(x) / 252)) <= 3]
    md, idv = d["misure"], d["in_vigore"]
    nd = min(idv["giorni_efficaci"], len(x))
    dd = [v for v in sharpe_d if abs(v * math.sqrt(len(x) / 252)) <= 3]
    composto = [int(a) for a, s in x.groupby(x.index.year) if (1 + s).prod() <= (1 + c.reindex(s.index)).prod()]
    tetto = dict(giorni=n, t=m["sharpe"] * math.sqrt(n / 252),
                 p_sconto=C18.sharpe_corretto(m["sharpe"], n, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sharpe_v, 3),
                 p_spy=Es.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], r["confronto_spy"]["misure"]["sharpe"]),
                 p_differenza=C18.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], dd if len(dd) >= 2 else sharpe_d, 3))
    return dict(giudizio=giudizio(r), t=iv["t_robusto"], giorni=len(x), giorni_efficaci=iv["giorni_efficaci"], p_sconto=r["esame"]["sconto"]["probabilita"],
                p_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"], sharpe_oltre=m["sharpe"],
                sharpe_spy_oltre=r["confronto_spy"]["misure"]["sharpe"], per_anno_somma=r["per_anno"], per_anno_composto_oltre=r["per_anno_composto"],
                anni_composto_in_perdita=composto, col_tetto=tetto)


def riassunto(M, o):
    t = o["tratte"]
    s = semplici(o["x"])
    chiuse = t[t.uscita.notna()]
    tenute = [M.giorni.get_loc(u) - M.giorni.get_loc(e) for e, u in zip(chiuse.entrata, chiuse.uscita)]
    s.update({k: o[k] for k in ("operazioni", "ordini", "salti", "spese", "investito", "posti", "aperte", "finale")})
    s.update(netto_medio=float(chiuse.netto.mean()), netto_mediano=float(chiuse.netto.median()), in_guadagno=float((chiuse.netto > 0).mean()),
             peggiore=float(chiuse.netto.min()), migliore=float(chiuse.netto.max()), sedute_medie=float(np.mean(tenute)), sedute_massime=int(max(tenute)),
             forzate=int(chiuse.forzata.sum()), per_anno_operazioni={int(a): int(v) for a, v in t.entrata.dt.year.value_counts().sort_index().items()},
             netto_medio_per_anno={int(a): float(v) for a, v in chiuse.groupby(chiuse.entrata.dt.year).netto.mean().items()},
             in_apertura=float((t.pagato < t.limite * (1 - 1e-9)).mean()))
    return s


def rimescolato(M, vera, giri=200):
    pool = M.pool[M.pool.vol100.notna()].copy()
    pool["q"] = pool.groupby("data").vol100.transform(lambda v: np.minimum((v.rank(method="first", pct=True) * 5).apply(np.ceil), 5)).astype(int)
    pool = pool[pool.data.isin(M.giorni[list(vera["n_ord"])])]
    per, quinto = {}, {}
    campi = [pool[k].to_numpy() for k in ("i", "c_a", "c_r", "l1", "o1", "dol21")]
    for j, (k, q) in enumerate(zip(M.giorni.get_indexer(pool.data), pool.q.to_numpy())):
        riga = tuple(x[j] for x in campi)
        per.setdefault((int(k), int(q)), []).append(riga)
        quinto[(int(k), int(riga[0]))] = int(q)
    gen = np.random.default_rng(363)

    def scelta(k, tenuti):
        presi, out = set(tenuti), []
        for i in vera["n_ord"].get(k, []):
            lista = per[(k, quinto[(k, int(i))])]
            for _ in range(200):
                r = lista[int(gen.integers(len(lista)))]
                if r[0] not in presi:
                    presi.add(r[0])
                    out.append(r)
                    break
        return out

    res = []
    for g in range(giri):
        o = Mo.conto(M, Mo.VERSIONI["A"], scelta=scelta)
        s = semplici(o["x"])
        res.append((s["annuo"], s["discesa"], criterio(o["x"], M.spy), o["operazioni"], o["ordini"]))
    return np.array(res, float)


def main():
    M = Mo.Mercato()
    c, spy = M.contanti, M.spy
    usi = {k: Mo.conto(M, z) for k, z in Mo.VERSIONI.items()}
    sharpe_v = [Es.sharpe(usi[k]["x"] - c) for k in usi]
    sharpe_d = [Es.sharpe(usi[k]["x"] - spy) for k in usi]
    out = {"spy": semplici(spy), "contanti": semplici(c), "versioni": {}, "informazione": {}}
    nuovo = not REG.exists()
    for k, z in Mo.VERSIONI.items():
        o = usi[k]
        v = dict(riassunto(M, o), criterio=criterio(o["x"], spy), **esame_intero(o["x"], spy, c, sharpe_v, sharpe_d))
        out["versioni"][k] = v
        o["x"].rename("r").to_csv(P / f"serie_{k}.csv")
        o["tratte"].to_csv(P / f"tratte_{k}.csv", index=False)
        with REG.open("a") as f:
            if nuovo:
                f.write("ora_utc,versione,limite,posti,operazioni,annuo,discesa,sharpe_oltre_contanti,esito\n")
                nuovo = False
            f.write(f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M},{k},{z},10,{v['operazioni']},{v['annuo']:.4f},{v['discesa']:.4f},{v['sharpe_oltre']:.3f},\"{v['giudizio']['scritta']}\"\n")
    for nome, arg in (("A mezzo punto sotto il limite", dict(margine=0.005)), ("A senza titoli sotto 1 milione al giorno", dict(minimo_dollari=1e6)),
                      ("A uscita forzata meno 50%", dict(sconto_forzata=0.5))):
        o = Mo.conto(M, Mo.VERSIONI["A"], **arg)
        out["informazione"][nome] = dict(riassunto(M, o), criterio=criterio(o["x"], spy), **esame_intero(o["x"], spy, c, sharpe_v, sharpe_d))
    g = rimescolato(M, usi["A"])
    a = out["versioni"]["A"]
    out["rimescolato"] = dict(giri=len(g), passano=int(g[:, 2].sum()), annuo_medio=float(g[:, 0].mean()), annuo_95=float(np.quantile(g[:, 0], 0.95)), annuo_massimo=float(g[:, 0].max()),
                              sopra_la_vera=int((g[:, 0] >= a["annuo"]).sum()), discesa_media=float(g[:, 1].mean()), operazioni_medie=float(g[:, 3].mean()), ordini_medi=float(g[:, 4].mean()))
    t = usi["A"]["tratte"]
    tondo = np.floor(t.limite * 100 + 1e-6) / 100
    out["A_non_riempite_col_limite_al_centesimo"] = int((t.minimo >= tondo - 1e-9).sum())
    (P / "esito.json").write_text(json.dumps(out, indent=1, default=float))
    for k, v in {**out["versioni"], **out["informazione"]}.items():
        print(f"{k[:28]:28} op {v['operazioni']} annuo {v['annuo']:.4f} disc {v['discesa']:.3f} crit {v['criterio']} t {v['t']:.2f} p {v['p_sconto']:.2f}/{v['p_spy']:.2f}/{v['p_differenza']:.2f} anni- {v['giudizio']['anni_in_perdita']}")
    print("SPY", round(out["spy"]["annuo"], 4), round(out["spy"]["discesa"], 4), "| rimescolato passa", out["rimescolato"]["passano"], "su 200")


main()

"""Prova 369: le tre versioni, la lettura scritta nelle regole e l'esame. Registra in varianti.csv (solo in aggiunta), scrive risultati.json e tabelle.txt."""
import json, pickle, datetime as dt, os, warnings
import mattoni as MT
import numpy as np, pandas as pd
import conto, scelta
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as ES
from stock.ricerca.giudizio import giudizio

QUI = "/home/user/agentic_trading_system/stock/ricerca/prova_369/"
NOMI = dict(A="coperta solo sotto la media a 200, regole ogni anno", B="sempre coperta, regole ogni anno", C="come A, regole scelte una volta sui fondi")
NOTA = "secondo calcolo, con gli interessi sul comprato oltre il 100 per cento; "


def registra(v, cosa):
    f = QUI + "varianti.csv"
    nuovo = not os.path.exists(f)
    with open(f, "a") as h:
        if nuovo:
            h.write("ora_utc,versione,descrizione,esito\n")
        h.write(f"{dt.datetime.utcnow():%Y-%m-%d %H:%M},{v},\"{NOMI[v]}\",\"{cosa}\"\n")


def misure(r):
    eq = np.r_[1.0, np.cumprod(1 + r.to_numpy())]
    m = r.groupby(r.index.to_period("M")).agg(lambda x: float((1 + x).prod() - 1) if len(x) >= 10 else np.nan).dropna()
    return dict(annuo=float(eq[-1] ** (252 / len(r)) - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()), sharpe=ES.sharpe(r),
                finale=float(10000 * eq[-1]), mesi_guadagno=float(100 * (m > 0).mean()), mesi=len(m))


def per_anno(r):
    return {int(a): float((1 + x).prod() - 1) for a, x in r.groupby(r.index.year)}


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    J = json.load(open(QUI + "regole.json"))
    V = J["regole"]; nomi = J["nomi"]
    B = pickle.load(open(MT.D + "p369/tmp/blocco_S.pkl", "rb"))
    giorni = B["giorni"]
    anni = range(2016, 2025)
    cand = {"A": conto.segnali(B, {a: V[str(a)] for a in anni})}
    cand["B"] = cand["A"]
    cand["C"] = conto.segnali(B, {a: V["C"] for a in anni})
    S = MT.spy()
    spy = S.c.pct_change().reindex(giorni)
    c = contanti_giornalieri(giorni)
    R, D = {}, {}
    for v in "ABC":
        try:
            R[v], D[v] = conto.simula(B, cand[v], coperta_sempre=v == "B")
        except Exception as e:
            registra(v, "interrotta da errore " + type(e).__name__); raise
    ms = misure(spy)
    sharpe_oltre = [ES.sharpe(R[v] - c) for v in "ABC"]
    sharpe_diff = [ES.sharpe(R[v] - spy) for v in "ABC"]
    out = dict(spy=ms, spy_per_anno=per_anno(spy), contanti_per_anno=per_anno(c), versioni={})
    for v in "ABC":
        r, d = R[v], D[v]
        m = misure(r)
        e = ES.esame(r, confronto=spy, contanti=c, sharpe_versioni=sharpe_oltre, n_versioni=3)
        g = giudizio(e)
        ed = ES.esame(r - spy, sharpe_versioni=sharpe_diff, n_versioni=3)
        iv = e["in_vigore"]
        x = r - c
        # t e probabilita' con i giorni efficaci mai sopra i giorni veri
        ne = min(iv["giorni_efficaci"], len(x))
        cap = dict(t=e["misure"]["sharpe"] * np.sqrt(ne / 252), prob=ES.prob_non_fortuna(e["misure"]["sharpe"], ne, e["misure"]["asimmetria"], e["misure"]["curtosi"]),
                   batte=ES.prob_non_fortuna(e["misure"]["sharpe"], ne, e["misure"]["asimmetria"], e["misure"]["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]))
        pa, pc = per_anno(r), per_anno(c)
        perdita_composta = [a for a in pa if pa[a] - pc[a] <= 0]
        t = d["trade"]
        anni_op = pd.Series([giorni[k[0]].year for k in t]).value_counts().sort_index().to_dict()
        alt = {}
        for nome, p in (("prestito_0", 0.0), ("prestito_15", 0.15)):
            r2 = conto.simula(B, cand[v], coperta_sempre=v == "B", prestito=p)[0]
            alt[nome] = misure(r2) | dict(anni_in_perdita=[a for a, y in (r2 - c).groupby(r2.index.year) if y.sum() <= 0])
        crit1 = bool(m["finale"] > ms["finale"] and m["discesa"] >= ms["discesa"])
        out["versioni"][v] = dict(
            **m, sharpe_oltre=e["misure"]["sharpe"], criterio1=crit1, prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_differenza_scontata=ed["esame"]["sconto"]["probabilita"], prob_differenza_senza=ed["esame"]["sconto"]["probabilita_senza"],
            t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), probabilita_scontata=e["esame"]["sconto"]["probabilita"],
            t_cappato=cap["t"], prob_cappata=cap["prob"], batte_cappata=cap["batte"], esame=g["scritta"], anni_in_perdita_somma=g["anni_in_perdita"],
            anni_in_perdita_composto=perdita_composta, per_anno=pa, anni_somma=e["per_anno"],
            operazioni=d["operazioni"], operazioni_per_anno={int(k): int(n) for k, n in anni_op.items()},
            operazioni_in_guadagno=float(np.mean([k[5] > 0 for k in t])), eccesso_medio_lordo=float(np.mean([k[6] for k in t])),
            eccesso_mediano_lordo=float(np.median([k[6] for k in t])), massimo_trade=float(max(k[5] for k in t)), minimo_trade=float(min(k[5] for k in t)),
            spese=dict(scarto=d["scarto"], tasse=d["tasse"], prestito=d["prestito"], debito=d["debito"], interessi_incassati=d["interessi"]),
            quota_azioni_media=float(np.mean(d["quota_azioni"])), copertura_media=float(np.mean(d["copertura"])) if d["copertura"] else None,
            copertura_min_max=[float(np.percentile(d["copertura"], 5)), float(np.percentile(d["copertura"], 95))] if d["copertura"] else None,
            massimo_lordo=d["massimo_lordo"], cassa_minima=d["cassa_min"], uscite_senza_barra=d["senza_barra_uscita"], altre=alt)
        registra(v, NOTA + f"operazioni {d['operazioni']}; annuo {100 * m['annuo']:.2f}% (SPY {100 * ms['annuo']:.2f}%); discesa {100 * m['discesa']:.1f}% (SPY {100 * ms['discesa']:.1f}%); criterio1 {'si' if crit1 else 'no'}; {g['scritta']}")
    # 3. segnale rimescolato sulla A
    gen = np.random.default_rng(369)
    passa, finali, disc = 0, [], []
    for n in range(100):
        r = conto.simula(B, cand["A"], caso=(D["A"]["piano"], gen))[0]
        m = misure(r)
        passa += bool(m["finale"] > ms["finale"] and m["discesa"] >= ms["discesa"])
        finali.append(m["annuo"]); disc.append(m["discesa"])
    a = out["versioni"]["A"]["annuo"]
    out["rimescolato"] = dict(giri=100, passa_criterio1=passa, annuo_mediano=float(np.median(finali)), annuo_5=float(np.percentile(finali, 5)),
                              annuo_95=float(np.percentile(finali, 95)), discesa_mediana=float(np.median(disc)), quanti_sopra_A=int(sum(x >= a for x in finali)))
    json.dump(out, open(QUI + "risultati.json", "w"), indent=1)
    pd.DataFrame(dict(A=R["A"], B=R["B"], C=R["C"], spy=spy, contanti=c)).to_csv(QUI + "serie_giornaliere.csv")
    # le 20 regole di ogni anno e il loro eccesso nell'anno dopo (casi con entrata in quell'anno)
    entrata = np.r_[giorni.year[1:], 2025][B["g"]]
    righe, regole_tab = [], []
    for chiave, anno_l in [(str(a), a) for a in anni] + [("C", a) for a in anni]:
        M_a = np.flatnonzero((entrata == anno_l) & B["vale"])
        vals, casi = [], []
        for k, r in enumerate(V[chiave]):
            h = r["uscita"]; j = scelta.USCITE.index(h)
            x = M_a[scelta.maschera(B["M"][M_a], r["combo"])]
            x = x[B["g"][x] + h < len(giorni)]
            ecc = float(B["E"][x, j].mean()) if len(x) else np.nan
            vals.append(ecc); casi.append(len(x))
            righe.append(dict(scelta=chiave, anno=anno_l, posto=k + 1, regola=" + ".join(nomi[i] for i in r["combo"]), uscita=h, voto=r["voto"], casi_F=r["casi_F"],
                              ecc_F=r["ecc_F"], casi_S=r.get("casi_S"), ecc_S=r.get("ecc_S"), casi_anno=len(x), ecc_anno=ecc))
        if vals:
            v_ = np.array(vals); n_ = np.array(casi); ok = n_ > 0
            regole_tab.append(dict(scelta="C" if chiave == "C" else "A", anno=anno_l, regole=len(vals), media_regole=float(v_[ok].mean()), media_casi=float((v_[ok] * n_[ok]).sum() / n_[ok].sum()),
                                   positive=int((v_[ok] > 0).sum()), con_casi=int(ok.sum()), casi=int(n_.sum())))
    pd.DataFrame(righe).to_csv(QUI + "regole_per_anno.csv", index=False)
    out["regole_anno_dopo"] = regole_tab
    json.dump(out, open(QUI + "risultati.json", "w"), indent=1)
    print("fatto")

"""Prova 364: versioni A (fissata) e B, esame intero, informazioni accanto, segnale rimescolato (200 giri, seme 364)."""
import csv, json, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_364")
import motore as M
from stock.ricerca.prova_001.esame import esame, sharpe, misure
from stock.ricerca.giudizio import giudizio

warnings.filterwarnings("ignore")
REG = M.PROVA / "varianti.csv"
VERSIONI = {"A": 0.05, "B": 0.03}
CAMPI = ["ora_utc", "versione", "limite", "stato", "operazioni", "annuo_composto", "discesa_max", "sharpe", "esito"]


def registra(**riga):
    nuovo = not REG.exists()
    with REG.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow(dict(ora_utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), **riga))


def mesi(r):
    g = r.groupby(r.index.to_period("M"))
    v = g.apply(lambda s: (1 + s).prod() - 1)[g.size() >= 10]
    return float((v > 0).mean()), len(v)


def composto(r):
    return {int(a): float((1 + s).prod() - 1) for a, s in r.groupby(r.index.year)}


def riassunto(D, r):
    x = r["rend"]
    m = misure(x)
    anni = len(x) / 252
    conto = r["conto"]
    f = r["fatti"]
    quota = conto.venduto / conto.conto.where(conto.conto > 0)
    return dict(operazioni=len(f), annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], mesi=mesi(x)[0],
                finale=float(conto.conto.iloc[-1]), spese={k: round(v) for k, v in r["spese"].items()},
                spese_annue_sul_conto_medio={k: v / conto.conto.mean() / anni for k, v in r["spese"].items()},
                venduto_medio=float(quota.mean()), venduto_max=float(quota.max()), posti_medi=float(conto.posti.mean()),
                margine=int((f.motivo == "margine").sum()), in_guadagno=float((f.guadagno > 0).mean()), resa_media=float(f.resa.mean()),
                resa_mediana=float(f.resa.median()), resa_media_per_anno={int(a): float(v) for a, v in f.groupby(f.entrata.dt.year).resa.mean().items()})


def main():
    D = M.Dati()
    spy = D.spy.fillna(0.0)
    cont = pd.Series(D.cont, index=D.cal)
    ms = misure(spy)
    out = {"spy": dict(annuo=ms["annuo_composto"], discesa=ms["discesa_max"], sharpe=ms["sharpe"], mesi=mesi(spy)[0], mesi_contati=mesi(spy)[1],
                       per_anno=composto(spy))}
    corse = {}
    for nome, z in VERSIONI.items():
        registra(versione=nome, limite=z, stato="avviata")
        corse[nome] = M.simula(D, z)
    sh = {n: sharpe(r["rend"] - cont) for n, r in corse.items()}
    shd = {n: sharpe(r["rend"] - spy) for n, r in corse.items()}
    for nome, r in corse.items():
        x = r["rend"]
        e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=list(sh.values()), n_versioni=2)
        g = giudizio(e)
        diff = esame(x - spy, sharpe_versioni=list(shd.values()), n_versioni=2)
        d = riassunto(D, r)
        iv = e["in_vigore"]
        oltre = {a: composto(x)[a] - composto(cont)[a] for a in composto(x)}
        d.update(criterio_rende_di_piu=bool(d["annuo"] > ms["annuo_composto"]), criterio_discesa=bool(d["discesa"] >= ms["discesa_max"]),
                 prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=diff["esame"]["sconto"]["probabilita"],
                 t_robusto=iv["t_robusto"], t_giorni_veri=e["misure"]["sharpe"] * (min(iv["giorni_efficaci"], len(x)) / 252) ** 0.5,
                 giorni=len(x), giorni_efficaci=iv["giorni_efficaci"], prob_con_sconto=e["esame"]["sconto"]["probabilita"], prob_senza=iv["probabilita"],
                 sharpe_oltre=e["misure"]["sharpe"], per_anno_somma=e["per_anno"], per_anno_conto=composto(x), per_anno_oltre_composto=oltre,
                 anni_perdita_composto=[a for a, v in oltre.items() if v <= 0], esito=g["scritta"])
        out[nome] = d
        r["rend"].to_csv(M.OUT / f"tmp/rend_{nome}.csv")
        r["fatti"].to_csv(M.PROVA / f"operazioni_{nome}.csv", index=False)
        registra(versione=nome, limite=VERSIONI[nome], stato="finita", operazioni=d["operazioni"], annuo_composto=round(d["annuo"], 4),
                 discesa_max=round(d["discesa"], 4), sharpe=round(d["sharpe"], 3), esito=g["scritta"])
    # informazioni accanto (non sono versioni)
    for nome, opz in (("A senza i difficili", dict(facili=True)), ("A prestito zero", dict(prestito=0.0)), ("A prestito 15%", dict(prestito=0.15))):
        r = M.simula(D, 0.05, **opz)
        x = r["rend"]
        e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=[sharpe(x - cont), sh["B"]], n_versioni=2)
        diff = esame(x - spy, sharpe_versioni=[sharpe(x - spy), shd["B"]], n_versioni=2)
        d = riassunto(D, r)
        oltre = {a: composto(x)[a] - composto(cont)[a] for a in composto(x)}
        d.update(t_robusto=e["in_vigore"]["t_robusto"], prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 prob_differenza=diff["esame"]["sconto"]["probabilita"], prob_con_sconto=e["esame"]["sconto"]["probabilita"],
                 per_anno_conto=composto(x), anni_perdita_composto=[a for a, v in oltre.items() if v <= 0], esito=giudizio(e)["scritta"])
        out[nome] = d
        r["fatti"].to_csv(M.OUT / f"tmp/fatti_{nome.replace(' ', '_').replace('%', '')}.csv", index=False)
    (M.PROVA / "risultati.json").write_text(json.dumps(out, indent=1))
    # segnale rimescolato
    rng = np.random.default_rng(364)
    quanti = corse["A"]["per_sera"]
    giri = []
    for i in range(200):
        r = M.simula(D, 0.05, caso=rng, quanti=quanti)
        m = misure(r["rend"])
        giri.append(dict(giro=i, annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], operazioni=len(r["fatti"]), ordini=r["ordini"],
                         passa=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"])))
    g = pd.DataFrame(giri)
    g.to_csv(M.PROVA / "rimescolato.csv", index=False)
    a = out["A"]
    out["rimescolato"] = dict(giri=len(g), passano=int(g.passa.sum()), annuo_mediano=float(g.annuo.median()), annuo_95=float(g.annuo.quantile(.95)),
                              discesa_mediana=float(g.discesa.median()), operazioni_mediane=float(g.operazioni.median()), ordini_mediani=float(g.ordini.median()),
                              quota_sotto_A=float((g.annuo < a["annuo"]).mean()), ordini_A=corse["A"]["ordini"])
    (M.PROVA / "risultati.json").write_text(json.dumps(out, indent=1))
    print("fatto")


main()

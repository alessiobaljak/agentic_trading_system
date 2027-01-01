"""Prova 335, passo 3: le tre versioni, gli esami, gli scenari accanto e il segnale rimescolato. Seme 335.
Uso: python3 -m stock.ricerca.prova_335.prova  ->  varianti.csv (in aggiunta), dati/p335/esito.json, dati/p335/serie.csv"""
import datetime as dt, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_001 import esame as X
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_335.conto import carica, eseguibili, conto
from stock.ricerca.prova_335.prepara import D

warnings.filterwarnings("ignore", category=DeprecationWarning)
QUI = Path(__file__).resolve().parent; SEME, GIRI = 335, 100
VERSIONI = {"V1": (("prima", "dopo"), "v5"), "V2": (("dopo",), "v5"), "V3": (("prima", "dopo"), "v10")}
SCENARI = {"base": {}, "prestito zero": dict(prestito=0.0), "prestito 15%": dict(prestito=0.15), "senza i non facili": dict(solo_facili=True),
           "scarto 0,05% per lato": dict(scarto=0.0005), "interessi su conto meno comprati e venduti": dict(interessi_netti=True)}


def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([{"quando": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), **riga}]).to_csv(f, mode="a", header=not f.exists(), index=False)


def scelti(c, v):
    gambe, col = VERSIONI[v]
    return c[c.gamba.isin(gambe) & c[col] & (c.motivo == "")].assign(priorita=lambda x: x.ret12)


def riassunto(x):
    eq = (1 + x).cumprod(); anni = len(x) / 252
    return {"annuo": float(eq.iloc[-1] ** (1 / anni) - 1), "discesa": float((eq / eq.cummax().clip(lower=1) - 1).min()), "sharpe_grezzo": X.sharpe(x)}


def main():
    M = carica(); c = pd.read_parquet(D / "casi.parquet"); c = eseguibili(M, c); cont = M["cont"]; spy = M["spy_ret"]; K = M["K"]
    esito = {"spy": {**riassunto(spy), "sharpe": X.sharpe(spy - cont)}, "spy_anni": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(K.year)},
             "cont_anni": {int(a): float((1 + g).prod() - 1) for a, g in cont.groupby(K.year)}, "spy_senza_asta": M["spy_senza_asta"], "scenari": {}}
    esito["motivi_scartati"] = {v: c[c[VERSIONI[v][1]] & c.gamba.isin(VERSIONI[v][0]) & (c.motivo != "")].groupby(["gamba", "motivo"]).size().rename(str).reset_index().values.tolist() for v in VERSIONI}
    serie = {"spy": spy, "contanti": cont}
    for nome, par in SCENARI.items():
        R = {}
        for v in VERSIONI:
            try:
                R[v] = conto(M, scelti(c, v), **par)
            except Exception as e:
                registra(dict(versione=v, scenario=nome, esito=f"ERRORE {type(e).__name__}: {e}")); raise
        sv = [X.sharpe(R[v][0] - cont) for v in VERSIONI]; sd = [X.sharpe(R[v][0] - spy) for v in VERSIONI]
        esito["scenari"][nome] = {}
        for v in VERSIONI:
            x, S = R[v]
            e = X.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sv, n_versioni=3); g = giudizio(e)
            d = X.esame(x - spy, sharpe_versioni=sd, n_versioni=3)
            iv = e["in_vigore"]; m = e["misure"]; nc = min(iv["giorni_efficaci"], len(x))
            tc = m["sharpe"] * math.sqrt(nc / 252)
            pb = X.prob_non_fortuna(m["sharpe"], nc, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
            nd = d["in_vigore"]["giorni_efficaci"]
            composti = {int(a): float((1 + gr).prod() - (1 + cont[gr.index]).prod()) for a, gr in x.groupby(K.year)}
            r = riassunto(x)
            r.update(sharpe=m["sharpe"], conteggi=S, giudizio=g["scritta"], anni_perdita=g["anni_in_perdita"], t=iv["t_robusto"], giorni=len(x), giorni_efficaci=iv["giorni_efficaci"], t_tagliato=tc,
                     p_sconto=e["esame"]["sconto"]["probabilita"], p_senza_sconto=iv["probabilita"], p_batte_sharpe=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_batte_sharpe_tagliata=pb,
                     p_differenza=d["esame"]["sconto"]["probabilita"], giorni_efficaci_differenza=nd, sharpe_differenza=d["misure"]["sharpe"],
                     batte_spy=bool(r["annuo"] > esito["spy"]["annuo"] and r["discesa"] >= esito["spy"]["discesa"]),
                     anni={int(a): float((1 + gr).prod() - 1) for a, gr in x.groupby(K.year)}, oltre_somma=e["per_anno"], oltre_composto=composti,
                     discesa_oltre=m["discesa_max"])
            esito["scenari"][nome][v] = r
            serie[f"{v}|{nome}"] = x
            spese = S["commissioni"] + S["tasse"] + S["prestito"] + S["debito"] + S["scarto"]
            registra(dict(versione=v, scenario=nome, operazioni=S["operazioni_prima"] + S["operazioni_dopo"], annuo=round(r["annuo"], 5), discesa=round(r["discesa"], 5), sharpe=round(m["sharpe"], 3),
                          spese_dollari=round(spese, 2), conto_finale=round(S["conto_finale"], 2), esito=g["scritta"]))
    # segnale rimescolato (V1): società prese a caso fra quelle con un caso quel giorno, stesso numero, stessi filtri
    buoni = c[c.motivo == ""].reset_index(drop=True); vinc = buoni[buoni.v5].groupby(["gamba", "ie"]).size().to_dict()
    gruppi = {k: g.index.to_numpy() for k, g in buoni.groupby(["gamba", "ie"])}
    rng = np.random.default_rng(SEME); giri = []
    for k in range(GIRI):
        idx = np.concatenate([rng.choice(gruppi[key], size=m, replace=False) for key, m in sorted(vinc.items())])
        s = buoni.loc[idx].assign(priorita=rng.random(len(idx)))
        x, S = conto(M, s); r = riassunto(x)
        giri.append({**r, "passa": bool(r["annuo"] > esito["spy"]["annuo"] and r["discesa"] >= esito["spy"]["discesa"]), "operazioni": S["operazioni_prima"] + S["operazioni_dopo"]})
    g = pd.DataFrame(giri); g.to_csv(D / "rimescolato.csv", index=False)
    v1 = esito["scenari"]["base"]["V1"]
    esito["rimescolato"] = {"giri": GIRI, "passano": int(g.passa.sum()), "annuo_mediano": float(g.annuo.median()), "annuo_min": float(g.annuo.min()), "annuo_max": float(g.annuo.max()),
                            "discesa_mediana": float(g.discesa.median()), "con_annuo_sopra_V1": int((g.annuo >= v1["annuo"]).sum()), "operazioni_mediane": float(g.operazioni.median())}
    registra(dict(versione="V1", scenario=f"segnale rimescolato, {GIRI} giri, seme {SEME}", annuo=round(float(g.annuo.median()), 5), discesa=round(float(g.discesa.median()), 5), esito=f"il criterio passa in {int(g.passa.sum())} giri su {GIRI}"))
    (D / "esito.json").write_text(json.dumps(esito, indent=1, default=float)); pd.DataFrame(serie).to_csv(D / "serie.csv")
    for v in VERSIONI:
        r = esito["scenari"]["base"][v]
        print(v, f"annuo {r['annuo']:.4f} discesa {r['discesa']:.3f} sharpe {r['sharpe']:.2f} t {r['t']:.2f} p {r['p_sconto']:.2f}/{r['p_batte_sharpe']:.2f}/{r['p_differenza']:.2f} | {r['giudizio']}")
    print("SPY", {k: round(v, 4) for k, v in esito["spy"].items()}, "| rimescolato", esito["rimescolato"]["passano"])


if __name__ == "__main__":
    main()

"""Le tre versioni, la lettura, l'esame e il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_310.prova"""
import datetime, json, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe, misure, prob_non_fortuna
from stock.ricerca.prova_310.conto import Dati, simula, riassunto, VERSIONI

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_310")
SEME, GIRI = 310, 100


def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([dict(ora=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), **riga)]).to_csv(f, mode="a", index=False, header=not f.exists())


def main():
    warnings.filterwarnings("ignore", message="esame senza lo sconto")
    D = Dati(); c = D.contanti; spy = D.r_spy
    X, ST, senza = {}, {}, {}
    for v in VERSIONI:
        try:
            X[v], ST[v] = simula(D, v, dettagli=True)
            senza[v], _ = simula(D, v, prestito=0.0)
        except Exception as e:
            registra(dict(versione=v, esito=f"errore: {type(e).__name__} {e}"[:200])); raise
    sh = [sharpe(X[v] - c) for v in VERSIONI]
    shd = [sharpe(X[v] - spy) for v in VERSIONI]
    spy_a, spy_dd = riassunto(spy)
    out = {"spy": dict(annuo=spy_a, discesa=spy_dd, sharpe=sharpe(spy), sharpe_oltre=sharpe(spy - c),
                       per_anno={int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)})}
    for v in VERSIONI:
        x = X[v]; st = ST[v]; titoli = st.pop("per_titolo")
        e = esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(e)
        d = esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        annuo, dd = riassunto(x)
        n_eff = min(e["in_vigore"]["giorni_efficaci"], len(x)); m = e["misure"]
        t_cap = m["sharpe"] * np.sqrt(n_eff / 252)
        p_cap_spy = prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
        composto = {int(a): float((1 + s).prod() - (1 + c[s.index]).prod()) for a, s in x.groupby(x.index.year)}
        conto = {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}
        anni = len(x) / 252
        spese = {k: st[k] for k in ("tasse", "scarto", "prestito", "debito")}
        capitale = 10000 * np.cumprod(1 + x.to_numpy())
        out[v] = dict(operazioni=int(st["comprate"] + st["vendute"]), ordini=st["ordini"], annuo=annuo, discesa=dd, sharpe=sharpe(x), sharpe_oltre=m["sharpe"],
                      annuo_senza_prestito=riassunto(senza[v])[0], finale=st["finale"], spese=spese,
                      spese_annue=sum(spese.values()) / anni / float(capitale.mean()), interessi=st["interessi"],
                      criterio1=bool(annuo > spy_a and dd >= spy_dd),
                      t=e["in_vigore"]["t_robusto"], giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni=len(x), t_limitato=float(t_cap),
                      t_65=e["controllo_65_ritardi"]["t_robusto"],
                      prob_sconto=e["esame"]["sconto"]["probabilita"], prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                      prob_sharpe_sopra_spy_limitata=p_cap_spy, prob_differenza=d["esame"]["sconto"]["probabilita"],
                      prob_assoluta_senza_sconto=e["in_vigore"]["probabilita"],
                      anni_oltre_contanti=e["per_anno"], anni_composto_oltre=composto, anni_conto=conto,
                      giudizio=g["scritta"], anni_in_perdita=g["anni_in_perdita"], anni_in_perdita_composto=[a for a, z in composto.items() if not z > 0],
                      **{k: st[k] for k in ("uscite", "forzate", "venduto_vero", "venduto_minimo", "basse_medie", "alte_medie")})
        pt = pd.Series(titoli); pt.index.names = ["anno", "i"]
        t = pt.groupby("i").sum().sort_values()
        out[v]["titoli_estremi"] = {D.cols[i]: round(float(z), 3) for i, z in pd.concat([t.head(5), t.tail(5)]).items()}
        x.rename("rendimento").to_csv(QUI / f"giorni_{v}.csv")
    # segnale rimescolato: le misure scambiate fra le società dello stesso settore nello stesso anno (solo V1)
    rng = np.random.default_rng(SEME); passa, annui = 0, []
    for giro in range(GIRI):
        mis = {}
        for a, u in D.gruppi.items():
            z = u.misura.to_numpy().copy()
            for idx in u.groupby("settore").indices.values():
                z[idx] = z[rng.permutation(idx)]
            mis[a] = z
        x, _ = simula(D, "V1", misure=mis)
        annuo, dd = riassunto(x); annui.append(annuo); passa += bool(annuo > spy_a and dd >= spy_dd)
    annui = np.array(annui)
    out["rimescolato"] = dict(giri=GIRI, passa_criterio1=int(passa), mediana_annuo=float(np.median(annui)), minimo=float(annui.min()), massimo=float(annui.max()),
                              quota_sotto_V1=float((annui < out["V1"]["annuo"]).mean()))
    for v in VERSIONI:
        o = out[v]
        registra(dict(versione=v, esito="calcolata", operazioni=o["operazioni"], annuo=round(o["annuo"], 4), discesa=round(o["discesa"], 4), sharpe=round(o["sharpe"], 3),
                      spy_annuo=round(spy_a, 4), spy_discesa=round(spy_dd, 4), t=round(o["t"], 2), prob_sharpe_spy=round(o["prob_sharpe_sopra_spy"], 3),
                      prob_differenza=round(o["prob_differenza"], 3), giudizio=o["giudizio"], seme=SEME))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    r = out["spy"]; print(f"SPY annuo {r['annuo']:.4f} discesa {r['discesa']:.4f} sharpe {r['sharpe']:.3f}")
    for v in VERSIONI:
        o = out[v]
        print(v, f"op {o['operazioni']} annuo {o['annuo']:.4f} disc {o['discesa']:.4f} sh {o['sharpe']:.3f}/{o['sharpe_oltre']:.3f} t {o['t']:.2f}/{o['t_limitato']:.2f} eff {o['giorni_efficaci']}/{o['giorni']} "
              f"pSpy {o['prob_sharpe_sopra_spy']:.3f}/{o['prob_sharpe_sopra_spy_limitata']:.3f} pDiff {o['prob_differenza']:.3f} pSconto {o['prob_sconto']:.3f}")
        print("  ", o["giudizio"], "| composto", o["anni_in_perdita_composto"], f"| spese/anno {o['spese_annue']:.4f} venduto {o['venduto_vero']:.2f} basse {o['basse_medie']:.1f} uscite {o['uscite']} forzate {o['forzate']}")
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main()

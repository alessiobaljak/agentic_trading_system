"""I conti della sezione 9 che stanno accanto e non decidono (nessuno è una versione)."""
from __future__ import annotations
import json
import warnings
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.prova_085 import motore
from forex.ricerca.prova_085.calcola import PASSAGGI, QUI, SEME, obiettivi_c, pesi_b
from forex.ricerca.prova_085.segnali import IX, NOMI, VAL, carica, segnali

GRUPPI = {"A": NOMI[0:6], "B": NOMI[6:10], "C": NOMI[10:17], "D": NOMI[17:21]}


def voci(m, r):
    """Somme per anno: prezzo, differenza dei tassi, margine, differenza fra i prezzi (con lo scarto), netto."""
    t0 = r["t0"]
    x = r["netto"].to_numpy()
    margine = (m.margine[t0:] * np.abs(r["quote"]) * (1 + x)[:, None]).sum(1)
    inter = (r["incassi"] + r["pagati"]).sum(1)
    costo = r["costo"].sum(1)
    prezzo = r["pnl"].sum(1) + costo - inter
    return {"prezzo": prezzo, "differenza_tassi": inter + margine, "margine": -margine, "spesa_prezzi": -costo, "netto": r["pnl"].sum(1)}


def breve(m, r):
    x = r["netto"]
    e = esame.esame(x, [esame.sharpe(x.to_numpy())])
    v = voci(m, r)
    n = len(x)
    anni = x.index.year.to_numpy()
    return {"rend": e["rendimento_annuo"], "sharpe": e["sharpe"], "disc": e["discesa_max"], "t": e["t_robusto"], "anni_negativi": e["anni_in_perdita"], "mesi": e["mesi_in_guadagno"],
            "per_anno": e["per_anno"], **{k: float(a.sum() / n * 260) for k, a in v.items()},
            "prima_delle_spese_per_anno": {int(a): float((v["prezzo"] + v["differenza_tassi"])[anni == a].sum()) for a in range(2016, 2025)}}


def tabella_conti(out):
    """Una riga per conto e per anno: prima delle spese (prezzo e differenza dei tassi) e dopo."""
    righe = [{"conto": n, "anno": a, "prima_delle_spese": e["prima_delle_spese_per_anno"][a], "netto_composto": e["per_anno"][a]}
             for n, e in out.items() if isinstance(e, dict) and "prima_delle_spese_per_anno" in e for a in e["per_anno"]]
    pd.DataFrame(righe).to_csv(QUI / "conti_accanto_per_anno.csv", index=False, float_format="%.6f")


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    d = carica()
    gg, P, I, S = segnali(d)
    m = motore.Mondo()
    uno = np.ones(21)
    X = motore.obiettivi(P, S, uno)
    base = motore.conto(m, X)
    assert np.allclose(base["netto"], pd.read_csv(QUI / "serie_A.csv")["netto"], atol=1e-9), "il conto A non si rifà"
    out = {"A": breve(m, base)}
    out["B_voci"] = breve(m, motore.conto(m, motore.obiettivi(P, S, pesi_b(m, P))))
    out["C_voci"] = breve(m, motore.conto(m, obiettivi_c(m, P, S)[0]))
    serie, libera = {}, {}
    for k, nome in enumerate(NOMI):
        w = np.zeros(21)
        w[k] = 1
        r = motore.conto(m, motore.obiettivi(P, S, w))
        serie[nome] = r["netto"]
        # anche senza la soglia di 0,10 (lettura 29 di AMBIGUITA.md)
        s = motore.conto(m, motore.obiettivi(P, S, w), soglia=0.0)
        libera[nome] = s["netto"]
        out["libero " + nome] = breve(m, s)
        out["solo " + nome] = breve(m, r)
        out["senza " + nome] = breve(m, motore.conto(m, motore.obiettivi(P, S, uno - w)))
    tabella = pd.DataFrame(serie)
    tabella.rename_axis("giorno").to_csv(QUI / "serie_segnali_A.csv.gz", float_format="%.9f")
    pd.DataFrame(libera).rename_axis("giorno").to_csv(QUI / "serie_segnali_A_senza_soglia.csv.gz", float_format="%.9f")
    legami = pd.DataFrame(libera).corr()
    legami.to_csv(QUI / "legami_segnali.csv", float_format="%.3f")
    gruppo = {n: g for g, nn in GRUPPI.items() for n in nn}
    medi = {}
    for i, a in enumerate(NOMI):
        for b in NOMI[i + 1:]:
            medi.setdefault(gruppo[a] + gruppo[b], []).append(legami.loc[a, b])
    out["legami_medi"] = {k: float(np.nanmean(v)) for k, v in medi.items()}
    for g, nn in GRUPPI.items():
        w = np.array([1.0 if n in nn else 0.0 for n in NOMI])
        out["solo gruppo " + g] = breve(m, motore.conto(m, motore.obiettivi(P, S, w)))
        out["senza gruppo " + g] = breve(m, motore.conto(m, motore.obiettivi(P, S, uno - w)))
    out["solo V9"] = breve(m, motore.conto(m, motore.obiettivi(P, S, uno, solo=np.r_[np.ones(9), np.zeros(5)])))
    out["senza B3 e C6"] = breve(m, motore.conto(m, motore.obiettivi(P, S, np.array([0.0 if n in ("B3", "C6") else 1.0 for n in NOMI]))))
    out["differenza doppia"] = breve(m, motore.conto(m, X, diff_per=2.0))
    out["un giorno dopo"] = breve(m, motore.conto(m, np.vstack([np.zeros((1, 14)), X[:-1]])))
    out["unita da 1000"] = breve(m, motore.conto(m, X, arrotonda=True))
    # versi a caso
    rng = np.random.default_rng(SEME)
    mio = float(np.prod(1 + base["netto"]) - 1)
    mio_sh = esame.sharpe(base["netto"].to_numpy())
    finali, sh = [], []
    for _ in range(500):
        w = rng.choice([-1.0, 1.0], 21)
        x = motore.conto(m, motore.obiettivi(P, S, w))["netto"].to_numpy()
        finali.append(np.prod(1 + x) - 1)
        sh.append(esame.sharpe(x))
    out["versi_a_caso"] = {"meglio_di_A": int((np.array(finali) > mio).sum()), "meglio_per_sharpe": int((np.array(sh) > mio_sh).sum()), "in_guadagno": int((np.array(finali) > 0).sum()),
                           "mediana_finale": float(np.median(finali)), "migliore": float(np.max(finali)), "A_finale": mio}
    # esposizione e giorni difficili
    usd = -base["quote"].sum(1)
    out["dollaro"] = {"media": float(usd.mean()), "media_assoluta": float(np.abs(usd).mean()), "massimo": float(np.abs(usd).max()), "giorni_oltre_1_5": float((np.abs(usd) > 1.5).mean())}
    serie_v = {v: pd.read_csv(QUI / f"serie_{v}.csv", index_col=0, parse_dates=True)["netto"] for v in "ABC"}
    out["giorni_difficili"] = {g: {v: float(serie_v[v][g]) for v in "ABC"} for g in ["2016-10-07", "2019-01-03", "2024-08-05"]}
    t = gg.get_loc(pd.Timestamp("2015-01-15"))
    pos = X[t - 1]
    out["15_gennaio_2015"] = {"posizione_franco": float(pos[IX["CHF"]]), "posizione_euro": float(pos[IX["EUR"]]), "dollaro": float(-pos.sum()),
                              "giorno": float((pos * (m.s_sera[t] / m.s_sera[t - 1] - 1)).sum())}
    da, a = motore.istanti(gg[[t - 1]], 17, 0)[0], motore.istanti(gg[[t]], 17, 0)[0]
    percorso = []
    for c in motore.COPPIE14:
        mm = dati.minuti(c, [2015])["c"]
        x = mm[(mm.index.values >= da) & (mm.index.values < a)]
        percorso.append(x if c.endswith("USD") else 1 / x)
    griglia = pd.concat(percorso, axis=1, sort=True).ffill()
    inizio = pd.Series(m.s_sera[t - 1], index=range(14))
    griglia.columns = range(14)
    giro = (griglia.fillna(inizio) / inizio - 1) @ pos
    out["15_gennaio_2015"]["peggiore_dentro"] = float(giro.min())
    tabella_conti(out)
    (PASSAGGI / "accanto.json").write_text(json.dumps(out, indent=1, default=str))
    print("fatto", len(out), "conti; versi a caso meglio di A:", out["versi_a_caso"]["meglio_di_A"])


if __name__ == "__main__":
    main()

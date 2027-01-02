"""Prova 376: le versioni non fissate che si avvicinano di più, in dettaglio.   python3 -m stock.ricerca.prova_376.vicine"""
from stock.ricerca.prova_376 import comune as K
import pandas as pd


def main():
    d = pd.read_csv(K.VARIANTI); spy = K.spy_totale()
    for prova, v in ((89, "V2"), (279, "A"), (361, "V0"), (222, "C")):
        r = d[(d.prova == prova) & (d.versione == v) & d.lettura.isna()].iloc[-1]
        print(f"{prova} {v} {r.fondo} op {int(r.operazioni)} conto {100*r.annuo_conto:.1f}% dd {100*r.discesa:.1f}% sh {r.sharpe_oltre:.2f} spese {100*r.spese_annue:.2f}% t {r.t_robusto:.2f}/{r.t_con_tetto:.2f} p {r.prob_sconto:.2f} spy {r.prob_battere_spy:.3f}/{r.prob_differenza:.2f} "
              f"mesi {r.mesi_buoni:.0f} ({r.mesi_buoni_spy:.0f}) SPY {100*r.spy_annuo:.1f}%/{100*r.spy_discesa:.1f}% perdita {r.anni_perdita_dal_2021}|{r.anni_perdita_prima}|composti {r.anni_perdita_composti}")
        print("   anni", {a: round(100 * r[f"a{a}"], 1) for a in range(2016, 2025)})
    x = pd.read_csv(K.MIEI / "serie_279.csv.gz", index_col=0, parse_dates=True)["vere|A"].dropna(); cc = K.contanti(x.index)
    for a, b in ((2016, 2020), (2021, 2024)):
        m = (x.index.year >= a) & (x.index.year <= b); s = spy.reindex(x.index)[m]; y = x[m]; print("279 A", a, b, f"annuo {100*K.E.misure(y)['annuo_composto']:.1f}% dd {100*K.E.misure(y)['discesa_max']:.1f}% sh {K.E.sharpe((x-cc)[m]):.2f} | SPY {100*K.E.misure(s)['annuo_composto']:.1f}% dd {100*K.E.misure(s)['discesa_max']:.1f}%")
    print("279 A somiglianza con lo SPY", round(float(x.corr(spy.reindex(x.index))), 2))


if __name__ == "__main__":
    main()

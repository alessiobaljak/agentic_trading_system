"""Il gruppo del demo con la 153 (SPY sempre più IEF a fine mese) al posto della 88 (solo IEF a fine mese). Solo serie già aperte e pubblicate.

Misura del 23 dicembre 2026, fatta dopo aver visto i numeri di ogni strategia: serve a decidere il demo, non è una prova.
Uso: python3 -m stock.ricerca.prova_153.nel_demo
"""
import numpy as np, pandas as pd
from stock.ricerca.prova_118 import prova as P, riportato as RP, demo_cinque_leva2 as D
from stock.ricerca.prova_153 import chiuso_2025_2026 as K
cal, r, fin = K.dati(); x153 = K.conto_pratico(cal, r['SPY'].fillna(0).to_numpy(), r['IEF'].fillna(0).to_numpy(), fin)['x']


def parti(nomi, co, lu, lo, ca, ins, idx):
    """Valore di ogni gruppo di parti da 1, mai ribilanciate: ritorna la curva sommata."""
    D.NOMI = nomi
    return (1 + D.come_il_demo(co, lu, lo, ca, ins, 2.0, idx)).cumprod() * len(nomi)


for per in ("2016-2024", "2025-2026"):
    if per == "2016-2024":
        ini = pd.Timestamp("2016-01-04"); P.INIZIO_BASE = ini; S, c0, c, spy, co, lu, lo, ca, ins = P.carica()
    else:
        S, c0, c, spy, co, lu, lo, ca, ins = D.dati_2025_2026(); ini = c0[0]
    lu = dict(lu); lu[88] = lo[88].copy(); idx = spy.dropna().index.intersection(c0); idx = idx[idx >= ini]
    y = x153.reindex(idx).fillna(0.0); c153 = (1 + y).cumprod()

    def stampa(nome, curva, base):
        x = curva / np.r_[base, curva.to_numpy()[:-1]] - 1
        v = P.valuta(pd.Series(x, index=idx), c, spy); a = v['per_anno_conto']
        print(f"{per} {nome:34s} {v['annuo_conto']*100:5.1f}% {v['discesa_max']*100:6.1f}%  sharpe {v['sharpe']:.2f} p {v['prob_spy']:.2f}", {k: round(z * 100, 1) for k, z in a.items() if k in (2018, 2020, 2022, 2025, 2026)})
    s = P.conto_misure(spy.reindex(idx)); print(per, 'SPY', round(s['annuo_conto'] * 100, 1), round(s['discesa_max'] * 100, 1))
    stampa('153 da sola', c153, 1)
    stampa('oggi: 20+50+88+96', parti([20, 50, 88, 96], co, lu, lo, ca, ins, idx), 4)
    stampa('20+50+96 e la 153 al posto della 88', parti([20, 50, 96], co, lu, lo, ca, ins, idx) + c153, 4)
    stampa('20+50+88+96 più la 153 (5 parti)', parti([20, 50, 88, 96], co, lu, lo, ca, ins, idx) + c153, 5)
    cs = (1 + spy.reindex(idx).fillna(0.0)).cumprod()
    stampa('20+50+96 e SPY semplice', parti([20, 50, 96], co, lu, lo, ca, ins, idx) + cs, 4)
    stampa('solo 20+50+96', parti([20, 50, 96], co, lu, lo, ca, ins, idx), 3)

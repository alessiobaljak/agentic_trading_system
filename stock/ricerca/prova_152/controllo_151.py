"""Prova 152: la V3 della 151, rifatta con il codice importato, torna identica? (nessuna scrittura nella 151)"""
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import prova as p151


def main():
    e, s, sc_ = p151.carica()
    ops = p151.operazioni(e, "V3", sc_)
    x = p151.conto(ops, s)
    g = p151.giudizio(x, s)
    salv = pd.read_csv(p151.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V3"]
    m = json.loads((p151.RIS / "misure.json").read_text())["V3"]
    diff = float(np.abs(x.reindex(salv.index) - salv).max())
    testo = (f"V3 della 151: giorni {len(x)} (salvati {len(salv)}), operazioni {len(ops)} (salvate {m['operazioni']}), scarto massimo della serie {diff:.1e}, "
             f"annuo {g['annuo_conto']:.6f} (salvato {m['annuo_conto']:.6f}), t {g['t_robusto']:.4f} (salvato {m['t_robusto']:.4f})")
    assert len(x) == len(salv) and len(ops) == m["operazioni"] and diff < 1e-12
    print(testo + " -> IDENTICA")
    (p151.QUI.parent / "prova_152" / "risultati" / "controllo_151.txt").write_text(testo + " -> IDENTICA\n")


if __name__ == "__main__":
    main()

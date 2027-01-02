"""Prova 375, accanto: il conto insieme (prova 374, versione A) e i suoi quattro pezzi con lo scarto misurato invece di quello prudente. Solo 2016-2024, nessuna regola cambiata.

    python3 -m stock.ricerca.prova_375.accanto_374
"""
import json
from pathlib import Path

import numpy as np

from stock.insieme import calcolo_224 as K
from stock.insieme import calcolo_374 as C

QUI = Path(__file__).parent
MISURATO = np.array([0.00005, 0.00005, 0.000054, 0.0005, 0.0005, 0.0005, 0.0005])     # SPY, QQQ, IEF da per_fondo.csv (il più alto fra 90° percentile e 0,005%)


def main() -> None:
    D = C.carica()
    out = {}
    for nome, sc in (("prudente", C.SCARTO.copy()), ("misurato", MISURATO)):
        C.SCARTO = sc
        x, info = C.conto(D, C.VERSIONI["A"], dettagli=True)
        xr = C.conto(D, C.VERSIONI["A"], ritardo=True)
        out[nome] = {"A": C.mis(x, D["cc"]), "anni": {str(a): float(v) for a, v in K.per_anno(x).items()}, "spese_punti": info["spese_punti"], "debito_punti": info["debito_punti"],
                     "A_un_giorno_di_ritardo": C.mis(xr, D["cc"]), "anni_ritardo": {str(a): float(v) for a, v in K.per_anno(xr).items()},
                     "sole": {k: C.mis(C.sola(D, k), D["cc"]) for k in C.QUATTRO}}
    (QUI / "accanto_374.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    for n, r in out.items():
        print(n, "| A", round(100 * r["A"]["annuo"], 1), round(100 * r["A"]["discesa"], 1), "mesi", round(100 * r["A"]["mesi_in_guadagno"]), "| spese", round(r["spese_punti"], 2), "debito", round(r["debito_punti"], 2),
              "|", {a: round(100 * v, 1) for a, v in r["anni"].items()})
        print("   ritardo", round(100 * r["A_un_giorno_di_ritardo"]["annuo"], 1), round(100 * r["A_un_giorno_di_ritardo"]["discesa"], 1), "2022", round(100 * r["anni_ritardo"]["2022"], 1),
              "| sole", {k: round(100 * v["annuo"], 1) for k, v in r["sole"].items()})


if __name__ == "__main__":
    main()

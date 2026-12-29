"""Prova 311, misura di lettura decisa dopo il risultato (vedi in fondo a TRECENTOUNDICESIMA.md).

Le uscite «obiettivo già superato all'apertura» si rifanno all'apertura del minuto invece che al livello dell'obiettivo.
Stesse operazioni, stessi minuti; non è una variante e non è il verdetto della prova.
Uso: ``python -m research.programma7.trecentoundicesima_lettura``
"""
import json

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella
from research.programma7 import trecentoundicesima as t311
from research.src import vault


def _aperture(s):
    z = np.load(t311.MINUTI / f"{s}.npz")
    return dict(zip((z["minuto"] - t311.D0 * 1440).tolist(), z["contratto"][:, 0].tolist()))


def rifai(trades, aperture):
    """Cambia il prezzo delle sole uscite di tipo 2; restituisce quanto è valso in media lo spostamento."""
    diff = []
    for tr in trades:
        if tr["tipo"] != 2:
            continue
        lato = t311.CONTI[tr["conto"]][1]
        o = aperture[tr["s"]][tr["x"]]
        if not np.isfinite(o) or lato * (o - tr["X"]) < 0:
            raise RuntimeError(f"apertura incoerente: {tr['s']} {tr['x']}")
        X = o * (1 - lato * m5.scarto(tr["s"]))
        spese_x = t311.FEE_MERCATO * X / tr["P"]
        netto = -t311.FEE_LIMITE - spese_x + tr["funding"] + lato * (X / tr["P"] - 1)
        diff.append(netto - tr["netto"])
        tr["lordo"], tr["netto"] = lato * (o / tr["P"] - 1), netto
        tr["spese"] = t311.FEE_LIMITE + spese_x + lato * (o - X) / tr["P"]
        tr["val"][-1] = netto
    return float(np.mean(diff)) if diff else 0.0, len(diff)


def main():
    T, _, _ = t311._carica()
    ap = {s: _aperture(s) for s in sorted({tr["s"] for v in T.values() for tr in v if tr["tipo"] == 2})}
    ris, serie = {}, {}
    for nome in ("A", "B", "C", "KA", "KB"):
        prima = float(np.mean([tr["netto"] for tr in T[nome]]))
        guadagno, quante = rifai(T[nome], ap)
        tr, rifiutate, _ = t311.lordo_massimo(T[nome])
        assert not rifiutate
        ret, c = t311.conto(tr)
        w = t311.settimane(ret)
        vault.controlla_serie(w, "settimane")
        serie[nome] = w
        anno = pd.to_datetime(ret.index * 86400, unit="s").year
        ris[nome] = dict(uscite_cambiate=quante, guadagno_medio=guadagno, netto_entrata_prima=prima,
                         netto_entrata=float(np.mean([z["netto"] for z in tr])), finale=c["finale"],
                         minimo_conto=c["minimo_conto"],
                         anno_composto={int(a): float((1 + x).prod() - 1) for a, x in ret.groupby(anno)})
    nuove = {f"311 {n} (lettura)": serie[n] for n in "ABC"}
    es = asticella.esame(nuove, candidate=list(nuove))["candidate"]
    for n in "ABC":
        ris[n]["esame"] = es[f"311 {n} (lettura)"]["in_vigore"]
    (t311.RIS / "lettura_apertura.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False))
    for n, r in ris.items():
        e = r.get("esame", {})
        print(n, f"cambiate {r['uscite_cambiate']} (+{r['guadagno_medio']:.3%} l'una) netto/entrata {r['netto_entrata_prima']:+.3%} -> "
              f"{r['netto_entrata']:+.3%} finale {r['finale']:.3f} min {r['minimo_conto']:.3f}",
              {a: round(100 * v, 1) for a, v in r["anno_composto"].items()}, e.get("esito", ""), round(e.get("t", 0), 2), round(e.get("probabilita", 0), 3))


if __name__ == "__main__":
    main()

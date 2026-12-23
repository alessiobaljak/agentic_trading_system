"""Backlog P56 (23 dicembre 2026): le prove del programma 6 che usano l'interesse aperto di fine giornata, rifatte sul dato corretto.

K1 (prova 12), K2 (28), M7 (25, il modello ad alberi della 14) e la miscela F5 + M7 + K2 (28), con lo stesso codice di allora, contro le serie salvate allora, sulle
stesse settimane e **solo fino al 31 dicembre 2024**. F5 non usa l'interesse aperto: fa da controllo (deve ridare la serie salvata). Nessuna variante nuova: è la stessa
prova con il dato giusto. Non riscrive i risultati delle prove vecchie. Uso: python3 -m research.programma6.ricontrollo_oi"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import (dodicesima as do, ottava as ot, quattordicesima as q, quindicesima as qd, seconda as sc, sesta as se, terza as te,
                                 undicesima as un, ventiquattresima as vq)

QUI = Path(__file__).parent
FINE = sc.giorno(2024, 12, 23)


def misura(df: pd.DataFrame) -> dict:
    x = df.loc[(df.index >= q.INIZIO) & (df.index <= FINE), "netto"].fillna(0.0)
    anni = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    n = te.numeri_settimana(x)
    return {"settimane": len(x), "sharpe": round(float(n["sharpe"]), 3), "annuo": round(float(n["annuo"]), 4), "discesa": round(float(n["discesa_max"]), 4),
            "per_anno": {int(a): round(float((1 + x[anni == a]).prod() - 1), 4) for a in sorted(set(anni))}}


def main() -> int:
    import research.programma6.venticinquesima as v25
    vt = v25.vt
    t0 = time.time()
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    pm, lun = un.pannello_metrics(pan), ps["lunedi"] - pan["t0"]
    sig, costo = ot.sigma_30(pan, lun), sc.costi_moneta(ps["simboli"])

    def conto(segnale):
        d = te.conto(vq.pesi_banda(np.where(np.isfinite(sig), segnale, np.nan), ps["U"], sig), ps["R"], ps["F"], costo)
        d.index = ps["lunedi"]
        return d
    nuove = {"F5": conto(-se.funding_7(pan, lun)), "K1": do.portafoglio_k1(pan, ps, pm, costo), "K2": conto(do.segnale_k1(pan, ps, pm))}
    print(f"[ricontrollo] F5, K1 e K2 in {time.time() - t0:.0f}s", flush=True)
    psi = te.pannello_settimane(pan, log=lambda x: None)
    X, _, Y = q.tabella_settimanale(pan, psi, psi["U"])
    Ps = [vt.previsioni_seme(s, X, Y, psi["U"], psi["lunedi"]) for s in vt.SEMI]
    with np.errstate(all="ignore"):
        nuove["M7"] = conto(np.where(psi["U"], vt.media_ranghi(Ps, psi["U"]), np.nan))
    nuove["F5 + M7 + K2"] = qd.combina({k: nuove[k] for k in ("F5", "M7", "K2")})
    vecchie = {"F5": ("ventiquattresima", "F5"), "K1": ("dodicesima", "K1"), "K2": ("ventottesima", "K2"), "M7": ("venticinquesima", "M7"),
               "F5 + M7 + K2": ("ventottesima", "F5_M7_K2")}
    out = {}
    for n, (cart, nome) in vecchie.items():
        v = pd.read_csv(QUI / f"risultati_{cart}" / f"settimane_{nome}.csv.gz", index_col=0)
        out[n] = {"salvata": misura(v), "dato_corretto": misura(nuove[n]),
                  "correlazione": round(float(np.corrcoef(*[d.loc[(d.index >= q.INIZIO) & (d.index <= FINE), "netto"].fillna(0.0) for d in (v, nuove[n])])[0, 1]), 4)}
    (QUI / "ricontrollo_oi.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for n, r in out.items():
        a, b = r["salvata"], r["dato_corretto"]
        print(f"{n}: Sharpe {a['sharpe']} -> {b['sharpe']}; annuo {100 * a['annuo']:+.1f}% -> {100 * b['annuo']:+.1f}%; discesa {100 * a['discesa']:.0f}% -> "
              f"{100 * b['discesa']:.0f}%; 2024 {100 * a['per_anno'].get(2024, 0):+.0f}% -> {100 * b['per_anno'].get(2024, 0):+.0f}%; correlazione {r['correlazione']}")
    print(f"{time.time() - t0:.0f} secondi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

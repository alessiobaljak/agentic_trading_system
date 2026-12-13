"""Prova 39: rifa le prove 18, 21 e 31 con il codice d'origine (non modificato), cambiando solo il costo per lato.
Uso (dalla radice): python3 -m stock.ricerca.prova_039.lancia <18|21|31> <stima|misurato>
I file d'origine non si scrivono: registri e risultati vanno in prova_039/risultati/p<N>_<modo>/ (VERIFICA.md punti 13-14)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_018 import fabbrica as fb
from stock.ricerca.prova_039 import costi as cs

QUI = Path(__file__).parent
MODO = {"v": "stima", "prova": 0}
_orig_simula = fb.simula
_orig_da_dati = fb.Pannello.da_dati


def simula(P, H, pann, prima, costi_top100=None):
    """Copia di fabbrica.simula: unica differenza, `lato` puo' venire da una matrice (T x N) in pann.extra['lato']."""
    lat = pann.extra.get("lato")
    if lat is None:
        return _orig_simula(P, H, pann, prima, costi_top100)
    Cf = pann.Cf
    S = fb.tenuta(P, H)
    Sp = np.vstack([np.zeros((1, S.shape[1])), S[:-1]])
    Cfp = np.vstack([np.full((1, Cf.shape[1]), np.nan), Cf[:-1]])
    dC = np.nan_to_num(Cf - Cfp)
    lordo = (Sp * dC).sum(1)
    rend = np.nan_to_num(Cf / Cfp - 1)
    lordo_senza_salti = (Sp * np.where(np.abs(rend) > fb.SALTO_ASSURDO, 0.0, dC)).sum(1)
    dS = S - Sp
    valore = np.abs(dS) * np.nan_to_num(Cf)
    costo = (valore * lat).sum(1)                     # unica riga cambiata: costo per lato misurato
    sec = fb.TASSA_SEC * (np.clip(-dS, 0, None) * np.nan_to_num(Cf)).sum(1)
    corti_ieri = (np.clip(-Sp, 0, None) * np.nan_to_num(Cfp)).sum(1)
    prestito = fb.PRESTITO * pann.giorni_di_calendario / 365.0 * corti_ieri
    da = None if prima is None else prima + H
    idx = pann.date

    def serie(x):
        s = pd.Series(x, index=idx)
        return s if da is None else s.iloc[da:]
    return {"netta": serie(lordo - costo - sec - prestito), "senza_costi": serie(lordo - sec),
            "netta_senza_salti": serie(lordo_senza_salti - costo - sec - prestito),
            "costi": serie(costo + sec + prestito), "lordo": serie(lordo),
            "esposizione": serie(np.abs(S * np.nan_to_num(Cf)).sum(1)), "scambio": serie(valore.sum(1))}


def da_dati(n: int = 500):
    p = _orig_da_dati(n)
    if MODO["v"] == "misurato" and MODO["prova"] == 18:
        R = cs.rango_mensile(p.date, p.simboli, n)
        p.extra["lato"] = cs.costo_da_rango(R, "chiusura")
        print("titolo-giorni fuori elenco con chiusura valida:", int((np.isnan(R) & np.isfinite(p.C)).sum()), flush=True)
    return p


def main(prova: int, modo: str):
    MODO.update(v=modo, prova=prova)
    fb.simula = simula
    fb.Pannello.da_dati = staticmethod(da_dati)
    out = QUI / "risultati" / f"p{prova}_{modo}"
    out.mkdir(parents=True, exist_ok=True)
    if prova == 18:
        from stock.ricerca.prova_018 import prova as p
        p.CSV, p.RIS = out / "varianti.csv", out
        o = p.esegui()
        print(prova, modo, "calcolate", o["n_varianti"], "fallite", len(o["falliti"]))
    elif prova == 21:
        from stock.ricerca.prova_021 import prova as p, motore as mo
        if modo == "misurato":
            c = cs.tabella()[("rango 251-500", "chiusura")] * 1.5
            mo.LATI = np.array([c, c, c])
        p.CSV, p.RIS = out / "varianti.csv", out
        o = p.esegui()
        print(prova, modo, "calcolate", o["n_varianti"], "fallite", len(o["falliti"]), "LATI", mo.LATI)
    elif prova == 31:
        from stock.ricerca.prova_031 import prova as p, pannello31 as pm
        orig = p.pannello31

        def pann31(pann=None):
            q = orig(pann)
            if modo == "misurato":
                z = np.load(pm.RIS / "universo.npz", allow_pickle=True)
                R = np.where(z["rango"] >= 0, z["rango"], np.nan).astype(float)
                q.extra["lato"] = cs.costo_da_rango(R, "chiusura")
            return q
        p.pannello31 = pann31
        p.CSV, p.RIS = out / "varianti.csv", out
        # CACHE (punteggi) resta quella della prova 31: non dipendono dai costi, sola lettura
        p.parte_a()
        p.finale()
    else:
        raise SystemExit("prova 18, 21 o 31")


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])

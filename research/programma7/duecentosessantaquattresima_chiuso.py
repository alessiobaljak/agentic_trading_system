"""Prova 264 sul periodo chiuso (regole f8da8f1, sezione finale di DUECENTOSESSANTAQUATTRESIMA.md). Stesso codice e stessi parametri della 264
(`duecentosessantaquattresima.py`: motore, costi, A e B), cambiano solo le date.
  python3 -m research.programma7.duecentosessantaquattresima_chiuso sviluppo   # rifa A e B sul 2021-2024 e confronta con riepilogo.json; non apre niente
  python3 -m research.programma7.duecentosessantaquattresima_chiuso chiuso     # SOLO con l'apertura scritta in research/vault/aperture.json
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np
import pandas as pd

from research.programma7 import duecentosessantaquattresima as m

RIS_C = m.QUI / "risultati_duecentosessantaquattresima_chiuso"
LUN_INIZIO_CHIUSO = 20087          # lunedi' 30 dicembre 2024
SEME = 264


def ultimo_giorno_completo(pan, FBok, RB) -> int:
    """Ultimo giorno (dall'epoca) con dati interi su tutte e due le borse. Un giorno e' intero su una borsa se le monete con dato sono almeno il 90%
    della mediana dei 30 giorni prima (Bybit: funding e prezzo; Binance: prezzo di apertura e di chiusura nel pannello). Vale il piu' piccolo dei due."""
    t0 = int(pan["t0"])

    nb = (FBok & np.isfinite(RB)).sum(axis=1)
    nn = (np.isfinite(pan["open"]) & np.isfinite(pan["close"])).sum(axis=1)
    # primo giorno scarso dopo l'ultimo giorno pieno consecutivo: si prende l'ultimo giorno intero prima del primo buco in coda
    def coda(n):
        med = pd.Series(n.astype(float)).rolling(30).median().shift(1).to_numpy()
        buono = n >= 0.9 * med
        buono[~np.isfinite(med)] = True
        i = len(n) - 1
        while i >= 0 and (n[i] == 0 or not buono[i]):
            i -= 1
        return i
    return t0 + min(coda(nb), coda(nn))


def lancia(pan, ps, FB, FBok, RB, da, ultimo):
    out = {}
    for v in ("A", "B"):
        df, dr = m.motore(pan, ps, FB, FBok, RB, v, da=da, ultimo=ultimo)
        out[v] = (df, dr, m.misure(df, dr))
    return out


def sviluppo() -> int:
    from research.programma6 import terza as te
    from research.src import vault
    t0 = time.time()
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    FB, FBok, RB = m.carica_bybit(pan, m.ANNI)
    out = lancia(pan, ps, FB, FBok, RB, 18630, m.ULTIMO_GIORNO)
    scritti = json.loads((m.RIS / "riepilogo.json").read_text())["risultati"]
    tutto = True
    for v, (df, dr, mis) in out.items():
        for k in ("settimane", "giorni", "rendimento_composto", "sharpe_365", "discesa", "coppie_medie", "spese_annue_punti", "funding_annuo_punti"):
            ok = abs(mis[k] - scritti[v][k]) < 1e-9
            tutto &= ok
            if not ok:
                print("DIVERSO", v, k, mis[k], scritti[v][k])
        for a, x in mis["per_anno_composto"].items():
            tutto &= abs(x - scritti[v]["per_anno_composto"][str(a)]) < 1e-9
    print("controllo sviluppo:", "TORNA" if tutto else "NON TORNA", f"({time.time() - t0:.0f}s)")
    print("ultimo giorno intero nei dati di sviluppo (solo prova del metodo):", ultimo_giorno_completo(pan, FBok, RB), "atteso 20088 (31 dic 2024, fine del pannello tagliato)")
    return 0 if tutto else 1


def chiuso() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    vault._deve_essere_aperto(264)                       # prima di ogni lettura del 2025 e del 2026
    t0 = time.time()
    cm = prove._commit()
    RIS_C.mkdir(exist_ok=True)
    pan = vault.pannello_aperto(264)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    FB, FBok, RB = m.carica_bybit(pan, (2024, 2025, 2026))
    ult = ultimo_giorno_completo(pan, FBok, RB)
    ultimo_lunedi = ult - 6 - ((ult - 6 + 3) % 7)       # ultimo lunedi' con lunedi' + 6 <= ult
    out = lancia(pan, ps, FB, FBok, RB, LUN_INIZIO_CHIUSO, ult)
    F5 = pd.read_csv(m.QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    res = {}
    for v, (df, dr, mis) in out.items():
        f5 = F5.reindex(df.index)["netto"]
        mis["correlazione_F5_settimane"] = float(df["netto"].corr(f5))
        mis["settimane_F5_in_comune"] = int(f5.notna().sum())
        mis["ultimo_giorno_intero"] = int(ult)
        mis["ultimo_lunedi"] = int(df.index.max())
        df.assign(F5=f5).to_csv(RIS_C / f"settimane_{v}.csv.gz")
        dr.to_csv(RIS_C / f"giorni_{v}.csv.gz", index=False)
        res[v] = mis
        prove.registra(m.ID, f"{v}_chiuso", {"variante": v, "coppie": m.VARIANTI[v][0], "gamba": m.VARIANTI[v][1], "periodo": "dal 2024-12-30", "ultimo_giorno": int(ult)},
                       "settimanale con conto giornaliero", mis["settimane"], mis, "periodo chiuso, nessuna decisione", seme=SEME, commit=cm)
    (RIS_C / "riepilogo.json").write_text(json.dumps(res, indent=1, default=str))
    for v, mis in res.items():
        print(v, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in mis.items() if k != "per_anno_composto"}, mis["per_anno_composto"])
    print(f"[fine] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit(sviluppo() if modo == "sviluppo" else chiuso() if modo == "chiuso" else print(__doc__) or 2)

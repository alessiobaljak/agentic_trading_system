"""Prova 38: la lista dei titoli segnalati dallo scanner giornaliero, per ogni giorno di entrata g (2016-02 .. 2024-12).
Universo del giorno = i 500 titoli del mese di g (dati_comuni.universo_mensile(500), scelto sul mese prima). Calendario = giorni dello SPY.
Scrive risultati/segnali.csv.gz (una riga per titolo e giorno con almeno uno schema) e stampa un riepilogo corto.
Lancio dalla radice:  python3 -m stock.ricerca.prova_038.segnali"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_038 import schemi as sc

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def calendario() -> pd.DatetimeIndex:
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    return vault.taglia(spy).index.tz_localize(None).normalize()


def tabella() -> pd.DataFrame:
    cal = calendario()
    u = dc.universo_mensile(500)
    d = dc.giornalieri_universo(500)
    d = vault.taglia(d.set_index("ora")).reset_index()
    prima = {cal[k]: cal[k - 1] for k in range(1, len(cal))}
    # giorni di entrata: dal primo giorno con universo (febbraio 2016)
    mesi = {m: set(x["simbolo"]) for m, x in u.groupby("mese")}
    giorni_tutti = pd.DatetimeIndex([g for g in cal if g.to_period("M").to_timestamp() in mesi])
    prec = pd.DatetimeIndex([prima[g] for g in giorni_tutti])
    righe = []
    for s, x in d.groupby("simbolo"):
        x = x.sort_values("ora").drop_duplicates("ora")
        date = x["ora"].values.astype("datetime64[ns]")
        close, vol = x["Close"].to_numpy(float), x["Volume"].to_numpy(float)
        # i giorni in cui il titolo e' nell'universo del mese
        in_u = np.array([s in mesi[g.to_period("M").to_timestamp()] for g in giorni_tutti])
        if not in_u.any():
            continue
        r = sc.schemi_simbolo(date, close, vol, giorni_tutti[in_u], prec[in_u])
        if r is not None:
            r.insert(0, "simbolo", s)
            righe.append(r)
    t = pd.concat(righe, ignore_index=True)
    t = t[(t["prezzo"] >= sc.PREZZO_MIN)]
    t["liquido"] = t["volume"] >= sc.VOLUME_MIN
    t["dollari"] = t["prezzo"] * t["volume"]
    return t


def main():
    RIS.mkdir(exist_ok=True)
    t = tabella()
    # righe con almeno uno schema (con e senza il filtro del volume, per contare quanti toglie)
    qualcuno = t[sc.SCHEMI].any(axis=1)
    t = t[qualcuno].copy()
    t["ordine"] = t.groupby("g")["dollari"].rank(ascending=False, method="first")
    t = t.sort_values(["g", "dollari"], ascending=[True, False])
    t.to_csv(RIS / "segnali.csv.gz", index=False)
    ng = t["g"].nunique()
    print("righe titolo-giorno con almeno uno schema (prezzo >= 5):", len(t), "giorni:", ng)
    for s in sc.SCHEMI:
        a, b = int(t[s].sum()), int((t[s] & t["liquido"]).sum())
        print(f"{s:16s} senza filtro volume {a:7d}  con filtro volume (1 milione) {b:7d}  medio al giorno {b/ng:5.1f}")


if __name__ == "__main__":
    main()

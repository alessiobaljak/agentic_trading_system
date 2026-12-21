"""Prova 118, 2 gennaio 2025 - 11 dicembre 2026: SOLO RIPORTATO (non entra nell'esame, non e' una prova pulita: periodo gia' aperto per le basi).
Stesso codice corretto di prova.py (contanti una volta sola), serie gia' salvate del periodo chiuso. Non apre dati nuovi (niente vault.segna_apertura).
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_118.riportato"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g1
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001.esame import misure
from stock.ricerca.prova_118 import prova as P

R, RIS = P.R, P.RIS
INI, FIN = pd.Timestamp("2025-01-02"), pd.Timestamp("2026-12-11")
F = {13: ("prova_013/risultati/chiuso_2025_2026_serie.csv", "serie"),
     20: ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
     50: ("prova_050/risultati/chiuso_2025_2026_giornaliero.csv", "netto"),
     56: ("prova_056/risultati/chiuso_2025_2026_giornaliero.csv", "netto"),
     88: ("prova_088/risultati/chiuso_2025_2026_giornaliero.csv", "netto"),
     96: ("prova_096/risultati/chiuso_2025_2026_giornaliero.csv", "netto"),
     116: ("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto")}


def main():
    S = {}
    for n, (f, col) in F.items():
        s = pd.read_csv(R / f, index_col=0, parse_dates=True)[col]
        S[n] = s[(s.index >= INI) & (s.index <= FIN)].dropna()
    cal = pd.DatetimeIndex(sorted(set().union(*[set(s.index) for s in S.values()])))
    c = g1.contanti(cal)
    spy = pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change()
    spy = spy.reindex(cal)
    q116 = pd.read_csv(R / F[116][0], index_col=0, parse_dates=True)["quota"].reindex(cal).fillna(0.0)
    conto, lunga, lorda, cassa, inside = {}, {}, {}, {}, {}
    zero = pd.Series(0.0, index=cal)
    for n in F:
        s = S[n].reindex(cal); pres = s.notna(); r = s.fillna(0.0)
        ins = zero
        if n == 13:
            r = (r + c).where(pres, 0.0); lu = zero; lo = pres.astype(float); ca = c.where(pres, 0.0)
        elif n == 88:
            r = (r + c).where(pres, 0.0); lo = (S[88].reindex(cal).fillna(0.0).abs() > 1e-12).astype(float); lu = zero; ca = c.where(pres, 0.0)
        elif n == 96:
            fuori = ((r - c).abs() < 1e-9)
            q = (~fuori).astype(float); lu = q; lo = q; ca = c * (1 - q)
        elif n == 116:
            lu = q116; lo = q116; ca = c * (1 - q116).clip(lower=0); ins = (q116 - 1).clip(lower=0) * P.PRESTITO_116
        else:
            q = (r != 0).astype(float); lu = q; lo = q; ca = zero
        conto[n], lunga[n], lorda[n], cassa[n], inside[n] = r, lu, lo, ca, ins
    mancanti = {n: int((~cal.isin(S[n].index)).sum()) for n in F}
    P.INIZIO_BASE = INI
    B2 = P.base2(cal, c, conto, lunga, lorda, cassa, inside, S)
    B6 = P.base2(cal, c, conto, lunga, lorda, cassa, inside, S, escludi=(13,))
    B1 = {"idx": cal, "rb": conto[13], "lunga": lunga[13], "lorda": lorda[13], "cassa": cassa[13], "inside": inside[13], "mancanti": {}}
    righe = []

    def riga(nome, x):
        v = P.valuta(x, c, spy); a = v["per_anno_conto"]
        righe.append({"riga": nome, "giorni": v["giorni"], "sharpe_oltre_contanti": round(v["sharpe"], 3), "annuo_sul_conto": round(v["annuo_conto"], 4),
                      "discesa": round(v["discesa_max"], 4), "anno_2025": round(a.get(2025, float("nan")), 4), "anno_2026": round(a.get(2026, float("nan")), 4),
                      "giorno_peggiore": round(v["giorno_peggiore"], 4), "conto_minimo": round(v["eq_min"], 3)})
    sp = spy.dropna(); cs = c.reindex(sp.index)
    a = {y: float((1 + sp[sp.index.year == y]).prod() - 1) for y in (2025, 2026)}
    cm = P.conto_misure(sp)
    righe.append({"riga": "SPY stessi giorni", "giorni": len(sp), "sharpe_oltre_contanti": round(misure(sp - cs)["sharpe"], 3), "annuo_sul_conto": round(cm["annuo_conto"], 4),
                  "discesa": round(cm["discesa_max"], 4), "anno_2025": round(a[2025], 4), "anno_2026": round(a[2026], 4), "giorno_peggiore": round(sp.min(), 4), "conto_minimo": round(cm["eq_min"], 3)})
    riga("base 1 (la 13) leva 1", B1["rb"]); riga("base 2 (sette) leva 1", B2["rb"]); riga("senza la 13, leva 1", B6["rb"])
    for nome, B, gs in (("base 1", B1, "ABC"), ("base 2", B2, "AC"), ("senza la 13", B6, "AC")):
        for g in gs:
            df, _, _ = P.percorso(B, g); riga(f"{nome} {g}", df["x"])
            df.to_csv(RIS / f"serie_riportato_{nome.replace(' ', '_')}_{g}.csv", index_label="giorno")
    out = pd.DataFrame(righe); out.to_csv(RIS / "riportato_2025_2026.csv", index=False)
    print("giorni mancanti per parte:", mancanti)
    print(out[["riga", "giorni", "sharpe_oltre_contanti", "annuo_sul_conto", "discesa", "anno_2025", "anno_2026"]].to_string(index=False))


if __name__ == "__main__":
    main()

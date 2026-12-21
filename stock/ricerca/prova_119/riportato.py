"""Prova 119, 2 gennaio 2025 - 11 dicembre 2026: SOLO RIPORTATO per le combinazioni che passano il criterio (non entra nel criterio).
Serie gia' salvate del periodo chiuso (gia' aperto per queste prove), stessa contabilita' di prova.py, nessun dato nuovo, niente vault.segna_apertura.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_119.riportato"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g1
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001.esame import misure
from stock.ricerca.prova_119 import prova as P

INI, FIN = pd.Timestamp("2025-01-02"), pd.Timestamp("2026-12-11")
# prova: (file, colonna, colonna quota o None)
F = {"013": ("prova_013/risultati/chiuso_2025_2026_serie.csv", "serie", None),
     "020": ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto", None),
     "034": ("prova_034/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "035": ("prova_035/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "036": ("prova_036/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "040": ("prova_040/risultati/chiuso_giornaliero.csv", "X2_netto", None),
     "041": ("prova_041/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "089": ("prova_089/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "096": ("prova_096/risultati/chiuso_2025_2026_giornaliero.csv", "netto", None),
     "113": ("prova_113/risultati/chiuso_2025_2026_serie_completa.csv", "conto", "quota")}


def costruisci(s, q, tipo, giornata, c, sp):
    cal = s.index
    zero = pd.Series(0.0, index=cal)
    if tipo == "E":
        rb = s + c; cassa = c.copy(); lunga = zero; attivo = s.abs() > 1e-12
    elif q is not None:
        rb = s; lunga = q; cassa = c * (1 - q).clip(lower=0); attivo = q > 0
    else:
        rb = s; ferma_c = ((s - c).abs() < 1e-10) & (s != 0); ferma_z = (s == 0)
        cassa = c.where(ferma_c, 0.0); attivo = ~(ferma_c | ferma_z); lunga = attivo.astype(float)
    return {"cal": cal, "rb": rb, "cassa": cassa, "lunga": lunga, "lorda": attivo.astype(float), "inside": zero, "attivo": attivo, "c": c, "spy": sp,
            "giornata": giornata, "gc": np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)].astype(float)}


def main():
    res = pd.read_csv(P.RIS / "risultati.csv", dtype={"prova": str})
    cand = res[res["criterio"]]
    spy_all = pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change()
    righe = []
    for (k, tipo, orizz), g in cand.groupby(["prova", "tipo", "orizzonte"]):
        if k not in F:
            for L in g["leva"]:
                righe.append({"prova": k, "leva": L, "nota": "serie giornaliera del 2025-2026 non salvata (solo il riassunto)"}); continue
            continue
        f, col, qc = F[k]
        d = pd.read_csv(P.R / f, index_col=0, parse_dates=True)
        d = d[(d.index >= INI) & (d.index <= FIN)]
        s = d[col].astype(float).dropna(); cal = s.index
        c = g1.contanti(cal); sp = spy_all.reindex(cal).fillna(0.0)
        q = d[qc].reindex(cal).fillna(0.0) if qc else None
        S = costruisci(s, q, tipo, orizz == "giornata", c, sp)
        for L in g["leva"]:
            x, _ = P.conto_x(S, L)
            xs = pd.Series(x, index=cal)
            ann, dd, _ = P.mis_conto(x)
            a_s, d_s, _ = P.mis_conto(sp.to_numpy())
            anni = {y: float((1 + xs[xs.index.year == y]).prod() - 1) for y in (2025, 2026)}
            spyy = {y: float((1 + sp[sp.index.year == y]).prod() - 1) for y in (2025, 2026)}
            righe.append({"prova": k, "leva": L, "giorni": len(xs), "sharpe_oltre_contanti": round(misure(xs - c)["sharpe"], 3), "annuo_sul_conto": round(ann, 4),
                          "discesa": round(dd, 4), "anno_2025": round(anni[2025], 4), "anno_2026": round(anni[2026], 4), "spy_annuo": round(a_s, 4), "spy_discesa": round(d_s, 4),
                          "spy_2025": round(spyy[2025], 4), "spy_2026": round(spyy[2026], 4), "sopra_spy_e_discesa_non_peggiore": bool(ann > a_s and dd >= d_s), "nota": ""})
    out = pd.DataFrame(righe); out.to_csv(P.RIS / "riportato_2025_2026.csv", index=False)
    pd.set_option("display.width", 220)
    print(out.drop(columns=["nota"], errors="ignore").to_string(index=False))


if __name__ == "__main__":
    main()

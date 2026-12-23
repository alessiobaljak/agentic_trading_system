"""Prova 156: controllo dei dati. Guarda solo date, buchi, scarto prezzo/valore e differenze fra fonti: nessun rendimento.

    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_156.verifica_dati
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_156.scarica import COPPIE, DATI, FONDI, TUTTI

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"


def leggi(nome: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True)
    return d


def main() -> None:
    RIS.mkdir(exist_ok=True)
    splits = json.loads((DATI / "splits.json").read_text())
    spy = leggi("yahoo_SPY.csv")
    cal = spy.index
    righe, strani, salti, fonti = [], [], [], []
    for s in TUTTI:
        y = leggi(f"yahoo_{s}.csv")
        a = pd.read_csv(DATI / next(f.name for f in DATI.glob(f"alpaca_{s}_1Day_*")), index_col=0)
        a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
        assert y.index.max() <= pd.Timestamp("2024-12-31") and a.index.max() <= pd.Timestamp("2024-12-31"), s
        com = y.index.intersection(a.index)
        rap = y["Close"].reindex(com) / a["Close"].reindex(com) - 1
        dentro = cal[(cal >= y.index.min())]
        fonti.append({"simbolo": s, "prima_yahoo": str(y.index.min().date()), "giorni_yahoo": len(y),
                      "sedute_mancanti_yahoo": len(dentro.difference(y.index)), "prezzi_vuoti": int(y["Close"].isna().sum()),
                      "volume_zero": int((y["Volume"] == 0).sum()), "prima_alpaca": str(a.index.min().date()),
                      "giorni_comuni": len(com), "diff_assoluta_mediana": float(rap.abs().median()),
                      "giorni_diff_oltre_0.5%": int((rap.abs() > 0.005).sum()), "giorni_diff_oltre_2%": int((rap.abs() > 0.02).sum()),
                      "diff_massima": float(rap.abs().max())})
    for s in FONDI:
        n = leggi(f"nav_{s}.csv")
        y = leggi(f"yahoo_{s}.csv")
        assert n.index.max() <= pd.Timestamp("2024-12-31"), s
        f = pd.Series(1.0, n.index)
        for g, r in splits[s].items():
            f[n.index < pd.Timestamp(g)] *= r
        nav = (n["nav"] / f).where(n["nav"] > 0)
        nav = nav[~nav.index.duplicated()]
        com = y.index.intersection(nav.dropna().index)
        d = y["Close"].reindex(com) / nav.reindex(com) - 1
        dal = max(nav.dropna().index.min(), y.index.min())
        sed = cal[cal >= dal]
        righe.append({"fondo": s, "coppia": COPPIE[s], "righe_valore": len(n), "doppie": int(n.index.duplicated().sum()),
                      "vuoti_o_zero": int((~(n["nav"] > 0)).sum()), "prima_valore": str(nav.dropna().index.min().date()),
                      "prima_prezzo": str(y.index.min().date()), "sedute_senza_valore": len(sed.difference(com)),
                      "sedute_senza_valore_2016_2024": len(sed[sed >= "2016-01-01"].difference(com)),
                      "valore_fermo_uguale_al_giorno_prima": int((nav.reindex(com).diff() == 0).sum()),
                      "scarto_mediano": float(d.median()), "scarto_q01": float(d.quantile(0.01)), "scarto_q99": float(d.quantile(0.99)),
                      "scarto_massimo_assoluto": float(d.abs().max()), "giorni_oltre_30%": int((d.abs() > 0.30).sum())})
        for g, v in d[d.abs() > 0.08].items():
            strani.append({"fondo": s, "data": g.date(), "scarto": float(v)})
        dd = d.diff()
        for g, v in dd[dd.abs() > 0.05].items():
            salti.append({"fondo": s, "data": g.date(), "salto_scarto": float(v), "frazionamento": str(g.date()) in splits[s]})
        for g, r in splits[s].items():
            t = pd.Timestamp(g)
            if t in d.index:
                i = d.index.get_loc(t)
                print(f"frazionamento {s} {g} {r:.3f}: scarto prima {d.iloc[i - 1]:+.4f}, quel giorno {d.iloc[i]:+.4f}")
            else:
                print(f"frazionamento {s} {g}: fuori dai dati")
    pd.DataFrame(righe).to_csv(RIS / "dati_fondi.csv", index=False)
    pd.DataFrame(fonti).to_csv(RIS / "dati_fonti.csv", index=False)
    pd.DataFrame(strani, columns=["fondo", "data", "scarto"]).to_csv(RIS / "dati_scarti_oltre_8.csv", index=False)
    pd.DataFrame(salti, columns=["fondo", "data", "salto_scarto", "frazionamento"]).to_csv(RIS / "dati_salti_oltre_5.csv", index=False)
    pd.set_option("display.width", 250)
    r = pd.DataFrame(righe)
    print(r[["fondo", "prima_valore", "prima_prezzo", "sedute_senza_valore_2016_2024", "scarto_mediano", "scarto_q01", "scarto_q99", "scarto_massimo_assoluto"]].to_string(index=False))
    print("salti oltre 5 punti:", len(salti), "di cui in un frazionamento:", sum(x["frazionamento"] for x in salti), "; scarti oltre 8%:", len(strani))
    pre = pd.read_csv(DATI / "prestabili.csv")
    print("coppie non facili da prestare:", [x for x in sorted(set(COPPIE.values())) if not bool(pre.set_index('simbolo').loc[x, 'easy_to_borrow'])])
    print("fondi non facili da prestare:", [x for x in FONDI if not bool(pre.set_index('simbolo').loc[x, 'easy_to_borrow'])])
    f = pd.DataFrame(fonti)
    print(f.sort_values("giorni_diff_oltre_0.5%", ascending=False).head(12)[["simbolo", "prima_yahoo", "sedute_mancanti_yahoo", "volume_zero", "prima_alpaca", "diff_assoluta_mediana", "giorni_diff_oltre_0.5%", "diff_massima"]].to_string(index=False))


if __name__ == "__main__":
    main()

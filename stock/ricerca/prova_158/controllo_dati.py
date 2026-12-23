"""Prova 158: controllo dei dati PRIMA di ogni rendimento delle varianti. Stampa solo date, conteggi, scambiato e differenze fra le due fonti.
Lancio: python3 -W ignore -m stock.ricerca.prova_158.controllo_dati"""
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
FONDI = ["LQD", "MUB", "MBB", "TIP", "PFF", "IEF", "SPY"]


def leggi(nome):
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    return d


def fine_mese(cal):
    per = cal.to_period("M")
    return [int(np.flatnonzero(per == m)[-1]) for m in per.unique()]


def principale():
    y = {s: leggi(f"yahoo_{s}.csv") for s in FONDI}
    cal = y["IEF"].index
    dentro = {cal[i] for t0 in fine_mese(cal) for i in (t0 - 2, t0 - 1, t0) if i >= 0}   # giorni di rendimento della finestra
    prima = {cal[t0 + 1] for t0 in fine_mese(cal) if t0 + 1 < len(cal)}                  # prima seduta del mese
    out = ["# Controllo dei dati (prova 158)", "", "## Yahoo", "",
           "| Fondo | dal | al | righe | mancanti sul calendario di IEF | vuoti o <=0 | date doppie | giorni a volume zero |", "|---|---|---|---|---|---|---|---|"]
    for s, d in y.items():
        att = cal[cal >= d.index[0]]
        out.append(f"| {s} | {d.index[0].date()} | {d.index[-1].date()} | {len(d)} | {len(att.difference(d.index))} | "
                   f"{int((d[['AdjClose', 'Close']].isna() | (d[['AdjClose', 'Close']] <= 0)).sum().sum())} | {int(d.index.duplicated().sum())} | {int((d['Volume'] == 0).sum())} |")
    out += ["", "## Distribuzioni (Yahoo) rispetto alla finestra (giorni di rendimento T-2, T-1, T0)", "",
            "| Fondo | periodo | stacchi | dentro la finestra | il primo giorno del mese | date dentro |", "|---|---|---|---|---|---|"]
    for s, d in y.items():
        ex = d.index[d["Dividends"] > 0]
        for nome, a, b in (("2008-2015", "2008-01-01", "2015-12-31"), ("2016-2024", "2016-01-01", "2024-12-31")):
            e = ex[(ex >= a) & (ex <= b)]
            dd = [x for x in e if x in dentro]
            out.append(f"| {s} | {nome} | {len(e)} | {len(dd)} | {sum(x in prima for x in e)} | {', '.join(str(x.date()) for x in dd[:12])}{' ...' if len(dd) > 12 else ''} |")
    out += ["", "## Alpaca 2016-2024: stacchi ricavati dal rapporto rettificato/grezzo, contro Yahoo", "",
            "| Fondo | stacchi Yahoo | stacchi Alpaca | solo Yahoo | solo Alpaca | frazionamenti Yahoo |", "|---|---|---|---|---|---|"]
    for s in FONDI:
        a, g = leggi(f"alpaca_{s}_all.csv"), leggi(f"alpaca_{s}_raw.csv")
        f = a["Close"] / g["Close"]
        salto = f / f.shift(1) - 1
        ea = salto.index[salto > 0.0008]
        d = y[s]
        ey = d.index[(d["Dividends"] > 0) & (d.index >= "2016-01-05")]
        solo_y, solo_a = ey.difference(ea), ea.difference(ey)
        fr = d["Stock Splits"][(d["Stock Splits"] != 0)]
        out.append(f"| {s} | {len(ey)} | {len(ea)} | {len(solo_y)} {[str(x.date()) for x in solo_y[:6]]} | {len(solo_a)} {[str(x.date()) for x in solo_a[:6]]} | {len(fr)} |")
    out += ["", "## Differenza fra le due fonti (rendimento aggiustato giornaliero Yahoo meno Alpaca), 2016-2024: solo le differenze", "",
            "| Fondo | giorni confrontati | mancanti in Alpaca | media assoluta (punti base) | massima (punti) e data | giorni oltre 0,5 punti | scarto annuo massimo (punti) | di cui nella finestra: media assoluta (punti base), massima (punti) |",
            "|---|---|---|---|---|---|---|---|"]
    for s in FONDI:
        a = leggi(f"alpaca_{s}_all.csv")
        ry, ra = y[s]["AdjClose"].pct_change(), a["Close"].pct_change()
        com = ry.index.intersection(ra.index)
        com = com[com >= "2016-01-05"]
        dif = ry[com] - ra[com]
        annui = [abs(((1 + ry[com][com.year == k]).prod() - (1 + ra[com][com.year == k]).prod()) * 100) for k in range(2016, 2025)]
        w = dif[dif.index.isin(list(dentro))]
        out.append(f"| {s} | {len(com)} | {len(cal[cal >= '2016-01-04'].difference(a.index))} | {dif.abs().mean()*1e4:.1f} | {dif.abs().max()*100:.2f} il {dif.abs().idxmax().date()} | "
                   f"{int((dif.abs() > 0.005).sum())} | {max(annui):.2f} | {w.abs().mean()*1e4:.1f}; {w.abs().max()*100:.2f} |")
    out += ["", "## Scambiato mediano al giorno 2016-2024 (Alpaca, chiusura grezza per volume), milioni di dollari", "",
            "| Fondo | mediano 2016-2024 | mediano dell'anno più basso | giorni senza barra |", "|---|---|---|---|"]
    for s in FONDI:
        g = leggi(f"alpaca_{s}_raw.csv")
        v = g["Close"] * g["Volume"] / 1e6
        pa = v.groupby(v.index.year).median()
        out.append(f"| {s} | {v.median():.0f} | {pa.min():.0f} ({pa.idxmin()}) | {int((g['Volume'] == 0).sum())} |")
    (RIS / "controllo_dati.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[6:]))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    principale()

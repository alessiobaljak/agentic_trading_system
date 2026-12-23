"""Prova 153: controllo dei dati su due fonti e della V3 della 88 con il calendario importato. Nessun rendimento delle varianti della 153.
Lancio: python3 -W ignore -m stock.ricerca.prova_153.controllo_dati"""
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_088 import prova as P88

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
BASE = QUI.parent / "dati"


def leggi(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    return d


def yahoo():
    y = {"SPY": leggi(BASE / "SPY.csv").rename(columns={"Adj Close": "AdjClose"}), "IEF": leggi(BASE / "p28_yahoo_IEF.csv"),
         "TLT": leggi(BASE / "p28_yahoo_TLT.csv"), "TYD": leggi(DATI / "yahoo_TYD.csv")}
    return y


def principale():
    y = yahoo()
    cal = y["IEF"].index
    out = ["# Controllo dei dati (prova 153)", ""]
    out.append("## Yahoo")
    out.append("| Fondo | dal | al | righe | mancanti sul calendario di IEF | vuoti/<=0 | date doppie | rend. giorno min | max |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for s, d in y.items():
        att = cal[cal >= d.index[0]]
        r = d["AdjClose"].pct_change()
        out.append(f"| {s} | {max(d.index[0], cal[0]).date()} | {d.index[-1].date()} | {len(d)} | {len(att.difference(d.index))} | "
                   f"{int((d[['AdjClose', 'Close']].isna() | (d[['AdjClose', 'Close']] <= 0)).sum().sum())} | {int(d.index.duplicated().sum())} | "
                   f"{r[r.index >= cal[0]].min():.3f} | {r[r.index >= cal[0]].max():.3f} |")
    # calendario delle finestre di V1-V6 sui giorni d'ordine
    fin = P88.finestre("V3", cal) + P88.finestre("V1", cal)
    ordini = pd.DatetimeIndex(sorted({cal[i] for a, b in fin for i in (a, b) if cal[i] >= pd.Timestamp("2016-01-04")}))
    out += ["", "## Yahoo contro Alpaca (rettifica completa), 2016-2024", "",
            "| Fondo | anno | Yahoo | Alpaca | differenza in punti |", "|---|---|---|---|---|"]
    riass = []
    for s, d in y.items():
        a = leggi(DATI / f"alpaca_{s}_all.csv")
        ry, ra = d["AdjClose"].pct_change(), a["Close"].pct_change()
        com = ry.index.intersection(ra.index)
        com = com[com >= "2016-01-05"]
        diff = (ry[com] - ra[com])
        annui = []
        for anno in range(2016, 2025):
            j = com[com.year == anno]
            v, w = (1 + ry[j]).prod() - 1, (1 + ra[j]).prod() - 1
            annui.append((v - w) * 100)
            out.append(f"| {s} | {anno} | {v*100:.2f}% | {w*100:.2f}% | {(v-w)*100:+.2f} |")
        nei = diff.reindex(ordini).dropna()
        riass.append(f"* {s}: giorni mancanti in Alpaca {len(cal[cal >= '2016-01-04'].difference(a.index))}; scarto giornaliero massimo "
                     f"{diff.abs().max()*100:.2f} punti (il {diff.abs().idxmax().date()}); giorni oltre 0,5 punti {int((diff.abs() > 0.005).sum())}; "
                     f"sui giorni d'ordine medio {nei.abs().mean()*100:.3f}, massimo {nei.abs().max()*100:.2f}; scarto annuo massimo {max(map(abs, annui)):.2f} punti; "
                     f"rendimento totale 2016-2024 Yahoo {((1+ry[com]).prod()-1)*100:.1f}% Alpaca {((1+ra[com]).prod()-1)*100:.1f}%")
    out += [""] + riass
    # TYD coerente con 3 volte IEF
    ri, rt = y["IEF"]["AdjClose"].pct_change(), y["TYD"]["AdjClose"].pct_change().reindex(cal)
    sel = rt.notna() & ri.notna()
    beta = float(np.cov(rt[sel], ri[sel])[0, 1] / ri[sel].var())
    out.append(f"* TYD contro IEF (Yahoo, {sel.sum()} giorni): pendenza {beta:.2f}, correlazione {np.corrcoef(rt[sel], ri[sel])[0,1]:.3f}")
    vol = y["TYD"]["Volume"]
    out.append("* TYD scambi: giorni a volume zero per anno " + ", ".join(f"{a} {int((v == 0).sum())}" for a, v in vol.groupby(vol.index.year)))
    out.append("* TYD volume mediano (quote) per anno " + ", ".join(f"{a} {int(v.median())}" for a, v in vol.groupby(vol.index.year)))
    # contanti
    f = leggi(DATI / "fred_DTB3.csv")
    s = pd.to_numeric(f.iloc[:, 0], errors="coerce").dropna()
    mio = (s.reindex(s.index.union(cal)).ffill().shift(1).reindex(cal) / 100 / 252).fillna(0.0)
    uff = contanti_giornalieri(cal)
    sel = cal >= "2016-01-04"
    out.append(f"* contanti: DTB3 1996-2024 contro contanti.py sul 2016-2024, scarto massimo {float((mio[sel]-uff[sel]).abs().max()):.1e}")
    # V3 della 88
    cal88, rr, rc = P88.carica()
    c = contanti_giornalieri(cal88)
    out += ["", "## La 88 con il calendario importato"]
    vecchi = leggi(QUI.parent / "prova_088" / "risultati" / "rendimenti_giornalieri.csv")
    for v in ("V3", "V1"):
        x = P88.simula(P88.posizione(P88.finestre(v, cal88), len(cal88)), rr["IEF"], c)["x"]
        dif = float((x - vecchi[f"{v}_sul_conto"].reindex(x.index)).abs().max())
        x16 = x[x.index >= "2016-01-04"]
        ecc = x16 - c.reindex(x16.index)
        ann = (1 + x16).prod() ** (252 / len(x16)) - 1
        sh = ecc.mean() / ecc.std() * np.sqrt(252)
        out.append(f"* {v} della 88 (finestra {'T-3' if v == 'V3' else 'T-5'}): scarto massimo con la serie salvata {dif:.1e} su {len(x)} giorni; "
                   f"2016-2024 sul conto {ann*100:.2f}% l'anno, Sharpe oltre i contanti {sh:.2f}")
    (RIS / "controllo_dati.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join([l for l in out if l.startswith("*")]))
    print("\n".join(out[2:8]))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    principale()

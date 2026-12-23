"""Prova 155: controlli dei dati, senza rendimenti di strategia. Scrive risultati/controllo_dati.txt.
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_155.controllo_dati"""
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
FONDI = ["SSO", "QLD", "DDM", "SDS", "QID", "DXD"]


def leggi(f):
    return pd.read_csv(DATI / f, index_col=0, parse_dates=True)


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    out = []
    spy = leggi("yahoo_SPY.csv")
    cal = spy.index
    mesi = pd.Series(cal, index=cal).groupby(cal.to_period("M"))
    pm = pd.DatetimeIndex([g.iloc[-2] for _, g in mesi])
    pm = pm[(pm >= "2006-09-01") & (pm <= "2024-12-31")]
    for s in FONDI:
        d, y, sp = leggi(f"proshares_{s}.csv"), leggi(f"yahoo_{s}.csv"), leggi(f"split_{s}.csv")
        q = d["Shares Outstanding (000)"].astype(float)
        nav = d["NAV"].astype(float)
        out.append(f"== {s}: {len(d)} righe {d.index[0].date()} - {d.index[-1].date()}; doppie {int(d.index.duplicated().sum())}; "
                   f"quote nulle/negative {int((~(q > 0)).sum())}; NAV nulli {int((~(nav > 0)).sum())}")
        man = cal[(cal >= d.index[0])].difference(d.index)
        extra = d.index.difference(cal)
        out.append(f"  giorni di borsa mancanti {len(man)}: {[str(x.date()) for x in man[:8]]}; giorni in più {len(extra)}: {[str(x.date()) for x in extra[:8]]}")
        out.append(f"  P(m) mancanti (da 9/2006): {[str(x.date()) for x in pm.difference(d.index)]}")
        for giorno, r in sp["rapporto"].items():
            i = d.index.searchsorted(giorno)
            fin = slice(max(1, i - 3), i + 4)
            rq = (q / q.shift(1)).iloc[fin]
            rn = (nav / nav.shift(1)).iloc[fin]
            out.append(f"  split {giorno.date()} x{r}: rapporto quote max/min {rq.max():.3f}/{rq.min():.3f}; NAV {rn.max():.3f}/{rn.min():.3f}")
        rq = q / q.shift(1)
        salti = rq[(rq > 1.35) | (rq < 0.7)]
        out.append(f"  salti delle quote in un giorno oltre +35%/-30%: {len(salti)}: " +
                   ", ".join(f"{g.date()} x{v:.2f}" for g, v in salti.items() if g >= pd.Timestamp('2006-10-01')))
        k = d["Assets Under Management"].astype(float) / (q * 1000 * nav)
        out.append(f"  patrimonio/(quote x NAV): mediana {k.median():.5f}, fuori di oltre 0,5%: {int(((k - 1).abs() > 0.005).sum())}")
        com = d.index.intersection(y.index)
        r = nav.loc[com] / y.loc[com, "Close"] - 1
        brutti = r[r.abs() > 0.02]
        out.append(f"  NAV/chiusura Yahoo: mediana {r.median():+.5f}, |scarto| 99,9% {r.abs().quantile(0.999):.4f}, oltre 2%: {len(brutti)}: " +
                   ", ".join(f"{g.date()} {v:+.3f}" for g, v in brutti.items())[:400])
        ferme = (q.diff() == 0).astype(int)
        lungo = ferme.groupby((ferme == 0).cumsum()).sum().max()
        a_pm = q.reindex(pm).dropna()
        out.append(f"  serie piu' lunga di quote ferme {int(lungo)} giorni; mesi con quote uguali a P(m) e P(m-1): {int((a_pm.diff() == 0).sum())}")
    for nome in ["SPY", "SSO", "VIX"]:
        y = leggi(f"yahoo_{nome}.csv")
        man = cal[cal >= y.index[0]].difference(y.index)
        out.append(f"== Yahoo {nome}: {y.index[0].date()} - {y.index[-1].date()}; mancanti {len(man)}; NaN {int(y['AdjClose'].isna().sum())}")
        if nome != "VIX":
            dv = y["Dividends"]
            out.append("  dividendi per anno: " + " ".join(f"{a}:{int(n)}" for a, n in (dv > 0).groupby(y.index.year).sum().items()))
    for f in DATI.glob("*.csv"):
        x = pd.read_csv(f, index_col=0, parse_dates=True)
        assert not len(x) or x.index.max() <= pd.Timestamp("2024-12-31"), f
    out.append("== nessuna riga dal 2025 in dati/: verificato")
    (RIS / "controllo_dati.txt").write_text("\n".join(out) + "\n")
    print(len(out), "righe")

"""Prova 365: sceglie per ogni fondo una copia di casa dei prezzi giornalieri (niente scarichi) e conta righe, date e buchi. Nessun rendimento."""
import sys
from pathlib import Path
import pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
FINE = pd.Timestamp("2024-12-31")
FONDI = "SPY QQQ IWM DIA XLB XLE XLF XLI XLK XLP XLU XLV XLY IYR SOXX EWJ TLT IEF HYG GLD DBC BIL".split()
MODELLI = ["yahoo_{s}.csv", "p213/yahoo_{s}.csv", "p256/yahoo_{s}.csv", "p28_yahoo_{s}.csv", "p61_yahoo_{s}.csv",
           "p249/yahoo_{s}.csv", "p42_yahoo_{s}.csv", "p59_yahoo_{s}.csv", "p270/yahoo_{s}.csv", "p223/yahoo_{s}.csv", "p224/p61_yahoo_{s}.csv", "{s}.csv"]


def leggi(f):
    d = pd.read_csv(f)
    d.columns = [c.lower().replace(" ", "").replace("_", "") for c in d.columns]
    col = next((c for c in ("date", "data") if c in d.columns), d.columns[0])
    d["data"] = pd.to_datetime(d[col].astype(str).str[:10], errors="coerce")
    return d[(d.data >= "2006-01-01") & (d.data <= FINE)].dropna(subset=["data"]).drop_duplicates("data").set_index("data").sort_index()


def scegli(s):
    ok, viste = [], []
    for m in MODELLI:
        f = D / m.format(s=s)
        if not f.exists():
            continue
        d = leggi(f)
        manca = {"open", "high", "low", "close", "adjclose", "volume"} - set(d.columns)
        viste.append((f, len(d), manca))
        if not manca and len(d):
            ok.append((d.index.min(), -len(d), str(f), f, d))
    if not ok:
        return None, None, viste
    ok.sort(key=lambda x: (x[0], x[1], x[2]))
    return ok[0][3], ok[0][4], viste


if __name__ == "__main__":
    cal = scegli("SPY")[1].index
    print("calendario SPY", len(cal), cal.min().date(), cal.max().date())
    for s in FONDI:
        f, d, viste = scegli(s)
        if f is None:
            print(s, "MANCA", [(str(v[0].relative_to(D)), v[1], sorted(v[2])) for v in viste])
            continue
        att = cal[(cal >= d.index.min())]
        buchi = len(att.difference(d.index))
        nulli = int(d[["open", "high", "low", "close", "adjclose", "volume"]].isna().any(axis=1).sum())
        zero = int((d.volume == 0).sum())
        storto = int(((d.high < d[["open", "close", "low"]].max(axis=1) * 0.999) | (d.low > d[["open", "close"]].min(axis=1) * 1.001)).sum())
        print(s, str(f.relative_to(D)), len(d), d.index.min().date(), d.index.max().date(), "buchi", buchi, "nulli", nulli, "vol0", zero, "storti", storto)

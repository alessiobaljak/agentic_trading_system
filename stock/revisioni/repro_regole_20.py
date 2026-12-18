"""Revisione del 18/12/2026 (regole contro paper e demo), Alto 1: le finestre della prova 20 («vigilia di festa, -5/+5, SPY lungo»).
Solo date e, per il confronto storico, lo SPY di sviluppo 2016-2024: nessun rendimento del 2025-2026, nessun file scritto.

    python3 stock/revisioni/repro_regole_20.py

1. Calendario pubblicato (FESTIVI del paper e feste 2025): finestre con partenza il 2/11/2026 (la regola applicata di continuo) e con partenza il
   18/12/2026 (come il paper e il demo). Atteso: Natale 17/12 -> 4/1 e Capodanno saltata nel primo caso; Capodanno 23/12 -> 8/1 nel secondo.
2. 2016-2024: la prova tiene Natale e salta Capodanno ogni anno con le due feste.
3. 2016-2023: rendimento dello SPY nelle due finestre (quanto pesa la differenza).
"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))
from stock.paper import aggiorna as A                       # noqa: E402
from stock.ricerca.prova_020 import prova as P20           # noqa: E402

FEST_2025 = {date(*d) for d in [(2025, 1, 1), (2025, 1, 9), (2025, 1, 20), (2025, 2, 17), (2025, 4, 18), (2025, 5, 26), (2025, 6, 19),
                                (2025, 7, 4), (2025, 9, 1), (2025, 11, 27), (2025, 12, 25)]}


class _C:
    pass


def finestre(cal: pd.DatetimeIndex) -> list:
    c = _C()
    c.T = len(cal)
    G = P20.eventi_fondi(c, P20.calendari(cal)["vigilia di festa"], -5, 5, "SPY", "lungo")
    return [(cal[e].date(), cal[x].date()) for e, x in zip(G.e, G.x)]


def calendario_pubblicato(inizio: str) -> pd.DatetimeIndex:
    d, out = pd.Timestamp(inizio).date(), []
    while d <= A.FINE_FESTIVI:
        if d.weekday() < 5 and d not in A.FESTIVI and d not in FEST_2025:
            out.append(pd.Timestamp(d))
        d += pd.Timedelta(days=1)
    return pd.DatetimeIndex(out)


def main() -> None:
    for inizio in ("2026-11-02", "2026-12-18"):
        f = [x for x in finestre(calendario_pubblicato(inizio)) if x[0] <= date(2027, 2, 1)]
        print("partenza", inizio, "->", [(str(a), str(b)) for a, b in f])
    spy = pd.read_csv(RADICE / "stock/ricerca/dati/SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    spy = spy[(spy.index >= "2016-01-04") & (spy.index <= "2024-12-31")]
    cal = spy.index
    tenute = [x for x in finestre(cal) if x[0].month == 12]
    print("2016-2024, finestre tenute con entrata in dicembre:", [(str(a), str(b)) for a, b in tenute])
    E = P20.calendari(cal)["vigilia di festa"]
    nat, cap = {}, {}
    for e in E:
        if cal[e].month == 12 and e - 5 >= 0 and e + 5 < len(cal):
            r = float(spy.iloc[e + 5] / spy.iloc[e - 5] - 1)
            (nat if cal[e].day <= 24 else cap)[cal[e].year] = (cal[e - 5].date(), cal[e + 5].date(), r)
    for a in sorted(set(nat) & set(cap)):
        print(a, "Natale", nat[a][0], "->", nat[a][1], f"{nat[a][2] * 100:+.2f}%", "| Capodanno", cap[a][0], "->", cap[a][1],
              f"{cap[a][2] * 100:+.2f}%", f"differenza {(cap[a][2] - nat[a][2]) * 100:+.2f} punti")


if __name__ == "__main__":
    main()

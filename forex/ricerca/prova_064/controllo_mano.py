"""Controllo a mano di tre operazioni a caso (seme 64), senza usare motore.py: legge i file dei minuti così come sono.
I prezzi vanno solo in forex/ricerca/dati/p064/ (mai nel repository); a schermo ore, spese e guadagni in punti base."""
from __future__ import annotations
import random
import sys
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_064")
from forex.ricerca import spese   # noqa: E402
from calendario import giorni     # noqa: E402

GRUPPO = ["EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDJPY", "USDCHF", "USDCAD"]
caso = random.Random(64)
validi = giorni()["A"]
while True:
    tre = [(caso.choice(validi), caso.choice(GRUPPO)) for _ in range(3)]
    if len({c.endswith("USD") for _, c in tre}) == 2:
        break
note = []
for D, c in tre:
    m = pd.read_parquet(f"/home/user/agentic_trading_system/forex/ricerca/dati/minuti/{c}_{D.year}.parquet").sort_index()
    ora_ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    prima = D - pd.Timedelta(days=1)
    dentro = m[(ora_ny >= pd.Timestamp(f"{prima.date()} 19:00", tz="America/New_York"))]
    fuori = m[(ora_ny >= pd.Timestamp(f"{D.date()} 16:00", tz="America/New_York"))]
    te, tx, e, x = dentro.index[0], fuori.index[0], float(dentro["o"].iloc[0]), float(fuori["o"].iloc[0])
    lato = 1 if c.endswith("USD") else -1
    quando = te if lato == 1 else tx
    d = float(spese.differenza(c, [quando])[0])
    s = spese.scarto(c)
    if lato == 1:
        netto = x * (1 - s) / (e * (1 + d) * (1 + s)) - 1
        lordo = x / e - 1
    else:
        netto = (e * (1 - s) - x * (1 + d) * (1 + s)) / (e * (1 - s)) * e / x
        lordo = (e - x) / x
    loc = lambda t: t.tz_localize("UTC").tz_convert("America/New_York").strftime("%a %d/%m/%Y %H:%M")
    notte = "nessuna" if tx.tz_localize("UTC").tz_convert("America/New_York").strftime("%H:%M") < "17:00" else "DA CONTARE"
    riga = (f"{c} {'compra' if lato == 1 else 'vende'} | entrata {loc(te)} uscita {loc(tx)} (New York) | differenza {d * 1e4:.2f} "
            f"pagata alle {'19' if lato == 1 else '16'} | scarto {s * 1e4:.2f} x2 | prima {lordo * 1e4:+.2f} dopo {netto * 1e4:+.2f} punti base | notte {notte}")
    print(riga)
    note.append(f"{riga} | prezzi {e} {x}")
open("/home/user/agentic_trading_system/forex/ricerca/dati/p064/controllo_mano.txt", "w").write("\n".join(note) + "\n")

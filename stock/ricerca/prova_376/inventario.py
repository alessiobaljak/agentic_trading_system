"""Prova 376: quali dati sono in casa per le prove da rifare. Solo nomi e grandezze di file di mercato, nessun rendimento."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

RIC = Path(__file__).parents[1]
DATI = RIC / "dati"


def main() -> None:
    c = defaultdict(lambda: [0, 0])
    for f in DATI.glob("alpaca_*_1Min_*_all.csv.gz"):
        s = re.match(r"alpaca_([A-Z.]+)_1Min", f.name)
        if s:
            c[s[1]][0] += 1; c[s[1]][1] += f.stat().st_size
    print("minuti a trimestri:", {k: (v[0], round(v[1] / 1e6)) for k, v in sorted(c.items()) if v[0] >= 20})
    for nome in ("p19_pannello.npz", "spy_prova008_seduta.csv.gz", "spy_prova008_1day.csv", "SPY.csv", "QQQ.csv", "IWM.csv", "TLT.csv", "IEF.csv", "TQQQ.csv", "fred_DTB3.csv", "p61_fred_DTB3.csv"):
        f = DATI / nome
        print(nome, round(f.stat().st_size / 1e6, 1) if f.exists() else "manca", end=" MB | ")
    print()
    d126 = RIC / "prova_126" / "dati"
    print("126:", (d126 / "arr.npz").exists(), (d126 / "giornalieri.csv.gz").exists(), (d126 / "rapporto_volume_chiusura.csv").exists(), len(list(d126.glob("m_*.csv.gz"))))
    print("altri nomi utili:", sorted(f.name for f in DATI.iterdir() if re.match(r"(aste|minuti|yahoo_)", f.name))[:60])


if __name__ == "__main__":
    main()

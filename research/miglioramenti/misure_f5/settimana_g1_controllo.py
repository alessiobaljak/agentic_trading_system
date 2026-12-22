"""Il paper di G1 contro la ricerca alle stesse ore (gate2 del 21 dicembre 2026, problema A26: «paper e demo circa 1,4 punti sotto la ricerca in 5 giorni»).
Il bot: il valore scritto nel registro a ogni ribilancio (circa le 00:09 UTC, prima delle spese). La ricerca: pesi, prezzi e funding dell'archivio dalle 00:00, al 300%.
Il giorno del bot va da un ribilancio all'altro: 9 minuti di scarto per parte, che si compensano da un giorno all'altro. Uso: python3 -m research.miglioramenti.misure_f5.settimana_g1_controllo
"""
import re
from pathlib import Path

import numpy as np

from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n

RADICE = Path(__file__).resolve().parents[3]


def bot(etichetta="paper_g1"):
    v, lim = {}, {}
    for f in (RADICE / "ops" / "results").glob("*log*.md"):
        for r in f.read_text(errors="ignore").splitlines():
            m = re.search(rf"\[{etichetta}\] ribilancio del ([\d-]+): .*costo ([\d.]+), equity ([\d.]+);", r)
            if m:
                v[m[1]] = float(m[3]) + float(m[2])               # il valore prima delle spese stimate
            m = re.search(rf"\[{etichetta}\] ordini limite del ([\d-]+): .*costo (-?[\d.]+) \(", r)
            if m:
                lim[m[1]] = float(m[2])
    return v, lim


def main():
    v, lim = bot()
    pan = sc.pannello(); ag.applica_stima(pan)
    t0, T = pan["t0"], pan["close"].shape[0]
    ini = sc.giorno(2026, 11, 20); giorni = np.arange(ini, t0 + T); idx = giorni - t0
    W, _, _ = n.pesi(pan, idx, n.universo_giorni(pan, idx))
    W = W.copy(); W[int(sc.giorno(2026, 12, 8) - ini):] *= 1.5
    lordo, sp, fu, D = n.variazioni(W, n.ritorni_tenuta(pan["open"], pan["close"])[idx], pan["funding"][idx], np.array([n.costo_di(s) for s in pan["simboli"]]))
    a = b = 1.0
    for k, g in enumerate(giorni):
        d, dopo = sc.data(int(g)), sc.data(int(g) + 1)
        if d < "2026-12-08" or d not in v or dopo not in v:
            continue
        rb = v[dopo] / v[d] - 1 + lim.get(d, 0.0) / v[d]          # il bot senza le spese degli ordini
        rr = float(lordo[k] - fu[k])
        a *= 1 + rb; b *= 1 + rr
        print(f"{d} bot {100*rb:+.2f} ricerca {100*rr:+.2f} differenza {100*(rb-rr):+.2f}  composti {100*(a-1):+.2f} {100*(b-1):+.2f}")
    print("in tutto", round(100 * (a / b - 1), 2), "punti")


if __name__ == "__main__":
    main()

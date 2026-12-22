"""Il paper di F5 ha contato giusto? (il proprietario, 22 dicembre 2026: «sei sicuro che non hai cambiato niente nel codice di G1, F5 o delle altre [...] mi
sembra veramente strano questo crollo»). La settimana di F5 dal 14 al 20 dicembre rifatta senza il bot: i pesi del 14 dicembre calcolati dalla ricerca
(`paper.json` del 21 dicembre, commit f2c2511), al 300%, i prezzi giornalieri e il funding dell'archivio di Binance; accanto i valori scritti dal bot nel
registro ai due ribilanci (14 e 21 dicembre, 00:09 UTC). Uso: python3 -m research.miglioramenti.misure_f5.settimana_f5_controllo
"""
import json
import subprocess

import numpy as np

from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n


def main():
    pj = json.loads(subprocess.run(["git", "show", "f2c2511:research/programma6/paper/paper.json"], capture_output=True, text=True).stdout)["adesso"]["F5"]
    assert pj["lunedi"] == "2026-12-14"
    pan = sc.pannello(); ag.applica_stima(pan)
    t0, sim = pan["t0"], pan["simboli"]
    R, F = n.ritorni_tenuta(pan["open"], pan["close"]), pan["funding"]
    for leva in (1.0, 1.5):
        x = np.zeros(len(sim))
        for lato in ("long", "short"):
            for s, v in pj[lato].items():
                x[sim.index(s)] = leva * v
        cap, solo_prezzi = 1.0, 1.0
        for g in range(int(sc.giorno(2026, 12, 14) - t0), int(sc.giorno(2026, 12, 21) - t0)):
            l, fu = float(x @ R[g]), float(x @ F[g])
            cap *= 1 + l - fu; solo_prezzi *= 1 + l
            print(f"  {int(200*leva)}% {sc.data(int(t0+g))} prezzi {100*l:+.2f} funding {-100*fu:+.2f} netto {100*(l-fu):+.2f} composto {100*(cap-1):+.2f}")
            x = x * (1 + R[g]) / (1 + l - fu)
        print(f"{int(200*leva)}%: settimana {100*(cap-1):+.2f}%")


if __name__ == "__main__":
    main()

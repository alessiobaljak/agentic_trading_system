"""Voti messi insieme e pesi dei giorni: cerca la forma meno fragile."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.profilo2 import medio

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); nz = np.nan_to_num; e, g = comp("EURUSD"), comp("GBPUSD"); pe = medio(e, 20); h = np.asarray(loc.hour); W = {"euro": nz(morb(e)), "sterlina .25": nz(morb(g, .25)), "medio .25": nz(morb(pe, .25))}; W["euro+sterlina"] = (W["euro"] + W["sterlina .25"]) / 2; W["euro+medio"] = (W["euro"] + W["medio .25"]) / 2; W["tre"] = (W["euro"] + W["sterlina .25"] + W["medio .25"]) / 3; W["orologio 16.5-20"] = ((loc.hour * 60 + loc.minute >= 990) & (h < 20)).astype(float)
    def giorni(w, p): z = segnale(b7, w, 24); return sum(q * np.roll(z, i, 0) for i, q in enumerate(p)) / np.sqrt(sum(q * q for q in p)) * .8
    for n, w in W.items():
        for nome, z in (("72 ore", segnale(b7, w, 72)), ("giorni 1,2,1", giorni(w, (1, 2, 1))), ("48 e 72", (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2)):
            scrivi(f"{n}, {nome}, 5", b5.conto(z[:, COL], 1))
            if nome != "48 e 72": scrivi(f"{n}, {nome}, 7", b7.conto(z, 1))
    p15 = segnale(b7, (h >= 15) & (h < 17), 48); z = giorni(W["tre"], (1, 2, 1)); scrivi("tre 1,2,1 + .5 (15-17), 5", b5.conto((z + .5 * p15)[:, COL], 1)); scrivi("tre 1,2,1 + .5 (15-17), 7", b7.conto(z + .5 * p15, 1)); m = np.ones(7); m[[2, 3]] = .5; scrivi("tre + .5 (15-17), 7 con oceaniche a metà", b7.conto((z + .5 * p15) * m, 1)); u = z + .5 * p15; u[:, [2, 3]] = p15[:, [2, 3]]; scrivi("tre + .5 (15-17); oceaniche solo 15-17", b7.conto(u, 1))

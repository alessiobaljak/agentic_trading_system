"""Il prezzo di vendita si abbassa quando la differenza si allarga (17-19 di New York): il guadagno di franco, dollaro canadese e dollari oceanici resta se si entra alle 4, se si usa il prezzo di mezzo e se il segnale si ferma due ore prima?"""
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_084.casa1 import *

if __name__ == "__main__":
    h = np.asarray(loc.hour + loc.minute / 60); H = dentro_casa(h); fa = ((h >= 15) & (h < 20))[:, None]; w = np.nan_to_num(tre_voti()); tt = lambda x: round(float(x.mean() / x.std() * np.sqrt(len(x))), 1)
    def punti(b): z2 = (segnale(b, w, 48) + segnale(b, w, 72)) / 2; z2[:, [2, 3]] = 0; z3 = -sum(b.zeta(mossa2(b, ~H * fa, o), 3) for o in (48, 72)) / 2; return (z2 + z3) / 2
    def riga(nome, b, z): R = np.nan_to_num(np.clip(b.R / b.vol, -5, 5)); print(f"{nome:52s} t lordo per valuta {dict(zip(P7, [tt((z * R)[60:, i]) for i in range(7)]))} tutte {tt((z * R)[60:].sum(1))}"); scrivi("   conto", b.conto(z, 1))
    b = Banco(P7); z19 = punti(b); riga("ricetta 1, entrata 19", b, z19)
    for en in (21, 4, 8): b4 = Banco(P7, en=en); riga(f"segnale delle 19, entrata alle {en} (dopo)", b4, z19)
    b = Banco(P7); mezzo = np.stack([np.nan_to_num(np.log1p((spese.differenza(c, G) - spese.RICARICO) / 2)) for c in ("EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDJPY", "USDCHF", "USDCAD")], 1); dm = np.diff(mezzo, axis=0, prepend=mezzo[:1]) * b.seg; b.DR = b.DR + np.where(b.DR != 0, dm, 0); riga("segnale dal prezzo di mezzo (tabella), entrata 19", b, punti(b))
    ieri = np.roll(z19, 1, 0); b = Banco(P7); riga("segnale vecchio di un giorno intero, entrata 19", b, ieri)

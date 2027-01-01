"""Perché la parità «notte contro serie_176» non torna: si cambia una cosa alla volta. PYTHONPATH=. python3 -B stock/insieme/risultati_346/diagnosi_parita.py"""
from pathlib import Path
import pandas as pd
from stock.insieme import calcolo_224 as C, calcolo_346 as T, posizioni as P
from stock.ricerca.prova_176.conto_finale import prudente, pulita

s = P.serie()["176"]
R = []
for nome, f, intere, extra in (("come_le_regole: pulita, quote intere, senza +1pb", pulita, True, 0.0), ("pulita, quote intere, +1pb", pulita, True, 1e-4),
                              ("prudente, frazioni senza filtro, +1pb", prudente, False, 1e-4), ("pulita, frazioni senza filtro, +1pb", pulita, False, 1e-4),
                              ("tavola com'e', frazioni senza filtro, +1pb", lambda z: z, False, 1e-4)):
    x = T.notte(T.tavola(f), 1.0, extra=extra, intere=intere).pl
    R.append(T.riga_parita(nome, x, s))
t = pd.DataFrame(R)
t.to_csv(Path(__file__).with_suffix(".csv"), index=False)
print(t.round(5).to_string(index=False))

"""Prova 074: fatti sui dati alle 8:00 di Tokyo, tutte le mattine (nessun rendimento), e riferimenti vecchi."""
from comune import DAT, GRUPPO, spese, da_minuti, segnale
import pandas as pd

for c in GRUPPO:
    m = pd.read_parquet(DAT / "mattine" / f"{c}.parquet")
    x = m[m.adesso.notna() & m.entra]
    d = spese.differenza(c, da_minuti(x.t_entrata))
    s = m[segnale(m, 2.0)]
    eta = (s["T"] - s.rif_giorno).dt.days
    print(c, f"mediana diff prima {x.d_ora.median() * 100:.4f}% dopo {pd.Series(d).median() * 100:.4f}%", "riferimenti oltre 5 giorni", int((eta > 5).sum()),
          "senza entrata", int((~s.entra).sum()), "segnali senza", [str(t.date()) for t in s[~s.entra]["T"]])

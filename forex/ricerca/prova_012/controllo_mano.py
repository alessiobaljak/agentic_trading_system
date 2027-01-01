"""Tre segnali a caso (seme 12) di coppie diverse, piu due vendite in aggiunta, rifatti passo per passo dai prezzi, senza le funzioni del motore."""
import glob
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_012 import motore

s = pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(str(motore.OUT / "segnali_*.parquet")))).sort_values(["coppia", "inizio"]).reset_index(drop=True)
tre = s.drop_duplicates(["coppia", "giorno"]).sample(frac=1, random_state=12).drop_duplicates("coppia").head(3)
venduti = s.drop_duplicates(["coppia", "giorno"])
venduti = venduti[(venduti.lato < 0) & ~venduti.coppia.isin(tre.coppia)].sample(frac=1, random_state=12).drop_duplicates("coppia").head(2)
tre = pd.concat([tre, venduti])
tab = pd.read_csv("forex/ricerca/differenze.csv")


def diff_mano(coppia, t):
    ny = t.tz_localize("UTC").tz_convert("America/New_York")
    g = tab[(tab.coppia == coppia) & (tab.giorno == ny.dayofweek) & (tab.ora == ny.hour)]
    anno = g[g.anno == ny.year].media; tipica = g.media.median()
    return max(anno.iloc[0] if len(anno) else tipica, tipica) + 0.0001


for r in tre.itertuples():
    m = dati.minuti(r.coppia); w = m[r.inizio: r.inizio + pd.Timedelta(minutes=14)]
    fine = r.inizio + pd.Timedelta(minutes=15); i = m[fine:].index[0]
    alle16 = (r.giorno + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    u = m[alle16:].index[0]; livello = w.o.iloc[0]; lato = 1 if w.c.iloc[-1] > w.o.iloc[0] else -1; sc = spese.scarto(r.coppia)
    print(r.coppia, r.finestra, "inizio", r.inizio, "UTC; minuti", len(w), "o", livello, "c", w.c.iloc[-1], "lato", lato, "forza", round(r.forza, 2))
    print("  differenza filtro", round(diff_mano(r.coppia, r.inizio), 6), "corpo/apertura", round(abs(w.c.iloc[-1] / livello - 1), 6))
    tu, ferma = u, None
    for t, x in m[i:u - pd.Timedelta(minutes=1)].iterrows():
        d = diff_mano(r.coppia, t)
        if (lato > 0 and x.l <= livello) or (lato < 0 and x.h * (1 + d) >= livello):
            tu, ferma = t, (min(x.o, livello) if lato > 0 else max(x.o * (1 + d), livello)); break
    de = diff_mano(r.coppia, i); du = diff_mano(r.coppia, tu)
    e = m.o[i] * (1 + de) * (1 + sc) if lato > 0 else m.o[i] * (1 - sc)
    if ferma is None: x = m.o[tu] * (1 - sc) if lato > 0 else m.o[tu] * (1 + du) * (1 + sc)
    else: x = ferma * (1 - sc) if lato > 0 else ferma * (1 + sc)
    tre_volte = [motore.per_tre(i), motore.per_tre(tu)]
    netto = lato * (x / e - 1)
    op = motore.Coppia(r.coppia).operazione(pd.Series(r._asdict()), True)
    print("  entrata", i, m.o[i], "eseguita", round(e, 6), "| uscita", tu, "eseguita", round(x, 6), "protezione" if ferma is not None else "ore 16")
    print("  differenza", round(de, 6), round(du, 6), "scarto", sc, "per tre", tre_volte, "notti", int(tu > alle16 + pd.Timedelta(hours=1)))
    print("  netto a mano", round(netto, 7), "motore", round(op["prezzo"] + op["notte"], 7), "lordo motore", round(op["lordo"], 7))

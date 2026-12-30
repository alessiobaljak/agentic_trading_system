"""Prova 244: controlli dei dati prima dei rendimenti (identità della serie dai prezzi dei moduli degli amministratori; casi persi)."""
import glob
import numpy as np, pandas as pd
from stock.ricerca.prova_244.casi import D, DATI, candidati


def main():
    p, x = candidati(); U = pd.read_csv(D / "universo.csv", parse_dates=["entrata"]); B = pd.read_parquet(D / "casi_barre.parquet"); B = B[B.v > 0]
    op = pd.concat([pd.read_parquet(f, columns=["cik", "giorno", "prezzo"]) for f in glob.glob(str(DATI / "p196" / "ins" / "*.parquet"))]); op = op[op.prezzo > 0].groupby(["cik", "giorno"], as_index=False).prezzo.median()
    O = dict(tuple(op.groupby("cik")))
    G = dict(tuple(B[B.caso.isin(U.caso)].groupby(["caso", "serie"])))
    q = []
    for r in U.itertuples():
        o = O.get(r.cik); d = G[(r.caso, r.serie)].set_index("g").c_r
        if o is None: continue
        j = o.set_index("giorno").join(d, how="inner")
        if len(j): q.append((r.caso, r.serie, float((np.abs(j.c_r / j.prezzo - 1) <= .1).mean()), len(j)))
    q = pd.DataFrame(q, columns=["caso", "serie", "quota", "n"]); male = q[q.quota < .5]
    print("identità: casi dell'universo controllabili", len(q), "su", len(U), "| quota che combacia (media)", round(q.quota.mean(), 3), "| casi sotto metà", len(male), male[male.n >= 2].serie.head(15).tolist())
    male.to_csv(D / "identita_dubbia.csv", index=False)
    def prezzo_prima(c, g):
        o = O.get(c)
        if o is None: return np.nan
        y = o[(o.giorno <= g) & (o.giorno > g - pd.Timedelta(days=365))]
        return y.prezzo.median() if len(y) else np.nan
    con_barre = set(B.caso); mappati = set(x.caso)
    for nome, ids in (("senza legame", p.index.difference(list(mappati))), ("legame ma nessuna barra", sorted(mappati - con_barre))):
        v = np.array([prezzo_prima(p.cik[i], p.depositato[i]) for i in ids])
        print(nome, len(ids), "| con un prezzo da amministratori nell'anno prima:", int(np.isfinite(v).sum()), "| di cui >= 5 $:", int((v >= 5).sum()), "| >= 10 $:", int((v >= 10).sum()))


if __name__ == "__main__":
    main()

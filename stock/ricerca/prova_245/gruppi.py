"""Prova 245, passo 2: pannelli, gruppi per anno e conteggio dei segnali. Nessun rendimento di strategia."""
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_245.comune import D, QUI
from stock.ricerca.prova_245.scarica import leggi

ANNI = range(2017, 2025)


def pannelli():
    r, a = leggi("raw"), leggi("all")
    r = r[r.v > 0].copy(); r["d"] = r.v * r.vw.fillna(r.c)
    a = a[a.v > 0]
    CR, OR, DV = (r.pivot(index="g", columns="s", values=k) for k in ("c", "o", "d"))
    C = a.pivot(index="g", columns="s", values="c").reindex(index=CR.index, columns=CR.columns)
    O = a.pivot(index="g", columns="s", values="o").reindex(index=CR.index, columns=CR.columns)
    C, O = correggi(C, O)
    CR = CR.where(C.notna()); C = C.where(CR.notna())
    vault.controlla_serie(C)
    return C, O, CR, DV


def spezza(C):
    """Numero del pezzo di serie: cresce dopo un buco di 20 o più sedute."""
    P = {}
    for s in C.columns:
        i = np.flatnonzero(C[s].notna().to_numpy())
        p = np.full(len(C), -1)
        if len(i):
            salto = np.r_[0, np.cumsum(np.diff(i) > 20)]
            p[i] = salto
        P[s] = p
    return pd.DataFrame(P, index=C.index)


def gruppi_anno(C, CR, DV, pezzi, anno):
    giorni = C.index[C.index.year < anno][-252:]
    c, p = C.loc[giorni], pezzi.loc[giorni]
    n = c.notna().sum()
    ok = (n >= 240) & c.iloc[:5].notna().any() & c.iloc[-5:].notna().any()
    ok &= p.where(p >= 0).max() == p.where(p >= 0).min()
    med = DV.loc[giorni].median()
    ok &= med >= 1e6
    S = list(ok[ok].index)
    ret = np.log(c[S]).diff()                          # solo fra sedute consecutive con barra
    # doppioni: stessa serie grezza sotto due simboli
    firma = {}
    attivi = pd.read_csv(QUI / "fondi.csv", keep_default_na=False).set_index("simbolo").stato
    for s in sorted(S, key=lambda s: (attivi.get(s) != "active", s)):
        k = tuple(np.nan_to_num(CR.loc[giorni, s].to_numpy()).round(4)[-120:])
        firma.setdefault(k, s)
    S = sorted(firma.values())
    R = ret[S].corr(min_periods=200).to_numpy().copy()
    np.fill_diagonal(R, -2); R = np.nan_to_num(R, nan=-2)
    i, j = np.where(np.triu(R >= 0.98, 1))
    ordine = np.argsort(-R[i, j], kind="stable")
    libero = np.ones(len(S), bool); G = []
    for k in ordine:
        a, b = i[k], j[k]
        if not (libero[a] and libero[b]): continue
        m = [a, b]
        while True:
            minimo = R[m].min(axis=0); minimo[m] = -2; minimo[~libero] = -2
            q = int(np.argmax(minimo))
            if minimo[q] < 0.98: break
            m.append(q)
        if len(m) >= 3:
            libero[m] = False
            G.append(sorted((S[x] for x in m), key=lambda s: -med[s]))
    vol = ret.std()
    return G, med, vol, len(S)


def scarti(C, pezzi, membri, anno):
    """Scarto s (giorni x membri) da circa 100 sedute prima dell'anno fino a gennaio dell'anno dopo."""
    ini = C.index.searchsorted(pd.Timestamp(anno, 1, 1))
    fin = min(len(C), C.index.searchsorted(pd.Timestamp(anno + 1, 1, 1)) + 15)
    lo = max(0, ini - 100)
    c, p = C[membri].iloc[lo:fin], pezzi[membri].iloc[lo:fin]
    for m in membri:                                   # solo il pezzo di serie della finestra di formazione
        base = p[m].iloc[:ini - lo]; base = base[base >= 0]
        if len(base): c.loc[p[m] != base.iloc[-1], m] = np.nan
    vivo = c.bfill().notna()                           # ha ancora barre da qui in avanti
    ln = np.log(c.ffill().where(vivo))
    r = ln.diff()
    n, tot = r.notna().sum(axis=1), r.sum(axis=1)
    altri = (-r.sub(tot, axis=0)).div((n - 1).where(n > 1), axis=0)
    d = (r - altri).fillna(0).cumsum()
    s = d - d.shift(1).rolling(20, min_periods=20).median()
    sd = s.shift(1).rolling(60, min_periods=40).std()
    s = s.where(vivo)
    return s, sd.where(c.notna()), c


def tutti():
    C, O, CR, DV = pannelli()
    pezzi = spezza(C)
    G, S = {}, []
    for anno in ANNI:
        gr, med, vol, n = gruppi_anno(C, CR, DV, pezzi, anno)
        for k, m in enumerate(gr):
            G[(anno, k)] = dict(membri=m, med={x: float(med[x]) for x in m}, vol={x: float(vol[x]) for x in m})
            s, sd, c = scarti(C, pezzi, m, anno)
            dentro = s.index.year == anno
            base = (s < -0.005) & (s < -3 * sd) & c.notna() & pd.DataFrame(np.repeat(dentro[:, None], len(m), 1), s.index, m)
            v = s.where(base).stack()
            S += [(anno, k, g, x, float(val)) for (g, x), val in v.items()]
        print(anno, "ammessi", n, "gruppi", len(gr), "fondi nei gruppi", sum(map(len, gr)), flush=True)
    segnali = pd.DataFrame(S, columns=["anno", "gruppo", "g", "fondo", "scarto"])
    return C, O, CR, DV, pezzi, G, segnali


if __name__ == "__main__":
    C, O, CR, DV, pezzi, G, segnali = tutti()
    righe = [(a, k, m, d["med"][m], d["vol"][m] / np.median(list(d["vol"].values()))) for (a, k), d in G.items() for m in d["membri"]]
    t = pd.DataFrame(righe, columns=["anno", "gruppo", "fondo", "controvalore_mediano", "volatilita_su_mediana_gruppo"])
    t.to_csv(QUI / "gruppi.csv", index=False)
    segnali.to_csv(D / "segnali.csv", index=False)
    print("segnali -0,5%:", segnali.groupby("anno").size().to_dict(), "totale", len(segnali), "; -1%:", int((segnali.scarto < -0.01).sum()))
    print("fondi distinti nei gruppi", t.fondo.nunique(), "; volatilità fuori 0,8-1,25 rispetto al gruppo:", sorted(t[(t.volatilita_su_mediana_gruppo > 1.25) | (t.volatilita_su_mediana_gruppo < 0.8)].fondo.unique())[:40])

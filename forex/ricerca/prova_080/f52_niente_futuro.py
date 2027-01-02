"""Famiglia 52: niente futuro (i dati tagliati a una data danno le stesse decisioni fino a quella data) e segnali mescolati sulle ricette finali. Uso: f52 taglio | f52 mescola N"""
import sys
from forex.ricerca import anni_di_ricerca as A_
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    if sys.argv[1] == "taglio":
        pieno = {N: calcola(RICETTE[N], dati())[0] for N in (1, 2, 3)}
        for fine in ("2017-08-17", "2019-11-28"):
            A_.FINE = pd.Timestamp(fine); A_.DOPO = A_.FINE + pd.Timedelta(days=1); A_.ANNI, A_.STORIA = range(2016, A_.FINE.year + 1), range(2013, A_.FINE.year + 1); d = leggi(ORE, [SEGNALE[0], SEGNALE[1]])
            for N in (1, 2, 3): s = calcola(RICETTE[N], d)[0]; a = s.iloc[:-1]; b = pieno[N].loc[a.index]; print(fine, "ricetta", N, "giorni", len(a), "differenza massima nel netto", float((a.netto - b.netto).abs().max()), "nella leva", float((a.leva - b.leva).abs().max()))
    else:
        d = dati(); g = d[0]; anno = np.asarray(g.year); R.pendenza = lambda *a, **k: -0.20; out = []; vero = {N: es.sharpe(calcola(RICETTE[N], d)[0].netto.to_numpy()) for N in (1, 2)}; borsa = R.borsa_del_mese
        for seme in range(int(sys.argv[2])):
            q = np.random.default_rng(seme); i = np.arange(len(g))
            for a in np.unique(anno): k = np.where(anno == a)[0]; i[k] = q.permutation(k)
            b, fm = borsa(g); mm = g.year * 12 + g.month; sg = pd.Series({u: q.choice([-1., 1.]) for u in np.unique(mm)}).reindex(mm).to_numpy(); R.borsa_del_mese = lambda g_, x=b * sg, f=fm: (x, f)
            r = []
            for N in (1, 2): s = calcola(RICETTE[N], d, mescola=i)[0]; r += [es.sharpe(s.netto.to_numpy()), es.sharpe(s.lordo.to_numpy()), s.netto.mean() * 26000]
            out.append(r)
        o = np.array(out); R.borsa_del_mese = borsa; print("vero", {k: round(v, 2) for k, v in vero.items()})
        for c, n in enumerate(("ricetta 1 netto", "ricetta 1 lordo", "ricetta 1 punti l'anno", "ricetta 2 netto", "ricetta 2 lordo", "ricetta 2 punti l'anno")): print("mescolato", n, "media", round(o[:, c].mean(), 2), "5-95", np.quantile(o[:, c], [.05, .95]).round(2), "massimo", round(o[:, c].max(), 2))

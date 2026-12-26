"""12. Classi diverse della stessa societa' in mano insieme, vendite allo scoperto riuscite sui titoli in crisi, uscite mancate, ricampionamento a blocchi, correlazione fra le due versioni."""
from base import *
R = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r3.pkl"); X, W = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r10.pkl")
C = [("CCL", "CUK"), ("GOOG", "GOOGL"), ("UA", "UAA"), ("LBTYA", "LBTYK"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("Z", "ZG"), ("DISCA", "DISCK"), ("LILA", "LILAK"), ("BBL", "BHP"), ("HEI", "HEI.A"), ("LEN", "LEN.B"), ("BF.A", "BF.B"), ("UN", "UL"), ("DELL", "DVMT"), ("LSXMA", "LSXMK"), ("BRK.A", "BRK.B"), ("AABA", "BABA")]
for (et, v), f in R.items():
    b = f.assign(s=f.sim.str.split("~").str[0]); g = b.groupby(["g", "lato"]).s.agg(set); n = sum(any(p in s and q in s for p, q in C) for s in g); s = f[f.lato < 0]; an = f.g.nunique() / 252
    gr = s[s.y < -.2]; peggio = s[s.y > .2]; print(f"{et} {v}: notti con due classi della stessa societa' {n}; venduti con guadagno oltre il 20% in una notte: {len(gr)}, {gr.pl.sum()/300/an:+.1f} punti l'anno (perdite oltre il 20%: {len(peggio)}, {peggio.pl.sum()/300/an:+.1f}); i primi:", s.nlargest(8, "pl")[["g", "sim", "pl"]].assign(g=lambda d: d.g.dt.date.astype(str)).values.tolist())
    print("   costo di mercato: giro medio %.2f volte il conto a notte; se il 5/10%% delle uscite manca l'asta e paga 0,36%% (misura della 167 dopo l'apertura): %.1f / %.1f punti l'anno (stima)" % (f.val.sum() / 3e4 / f.g.nunique(), .05 * 36e-4 * 25200 * f.val.sum() / 3e4 / f.g.nunique(), .1 * 36e-4 * 25200 * f.val.sum() / 3e4 / f.g.nunique()))
rng = np.random.default_rng(5)
for nome, ee in (("2018-2024", ("sviluppo",)), ("2025-2026", ("chiuso",)), ("tutto senza 2020-21", ("sviluppo", "chiuso"))):
    for v in ("V0", "V1"):
        x = pd.concat([X[e, v] for e in ee]); w = pd.concat([W[e] for e in ee])
        if "senza" in nome: k = ~x.index.year.isin([2020, 2021]); x, w = x[k], w[k]
        a, b = x.to_numpy(), w.to_numpy(); n = len(a); L = 20; q = []
        for _ in range(3000): i = (rng.integers(0, n, n // L + 1)[:, None] + np.arange(L)).ravel()[:n] % n; q.append((ann(a[i]), ann(b[i]), dis(a[i]), dis(b[i])))
        q = np.array(q); print(f"{nome} {v}: {ann(a):.1f}% contro {ann(b):.1f}%, t della differenza {tt(a-b):.2f}; ricampionando a blocchi di 20 notti: 5o-95o {np.quantile(q[:,0],.05):.1f}-{np.quantile(q[:,0],.95):.1f}%, sopra lo SPY nel {100*(q[:,0]>q[:,1]).mean():.0f}%, e con discesa minore nel {100*((q[:,0]>q[:,1])&(q[:,2]>=q[:,3])).mean():.0f}%; meta' delle volte discesa oltre {np.median(q[:,2]):.1f}%, una su venti oltre {np.quantile(q[:,2],.05):.1f}%")

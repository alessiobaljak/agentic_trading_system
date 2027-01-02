"""Famiglia 27: quale parte del movimento prima del cambio di Londra torna indietro: quella spiegata dalla borsa, oro e petrolio o il resto; movimento regolare o a strappi; con chi concorda; per valuta."""
from forex.ricerca.prova_080.f22_scansione import *
from forex.ricerca.prova_080.f10_altri import SA, pr
from forex.ricerca.prova_080.f16_forma import pend, BU
from forex.ricerca.prova_080.f6_valute_fix import KV, VAL
B = np.zeros(48, bool); B[BU] = True
if __name__ == "__main__":
    F = lg(961) - lg(930); y = (lm(1980) - lm(962)) / VG; q0 = IN[:, None] & B; A0, A1 = pr(SA, posto("LO", 930)), pr(SA, posto("LO", 960)); ra = np.nan_to_num(np.log(A1 / A0)); nomi = ["borsa", "oro", "brent", "wti"]
    def mostra(n, x, q=q0): print(f"{n:38s}", int((q & np.isfinite(x)).sum()), [round(float(v), 3) for v in pend(np.clip(x / VG, -3, 3), y, q)], [round(float(pend(np.clip(x / VG, -3, 3), y, q & (GA == a)[:, None])[0]), 3) for a in range(2016, 2021)])
    mostra("tutto", F); sp = np.zeros_like(F); n = 120
    X = ra[:, :2]; 
    for t in range(len(GG)):
        if GA[t] < 2016 or t < n: continue
        a, b = X[t - n:t], np.nan_to_num(F[t - n:t]); bet = np.linalg.solve(a.T @ a + 1e-7 * np.eye(2), a.T @ b); sp[t] = X[t] @ bet
    mostra("parte spiegata da borsa e oro", sp); mostra("resto", F - sp)
    M1 = np.stack([lg(m) for m in range(930, 962)]); d1 = np.abs(np.diff(M1, axis=0)); ef = np.abs(F) / np.nansum(d1, 0); mx = np.nanmax(d1, 0) / (np.abs(F) + 1e-9)
    med = np.nanmedian(ef[q0]); big = np.abs(F / VG) > .2
    for a, b in ((0, .15), (.15, .3), (.3, .45), (.45, 1)): mostra(f"regolarità {a}-{b}", F, q0 & (ef >= a) & (ef < b))
    for a, b in ((0, .2), (.2, .35), (.35, .6), (.6, 99)): mostra(f"minuto piu grande {a}-{b} del totale", F, q0 & big & (mx >= a) & (mx < b))
    R5, R25 = lg(961) - lg(955), lg(955) - lg(930); mostra("ultimi minuti d'accordo", F, q0 & (np.sign(R5) == np.sign(R25))); mostra("ultimi minuti contro: F", F, q0 & (np.sign(R5) != np.sign(R25))); mostra("  ultimi minuti contro: R5", R5, q0 & (np.sign(R5) != np.sign(R25))); mostra("  ultimi minuti contro: R25", R25, q0 & (np.sign(R5) != np.sign(R25)))
    gi = lg(930) - lg(480); mostra("d'accordo con la giornata", F, q0 & (np.sign(gi) == np.sign(F))); mostra("contro la giornata", F, q0 & (np.sign(gi) != np.sign(F)))
    fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy()
    for a, b in ((0, 1), (1, 3), (3, 8), (8, 30)): mostra(f"giorni alla fine del mese {a}-{b}", F, q0 & ((fm >= a) & (fm < b))[:, None])
    for g_ in range(5): mostra(f"giorno della settimana {g_}", F, q0 & (GG.dayofweek.to_numpy() == g_)[:, None])
    W = np.stack([s * F[:, j] for j, s in KV], 1); Y = np.stack([s * y[:, j] for j, s in KV], 1); V = np.stack([VG[:, j] for j, s in KV], 1)
    for i, v in enumerate(VAL): print(v, [round(float(k), 3) for k in pend(np.clip(W[:, [i]] / V[:, [i]], -3, 3), Y[:, [i]], IN[:, None])], [round(float(pend(np.clip(W[:, [i]] / V[:, [i]], -3, 3), Y[:, [i]], (GA == a)[:, None])[0]), 2) for a in range(2016, 2021)])
    for lag in (1, 2, 3, 5): mostra(f"movimento del cambio di {lag} giorni prima", np.vstack([np.full((lag, 48), np.nan), F[:-lag]]))

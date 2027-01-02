"""Famiglia 2: un orario fisso per ogni coppia (comprata, ferma o venduta a ogni quarto d'ora) imparato solo dagli anni prima, tenendo conto delle spese (programmazione dinamica)."""
import sys
from forex.ricerca.prova_080.comune import *
PASSO = 15; N = 1440 // PASSO


def matrici(z="NY"):
    """Prezzo scambiabile (ultimo noto se manca) a ogni quarto d'ora, per giorno di scambio; slot 0 = 17:00 di New York."""
    f = DOVE / f"f2_{z}.npz"
    if f.exists(): d = np.load(f); return d["X"], pd.DatetimeIndex(d["gg"]), d["C"]
    P, S = carica("P", False), carica("S", False); D, fo, sc = spese_pannello(); Q = np.where(np.isnan(P), S, P)
    Q = pd.DataFrame(Q).ffill(limit=12).to_numpy()
    gg = pd.DatetimeIndex(sorted(set(giorno[giorno >= "2013-01-02"]))); gg = gg[gg.dayofweek < 5]; loc = NY.tz_localize(None); pos = pd.Series(np.arange(len(g)), index=loc); pos = pos[~pos.index.duplicated()]
    X = np.full((len(gg), N + 1, 48), np.nan, "f4"); C = np.full((len(gg), N + 1, 48), np.nan, "f4")
    for k in range(N + 1):
        p = pos.reindex(gg - pd.Timedelta(hours=7) + pd.Timedelta(minutes=k * PASSO)).to_numpy(); ok = ~np.isnan(p); i = p[ok].astype(int); X[ok, k] = Q[i]; C[ok, k] = D[i] + 2 * sc[i]
    np.savez(f, X=X, gg=gg.to_numpy(), C=C); return X, gg, C


VIETATI = np.zeros(N + 1, bool); VIETATI[:6] = True; VIETATI[-2:] = True            # dalle 16:30 alle 18:30 di New York non si scambia


def orario(m, c, nl, ns, lam=1.0, max_giri=9):
    """m: rendimento medio di ogni quarto d'ora; c: costo di un giro in quel quarto d'ora; nl, ns: interesse medio di una notte per chi è comprato o venduto. Posizioni cicliche."""
    st = (-1, 0, 1); best = None
    for s0 in st:
        v = {s: (0.0 if s == s0 else -9e9) for s in st}; via = []
        for k in range(N):
            nv, pr = {}, {}
            for b in st:
                o = [(v[a] - (0 if a == b else (9e9 if VIETATI[k] else lam * abs(a - b) * c[k] / 2)), a) for a in st]; x, a = max(o); nv[b] = x + b * m[k] + ((nl if b > 0 else ns if b < 0 else 0) if k == N - 1 else 0); pr[b] = a
            v = nv; via.append(pr)
        if best is None or v[s0] > best[0]:
            q = s0; pos = []
            for pr in via[::-1]: pos.append(q); q = pr[q]
            best = (v[s0], pos[::-1])
    return best[0], np.array(best[1])


def prova(R, C, nl, ns, gg, anni_prova, storia, lam, coppie, soglia_t=0.0):
    """Serie giornaliera netta media delle coppie, con l'orario imparato negli anni prima."""
    fuori = {}
    for a in anni_prova:
        tr = (gg.year < a) & (gg.year >= a - storia); te = gg.year == a
        for j in coppie:
            m = np.nanmean(R[tr, :, j], 0); c = np.nanmean(C[tr, :N, j], 0); v, pos = orario(m, c, np.nanmean(nl[tr, j]), np.nanmean(ns[tr, j]), lam)
            if v <= 0 or not pos.any(): fuori[(a, j)] = (pos, v, np.zeros(te.sum()), np.zeros(te.sum())); continue
            gira = np.abs(np.diff(np.r_[pos[-1], pos])); 
            def serie(x): lo = np.nan_to_num(R[x, :, j]) @ pos; return lo, lo - np.nan_to_num(C[x, :N, j]) @ (gira / 2) + (nl[x, j] if pos[-1] > 0 else ns[x, j] if pos[-1] < 0 else 0)
            z = serie(tr)[1]
            if np.nanmean(z) / np.nanstd(z) * np.sqrt(len(z)) < soglia_t: fuori[(a, j)] = (pos * 0, v, np.zeros(te.sum()), np.zeros(te.sum())); continue
            lo, ne = serie(te); fuori[(a, j)] = (pos, v, lo, ne)
    return fuori


if __name__ == "__main__":
    X, gg, C = matrici(); R = np.diff(np.log(X), axis=1); R[~(np.abs(R) < .1)] = np.nan
    nl = np.stack([spese.notte(c, np.maximum(gg, pd.Timestamp("2016-01-01")) if False else gg, 1) for c in TUTTE], 1); ns = np.stack([spese.notte(c, gg, -1) for c in TUTTE], 1)
    anni = range(2016, 2021); te = gg.year >= 2016
    for storia in (3, 5):
        for lam in (1.0, 1.5, 2.0):
            for st in (0, 1.5, 2.5):
                f = prova(R, C, nl, ns, gg, anni, storia, lam, i28 if len(sys.argv) < 2 else range(48), st)
                att = [k for k in f if f[k][0].any()]; net = np.array([f[k][3].mean() for k in att]) * 1e4; lor = np.array([f[k][2].mean() for k in att]) * 1e4
                T = pd.concat([pd.Series(sum(f[(a, j)][3] for j in {k[1] for k in f}) / max(1, sum(f[(a, j)][0].any() for j in {k[1] for k in f})), index=gg[gg.year == a]) for a in anni])
                print(storia, lam, st, "coppie-anno", len(att), "lordo", lor.mean().round(2), "netto", net.mean().round(2), "Sharpe", round(T.mean() / T.std() * 260 ** .5, 2), (T.groupby(T.index.year).sum() * 100).round(1).tolist())

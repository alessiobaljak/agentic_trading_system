"""Prova 080: motore veloce per regole «a un'ora fissa di una città»: prezzi, spese e interessi per giorno."""
from functools import lru_cache
from forex.ricerca.prova_080.comune import *
P, S = carica("P", False), carica("S", False); D, fo, sc = spese_pannello()
GG = pd.DatetimeIndex(sorted(set(giorno[giorno >= "2013-01-02"]))); GG = GG[GG.dayofweek < 5]; GA = GG.year.to_numpy(); IN = GA >= 2016
_pos = {}
for _z, _t in FUSI.items():
    _p = pd.Series(np.arange(len(g)), index=_t.tz_localize(None)); _pos[_z] = _p[~_p.index.duplicated()]
_g0 = GG.where(GG >= "2015-12-30", pd.Timestamp("2015-12-30"))
NT = {s: np.stack([spese.notte(c, _g0, s) for c in TUTTE], 1) for s in (1, -1)}


@lru_cache(None)
def posto(z, m, dg=0):
    """Posizione nella griglia dell'ora locale m (minuti dalla mezzanotte di z) del giorno GG + dg giorni di scambio."""
    d = GG if dg == 0 else pd.DatetimeIndex(list(GG[dg:]) + [pd.NaT] * dg) if dg > 0 else pd.DatetimeIndex([pd.NaT] * (-dg) + list(GG[:dg]))
    return _pos[z].reindex(d + pd.Timedelta(minutes=int(m))).to_numpy()


def prendi(M, p):
    x = np.full((len(GG), 48), np.nan); ok = ~np.isnan(p); x[ok] = M[p[ok].astype(int)]; return x


def segnale(z, a, b, dga=0, dgb=0): return np.log(prendi(S, posto(z, b, dgb)) / prendi(S, posto(z, a, dga)))


def zeta(r, n=60): return r / pd.DataFrame(r).rolling(n, min_periods=40).std().shift(1).to_numpy()


def esito(z, e, u, dgu=0, dge=0):
    """Rendimento lordo di chi compra, costo di chi compra e di chi vende (spese, scarti e notti) entrando alle e e uscendo alle u (giorno di scambio + dgu)."""
    pe, pu = posto(z, e, dge), posto(z, u, dgu); E, U = prendi(P, pe), prendi(P, pu); f = U / E - 1; f[np.abs(f) > .25] = np.nan
    k = prendi(sc, pe) + prendi(sc, pu); cl, cv = prendi(D, pe) + k, prendi(D, pu) + k
    ge = giorno[np.nan_to_num(pe).astype(int)]; gu = giorno[np.nan_to_num(pu).astype(int)]; i0 = GG.get_indexer(ge); i1 = GG.get_indexer(gu)      # notti fra i due giorni di scambio
    for s, c in ((1, cl), (-1, cv)):
        cum = np.vstack([np.zeros((1, 48)), np.cumsum(NT[s], 0)]); c -= np.where(((i0 >= 0) & (i1 >= i0))[:, None], cum[np.maximum(i1, 0)] - cum[np.maximum(i0, 0)], 0)
    return f, cl, cv


def conto(w, f, cl, cv):
    """w: peso di ogni coppia (volte il conto, con segno). Torna serie giornaliera lorda, netta e numero."""
    ok = np.isfinite(w) & np.isfinite(f) & np.isfinite(cl) & np.isfinite(cv) & (w != 0); w = np.where(ok, w, 0); lo = np.where(ok, w * f, 0).sum(1); co = np.where(ok, np.where(w > 0, w * cl, -w * cv), 0).sum(1)
    return lo, lo - co, ok.sum(1), np.abs(w).sum(1)


def voto(lo, ne, n=None, gr=None, da=2016):
    q = GA >= da; x, l = ne[q], lo[q]; s = x.std() * 260 ** .5; an = [round(x[GA[q] == y].sum() * 100, 1) for y in range(da, int(GA.max()) + 1)]; sh = lambda v: v.mean() / v.std() * 260 ** .5 if v.std() > 0 else 0
    return dict(sh_lordo=round(sh(l), 2), sh_netto=round(sh(x), 2), anno=round(x.mean() * 26000, 1), vol=round(s * 100, 1), giri=int(n[q].sum()) if n is not None else 0,
                lordo_bp=round(l.sum() / gr[q].sum() * 1e4, 2) if gr is not None else 0, netto_bp=round(x.sum() / gr[q].sum() * 1e4, 2) if gr is not None else 0, anni=an)

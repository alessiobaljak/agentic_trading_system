"""Verifiche della prova 124. Lanciare dalla radice:  python3 -m stock.ricerca.prova_124.verifiche_prova124  (le ultime tre richiedono i risultati)."""
import json
import os

import numpy as np
import pandas as pd

from stock.ricerca.prova_124 import prova as P
from stock.ricerca.prova_001.esame import esame, sharpe


def riferimento(O, H, L, C, d, livello, t0, dist, si, so, mercato=False):
    """Calcolo a mano, barra per barra, di UN titolo (scritto a parte, senza vettori)."""
    n = len(O)
    t = None
    if mercato:
        if np.isnan(O[t0]): return (False, 0, np.nan, np.nan, False)
        t = t0; base = O[t0]
    else:
        for k in range(t0, P.FINE_ENTRATA + 1):
            if d > 0 and H[k] >= livello: t = k; base = max(livello, O[k]); break
            if d < 0 and L[k] <= livello: t = k; base = min(livello, O[k]); break
        if t is None: return (False, 0, np.nan, np.nan, False)
    e = base * (1 + si) if d > 0 else base * (1 - si)
    stop = e - dist if d > 0 else e + dist
    for k in range(t, P.ULT):
        if np.isnan(L[k]): continue
        if d > 0 and L[k] <= stop:
            px = stop if k == t else min(stop, O[k]); return (True, t, e, px * (1 - si), True)
        if d < 0 and H[k] >= stop:
            px = stop if k == t else max(stop, O[k]); return (True, t, e, px * (1 + si), True)
    p = O[P.ULT] if not np.isnan(O[P.ULT]) else C[~np.isnan(C)][-1]
    return (True, t, e, p * (1 - so) if d > 0 else p * (1 + so), False)


def test_simula_contro_calcolo_a_mano():
    rng = np.random.default_rng(1); n = 400
    px = 100 + np.cumsum(rng.normal(0, 0.15, (n, P.NSLOT)), axis=1)
    O = px + rng.normal(0, 0.05, px.shape); C = px; H = np.maximum(O, C) + abs(rng.normal(0, 0.1, px.shape)); L = np.minimum(O, C) - abs(rng.normal(0, 0.1, px.shape))
    drop = rng.random(px.shape) < 0.03; drop[:, 0] = False
    for a in (O, H, L, C): a[drop] = np.nan
    d = np.where(rng.random(n) < 0.5, 1.0, -1.0); liv = np.where(d > 0, H[:, 0], L[:, 0]); dist = np.full(n, 0.3); si = np.full(n, 0.001); so = np.full(n, 0.0005)
    for mercato, t0 in ((False, 1), (True, 1), (False, 3)):
        ok, t, e, x, st = P.simula(O, H, L, C, d, liv, t0, dist, si, so, mercato)
        for i in range(n):
            r = riferimento(O[i], H[i], L[i], C[i], d[i], liv[i], t0, dist[i], si[i], so[i], mercato)
            assert bool(ok[i]) == r[0], (i, mercato)
            if r[0]:
                assert t[i] == r[1] and abs(e[i] - r[2]) < 1e-9 and abs(x[i] - r[3]) < 1e-9 and bool(st[i]) == r[4], (i, mercato, e[i], r[2], x[i], r[3])


def _giocattolo(Hv, Lv, Ov, d):
    O = np.full((1, P.NSLOT), 100.0); H = O.copy(); L = O.copy(); C = O.copy()
    for k, v in Hv.items(): H[0, k] = v
    for k, v in Lv.items(): L[0, k] = v
    for k, v in Ov.items(): O[0, k] = v
    return O, H, L, C


def test_giocattolo_lungo_fermato_nella_barra_di_entrata():
    O, H, L, C = _giocattolo({2: 101.0}, {2: 99.0}, {}, 1)
    ok, t, e, x, st = P.simula(O, H, L, C, np.array([1.0]), np.array([100.5]), 1, np.array([0.5]), np.array([0.0]), np.array([0.0]))
    assert ok[0] and t[0] == 2 and abs(e[0] - 100.5) < 1e-12 and st[0] and abs(x[0] - 100.0) < 1e-12      # entrata e stop nella stessa barra: perdita


def test_giocattolo_salto_all_apertura_e_corto():
    O, H, L, C = _giocattolo({2: 103.0}, {2: 102.0}, {2: 102.5}, 1)
    ok, t, e, x, st = P.simula(O, H, L, C, np.array([1.0]), np.array([100.5]), 1, np.array([0.5]), np.array([0.001]), np.array([0.0]))
    assert abs(e[0] - 102.5 * 1.001) < 1e-9                                  # riempito all'apertura, non al livello
    O, H, L, C = _giocattolo({}, {3: 99.0}, {}, -1)
    ok, t, e, x, st = P.simula(O, H, L, C, np.array([-1.0]), np.array([99.5]), 1, np.array([5.0]), np.array([0.0]), np.array([0.0]))
    assert ok[0] and t[0] == 3 and abs(e[0] - 99.5) < 1e-12 and not st[0] and abs(x[0] - 100.0) < 1e-12   # corto: ordine al minimo, uscita a 100 alle 15:55


def test_dimensione_e_tetto():
    ok = np.array([[True, True, True]]); t = np.array([[5, 1, 3]]); e = np.full((1, 3), 100.0); x = np.full((1, 3), 101.0)
    d = np.ones((1, 3)); dist = np.full((1, 3), 0.1)
    pnl, sh, _ = P.dimensiona(ok, t, e, x, d, dist, 20, 4)
    # rischio 20 $ / 0,1 = 200 quote = 20.000 $ a posizione; tetto 160.000: tutte e tre entrano; ordine di tempo 1,3,5
    assert (sh == 200).all() and abs(pnl[0] - (3 * 200 * 1.0 - P.SEC * 3 * 200 * 101.0)) < 1e-9
    dist = np.full((1, 3), 0.02)                 # 1000 quote = 100.000 $ ciascuna: la prima entra intera, la seconda ridotta a 60.000 $, la terza a 0
    pnl, sh, (okS, *_r, ordine) = P.dimensiona(ok, t, e, x, d, dist, 20, 4)
    assert list(ordine[0]) == [1, 2, 0] and list(sh[0]) == [1000, 600, 0]


def test_rischio_diviso_il_numero_dei_titoli():
    ok = np.array([[True]]); a = P.dimensiona(ok, np.array([[1]]), np.array([[100.0]]), np.array([[100.0]]), np.ones((1, 1)), np.array([[0.1]]), 50, 4)[1]
    assert a[0, 0] == 80                          # 400/50 = 8 $ / 0,1


def test_tipo_E_contanti_una_volta_sola():
    idx = pd.bdate_range("2020-01-01", periods=300); rng = np.random.default_rng(3)
    x = pd.Series(rng.normal(0.0005, 0.004, 300), index=idx); cc = pd.Series(0.0002, index=idx)
    assert abs(esame(x + cc, None, contanti=cc)["misure"]["sharpe"] - sharpe(x)) < 1e-9


def test_nessun_dato_dal_2025():
    for f in (P.RIS / "serie_V1.csv",):
        if f.exists():
            s = pd.read_csv(f, index_col="giorno", parse_dates=True); assert s.index.max() <= pd.Timestamp("2024-12-31")
    if (P.DATI / "operazioni.pkl").exists():
        R = pd.read_pickle(P.DATI / "operazioni.pkl"); assert R["giorno"].max() <= pd.Timestamp("2024-12-31")


def test_scarti_misurati_prima_dei_rendimenti():
    f = P.RIS / "costi_minuto.csv"
    if not f.exists(): return
    o = pd.read_csv(f); assert (o["S_mediana"] >= 0).all()
    v = P.QUI / "varianti.csv"
    if v.exists():
        assert os.path.getmtime(f) < os.path.getmtime(v)


def test_tre_giorni_a_mano_contro_il_motore():
    """Quadratura: per 3 giorni veri, ogni operazione A (V1) ricalcolata con `riferimento` dalle barre scaricate."""
    f = P.DATI / "operazioni.pkl"
    if not f.exists(): return
    R = pd.read_pickle(f); out = []
    for g in R["giorno"].drop_duplicates().sample(3, random_state=124):
        d = pd.read_csv(P.DATI / f"b_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        d["slot"] = (P._minuti(d, g) - 570) // 5
        x = R[R["giorno"] == g]
        x = x[x["A_ok"]].head(15)
        for r in x.itertuples():
            b = d[(d["simbolo"] == r.simbolo) & (d["slot"] >= 0) & (d["slot"] < 78) & (d["Volume"] > 0)]
            A = {k: np.full(78, np.nan) for k in ("Open", "High", "Low", "Close")}
            for k in A: A[k][b["slot"].to_numpy()] = b[k].to_numpy(float)
            liv = A["High"][0] if r.d > 0 else A["Low"][0]
            ok, t, e, xx, st = riferimento(A["Open"], A["High"], A["Low"], A["Close"], r.d, liv, 1, r.dist, r.sin, r.sout)
            assert ok and t == r.A_t and abs(e - r.A_e) < 1e-6 and abs(xx - r.A_x) < 1e-6 and st == r.A_st, (g, r.simbolo)
            out.append((str(g.date()), r.simbolo, int(r.d), int(r.A_t), round(r.A_e, 4), round(r.A_x, 4), bool(r.A_st)))
    json.dump(out, open(P.RIS / "quadratura_tre_giorni.json", "w"))
    assert len(out) >= 10


def test_diagnosi_stop_nella_barra_di_entrata():
    """Informazione (non cambia nessun numero): su 12 giorni a caso, quota delle operazioni V1 riempite la cui barra d'entrata tocca anche lo stop."""
    f = P.DATI / "operazioni.pkl"
    if not f.exists(): return
    R = pd.read_pickle(f); n = m = 0
    for g in R["giorno"].drop_duplicates().sample(12, random_state=7):
        d = pd.read_csv(P.DATI / f"b_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        d["slot"] = (P._minuti(d, g) - 570) // 5
        for r in R[(R["giorno"] == g) & R["A_ok"]].itertuples():
            b = d[(d["simbolo"] == r.simbolo) & (d["slot"] == r.A_t)]
            if b.empty: continue
            lo, hi = float(b["Low"].iloc[0]), float(b["High"].iloc[0]); stop = r.A_e - r.d * r.dist
            n += 1; m += int(lo <= stop if r.d > 0 else hi >= stop)
    json.dump({"operazioni": n, "quota_stop_nella_barra_di_entrata": m / n}, open(P.RIS / "diagnosi_stop_barra_entrata.json", "w"))
    assert n > 100


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_"):
            v(); n += 1; print("OK", k)
    print(n, "controlli passati")

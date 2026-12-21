"""Verifiche della prova 126. Lanciare dalla radice:  python3 -m stock.ricerca.prova_126.verifiche_prova126  (le ultime richiedono i dati scaricati e i risultati)."""
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.prova_126 import prova as P
from stock.ricerca.prova_126 import scarica as S

N, ULT, LS = P.N, P.ULT, P.LAST_STOP


def riferimento(b, d, t0, dist, si, so, lettura="media", stop=True, mult=1.0):
    """Calcolo a mano, minuto per minuto, di UN giorno. b = {minuto: (open, high, low, close)}. Ritorna (ok, e, x, fermato) o (False, ...)."""
    if d == 0 or t0 not in b:
        return (False, np.nan, np.nan, False)
    e = b[t0][0] * (1 + d * si * mult)
    stop_px = e - d * dist
    if stop:
        for k in range(t0, LS + 1):
            if k not in b:
                continue
            o, h, l, c = b[k]
            if k == t0 and lettura == "ottimista":
                continue
            if d > 0:
                hit = (l <= stop_px) if (k > t0 or lettura == "prudente") else (c <= stop_px)
            else:
                hit = (h >= stop_px) if (k > t0 or lettura == "prudente") else (c >= stop_px)
            if hit:
                px = stop_px if k == t0 else (min(stop_px, o) if d > 0 else max(stop_px, o))
                sb = max(P.MINIMO, (h - l) / c / 2) * mult
                return (True, e, px * (1 - d * sb), True)
    for j in range(ULT, N):
        if j in b:
            p = b[j][0]; break
    else:
        p = b[max(b)][3]
    return (True, e, p * (1 - d * so * mult), False)


def sintetico(n=300, seed=1):
    rng = np.random.default_rng(seed)
    px = 100 + np.cumsum(rng.normal(0, 0.03, (n, N)), axis=1)
    O = px + rng.normal(0, 0.01, px.shape); C = px
    H = np.maximum(O, C) + abs(rng.normal(0, 0.02, px.shape)); L = np.minimum(O, C) - abs(rng.normal(0, 0.02, px.shape))
    drop = rng.random(px.shape) < 0.05; drop[:, 0] = False
    for a in (O, H, L, C):
        a[drop] = np.nan
    return O, H, L, C


def test_simula_contro_calcolo_a_mano():
    O, H, L, C = sintetico(); n = len(O)
    rng = np.random.default_rng(2); d = np.where(rng.random(n) < 0.5, 1.0, -1.0); d[::17] = 0
    dist = np.full(n, 0.12); si = np.full(n, 0.0004); so = np.full(n, 0.0002)
    for t0 in (5, 15):
        for lettura in ("prudente", "media", "ottimista"):
            for stop in (True, False):
                for mult in (1.0, 2.0):
                    ok, e, x, er, xr, fe = P.simula(O, H, L, C, d, t0, dist, si, so, lettura, stop, mult)
                    for i in range(n):
                        b = {k: (O[i, k], H[i, k], L[i, k], C[i, k]) for k in range(N) if not np.isnan(O[i, k])}
                        r = riferimento(b, d[i], t0, dist[i], si[i], so[i], lettura, stop, mult)
                        assert bool(ok[i]) == r[0], (i, t0, lettura, stop)
                        if r[0]:
                            assert abs(e[i] - r[1]) < 1e-9 and abs(x[i] - r[2]) < 1e-9 and bool(fe[i]) == r[3], (i, t0, lettura, stop, mult, x[i], r[2])


def _giocattolo(t0=5):
    O = np.full((1, N), 100.0); H = np.full((1, N), 100.05); L = np.full((1, N), 99.95); C = np.full((1, N), 100.0)
    return O, H, L, C


def _sim(O, H, L, C, d, lettura, dist=0.1, si=0.0, so=0.0, stop=True):
    return P.simula(O, H, L, C, np.array([float(d)]), 5, np.array([dist]), np.array([si]), np.array([so]), lettura, stop)


def test_giocattolo_tre_letture_nel_minuto_d_entrata():
    # lungo entrato a 100, stop a 99,90; il minuto d'entrata ha minimo 99,85 (tocca) e chiusura 100 (sopra lo stop)
    O, H, L, C = _giocattolo(); L[0, 5] = 99.85
    pr = _sim(O, H, L, C, 1, "prudente"); me = _sim(O, H, L, C, 1, "media"); ot = _sim(O, H, L, C, 1, "ottimista")
    assert pr[5][0] and abs(pr[2][0] - (99.90 * (1 - max(P.MINIMO, (100.05 - 99.85) / 100 / 2)))) < 1e-9
    assert not me[5][0] and not ot[5][0]                                     # media: la chiusura è sopra lo stop; ottimista: non conta
    C[0, 5] = 99.80                                                          # ora chiude sotto lo stop: la media conta, l'ottimista no
    me = _sim(O, H, L, C, 1, "media"); ot = _sim(O, H, L, C, 1, "ottimista")
    assert me[5][0] and not ot[5][0]


def test_giocattolo_salto_dopo_l_entrata_corto_e_senza_stop():
    O, H, L, C = _giocattolo(); O[0, 9] = 99.50; L[0, 9] = 99.40             # lungo: il minuto 9:39 apre a 99,50 (sotto lo stop): uscita all'apertura
    r = _sim(O, H, L, C, 1, "media"); assert r[5][0] and abs(r[2][0] - 99.50 * (1 - P.MINIMO * 0 - max(P.MINIMO, (100.05 - 99.40) / 100 / 2))) < 1e-9
    O, H, L, C = _giocattolo(); H[0, 8] = 100.20                              # corto: il massimo 100,20 supera lo stop 100,10 al minuto 9:38
    r = _sim(O, H, L, C, -1, "media"); assert r[5][0] and abs(r[2][0] - 100.10 * (1 + max(P.MINIMO, (100.20 - 99.95) / 100 / 2))) < 1e-9
    r = _sim(O, H, L, C, -1, "media", stop=False); assert not r[5][0] and abs(r[2][0] - 100.0) < 1e-12   # V4: nessuno stop, uscita alle 15:55
    O, H, L, C = _giocattolo(); L[0, 385] = 90.0                              # il minuto 15:55 non si controlla (si esce comunque all'apertura)
    r = _sim(O, H, L, C, 1, "prudente"); assert not r[5][0]


def test_scelta_leva_e_tipo_E():
    idx = pd.bdate_range("2020-01-01", periods=400); rng = np.random.default_rng(3)
    x = pd.Series(rng.normal(0.0003, 0.002, 400), index=idx); cc = pd.Series(0.0002, index=idx)
    assert abs(esame(x + cc, None, contanti=cc)["misure"]["sharpe"] - sharpe(x)) < 1e-9          # contanti tolti una volta
    assert P.scelta_leva(x, cc) in (1, 2, 4)
    y = pd.Series(np.where(np.arange(400) % 50 == 0, -0.15, 0.0005), index=idx)                  # discesa grande: la leva scende
    assert P.scelta_leva(y, cc) < 4
    assert abs(P.mis_conto(2 * x + cc)[0] - (np.cumprod(1 + 2 * x.to_numpy() + cc.to_numpy())[-1] ** (252 / 400) - 1)) < 1e-12


def test_nessun_dato_dal_2025():
    cal = S.calendario(); assert cal.max() <= pd.Timestamp("2024-12-31") and cal.min() >= pd.Timestamp("2016-01-01")
    for f in P.RIS.glob("serie_*.csv"):
        s = pd.read_csv(f, index_col="giorno", parse_dates=True); assert s.index.max() <= pd.Timestamp("2024-12-31"), f


def test_scarto_misurato_prima_dei_rendimenti():
    v = P.QUI / "varianti.csv"
    if not v.exists(): return
    d = pd.read_csv(v); assert (P.RIS / "costi_minuto.csv").exists()
    i = list(d["variante"]).index("costi_minuto"); assert d["variante"].iloc[:i].isin(["dati_controllo"]).all()
    o = pd.read_csv(P.RIS / "costi_minuto.csv"); assert (o["scarto_usato"] >= P.MINIMO - 1e-12).all()


def test_contraria_e_direzione_forzata():
    ctx = P.contesto_completo(); cal, A, G, valido, S_, _, _ = ctx; cfg = P.CONFIG["V1"]
    a = P.opera(cfg, A, G, cal, valido, S_); c = P.opera(cfg, A, G, cal, valido, S_, dirmode="contraria")
    assert (c["d"] == -a["d"]).all() and (a["d_segnale"] == c["d_segnale"]).all()
    f = P.opera(cfg, A, G, cal, valido, S_, d_forzata=a["d"]); assert np.allclose(f["x"], a["x"])
    assert (a["d"][~valido] == 0).all()                                      # mezze giornate saltate


def test_tre_giorni_veri_a_mano_con_tre_letture():
    """Quadratura: 3 giorni veri di QQQ (V1) ricalcolati con `riferimento` dai file grezzi delle barre al minuto, ATR e scarto presi a parte."""
    ctx = P.contesto_completo(); cal, A, G, valido, S_, _, _ = ctx; cfg = P.CONFIG["V1"]
    gd = pd.read_csv(S.DATI / "giornalieri.csv.gz", parse_dates=["ora"]); q = gd[gd["simbolo"] == "QQQ"].sort_values("ora").reset_index(drop=True)
    out = []; rng = np.random.default_rng(126)
    cand = [i for i in range(len(cal)) if valido[i] and i >= 16 and not np.isnan(A["QQQ"]["Open"][i, 5])]
    giorni = [cand[j] for j in rng.choice(len(cand), 3, replace=False)]
    risultati = {l: P.opera(cfg, A, G, cal, valido, S_, lettura=l) for l in ("prudente", "media", "ottimista")}
    diversi = [i for i in cand if abs(risultati["prudente"]["x"][i] - risultati["ottimista"]["x"][i]) > 1e-9 or abs(risultati["media"]["x"][i] - risultati["ottimista"]["x"][i]) > 1e-9]
    giorni += [diversi[j] for j in rng.choice(len(diversi), 2, replace=False)]       # due giorni in cui le tre letture danno risultati diversi
    for i in giorni:
        g = cal[i]
        d = pd.read_csv(S.DATI / f"m_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False); d = d[d["simbolo"] == "QQQ"]
        t = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(S.NY)
        slot = (t.dt.hour * 60 + t.dt.minute - 570).to_numpy()
        b = {int(s): (o, h, l, c) for s, o, h, l, c, v in zip(slot, d["Open"], d["High"], d["Low"], d["Close"], d["Volume"]) if 0 <= s < N and v > 0}
        o0 = b[0][0]; cs = [b[k][3] for k in range(5) if k in b][-1]; dirz = float(np.sign(cs - o0))
        k = q.index[q["ora"] == g][0]; tr = []                                # ATR a mano: i 14 giorni prima
        for j in range(k - 14, k):
            pc = q.loc[j - 1, "Close"]; tr.append(max(q.loc[j, "High"] - q.loc[j, "Low"], abs(q.loc[j, "High"] - pc), abs(q.loc[j, "Low"] - pc)))
        atr = float(np.mean(tr))
        o = pd.read_csv(P.RIS / "costi_minuto.csv"); oo = o[(o["fondo"] == "QQQ") & (o["anno"] == g.year)]
        si = float(oo[oo["lato"] == "entrata_9:35"]["scarto_usato"].iloc[0]); so = float(oo[oo["lato"] == "uscita_15:55"]["scarto_usato"].iloc[0])
        for l in ("prudente", "media", "ottimista"):
            r = riferimento(b, dirz, 5, 0.10 * atr, si, so, l)
            R = risultati[l]
            assert bool(R["ok"][i]) == r[0], (g, l)
            if r[0]:
                e, x, fe = r[1], r[2], r[3]; sh = np.floor(P.CONTO / e)
                pnl = sh * dirz * (x - e) - P.SEC * (x if dirz > 0 else e) * sh
                assert abs(R["x"][i] - pnl / P.CONTO) < 1e-9 and bool(R["ferm"][i]) == fe, (g, l, R["x"][i], pnl / P.CONTO)
                out.append({"giorno": str(g.date()), "lettura": l, "direzione": int(dirz), "atr": round(atr, 4), "entrata": round(e, 4), "uscita": round(x, 4), "stop": bool(fe),
                            "quote": int(sh), "profitto_$": round(float(pnl), 2), "motore_$": round(float(R["x"][i] * P.CONTO), 2)})
            else:
                out.append({"giorno": str(g.date()), "lettura": l, "nessuna_operazione": True, "direzione": int(dirz)})
    json.dump(out, open(P.RIS / "quadratura_tre_giorni.json", "w"), indent=1)
    assert len(out) == 15


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_"):
            v(); n += 1; print("OK", k)
    print(n, "controlli passati")

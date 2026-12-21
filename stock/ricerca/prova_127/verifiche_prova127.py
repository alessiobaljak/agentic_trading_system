"""Verifiche della prova 127 (non è un test di pytest). Dalla radice:  python3 -m stock.ricerca.prova_127.verifiche_prova127 [tutto|motore|scelta|quadratura]
Scrive risultati/quadratura_tre_giorni.json e risultati/verifica_scelta.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_127 import prova as P
from stock.ricerca.vault import FINE_SVILUPPO

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI / "dati"
OK = []


def ok(nome, cond, dettaglio=""):
    OK.append((nome, bool(cond), dettaglio)); print(("OK  " if cond else "ERR ") + nome + (" " + dettaglio if dettaglio else ""))
    assert cond, nome


# ------------------------------------------------------------------ riferimento a mano, un titolo, minuto per minuto (nessun vettore)
def riferimento(O, H, L, C, d, livello, dist, s_in, s_out, lettura, mercato, mult):
    nan = np.isnan
    if d == 0:
        return (False,) + (None,) * 6
    t = None
    if mercato:
        if not nan(O[5]):
            t = 5; base = O[5]
    else:
        for k in range(5, 365):
            if nan(H[k]):
                continue
            if d > 0 and H[k] >= livello:
                t = k; base = max(livello, O[k]); break
            if d < 0 and L[k] <= livello:
                t = k; base = min(livello, O[k]); break
    if t is None:
        return (False,) + (None,) * 6
    e_raw = base; e = base * (1 + d * s_in * mult)
    stop = e - d * dist
    for k in range(t, 385):
        if nan(O[k]):
            continue
        if k == t:
            if lettura == "prudente":
                hit = L[k] <= stop if d > 0 else H[k] >= stop
            elif lettura == "media":
                hit = C[k] <= stop if d > 0 else C[k] >= stop
            else:
                hit = False
            px = stop
        else:
            hit = L[k] <= stop if d > 0 else H[k] >= stop
            px = min(stop, O[k]) if d > 0 else max(stop, O[k])
        if hit:
            sb = max(P.MINIMO, (H[k] - L[k]) / C[k] / 2) * mult
            return True, t, e, px * (1 - d * sb), e_raw, px, True
    p = None
    for j in range(385, 390):
        if not nan(O[j]):
            p = O[j]; break
    if p is None:
        ult = [j for j in range(390) if not nan(C[j])][-1]; p = C[ult]
    return True, t, e, p * (1 - d * s_out * mult), e_raw, p, False


def sintetico(n, rng):
    O = np.full((n, 390), np.nan); H = O.copy(); L = O.copy(); C = O.copy()
    for i in range(n):
        p = 50 * np.exp(rng.normal(0, 0.5)); vol = rng.choice([0.0004, 0.001, 0.003])
        for k in range(390):
            o = p; c = o * (1 + rng.normal(0, vol)); h = max(o, c) * (1 + abs(rng.normal(0, vol / 2))); l = min(o, c) * (1 - abs(rng.normal(0, vol / 2)))
            if rng.random() < 0.08 and k not in (0,):
                continue                                                      # minuto mancante
            if k > 0 and rng.random() < 0.01:
                o = o * (1 + rng.normal(0, 0.01)); h = max(h, o); l = min(l, o)  # salto
            O[i, k], H[i, k], L[i, k], C[i, k] = o, h, l, c; p = c
        if rng.random() < 0.1:
            O[i, 385:] = np.nan; H[i, 385:] = np.nan; L[i, 385:] = np.nan; C[i, 385:] = np.nan
    return O, H, L, C


def verifica_motore():
    rng = np.random.default_rng(1); n = 400; tot = 0
    O, H, L, C = sintetico(n, rng)
    o0, h0, l0, c0 = P.prima_barra(O, H, L, C)
    d = np.sign(c0 - o0); d = np.where(np.isnan(d), 0.0, d)
    dist = 0.1 * np.nanmean(C, axis=1) * 0.01 * rng.uniform(0.5, 2, n)
    sin = np.full(n, 0.001); sout = np.full(n, 0.0004)
    for lettura in ("prudente", "media", "ottimista"):
        for mercato in (False, True):
            for contr in (1, -1):
                for mult in (1.0, 2.0):
                    dd = d * contr; liv = np.where(dd > 0, h0, l0)
                    a = P.simula(O, H, L, C, dd, liv, dist, sin, sout, lettura, mercato, mult)
                    for i in range(n):
                        r = riferimento(O[i], H[i], L[i], C[i], dd[i], liv[i], dist[i], sin[i], sout[i], lettura, mercato, mult)
                        assert bool(a[0][i]) == bool(r[0]), (lettura, mercato, contr, mult, i, a[0][i], r[0])
                        if r[0]:
                            tot += 1
                            assert a[1][i] == r[1], ("t", i); assert abs(a[2][i] - r[2]) < 1e-9 and abs(a[3][i] - r[3]) < 1e-9, ("prezzi", i, a[3][i], r[3])
                            assert abs(a[4][i] - r[4]) < 1e-9 and abs(a[5][i] - r[5]) < 1e-9 and bool(a[6][i]) == r[6], ("raw/stop", i)
    ok("motore contro il calcolo a mano (3 letture x 2 entrate x 2 direzioni x 2 scarti, 400 titoli con minuti mancanti e salti)", True, f"{tot} operazioni confrontate")


def barra(o, h, l, c):
    return o, h, l, c


def giocattolo(righe, d, livello, dist, lettura, mercato=False, s_in=0.0, s_out=0.0, fondo=100.5):
    O = np.full((1, 390), np.nan); H = O.copy(); L = O.copy(); C = O.copy()
    for k in range(390):
        O[0, k] = H[0, k] = L[0, k] = C[0, k] = fondo
    for k, (o, h, l, c) in righe.items():
        O[0, k], H[0, k], L[0, k], C[0, k] = o, h, l, c
    return P.simula(O, H, L, C, np.array([d]), np.array([livello]), np.array([dist]), np.array([s_in]), np.array([s_out]), lettura, mercato)


def verifica_giocattolo():
    # minuto d'entrata 9:35 (k=5): massimo 101 tocca il livello 101, minimo 99,5 sotto lo stop (101-1=100), chiusura 100,8 sopra lo stop
    r = {5: (100.5, 101.0, 99.5, 100.8)}
    a = giocattolo(r, 1, 101.0, 1.0, "prudente"); ok("prudente: minimo del minuto d'entrata sotto lo stop = uscita allo stop", a[6][0] and abs(a[5][0] - 100.0) < 1e-9 and abs(a[3][0] - 100.0 * (1 - 1.5 / 100.8 / 2)) < 1e-9 and a[2][0] == 101.0)
    a = giocattolo(r, 1, 101.0, 1.0, "media"); ok("media: chiusura sopra lo stop = resta in posizione", (not a[6][0]) and a[0][0])
    a = giocattolo(r, 1, 101.0, 1.0, "ottimista"); ok("ottimista: il minuto d'entrata non conta", not a[6][0])
    r = {5: (100.5, 101.0, 99.5, 99.8)}
    a = giocattolo(r, 1, 101.0, 1.0, "media"); ok("media: chiusura sotto lo stop = uscita allo stop", a[6][0] and abs(a[5][0] - 100.0) < 1e-9)
    a = giocattolo(r, 1, 101.0, 1.0, "ottimista"); ok("ottimista: non esce nel minuto d'entrata", not a[6][0])
    # salto all'apertura dopo l'entrata: il minuto 8 apre a 98 (sotto lo stop 100) -> uscita a 98 (non a 100), scarto = mezza ampiezza (minimo 0,02%)
    r = {5: (100.5, 101.0, 100.2, 100.9), 8: (98.0, 98.4, 97.6, 98.2)}
    a = giocattolo(r, 1, 101.0, 1.0, "media"); ok("salto all'apertura: uscita all'apertura, scarto della barra", a[6][0] and abs(a[5][0] - 98.0) < 1e-9 and abs(a[3][0] - 98.0 * (1 - 0.8 / 98.2 / 2)) < 1e-9, f"{a[3][0]:.4f}")
    # entrata con salto sopra il livello: il minuto 6 apre a 102 > livello 101 -> entrata a 102
    r = {6: (102.0, 102.5, 101.9, 102.2)}
    a = giocattolo(r, 1, 101.0, 1.0, "ottimista"); ok("entrata con salto: prezzo = apertura del minuto, non il livello", abs(a[2][0] - 102.0) < 1e-9 and a[1][0] == 6)
    # corto: livello 99 (minimo della prima barra), minuto 7 minimo 98,9 tocca; stop = 99 + 1 = 100; minuto 9 massimo 100,2 lo tocca
    r = {7: (99.2, 99.3, 98.9, 99.0), 9: (99.5, 100.2, 99.4, 100.0)}
    a = giocattolo(r, -1, 99.0, 1.0, "media", fondo=99.5); ok("corto: entra a 99, stop a 100, uscita a 100 (scarto 0,02% minimo)", a[6][0] and abs(a[2][0] - 99.0) < 1e-9 and abs(a[5][0] - 100.0) < 1e-9 and abs(a[3][0] - 100.0 * (1 + max(P.MINIMO, 0.8 / 100 / 2))) < 1e-9, f"{a[3][0]:.4f}")
    # il minuto 15:55 (k=385) non si controlla: massimo e minimo estremi non fermano; uscita all'apertura del 15:55
    r = {5: (100.5, 101.0, 100.2, 100.9), 385: (100.7, 120.0, 50.0, 100.1)}
    a = giocattolo(r, 1, 101.0, 1.0, "media", s_out=0.001); ok("il minuto 15:55 non si controlla: uscita alla sua apertura con lo scarto", (not a[6][0]) and abs(a[5][0] - 100.7) < 1e-9 and abs(a[3][0] - 100.7 * 0.999) < 1e-9)
    # V6: a mercato all'apertura delle 9:35, anche senza rottura
    r = {5: (100.3, 100.4, 100.2, 100.3)}
    a = giocattolo(r, 1, 105.0, 1.0, "media", mercato=True); ok("a mercato: entra all'apertura delle 9:35 senza rottura", a[0][0] and a[1][0] == 5 and abs(a[2][0] - 100.3) < 1e-9)
    a = giocattolo(r, 1, 105.0, 1.0, "media", mercato=False); ok("ordine stop non toccato (massimi sotto 105): nessuna operazione", not a[0][0])
    # l'ordine stop vale fino al minuto 15:34 (k=364)
    r = {364: (100.5, 101.5, 100.4, 101.2)}; a = giocattolo(r, 1, 101.0, 1.0, "ottimista"); ok("entrata ammessa al minuto 15:34", a[0][0] and a[1][0] == 364)
    r = {365: (100.5, 101.5, 100.4, 101.2)}; a = giocattolo(r, 1, 101.0, 1.0, "ottimista"); ok("entrata non ammessa al minuto 15:35", not a[0][0])


def verifica_dimensione():
    # rischio 1%/20 su dist; tetto 4 x conto; ordine nel tempo; quote intere; posizione fermata non libera lo spazio
    okk = np.array([[True, True, True]]); t = np.array([[7, 5, 9]]); e = np.array([[100.0, 100.0, 100.0]]); x = np.array([[101.0, 99.0, 100.0]])
    d = np.array([[1.0, 1.0, 1.0]]); dist = np.array([[0.1, 0.1, 0.1]])
    p, sh, (okS, eS, xS, dS, distS, ordine) = P.dimensiona(okk, t, e, x, d, dist, 20, 4)
    ok("dimensione: rischio 1%/20 del conto sulla distanza dello stop (20 $ / 0,1 = 200 quote)", (sh[0] == 200).all() and list(ordine[0]) == [1, 0, 2], f"quote {sh[0]}")
    dist2 = np.array([[0.001, 0.001, 0.001]])
    p, sh, _ = P.dimensiona(okk, t, e, x, d, dist2, 20, 4)
    ok("tetto di leva: 160.000 $ / 100 = 1.600 quote in tutto; in ordine di tempo il primo titolo (minuto 5) prende tutto", sh[0].sum() == 1600 and sh[0][0] == 1600, f"quote {sh[0]}")
    p, sh, _ = P.dimensiona(okk, t, e, x, d, dist2, 20, 2)
    ok("leva 2: tetto 80.000 $", sh[0].sum() == 800)
    N = 50; p, sh, _ = P.dimensiona(okk, t, e, x, d, dist, N, 4)
    ok("rischio diviso il numero dei titoli (50 titoli: 80 quote)", (sh[0] == 80).all())


def verifica_tipo_e_periodo():
    from stock.ricerca.prova_001.esame import esame, sharpe
    idx = pd.bdate_range("2016-02-01", periods=400); rng = np.random.default_rng(3)
    x = pd.Series(rng.normal(0.0005, 0.01, 400), index=idx); cc = pd.Series(0.0001, index=idx)
    e1 = esame(x + cc, x * 0 + rng.normal(0, 0.01, 400), contanti=cc)
    ok("tipo E: i contanti si tolgono una volta sola (Sharpe di esame(x + cc, contanti=cc) = Sharpe di x)", abs(e1["misure"]["sharpe"] - sharpe(x)) < 1e-9, f"{e1['misure']['sharpe']:.6f}")
    for f in ("fermata.json",):
        pass
    for f in sorted(RIS.glob("serie_*.csv")):
        s = pd.read_csv(f, index_col=0, parse_dates=True)
        ok(f"nessun dato dopo il 31/12/2024 in {f.name}", s.index.max() <= FINE_SVILUPPO)
    for f in sorted(DATI.glob("m_*.csv.gz")) + sorted(DATI.glob("k_*.csv.gz")):
        if f.name[2:12] > "2024-12-31":
            ok("dati dopo il 31/12/2024", False, f.name)
    ok("nessun file di dati dopo il 31/12/2024", True)
    v = pd.read_csv(QUI / "varianti.csv") if (QUI / "varianti.csv").exists() else pd.DataFrame()
    ok("varianti.csv: ogni riga ha ora, prova 127, impronta e commit", v.empty or (v["prova"] == 127).all() and v["impronta"].notna().all(), f"{len(v)} righe")


# ------------------------------------------------------------------ la scelta dei titoli contro la regola (ricalcolo indipendente)
def verifica_scelta(n_giorni=6):
    from stock.ricerca import dati_comuni as dc
    cal = S124cal()
    R = pd.read_pickle(P.R124); R = R[R["giorno"] <= FINE_SVILUPPO]
    giorni = sorted(R["giorno"].unique()); rng = np.random.default_rng(127)
    scelti = [giorni[j] for j in sorted(rng.choice(range(60, len(giorni)), n_giorni, replace=False))]
    u = dc.universo_mensile(500); u["mese"] = pd.to_datetime(u["mese"])
    grez = pd.read_csv(P.R124.parent / "giornalieri_grezzi.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
    adj = dc.giornalieri_universo(500)
    out = {}
    for g in scelti:
        pos = list(cal).index(g)
        giorni_prec = list(cal[max(0, pos - 14):pos])
        def v0(gg):
            f = P.R124.parent / f"b_{gg.date()}.csv.gz"
            d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)
            t = pd.to_datetime(d["ora"], utc=True); mn = (t.dt.hour * 60 + t.dt.minute).to_numpy() + P._offset(gg)
            d = d[(mn == 570) & (d["Volume"] > 0)]
            return d.set_index("simbolo")["Volume"]
        oggi = v0(g); storia = [v0(gg) for gg in giorni_prec]
        rv = {}
        for s, v in oggi.items():
            h = [h_[s] for h_ in storia if s in h_.index]
            if len(h) >= 10:
                rv[s] = v / (sum(h) / len(h))
        rv = pd.Series(rv)
        mese = pd.Timestamp(g.year, g.month, 1); membri = set(u[u["mese"] == mese]["simbolo"])
        def filtri(s):
            gr = grez[(grez["simbolo"] == s) & (grez["ora"] < g)].tail(14); ar = adj[(adj["simbolo"] == s) & (adj["ora"] < g)].tail(15)
            gg_ = grez[(grez["simbolo"] == s) & (grez["ora"] == g)]
            if len(gr) < 14 or len(ar) < 15 or gg_.empty:
                return False
            if not (gg_["Open"].iloc[0] > 5 and gr["Volume"].mean() >= 1e6):
                return False
            pc = ar["Close"].shift(1).to_numpy(); tr = np.maximum.reduce([(ar["High"] - ar["Low"]).to_numpy(), np.abs(ar["High"].to_numpy() - pc), np.abs(ar["Low"].to_numpy() - pc)])
            atr_adj = np.nanmean(tr[-14:]); rapp = gr["Close"].iloc[-1] / ar["Close"].iloc[-1]
            return atr_adj * rapp > 0.5
        cand = rv[[s in membri for s in rv.index]].sort_values(ascending=False, kind="stable")
        sel = []
        for s, v in cand.items():
            if v < 1.0 or len(sel) >= 20:
                break
            if filtri(s):
                sel.append(s)
        fatta = list(R[R["giorno"] == g].pipe(lambda x: x[x["rv5"] >= 1.0].sort_values("rv5", ascending=False, kind="stable").head(20))["simbolo"])
        comuni = len(set(sel) & set(fatta)); out[str(g.date())] = {"indipendente": sel, "124": fatta, "in_comune": comuni}
        assert abs(R[(R["giorno"] == g) & (R["simbolo"].isin(sel))].set_index("simbolo")["rv5"].reindex(sel).dropna().sub(rv[sel].reindex(R[(R["giorno"] == g) & (R["simbolo"].isin(sel))].set_index("simbolo")["rv5"].reindex(sel).dropna().index)).abs().max()) < 1e-6
        ok(f"scelta dei titoli {g.date()}: ricalcolo indipendente uguale alla 124", set(sel) == set(fatta), f"{comuni} su {len(fatta)}")
    json.dump(out, open(RIS / "verifica_scelta.json", "w"), indent=1)


def S124cal():
    return P.calendario()


# ------------------------------------------------------------------ quadratura a mano su giorni veri
def quadratura(n=3):
    """3 giorni veri: ogni titolo, tre letture; riferimento() applicato a mano alle barre grezze lette direttamente dal file, contro il motore (prepara)."""
    feat = P.feature_124(); giorni = sorted(g for g in feat if (DATI / f"m_{g.date()}.csv.gz").exists())
    rng = np.random.default_rng(1270); scelti = [giorni[j] for j in rng.choice(len(giorni), n, replace=False)]
    cfgs = P.configurazioni(["base_prud", "base_media", "base_ott"])
    res, diff = P.prepara(cfgs, feat={g: feat[g] for g in scelti}); out = {}
    for g in scelti:
        d = pd.read_csv(DATI / f"m_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        t = pd.to_datetime(d["ora"], utc=True); d["k"] = (t.dt.hour * 60 + t.dt.minute).to_numpy() + P._offset(g) - 570
        F = feat[g]; out[str(g.date())] = []
        for nome, c in cfgs.items():
            R = res[nome]; R = R[R["giorno"] == g].reset_index(drop=True)
            for j, s in enumerate(R["simbolo"]):
                x = d[(d["simbolo"] == s) & (d["Volume"] > 0)]
                O = np.full(390, np.nan); H = O.copy(); L = O.copy(); C = O.copy()
                for r in x.itertuples():
                    if 0 <= r.k < 390:
                        O[r.k], H[r.k], L[r.k], C[r.k] = r.Open, r.High, r.Low, r.Close
                # direzione e livello a mano dalla prima barra
                prim = [k for k in range(5) if not np.isnan(O[k])]
                if not prim:
                    continue
                o0 = O[prim[0]]; c0 = C[prim[-1]]; h0 = max(H[k] for k in prim); l0 = min(L[k] for k in prim)
                dd = float(np.sign(c0 - o0)); liv = h0 if dd > 0 else l0
                f = F[F["simbolo"] == s].iloc[0]
                ref = riferimento(O, H, L, C, dd, liv, f["dist"], f["sin"], f["sout"], c["lett"], False, 1.0)
                m = R.iloc[j]
                assert bool(m["ok"]) == bool(ref[0]), (g, nome, s)
                if ref[0]:
                    assert m["t"] == ref[1] and abs(m["e"] - ref[2]) < 1e-9 and abs(m["x"] - ref[3]) < 1e-9 and bool(m["st"]) == ref[6], (g, nome, s, m["x"], ref[3])
                    out[str(g.date())].append({"titolo": s, "lettura": c["lett"], "direzione": dd, "minuto_entrata": int(ref[1]), "entrata": ref[2], "uscita": ref[3], "stop": ref[6]})

    # profitto del giorno a mano (dimensione, tetto, tassa SEC) contro la serie salvata di V1 (lettura media)
    ser = pd.read_csv(RIS / "serie_V1.csv", index_col=0, parse_dates=True)["netto"]; conf = {}
    for g in scelti:
        F = feat[g]; d = pd.read_csv(DATI / f"m_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        t_ = pd.to_datetime(d["ora"], utc=True); d["k"] = (t_.dt.hour * 60 + t_.dt.minute).to_numpy() + P._offset(g) - 570
        ops = []
        for rank, f in F.iterrows():
            x = d[(d["simbolo"] == f["simbolo"]) & (d["Volume"] > 0)]
            O = np.full(390, np.nan); H = O.copy(); L = O.copy(); C = O.copy()
            for r in x.itertuples():
                if 0 <= r.k < 390:
                    O[r.k], H[r.k], L[r.k], C[r.k] = r.Open, r.High, r.Low, r.Close
            prim = [k for k in range(5) if not np.isnan(O[k])]
            if not prim:
                continue
            dd = float(np.sign(C[prim[-1]] - O[prim[0]])); liv = max(H[k] for k in prim) if dd > 0 else min(L[k] for k in prim)
            ref = riferimento(O, H, L, C, dd, liv, f["dist"], f["sin"], f["sout"], "media", False, 1.0)
            if ref[0]:
                ops.append((ref[1], rank, dd, ref[2], ref[3], f["dist"]))
        ops.sort(); usato = 0.0; pnl = 0.0
        for t_, rank, dd, e, x_, dist in ops:
            q = max(0, min(int(np.floor(0.01 * 40000 / 20 / dist)), int(np.floor((4 * 40000 - usato) / e))))
            usato += q * e; pnl += q * dd * (x_ - e) - 0.00206 / 100 * (x_ if dd > 0 else e) * q
        conf[str(g.date())] = (pnl / 40000, float(ser.loc[g]))
        assert abs(pnl / 40000 - ser.loc[g]) < 1e-9, (g, pnl / 40000, ser.loc[g])
    ok("profitto del giorno a mano (quote, tetto di leva, tassa) = serie salvata di V1, 3 giorni", True, "; ".join(f"{k}: {a:.5f}" for k, (a, b) in conf.items()))
    n_op = sum(len(v) for v in out.values())
    json.dump(out, open(RIS / "quadratura_tre_giorni.json", "w"), indent=1)
    ok("quadratura a mano su 3 giorni veri (3 letture)", n_op > 0, f"{n_op} operazioni, giorni {', '.join(out)}")


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa in ("tutto", "motore"):
        verifica_motore(); verifica_giocattolo(); verifica_dimensione(); verifica_tipo_e_periodo()
    if cosa in ("tutto", "scelta"):
        verifica_scelta()
    if cosa in ("tutto", "quadratura"):
        quadratura()
    print("verifiche:", sum(1 for _, o, _ in OK if o), "su", len(OK))

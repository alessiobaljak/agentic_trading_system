"""Riconto delle prove di notte o di pochi giorni: dati e segnali dal codice d'origine, cambiano solo i costi. Nessuna richiesta di rete.

    python3 -m stock.ricerca.prova_376.notte 1|17|57|84|135|222|239|317|361|279
"""
from stock.ricerca.prova_376 import comune as K
import sys

import numpy as np
import pandas as pd
import requests


def _no(*a, **k):
    raise RuntimeError("prova 376: dato mancante in casa, nessuna richiesta di rete ammessa qui")


requests.get = _no
requests.Session.request = _no
LIV = K.LIVELLI + ("origine",)
SPY = ("SPY",)


def asta(prezzo, livello):
    """Costo per lato in asta, in frazione del prezzo: 0,0043 $ per azione; nei livelli 0,01% e 0,02% più quello scarto."""
    p = np.asarray(prezzo, float)
    return 0.0 * p if livello == "zero" else K.ASTA / p + {"0,01%": 0.0001, "0,02%": 0.0002}.get(livello, 0.0)


def migliore(S, ammesse=None):
    """La versione con lo Sharpe oltre i contanti più alto nel 2016-2020, spese vere."""
    t = {}
    for k, s in S["vere"].items():
        if ammesse and k not in ammesse: continue
        x = s["conto"]; x = x[x.index.year <= 2020]; t[k] = K.E.sharpe(x - K.contanti(x.index))
    print("2016-2020, Sharpe:", {k: round(v, 2) for k, v in t.items()})
    return max(t, key=t.get)


def chiudi(prova, S, fissata, fondi, n, spy=None, note="fissata = migliore del 2016-2020"):
    R = K.giudica_tutte(prova, S, K.spy_totale() if spy is None else spy, fissata=fissata, fondi=fondi, n=n, note=note)
    K.stampa(R, fissata); return R


def p1():
    from stock.ricerca.prova_001 import prova as P
    G = {}
    for s in ("SPY", "QQQ"):
        d = P.carica(s); raw = pd.read_csv(K.DATI / f"{s}.csv", index_col=0, parse_dates=True); d["ch0"] = raw["Close"].shift(1).reindex(d.index); G[s] = d.loc["2016-01-04":"2024-12-31"]

    def una(s, liv):
        d = G[s]; c = P.COSTO + 0 * d.notte if liv == "origine" else asta(d.ch0, liv) + (1 + d.notte) * (asta(d.apertura, liv) + K.tassa(d.apertura, liv))
        return d.notte - c, c
    S = {}
    for liv in LIV:
        a, b = una("SPY", liv), una("QQQ", liv); n = len(a[0])
        S[liv] = {"1 SPY": dict(conto=a[0], op=n, spese=float(a[1].sum())), "2 QQQ": dict(conto=b[0], op=n, spese=float(b[1].sum())),
                  "3 meta e meta": dict(conto=(a[0] + b[0]) / 2, op=2 * n, spese=float((a[1] + b[1]).sum() / 2))}
    chiudi(1, S, migliore(S), {"1 SPY": "SPY", "2 QQQ": "QQQ", "3 meta e meta": "SPY QQQ"}, 3)


def p17():
    from stock.ricerca.prova_017 import prova as P
    ev = pd.read_csv(P.QUI / "riunioni_fed_2016_2024.csv", parse_dates=["giorno_annuncio"]); ev = pd.DatetimeIndex(ev[ev["tipo"] == "programmata"]["giorno_annuncio"])
    d = P.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); gb = d.index.tz_localize(None).normalize(); ind = gb[1:]; cc = K.contanti(ind)
    S = {liv: {} for liv in LIV}; fondi = {}
    for v, f in ((1, "SPY"), (2, "SPY"), (3, "QQQ")):
        w, problemi = P.finestre(f, ev, gb, 2 if v == 2 else 1); w = w[w.index.isin(ind)]; print("finestra", v, f, "riunioni", len(w), "problemi", len(problemi))
        for peso in (2, 1):
            k = f"v{v} peso {peso}"; fondi[k] = f
            for liv in LIV:
                if liv == "origine": net = P.netto(w, peso, peso == 2); sp = P.LATO * 2 * peso + 0 * net
                else:
                    l = K.lato(f, liv); rap = 1 + w.lordo; sp = peso * (l + rap * (l + K.tassa(w.prezzo_uscita, liv))); net = peso * w.lordo - sp - (peso - 1) * K.DEBITO * w.giorni_calendario
                x = cc.copy(); x.loc[net.index] = net; S[liv][k] = dict(conto=x, op=len(w), spese=float(sp.sum()))
    chiudi(17, S, migliore(S), fondi, 6)


def p57():
    from stock.ricerca.prova_057 import prova as P
    px = {s: P.prezzi(s) for s in ("SPY", "QQQ")}; btc = P.P54.leggi_btc(); S = {liv: {} for liv in LIV}; fondi = {}
    for v, par in P.VARIANTI.items():
        f = par["strumento"]; d = px[f]; df, ordini = P.serie_variante(v, P.riaperture(d.index, btc), d); k = par["nome"]; fondi[k] = f; cc = K.contanti(df.index)
        o, c = d["Open"].reindex(df.index), d["Close"].reindex(df.index); rap = c / o; p = df["peso"]
        for liv in LIV:
            sp = df["costo"] if liv == "origine" else p.abs() * (asta(o, liv) + rap * asta(c, liv) + np.where(p > 0, rap * K.tassa(c, liv), K.tassa(o, liv)))
            S[liv][k] = dict(conto=df["lordo"] - sp + cc, op=int((p != 0).sum()), spese=float(sp.sum()))
    chiudi(57, S, migliore(S), fondi, 4)


def p84():
    from stock.ricerca.prova_084 import prova as P
    D = P.costruisci(); ds = D["calendario"]; adj = pd.read_csv(K.DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"].reindex(ds).ffill(); spy = adj.pct_change(); S = {liv: {} for liv in LIV}; fondi = {}
    for k, (f, regola) in P.VARIANTI.items():
        pos = P.posizione(D, f, regola); s = P.serie(D, f, pos); fondi[k] = f; F = D["fondi"][f]; cc = K.contanti(s.index); sel = ds[:-1] >= P.INIZIO_ENTRATE
        r, ent, gg = (pd.Series(np.asarray(F[q][:-1], float)[sel], index=s.index) for q in ("r", "chiusura", "giorni_cal")); q = s["pos"]; rap = 1 + r
        for liv in LIV:
            if liv == "origine": net = s["netto"]; sp = s["lordo"] - s["netto"]
            else:
                l = K.lato(f, liv); sp = (l + 2 * l * rap + np.where(q > 0, rap * K.tassa(ent * rap, liv), K.tassa(ent, liv)) + np.where(q < 0, K.PRESTITO * gg, 0.0)).where(q != 0, 0.0); net = (q * r).fillna(0.0) - sp
            S[liv][k] = dict(conto=net.where(q != 0, cc), op=int((q != 0).sum()), spese=float(sp.sum()))
    chiudi(84, S, migliore(S, [k for k in P.VARIANTI if k != "V3"]), fondi, 6, spy=spy)


def p135():
    from stock.ricerca.prova_135 import prova as P
    D = P.Dati(); C = {f: P.leggi(f) for f in ("SPY", "IWM")}; S = {liv: {} for liv in LIV}; ind = D.idx

    def mia(v, on, liv):
        f = D.fondo[v["strumento"]]; u = v["extra"]; raw = C[v["strumento"]]; ch = raw["Close"].reindex(ind).to_numpy(float); ch0 = raw["Close"].shift(1).reindex(ind).to_numpy(float); ap = raw["Open"].reindex(ind).to_numpy(float)
        if v["intraday"]:
            su = 1 + np.nan_to_num(f["g"]); i = np.nan_to_num(f["i"]); lordo = np.where(on, su * i, 0.0) * u
            costo = on * u * su * (asta(ap, liv) + (1 + i) * (asta(ch, liv) + K.tassa(ch, liv))); inter = 0.0 * lordo
        else:
            r = np.nan_to_num(f["r"]); lordo = np.where(on, r, 0.0) * u; entra = on & ~np.r_[False, on[:-1]]; esce = on & ~np.r_[on[1:], False]
            costo = entra * u * asta(ch0, liv) + esce * u * (1 + r) * (asta(ch, liv) + K.tassa(ch, liv)); inter = on * max((1.0 if v["base"] else 0.0) + u - 1.0, 0.0) * K.DEBITO * D.notti
        if v["base"]:
            x = D.spy + lordo - costo - inter; x[0] -= asta(C["SPY"]["Close"].reindex(ind).to_numpy(float)[0], liv)
        else: x = np.where(on, 0.0, D.c) + lordo - costo - inter
        return x, costo
    for k, v in P.VARIANTI.items():
        on = P.eventi(D, v)
        for liv in LIV:
            x, costo = P.simula(D, v, on)[:2] if liv == "origine" else mia(v, on, liv)
            S[liv][k] = dict(conto=pd.Series(x, index=ind), op=int(on.sum()), spese=float(np.sum(costo)))
    chiudi(135, S, migliore(S), {k: "SPY e IWM" if v["strumento"] == "IWM" else "SPY" for k, v in P.VARIANTI.items()}, 6)


def _spese(x0, x):
    """Spese di un conto simulato: quanto toglie ogni giorno rispetto allo stesso conto senza spese."""
    return float((x0 - x).sum())


def p222():
    from stock.ricerca.prova_222 import prova as P, dati as Q
    cal, px, V, _ = Q.carica(); terzi = [g for L in V.values() for _, t, g, _ in L if t]; cont = K.contanti(cal); veri = (P.ASTA, P.SCARTO, P.SEC, P.FINRA)
    vers = {"A": dict(notte=2.0, giorno=1.0), "B": dict(notte=2.0, giorno=0.0), "C": dict(notte=2.0, giorno=0.0, spy_fisso=True)}; giro = {"A": 5, "B": 4, "C": 4}
    spy = ((px["SPY"].ch + px["SPY"]["div"]) / px["SPY"].ch.shift(1) - 1).iloc[1:]; S = {liv: {} for liv in LIV}; ev = cal[1:].isin(terzi)
    for liv in ("zero",) + tuple(l for l in LIV if l != "zero"):
        l = 0.0 if liv in ("zero", "origine") else K.lato("SPY", liv)
        P.ASTA, P.SCARTO, P.SEC, P.FINRA = veri if liv == "origine" else ((0.0, 0.0, 0.0, 0.0) if liv == "zero" else (veri[0], 2 * l, veri[2], veri[3]))
        for k, a in vers.items():
            x, info = P.simula(cal, px, terzi, cont, **a)
            if liv in ("0,01%", "0,02%"): x = x - ev * l * giro[k]                      # lo scarto anche sugli ordini in asta
            S[liv][k] = dict(conto=x, op=info["ordini"], spese=0.0 if liv == "zero" else _spese(S["zero"][k]["conto"], x))
    P.ASTA, P.SCARTO, P.SEC, P.FINRA = veri
    chiudi(222, S, "A", {k: "SPY QQQ" for k in vers}, 3, spy=spy, note="fissata nel codice")


def p239():
    from stock.ricerca.prova_239 import prova as P
    M = P.M; VV = P.versioni(); veri = (M.SCARTO, M.ASTA, M.SEC, M.FINRA); S = {liv: {} for liv in LIV}
    for liv in ("zero",) + tuple(l for l in LIV if l != "zero"):
        M.SCARTO, M.ASTA, M.SEC, M.FINRA = {"zero": (0.0, 0.0, 0.0, 0.0), "origine": veri, "vere": (0.0,) + veri[1:], "0,01%": (0.0001,) + veri[1:], "0,02%": (0.0002,) + veri[1:]}[liv]
        for v in VV:
            x, forzate, c = M.periodo(v["d"], v["voluta"], M.INIZIO, M.FINE); q = v["voluta"].reindex(x.index)
            S[liv][v["nome"]] = dict(conto=x, op=int((q.diff().fillna(0) != 0).sum()), spese=0.0 if liv == "zero" else _spese(S["zero"][v["nome"]]["conto"], x))
    M.SCARTO, M.ASTA, M.SEC, M.FINRA = veri
    chiudi(239, S, "V1", {"V1": "SPY", "V2": "SPY", "V3": "QQQ"}, 3, note="fissata nel codice")


def p317():
    from stock.ricerca.prova_317 import prova as P
    T, px = P.segnale(), P.prezzi(); idx = px["SPY"].index; g = idx[1:]; sig = T.segnale.reindex(idx).to_numpy(bool); cassa = K.contanti(idx).to_numpy(float); notti = np.concatenate([[0], np.diff(idx.values).astype("timedelta64[D]").astype(int)])
    X = {s: (px[s].p.to_numpy(float), px[s]["div"].to_numpy(float)) for s in px}; veri = (P.AZIONE, P.SEC, P.FINRA); S = {liv: {} for liv in LIV}; p, d = X["SPY"]; spy = pd.Series((p[1:] + d[1:]) / p[:-1] - 1, index=g)
    for liv in ("zero",) + tuple(l for l in LIV if l != "zero"):
        P.AZIONE, P.SEC, P.FINRA = (0.0, 0.0, 0.0) if liv == "zero" else veri; l = {"0,01%": 0.0001, "0,02%": 0.0002}.get(liv, 0.0)
        for k, (s, lato) in P.VERSIONI.items():
            t = sig if lato < 0 else ~sig; r = P.simula(X[s], lato, t, cassa, notti); x = pd.Series(r["r"], index=g)
            entra = t & ~np.r_[False, t[:-1]]; esce = t & ~np.r_[t[1:], False]; entra[1] = t[1]; x = x - l * (entra.astype(float) + esce)[1:]
            S[liv][k] = dict(conto=x, op=r["operazioni"], spese=0.0 if liv == "zero" else _spese(S["zero"][k]["conto"], x))
    P.AZIONE, P.SEC, P.FINRA = veri
    chiudi(317, S, "A", {k: v[0] for k, v in P.VERSIONI.items()}, 3, spy=spy, note="fissata nel codice; spese d'origine già vere")


def p361():
    from stock.ricerca.prova_361 import conto as P
    y, ix, c, sg, *_ = P.prepara(); pos = P.posizioni(sg, ix); S = {liv: {} for liv in LIV}
    for liv in LIV:
        for k in P.V:
            x, sp, _ = P.conto(pos[k], y, c, extra={"0,01%": 0.0001, "0,02%": 0.0002}.get(liv, 0.0), cassa_rende=True, spese=liv != "zero")
            S[liv][k] = dict(conto=x, op=int((pos[k].diff().abs() > 0).sum()), spese=float((sp / (P.K * (1 + x).cumprod())).sum()))
    o, _, _ = P.conto(pos["originale"], y, c, cassa_rende=True); pd.DataFrame({"regola_vix": o, "dentro": pos["originale"]}).to_csv(K.MIEI / "regola_vix.csv")
    chiudi(361, S, "V0", {k: "SPY" for k in P.V}, 3, note="fissata nel codice; spese d'origine già vere")


def p279():
    """La foresta si rifà con un processore solo; le previsioni si salvano a pezzi in dati/p376/ e il programma riprende da lì (si ferma da sé dopo 9 minuti)."""
    import time
    from sklearn.ensemble import RandomForestRegressor as RF
    from stock.ricerca.prova_279 import calcolo as Q
    Q.RandomForestRegressor = lambda **k: RF(**{**k, "n_jobs": 1}); t0 = time.time()
    spy = Q.leggi_spy(); letti, rap = Q.controlli_dati(spy); assert not rap["file_non_ancora_letti"] and rap["quota_mancante_massima"] <= 0.03 and not rap["spy_righe_sbagliate"]
    sedute = spy.index; X, _ = Q.variabili(letti, sedute); con = K.contanti(sedute).to_numpy(); o, div = spy["Open"].to_numpy(float), spy["div"].to_numpy(float)
    y = np.full(len(sedute), np.nan); y[:-1] = (o[1:] + div[1:]) / o[:-1] - 1 - con[:-1]; primo = sedute.searchsorted(pd.Timestamp(Q.INIZIO_GIUDIZIO)); ultimo = len(sedute) - 2; pred = {}
    for v, M in (("A", X[[n for n in X.columns if n.startswith("US_")]].to_numpy()), ("B", X.to_numpy())):
        f = K.MIEI / f"p279_previsioni_{v}.npy"; p = np.load(f) if f.exists() else np.full(len(y), np.nan); fatti = K.MIEI / f"p279_fatti_{v}.txt"; da = int(fatti.read_text()) if fatti.exists() else primo
        for i0 in range(da, ultimo + 1, 20):
            if time.time() - t0 > 540: print("pausa", v, "fatte", (i0 - primo) // 20, "stime su", (ultimo - primo) // 20 + 1); return
            a = min(i0 + 19, ultimo); q, _ = Q.previsioni(M, y, i0, a); p[i0:a + 1] = q[i0:a + 1]; np.save(f, p); fatti.write_text(str(i0 + 20))
        pred[v] = p[primo:ultimo + 1]
    pos = {"A": Q.posizioni(pred["A"], -1), "B": Q.posizioni(pred["B"], -1), "C": Q.posizioni(pred["B"], 0)}; date = sedute[primo:ultimo + 1]; veri = (Q.PER_AZIONE_ASTA, Q.SEC, Q.FINRA); S = {liv: {} for liv in LIV}
    spy_r = pd.Series((o[primo + 1:ultimo + 2] + div[primo + 1:ultimo + 2]) / o[primo:ultimo + 1] - 1, index=date)
    for liv in ("zero",) + tuple(l for l in LIV if l != "zero"):
        Q.PER_AZIONE_ASTA, Q.SEC, Q.FINRA = (0.0, 0.0, 0.0) if liv == "zero" else veri
        for v, p in pos.items():
            x, info = Q.conto(p, spy, con, primo, scarto={"0,01%": 0.0001, "0,02%": 0.0002}.get(liv, 0.0)); S[liv][v] = dict(conto=x, op=int(info["cambi"].sum()), spese=0.0 if liv == "zero" else _spese(S["zero"][v]["conto"], x))
    Q.PER_AZIONE_ASTA, Q.SEC, Q.FINRA = veri
    chiudi(279, S, "B", {v: "SPY" for v in "ABC"}, 3, spy=spy_r, note="fissata nel codice; spese d'origine già vere")


if __name__ == "__main__":
    globals()[f"p{int(sys.argv[1])}"]()

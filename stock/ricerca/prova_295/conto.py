"""Prova 295: il conto (R conti insieme), le versioni, il segnale rimescolato, l'esame. Solo fino al 31/12/2024. Regole: REGOLE.md, AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_295.conto"""
import json, sys, warnings
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca import contanti, giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_295 import dati as dt

SEME, GIRI, CONTO = 295, 200, 10000.0
COMM, SEC, FINRA, FINRA_MAX, DEBITO, DURATA = 0.0043, 20.60e-6, 0.000166, 8.30, 0.0675, 252
VERSIONI = {"V1": dict(peso=0.05, tetto=1.0, spy=0.0), "V2": dict(peso=0.025, tetto=0.5, spy=1.0), "V3": dict(peso=0.05, tetto=1.0, spy=0.0)}


def prepara(aste=True):
    """Prezzi tenuti (ultimo valore), fine di ogni serie, cambi di simbolo, eventi con entrata e uscita."""
    T = pd.read_pickle(dt.D / "pannello.pkl"); K = T["c"].index; cols = T["c"].columns
    E = pd.read_csv(dt.QUI / "eventi.csv", parse_dates=["data", "giorno"])
    C, RAW = T["c"].to_numpy(copy=True), T["raw"].to_numpy(copy=True); cik = T["cik"].to_numpy()
    barra = np.isfinite(C) & np.isfinite(RAW)
    primo = barra.argmax(0); ultimo = len(K) - 1 - barra[::-1].argmax(0)
    sorgente = [np.full(len(K), c, dtype=object) for c in cols]
    per_cik = {}
    for k in range(len(cols)):
        v = cik[:, k]; v = v[np.isfinite(v)]
        for x in np.unique(v):
            per_cik.setdefault(int(x), []).append(k)
    # cambio di simbolo: la serie di un evento finisce e la stessa società ne ha un'altra subito dopo, a un prezzo vicino
    cambi = 0
    for r in E.itertuples():
        k = cols.get_loc(r.col)
        for _ in range(3):
            u = ultimo[k]
            if u >= len(K) - 1:
                break
            seg = [j for j in per_cik.get(int(r.cik), []) if j != k and u < primo[j] <= u + 10 and abs(RAW[primo[j], j] / RAW[u, k] - 1) <= 0.2]
            if not seg:
                break
            j = seg[0]; p = primo[j]; u2 = ultimo[j]
            C[p:u2 + 1, k] = C[p:u2 + 1, j] * (C[u, k] * (RAW[p, j] / RAW[u, k]) / C[p, j])
            RAW[p:u2 + 1, k] = RAW[p:u2 + 1, j]; barra[p:u2 + 1, k] = barra[p:u2 + 1, j]
            sorgente[k][p:] = cols[j]; ultimo[k] = u2; cambi += 1
    P = pd.DataFrame(C).ffill().to_numpy(); PR = pd.DataFrame(RAW).ffill().to_numpy()
    E["entrata"] = K.searchsorted(E.data.to_numpy(), side="right") + 1
    kk = cols.get_indexer(E.col)
    E["apribile"] = [e < len(K) and bool(barra[e, k]) and ultimo[k] > e for e, k in zip(E.entrata, kk)]
    E["uscita"] = [min(e + DURATA, ultimo[k]) if a else -1 for e, k, a in zip(E.entrata, kk, E.apribile)]
    E["finita"] = [a and ultimo[k] < min(e + DURATA, len(K) - 1) for e, k, a in zip(E.entrata, kk, E.apribile)]
    E["aperta_a_fine"] = [a and e + DURATA > len(K) - 1 and not f for e, a, f in zip(E.entrata, E.apribile, E.finita)]
    E.loc[E.aperta_a_fine, "uscita"] = -1
    asta = {}
    if aste:
        a = pd.read_csv(dt.D / "aste.csv")
        for r in a.dropna().itertuples():
            asta[(r.col, r.g)] = float(r.ch)
    M = dict(T=T, K=K, cols=cols, E=E, P=P, RAW=PR, barra=barra, ultimo=ultimo, sorgente=sorgente, cambi=cambi, asta=asta)
    s = pd.read_csv(dt.BASE / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    w = pd.read_csv(dt.BASE / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    assert s["Adj Close"].notna().all() and w.AdjClose.notna().all()
    M.update(spy=s["Adj Close"].to_numpy(), spy_g=s.Close.to_numpy(), iwm=w.AdjClose.to_numpy(), iwm_g=w.Close.to_numpy(), cash=contanti.contanti_giornalieri(K))
    return M


def spese(delta, grezzo):
    """delta: dollari scambiati (positivo compra, negativo vende)."""
    q = np.abs(delta) / grezzo
    return COMM * q + np.where(delta < 0, SEC * np.abs(delta) + np.minimum(FINRA * q, FINRA_MAX), 0.0)


def gira(M, quali, colonne, v, prestito=0.03, doppio=False, con_aste=True, compensa=False):
    """quali: eventi (righe di M['E']); colonne: R x n indici di serie. Rende (rendimenti giorni x R, diario del primo conto)."""
    K, P, RAW, E = M["K"], M["P"], M["RAW"], M["E"].iloc[quali]
    T, (R, n) = len(K), colonne.shape
    ent = np.broadcast_to(E.entrata.to_numpy(), (R, n))
    ult = M["ultimo"][colonne]
    valido = (ent < T) & M["barra"][np.minimum(ent, T - 1), colonne] & (ult > ent)
    fine = np.where(ult < np.minimum(ent + DURATA, T - 1), ult, np.where(ent + DURATA <= T - 1, ent + DURATA, -1))
    finita = (fine >= 0) & (ult < np.minimum(ent + DURATA, T - 1))
    q = np.zeros((R, n)); cassa = np.full(R, CONTO); qi = np.zeros(R); qs = np.zeros(R)
    prima = np.full(R, CONTO); lungo = np.zeros(R); corto = np.zeros(R); n_prima = np.zeros(R, int); morto = np.zeros((R, n), bool)
    out = np.zeros((T, R)); cash = M["cash"].to_numpy()
    d = dict(aperte=0, non_aperte=0, forzate=0, spese=0.0, interessi=0.0, prestito=0.0, incassati=0.0, aperte_insieme=0, somma_aperte=0, margine_minimo=9e9, contributi=np.zeros(n))
    ent_c = np.where(valido, ent, -1)
    mese = np.r_[True, K.month[1:] != K.month[:-1]]
    righe = np.arange(R)
    for t in range(T):
        px = np.nan_to_num(P[t, colonne]); rg = np.where(RAW[t, colonne] > 0, RAW[t, colonne], 1.0)
        nasce = ent_c == t; muore = (fine == t) & (q > 0)
        if con_aste:
            g = str(K[t].date())
            for i in np.flatnonzero(nasce[0] | muore[0]):
                a = M["asta"].get((M["cols"][colonne[0, i]], g))
                if a and abs(a / rg[0, i] - 1) <= 0.2:
                    px[0, i] *= a / rg[0, i]; rg[0, i] = a
        if doppio:
            m2 = muore & finita
            px = np.where(m2, 2 * px, px); rg = np.where(m2, 2 * rg, rg)
        if t:
            nd = (K[t] - K[t - 1]).days
            ii = np.maximum(0, lungo - prima - (corto if compensa else 0)) * DEBITO * nd / 360
            pp = corto * prestito * nd / 360
            inc = np.maximum(0, prima - lungo) * cash[t]
            cassa += inc - ii - pp
            d["interessi"] += ii[0]; d["prestito"] += pp[0]; d["incassati"] += inc[0]
        si, iw = M["spy"][t], M["iwm"][t]
        eq = cassa + qi * iw + qs * si - (q * px).sum(1)
        giorno = nasce.any(1) | muore.any(1)
        lavora = giorno | mese[t] | (t == 0)
        if lavora.any():
            costo = np.zeros(R)
            if muore.any():
                dv = np.where(muore, q * px, 0.0)                       # ricompra
                costo += spese(dv, rg).sum(1); cassa -= dv.sum(1); q = np.where(muore, 0.0, q)
            attive = (q > 0) | (nasce & ~morto)
            na = attive.sum(1)
            w = np.minimum(v["peso"], v["tetto"] / np.maximum(na, 1))
            tutti = giorno & ((na > 20) | (n_prima > 20))
            tocca = nasce | (tutti[:, None] & (q > 0))
            if tocca.any():
                base = np.maximum(eq, 0)
                quote = np.floor((w * base)[:, None] / rg)
                nuovo = quote * rg                                       # valore corto voluto
                vecchio = q * px
                dv = np.where(tocca, nuovo - vecchio, 0.0)              # positivo = si vende altro allo scoperto
                costo += spese(-dv, rg).sum(1); cassa += dv.sum(1)
                q = np.where(tocca, np.divide(nuovo, px, out=np.zeros_like(nuovo), where=px > 0), q)
                d["aperte"] += int((nasce[0] & (quote[0] > 0)).sum()); d["non_aperte"] += int((nasce[0] & (quote[0] == 0)).sum())
            n_prima = np.where(giorno, (q > 0).sum(1), n_prima)
            corti = (q * px).sum(1)
            di = np.where(lavora, corti - qi * iw, 0.0)
            costo += spese(di, M["iwm_g"][t]); cassa -= di; qi = qi + di / iw
            if v["spy"]:
                ds = np.where(lavora, v["spy"] * np.maximum(eq, 0) - qs * si, 0.0)
                costo += spese(ds, M["spy_g"][t]); cassa -= ds; qs = qs + ds / si
            cassa -= costo; d["spese"] += costo[0]
        val = q * px; corto = val.sum(1); lungo = qi * iw + qs * si
        eq = cassa + lungo - corto
        azioni = val / rg
        req = np.where(val > 0, np.where(rg < 5, np.maximum(2.5 * azioni, val), np.maximum(5 * azioni, 0.30 * val)), 0).sum(1) + 0.30 * lungo
        usate = req > 0
        if usate[0]:
            d["margine_minimo"] = min(d["margine_minimo"], float(eq[0] / req[0]))
        sotto = usate & (eq < req)
        if sotto.any():
            d["forzate"] += int(sotto.sum())
            costo = np.where(sotto, spese(val, rg).sum(1) + spese(-qi * iw, M["iwm_g"][t]) + spese(-qs * si, M["spy_g"][t]), 0.0)
            cassa = np.where(sotto, eq - costo, cassa)
            morto |= sotto[:, None] & (q > 0)
            q = np.where(sotto[:, None], 0.0, q); qi = np.where(sotto, 0.0, qi); qs = np.where(sotto, 0.0, qs)
            lungo = np.where(sotto, 0.0, lungo); corto = np.where(sotto, 0.0, corto); eq = eq - costo
        out[t] = np.where(prima > 0, eq / np.where(prima > 0, prima, 1) - 1, 0.0)
        out[t] = np.maximum(out[t], -1.0)
        prima = np.maximum(eq, 0)
        aperte = int((q[0] > 0).sum()); d["aperte_insieme"] = max(d["aperte_insieme"], aperte); d["somma_aperte"] += aperte
    return out, d


def lotteria(M):
    """V3: eventi con chiusura sotto la mediana e variabilità sopra la mediana degli eventi dei 365 giorni prima (almeno 10)."""
    E, T = M["E"], M["T"]; kk = M["cols"].get_indexer(E.col)
    ret = T["c"].pct_change(fill_method=None)
    sd = ret.rolling(60, min_periods=20).std()
    pr = np.array([T["raw"].to_numpy()[M["K"].get_loc(g), k] for g, k in zip(E.giorno, kk)])
    va = np.array([sd.to_numpy()[M["K"].get_loc(g), k] for g, k in zip(E.giorno, kk)])
    scelti = []
    for i, r in enumerate(E.itertuples()):
        x = ((E.entrata < r.entrata) & (E.data >= r.data - pd.Timedelta(365, "D"))).to_numpy() & E.apribile.to_numpy()
        if r.apribile and x.sum() >= 10 and pr[i] < np.median(pr[x]) and va[i] > np.nanmedian(va[x]):
            scelti.append(i)
    return np.array(scelti)


def rimescola(M, quali, giri=GIRI):
    T = M["T"]; rng = np.random.default_rng(SEME)
    ok, med = dt.filtri(T); ok = ok.to_numpy().copy(); med = med.to_numpy(); raw = T["raw"].to_numpy(); cik = T["cik"].to_numpy()
    no = dt.sic_no()
    ok &= ~np.isin(np.nan_to_num(cik, nan=-1).astype(np.int64), list(no))
    E = M["E"].iloc[quali]; out = np.zeros((giri, len(E)), int); soli = 0
    for j, r in enumerate(E.itertuples()):
        t = M["K"].get_loc(r.giorno); k = M["cols"].get_loc(r.col)
        u = np.flatnonzero(ok[t])
        bp = np.quantile(raw[t, u], [.2, .4, .6, .8]); bm = np.quantile(med[t, u], [.2, .4, .6, .8])
        stessi = u[(np.searchsorted(bp, raw[t, u]) == np.searchsorted(bp, raw[t, k])) & (np.searchsorted(bm, med[t, u]) == np.searchsorted(bm, med[t, k]))]
        soli += len(stessi) == 0
        out[:, j] = rng.choice(stessi if len(stessi) else u, giri)
    return out, soli


def discesa(x):
    eq = np.cumprod(1 + np.asarray(x, float)); return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def annuo(x):
    return float(np.prod(1 + np.asarray(x, float)) ** (252 / len(x)) - 1)


def registra(nome, dati):
    f = dt.QUI / "varianti.csv"
    if not f.exists():
        f.write_text("ora,versione,dettaglio\n")
    with f.open("a") as o:
        o.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ},{nome},\"{json.dumps(dati).replace(chr(34), chr(39))}\"\n")


def main():
    M = prepara(); E = M["E"]; K = M["K"]; C = M["cash"]
    spy = pd.Series(M["spy"], index=K).pct_change().fillna(0.0)
    tutti = np.flatnonzero(E.apribile.to_numpy())
    lot = lotteria(M)
    scelte = {"V1": tutti, "V2": tutti, "V3": lot}
    X, D = {}, {}
    for nome, v in VERSIONI.items():
        registra(nome, {"stato": "partita", "eventi": int(len(scelte[nome]))})
        col = M["cols"].get_indexer(E.col.iloc[scelte[nome]])[None, :]
        o, d = gira(M, scelte[nome], col, v)
        X[nome] = pd.Series(o[:, 0], index=K); D[nome] = d
    pd.DataFrame(X).assign(SPY=spy).to_csv(dt.QUI / "serie_giornaliere.csv")
    ex = {n: x - C for n, x in X.items()}; exs = spy - C
    sh = [es.sharpe(ex[n]) for n in X]
    diff = {n: X[n] - spy for n in X}; shd = [es.sharpe(diff[n]) for n in X]
    R = {"spy": dict(annuo=annuo(spy), discesa=discesa(spy), sharpe=es.sharpe(spy), sharpe_oltre=es.sharpe(exs))}
    zero = pd.Series(0.0, index=K)
    for n, x in X.items():
        r = es.esame(x, confronto=spy, contanti=C, sharpe_versioni=sh, n_versioni=3)
        rd = es.esame(diff[n], contanti=zero, sharpe_versioni=shd, n_versioni=3)
        g = giudizio.giudizio(r)
        m = r["misure"]; iv = r["in_vigore"]; ne = min(iv["giorni_efficaci"], len(x))
        t_cap = m["sharpe"] * np.sqrt(ne / 252)
        pa = es.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=es.sharpe(exs))
        pb = rd["esame"]["sconto"]["probabilita"]
        anni = {int(a): (float((1 + X[n][K.year == a]).prod() - 1), float((1 + spy[K.year == a]).prod() - 1), float((1 + C[K.year == a]).prod() - 1), float(ex[n][K.year == a].sum())) for a in range(2016, 2025)}
        d = D[n]; c = d.pop("contributi")
        R[n] = dict(annuo=annuo(x), discesa=discesa(x), sharpe=es.sharpe(x), sharpe_oltre=m["sharpe"], criterio=bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
                    prob_spy=pa, prob_spy_giorni_esame=r["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=pb, t=iv["t_robusto"], t_cap=t_cap, giorni_efficaci=iv["giorni_efficaci"],
                    prob_esame=r["esame"]["sconto"]["probabilita"], esame=g["scritta"], anni=anni, anni_persi_composti=[a for a, y in anni.items() if not (1 + y[0]) > (1 + y[2])],
                    media_aperte=d.pop("somma_aperte") / len(K), **d)
        registra(n, {k: R[n][k] for k in ("annuo", "discesa", "sharpe", "criterio", "prob_spy", "prob_differenza", "t", "esame", "aperte", "spese")})
    info = {}
    col = M["cols"].get_indexer(E.col.iloc[tutti])[None, :]
    for nome, kw in (("prestito 0%", dict(prestito=0.0)), ("prestito 15%", dict(prestito=0.15)), ("usciti dalla borsa ricomprati al doppio", dict(doppio=True)), ("senza aste (chiusura delle barre)", dict(con_aste=False))):
        for n in ("V1", "V2", "V3"):
            if n != "V1" and nome.startswith("senza"):
                continue
            c2 = M["cols"].get_indexer(E.col.iloc[scelte[n]])[None, :]
            o, _ = gira(M, scelte[n], c2, VERSIONI[n], **kw)
            x = pd.Series(o[:, 0], index=K)
            info[f"{n} {nome}"] = dict(annuo=annuo(x), discesa=discesa(x), criterio=bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)))
    o, _ = gira(M, tutti, col, VERSIONI["V2"], compensa=True)
    info["V2 debito compensato"] = dict(annuo=annuo(o[:, 0]), discesa=discesa(o[:, 0]))
    R["informazione"] = info
    cc, soli = rimescola(M, tutti)
    o, _ = gira(M, tutti, cc, VERSIONI["V1"], con_aste=False)
    a = np.array([annuo(o[:, i]) for i in range(GIRI)]); dd = np.array([discesa(o[:, i]) for i in range(GIRI)])
    passa = int(((a > annuo(spy)) & (dd >= discesa(spy))).sum())
    R["rimescolato"] = dict(giri=GIRI, passa=passa, annuo_mediano=float(np.median(a)), annuo_95=float(np.quantile(a, .95)), discesa_mediana=float(np.median(dd)),
                            sopra_V1=float((a >= info["V1 senza aste (chiusura delle barre)"]["annuo"]).mean()), eventi_senza_simili=int(soli))
    facile = pd.read_csv(dt.BASE / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    s = [c.split("~")[0] for c in E.col.iloc[tutti]]
    f = facile.reindex(s)
    R["eventi"] = dict(in_tutto=len(E), apribili=len(tutti), per_anno=E.data.dt.year.value_counts().sort_index().to_dict(), lotteria=int(len(lot)),
                       usciti_prima=int(E.finita.sum()), aperti_a_fine=int(E.aperta_a_fine.sum()), cambi_simbolo=M["cambi"],
                       prestabili_oggi=int((f.facile_prestito.astype(str) == "True").sum()), in_elenco_alpaca=int(f.nome.notna().sum()),
                       prezzo_sotto_5=int(sum(M["RAW"][e, M["cols"].get_loc(c)] < 5 for e, c in zip(E.entrata.iloc[tutti], E.col.iloc[tutti]))))
    # esito per evento: titolo corto meno IWM sugli stessi giorni (prezzi corretti, senza spese)
    righe = []
    for r in E[E.apribile].itertuples():
        k = M["cols"].get_loc(r.col); u = r.uscita if r.uscita >= 0 else len(K) - 1
        p = M["P"][r.entrata:u + 1, k]
        righe.append(dict(col=r.col, data=r.data.date(), entrata=K[r.entrata].date(), uscita=K[u].date(), titolo=p[-1] / p[0] - 1, iwm=M["iwm"][u] / M["iwm"][r.entrata] - 1,
                          massimo=p.max() / p[0] - 1, salto=float(np.max(np.abs(np.diff(p) / p[:-1]))) if len(p) > 1 else 0.0, finita=r.finita))
    ev = pd.DataFrame(righe); ev.to_csv(dt.QUI / "esiti_eventi.csv", index=False)
    R["per_evento"] = dict(titolo_medio=float(ev.titolo.mean()), titolo_mediano=float(ev.titolo.median()), meno_iwm_medio=float((ev.titolo - ev.iwm).mean()),
                           meno_iwm_mediano=float((ev.titolo - ev.iwm).median()), raddoppiati=int((ev.massimo >= 1).sum()), salti_oltre_100=int((ev.salto > 1).sum()))
    (dt.QUI / "risultati.json").write_text(json.dumps(R, indent=1, default=float))
    for n in ("spy", "V1", "V2", "V3"):
        r = R[n]; print(n, f"annuo {r['annuo']:.3f} discesa {r['discesa']:.3f} sharpe {r['sharpe']:.2f}", "" if n == "spy" else f"crit {r['criterio']} pA {r['prob_spy']:.2f} pB {r['prob_differenza']:.2f} t {r['t']:.2f} ap {r['aperte']}/{r['non_aperte']} forz {r['forzate']}")
    for n in ("V1", "V2", "V3"):
        print(n, R[n]["esame"])
    print("rimescolato", R["rimescolato"]); print("eventi", R["eventi"]); print("per evento", R["per_evento"])


if __name__ == "__main__":
    warnings.filterwarnings("ignore"); main()

"""Prova 181 (REGOLE.md, AMBIGUITA.md): il modello della 176 V2 che impara i 5 giorni dopo.
Uso: python3 -m stock.ricerca.prova_181.prova bersaglio | anno <Y> | conto | caso"""
import glob, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = Q.DATI / "p181"
H, TAGLIO, STACCO, DEBITO, BASE_E = 5, .15, 10, .0675, 1e-4


def chiusure(simboli):
    """Chiusure aggiustate (dati/p167) sui giorni dello SPY, riempite con l'ultima nota; `vera` dice dove il prezzo c'e' davvero."""
    f = DATI / "chiusure.parquet"
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize()
    if not f.exists():
        L = []
        for p in sorted(glob.glob(str(Q.DATI / "p167" / "all_*.csv.gz"))):
            v = pd.read_csv(p, usecols=["simbolo", "ora", "Close"], dtype={"simbolo": str}, keep_default_na=False); v = v[v.simbolo.isin(simboli)]
            v["ora"] = pd.to_datetime(v.ora.astype(str).str[:10]); L.append(v)
        d = pd.concat(L).drop_duplicates(["ora", "simbolo"]); d.pivot(index="ora", columns="simbolo", values="Close").reindex(spy.index).sort_index(axis=1).astype("float64").to_parquet(f)
    C = pd.read_parquet(f); assert C.index.max() <= pd.Timestamp("2024-12-31")
    return C.ffill(), C.notna(), spy.Close.astype(float)


def bersaglio():
    DATI.mkdir(parents=True, exist_ok=True); B = I.leggi("sviluppo")
    assert B.g.max() <= pd.Timestamp("2024-12-31"), "il 2025 non si legge"
    C, vera, spy = chiusure(set(B.sim)); i = C.index.get_indexer(B.g); j = C.columns.get_indexer(B.sim); assert (i >= 0).all() and (j >= 0).all()
    V = C.to_numpy(); s = spy.to_numpy(); fine = i + H; ok = fine < len(C); y5 = np.full(len(B), np.nan, "float32")
    r = V[fine[ok], j[ok]] / V[i[ok], j[ok]] - 1; m = s[fine[ok]] / s[i[ok]] - 1; y5[ok] = np.clip(r - m, -TAGLIO, TAGLIO)
    D = B[["g", "sim", "y", "giu"] + T.F].copy(); D["y5"] = y5
    for c in ["y", "giu", "y5"] + T.F: D[c] = D[c].astype("float32")
    D.to_parquet(DATI / "tavola.parquet", index=False)
    print("righe", len(D), "dal", D.g.min().date(), "al", D.g.max().date(), "| con bersaglio", int(ok.sum()), "| buco nella finestra", int((~vera.to_numpy()[fine[ok], j[ok]]).sum()))


def anno(a):
    from sklearn.ensemble import HistGradientBoostingRegressor
    D = pd.read_parquet(DATI / "tavola.parquet", columns=["g", "y5"] + T.F); y = D.g.dt.year
    gt = np.sort(D.g[y < a].unique()); limite = gt[-(STACCO + 1)]; r = ((y < a) & (D.g <= limite) & D.y5.notna()).to_numpy()
    X = D.loc[r, T.F].to_numpy("float32"); t = D.y5.to_numpy()[r]; te = (y == a).to_numpy(); Xt = D.loc[te, T.F].to_numpy("float32"); del D
    p = np.zeros(len(Xt))
    for s in range(1, 6):
        m = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t)
        assert m.n_iter_ == 200; p += m.predict(Xt) / 5
    Z = pd.read_parquet(DATI / "tavola.parquet", columns=["g", "sim"]); Z[te].assign(s=p).to_parquet(DATI / f"punti_{a}.parquet", index=False)
    print(a, "righe di allenamento", len(X), "fino al", pd.Timestamp(limite).date(), flush=True)


class Mercato:
    def __init__(self):
        P = pd.concat([pd.read_parquet(DATI / f"punti_{a}.parquet") for a in range(2018, 2025)])
        Z = pd.read_parquet(DATI / "tavola.parquet", columns=["g", "sim", "y", "giu"]).merge(P, on=["g", "sim"])
        Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0
        C, vera, spy = chiusure(set(Z.sim)); self.C, self.vera, self.K = C.to_numpy(), vera.to_numpy(), C.index
        Z["i"] = self.K.get_indexer(Z.g); Z["j"] = C.columns.get_indexer(Z.sim); self.T = len(self.K); self.ultimo = self.T - 1
        self.Z = Z.sort_values(["i", "j"]).reset_index(drop=True)
        self.gg = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]          # giorni di calendario dalla seduta prima
        self.primo = int(self.Z.i.min()); self.giorni = self.K[self.primo + 1:]
        self.spy = spy.pct_change().reindex(self.giorni); self.cont = pd.Series(np.asarray(contanti_giornalieri(self.giorni)), index=self.giorni).fillna(0)
        self.deb = pd.Series(DEBITO / 360 * .5 * self.gg[self.primo + 1:], index=self.giorni)

    def serie(self, v):
        return pd.Series(v[self.primo + 1:], index=self.giorni)


def vuoti(M):
    return {k: np.zeros((2, M.T)) for k in ("lordo", "n_in", "n_out", "sec", "prestito")}        # riga 0 comprati, 1 allo scoperto


def fisse(M, i, j, lato, w):
    """Posizioni tenute H sedute esatte (chiuse prima solo alla fine del 2024)."""
    a = vuoti(M); s = (lato < 0).astype(int); base = M.C[i, j]; fine = np.minimum(i + H, M.ultimo)
    assert np.isfinite(base).all()
    for k in range(1, H + 1):
        m = i + k <= fine; t = i[m] + k
        np.add.at(a["lordo"], (s[m], t), w * lato[m] * (M.C[t, j[m]] - M.C[t - 1, j[m]]) / base[m])
        np.add.at(a["prestito"], (s[m], t), w * (lato[m] < 0) * Q.PRESTITO / 360 * M.gg[t])
    np.add.at(a["n_in"], (s, i + 1), w); np.add.at(a["n_out"], (s, fine), w)
    np.add.at(a["sec"], (s, np.where(lato > 0, fine, i + 1)), w * Q.SEC)
    return a


def netto(M, a, e, lato=None):
    x = a["lordo"] - e * (a["n_in"] + a["n_out"]) - a["sec"] - a["prestito"]
    return M.serie(x.sum(0) if lato is None else x[lato])


def scelte(M, Z, s, n):
    f = Q.posizioni(Z, s, n); f = f[f.i < M.ultimo]; return f.i.to_numpy(), f.j.to_numpy(), f.lato.to_numpy(), .5 / H / n


def libro(M, n=50):
    """Versione C: un libro di n + n, il titolo resta finche' il punteggio sta nella meta' buona."""
    a = vuoti(M); w = .5 / n; libro_ = {}; P = []; Z = M.Z; I_ = Z.i.to_numpy(); tagli = np.flatnonzero(np.r_[True, I_[1:] != I_[:-1]]); fin = np.r_[tagli[1:], len(Z)]
    J, S, G = Z.j.to_numpy(), Z.s.to_numpy(), Z.giu.to_numpy(); giorni = {I_[x]: (x, y) for x, y in zip(tagli, fin)}

    def chiudi(j, t):
        lato, i = libro_.pop(j); k = int(lato < 0); a["n_out"][k, t] += w; P.append((i, t, j, lato))
        if lato > 0: a["sec"][k, t] += w * Q.SEC
    for t in range(M.primo, M.T):
        for j, (lato, i) in libro_.items():
            k = int(lato < 0); a["lordo"][k, t] += w * lato * (M.C[t, j] - M.C[t - 1, j]) / M.C[i, j]; a["prestito"][k, t] += w * (lato < 0) * Q.PRESTITO / 360 * M.gg[t]
        if t == M.ultimo:
            for j in list(libro_): chiudi(j, t)
            break
        x, y = giorni.get(t, (0, 0)); j, s, g = J[x:y], S[x:y], G[x:y]; sc = dict(zip(j.tolist(), s.tolist())); med = np.median(s) if len(s) else np.nan
        for jj, (lato, _) in list(libro_.items()):
            if jj not in sc or not (sc[jj] > med if lato > 0 else sc[jj] < med): chiudi(jj, t)
        if len(j) < 2 * n + 20: continue
        for lato in (1, -1):
            posti = n - sum(1 for v, _ in libro_.values() if v == lato)
            for q in np.argsort(-s if lato > 0 else s, kind="stable"):
                if posti <= 0: break
                jj = int(j[q])
                if jj in libro_ or (lato < 0 and g[q] < Q.SSR) or not (s[q] > med if lato > 0 else s[q] < med): continue
                libro_[jj] = (lato, t); k = int(lato < 0); a["n_in"][k, t + 1] += w; posti -= 1
                if lato < 0: a["sec"][k, t + 1] += w * Q.SEC
    return a, pd.DataFrame(P, columns=["i", "fine", "j", "lato"])


def composto(x): return float((1 + x).prod() - 1)


def discesa(x):
    v = (1 + x).cumprod(); return float((v / v.cummax().clip(lower=1) - 1).min())


def lettura(M, A, sh):
    """A = netta della versione A (senza interessi). sh = Sharpe oltre i contanti delle tre versioni."""
    P = M.spy + A - M.deb; conto = A + .5 * M.cont; ex = E.esame(conto, contanti=M.cont, sharpe_versioni=sh, n_versioni=3); iv = ex["in_vigore"]
    pos = sum(v > 0 for v in ex["per_anno"].values())
    v = {"P rende piu' dello SPY": composto(P) > composto(M.spy), "discesa di P non superiore": discesa(P) >= discesa(M.spy) - 1e-9,
         "A oltre i contanti positiva": ex["misure"]["annuo_somma"] > 0, "t robusto di A almeno 2": iv["t_robusto"] >= 2,
         "almeno 5 anni su 7 positivi": pos >= 5, "probabilita' con sconto almeno 0,80": ex["esame"]["sconto"]["probabilita"] >= .8}
    return v, ex, P, pos


def sh_ex(M, a, e=BASE_E): return E.sharpe(netto(M, a, e) - .5 * M.cont)


def riga(M, x):
    return dict(giorni=len(x), annuo_pct=100 * x.mean() * 252, composto_annuo_pct=100 * ((1 + x).prod() ** (252 / len(x)) - 1), sharpe=E.sharpe(x), discesa_pct=100 * discesa(x), totale_pct=100 * composto(x))


def conto():
    pd.set_option("display.width", 250, "display.max_columns", 40); RIS.mkdir(exist_ok=True); M = Mercato(); Z = M.Z
    pos = {"A": scelte(M, Z, Z.s, 50), "B": scelte(M, Z, Z.s, 25)}; acc = {k: fisse(M, *v) for k, v in pos.items()}; acc["C"], PC = libro(M)
    sh = [sh_ex(M, acc[k]) for k in "ABC"]; vari, anni, serie = [], [], {}
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    for k, a in acc.items():
        n = {"A": 50, "B": 25, "C": 50}[k]
        nin = a["n_in"].sum(); anni_tot = len(M.giorni) / 252
        for e in (0.0, 1e-4, 2e-4, 5e-4):
            x = netto(M, a, e); ex = E.esame(x + .5 * M.cont, contanti=M.cont, sharpe_versioni=[sh_ex(M, acc[q], e) for q in "ABC"], n_versioni=3); P = M.spy + x - M.deb
            vari.append(dict(ora_utc=ora, prova=181, versione=k, per_lato=n, scarto_pct_lato=100 * e, seme="1-5", **{f"A_{q}": v for q, v in riga(M, x).items()},
                             ex_annuo_pct=100 * ex["misure"]["annuo_somma"], ex_sharpe=ex["misure"]["sharpe"], t_robusto=ex["in_vigore"]["t_robusto"], anni_positivi=sum(v > 0 for v in ex["per_anno"].values()),
                             prob_sconto=ex["esame"]["sconto"]["probabilita"], P_totale_pct=100 * composto(P), SPY_totale_pct=100 * composto(M.spy), P_discesa_pct=100 * discesa(P), SPY_discesa_pct=100 * discesa(M.spy),
                             lordo_annuo_pct=100 * a["lordo"].sum() / anni_tot, scarto_annuo_pct=100 * e * (a["n_in"] + a["n_out"]).sum() / anni_tot, tassa_annuo_pct=100 * a["sec"].sum() / anni_tot,
                             prestito_annuo_pct=100 * a["prestito"].sum() / anni_tot, contante_scambiato_volte_anno=2 * nin / anni_tot))
        x = netto(M, a, BASE_E); P = M.spy + x - M.deb; serie[k] = x; serie["P_" + k] = P
        for y in range(2018, 2025):
            m = x.index.year == y; anni.append(dict(versione=k, anno=y, A_netta_pct=100 * x[m].sum(), comprati_pct=100 * netto(M, a, BASE_E, 0)[m].sum(), scoperti_pct=100 * netto(M, a, BASE_E, 1)[m].sum(),
                oltre_contanti_pct=100 * (x - .5 * M.cont)[m].sum(), oltre_contanti_composto_pct=100 * (composto((x + .5 * M.cont)[m]) - composto(M.cont[m])), P_pct=100 * composto(P[m]), SPY_pct=100 * composto(M.spy[m])))
    V = pd.DataFrame(vari); V.to_csv(RIS / "varianti.csv", index=False); Y = pd.DataFrame(anni); Y.to_csv(RIS / "anni.csv", index=False)
    serie["SPY"] = M.spy; serie["contanti"] = M.cont; pd.DataFrame(serie).round(7).to_csv(RIS / "serie.csv")
    print(V[["versione", "scarto_pct_lato", "A_annuo_pct", "A_sharpe", "A_discesa_pct", "ex_annuo_pct", "t_robusto", "anni_positivi", "prob_sconto", "P_totale_pct", "P_discesa_pct"]].round(2).to_string(index=False))
    print("SPY totale", round(100 * composto(M.spy), 1), "discesa", round(100 * discesa(M.spy), 1))
    print(Y[Y.versione == "A"].drop(columns="versione").round(1).to_string(index=False))
    print(Y.pivot(index="anno", columns="versione", values="A_netta_pct").round(1).T.to_string())
    v, ex, P, npos = lettura(M, serie["A"], sh); es_p = E.esame(P, M.spy, contanti=M.cont, sharpe_versioni=[E.sharpe(serie["P_" + k] - M.cont) for k in "ABC"], n_versioni=3)
    print("LETTURA", v, "->", all(v.values())); print("A t", round(ex["in_vigore"]["t_robusto"], 2), "prob sconto", round(ex["esame"]["sconto"]["probabilita"], 3), "senza", round(ex["in_vigore"]["probabilita"], 3))
    print("P: prob sconto", round(es_p["esame"]["sconto"]["probabilita"], 3), "prob di battere lo SPY", round(es_p["confronto_spy"]["probabilita_di_battere_lo_spy"], 3))
    sola = serie["A"]; s2 = E.esame(sola, sharpe_versioni=[E.sharpe(serie[k]) for k in "ABC"], n_versioni=3); print("differenza sola (senza interessi): t", round(s2["in_vigore"]["t_robusto"], 2), "prob", round(s2["esame"]["sconto"]["probabilita"], 3))
    m = ~sola.index.year.isin([2020, 2021]); print("A senza 2020-2021: annuo %", round(100 * sola[m].mean() * 252, 2), "| A lati, annuo %", [round(100 * netto(M, acc["A"], BASE_E, q).mean() * 252, 2) for q in (0, 1)], "| A + interessi annuo %", round(100 * (sola + .5 * M.cont).mean() * 252, 2))
    g, lf = [], []
    for k in ("A", "B"):
        i, j, lato, _ = pos[k]
        for d in range(1, H + 1):
            m = i + d <= M.ultimo; r = lato[m] * (M.C[i[m] + d, j[m]] - M.C[i[m] + d - 1, j[m]]) / M.C[i[m], j[m]]
            g.append(dict(versione=k, giorno=d, tutti_pb=1e4 * r.mean(), comprati_pb=1e4 * r[lato[m] > 0].mean(), scoperti_pb=1e4 * r[lato[m] < 0].mean(), posizioni=int(m.sum())))
        f = Q.posizioni(Z, Z.s, {"A": 50, "B": 25}[k]); f = f[f.i < M.ultimo]; r = f.lato * f.y
        g.append(dict(versione=k, giorno="notte asta-asta", tutti_pb=1e4 * r.mean(), comprati_pb=1e4 * r[f.lato > 0].mean(), scoperti_pb=1e4 * r[f.lato < 0].mean(), posizioni=int(r.notna().sum())))
    g = pd.DataFrame(g); g.to_csv(RIS / "giorni_di_tenuta.csv", index=False); print(g.round(2).to_string(index=False))
    d = (PC.fine - PC.i); print("C: posizioni", len(PC), "durata media sedute", round(d.mean(), 2), "mediana", d.median(), "massima", d.max())
    n176 = pd.read_csv(Path(I.__file__).with_name("risultati") / "serie_v2_sviluppo.csv", index_col=0, parse_dates=True)
    succ = pd.Series(M.K[1:], index=M.K[:-1]); n176 = n176[n176.index.isin(succ.index)]; n176.index = succ.reindex(n176.index).values
    for c in ("V2 tutti 25, corti possibili", "V2 tutti 50, corti possibili"):
        print("correlazione con la notte 176", c, {k: round(float(serie[k].corr(n176[c])), 2) for k in "ABC"})
    i, j, lato, w = pos["A"]; fine = np.minimum(i + H, M.ultimo); r = M.C[fine, j] / M.C[i, j] - 1
    buco = np.zeros(len(i), bool)
    for d in range(1, H + 1): buco |= ~M.vera[np.minimum(i + d, fine), j]
    big = np.abs(r) > .5; x2 = netto(M, fisse(M, i[~big], j[~big], lato[~big], w), BASE_E)
    print("A: posizioni", len(i), "| con un prezzo mancante", int(buco.sum()), "| mosse oltre 50%", int(big.sum()), "guadagno da queste, punti % totali", round(float(100 * w * (lato[big] * r[big]).sum()), 2), "| A senza, annuo %", round(100 * x2.mean() * 252, 2), "| posizioni con rapporto prezzo >3 o <1/3:", int(((r > 2) | (r < -2 / 3)).sum()))
    q = pd.DataFrame(dict(g=M.K[i], sim=Z.drop_duplicates("j").set_index("j").sim.reindex(j).values, lato=lato, r5=r))[big]; q.reindex(q.r5.abs().sort_values(ascending=False).index).to_csv(RIS / "mosse_oltre_50.csv", index=False)


def caso(giri=200, seme=181):
    M = Mercato(); Z = M.Z; rng = np.random.default_rng(seme); t0 = time.time()
    V = pd.read_csv(RIS / "varianti.csv"); sh = V[np.isclose(V.scarto_pct_lato, .01)].set_index("versione").ex_sharpe
    I_ = Z.i.to_numpy(); tagli = np.flatnonzero(np.r_[True, I_[1:] != I_[:-1]]); fin = np.r_[tagli[1:], len(Z)]; J = Z.j.to_numpy(); ok = ~(Z.giu.to_numpy() < Q.SSR)
    blocchi = [(I_[a], J[a:b], np.flatnonzero(ok[a:b])) for a, b in zip(tagli, fin) if I_[a] < M.ultimo and b - a >= 120]; L = []
    for giro in range(giri):
        i, j, lato = [], [], []
        for g, col, vend in blocchi:
            s = rng.random(len(col)); su = np.argpartition(-s, 50)[:50]; v = vend[~np.isin(vend, su)]; giu = v[np.argpartition(s[v], 50)[:50]]
            i.append(np.full(100, g)); j.append(col[su]); j.append(col[giu]); lato.append(np.repeat([1, -1], 50))
        A = netto(M, fisse(M, np.concatenate(i), np.concatenate(j), np.concatenate(lato), .5 / H / 50), BASE_E)
        v, ex, P, npos = lettura(M, A, [E.sharpe(A - .5 * M.cont), sh["B"], sh["C"]])
        L.append(dict(giro=giro, passa=all(v.values()), A_annuo_pct=100 * A.mean() * 252, t=ex["in_vigore"]["t_robusto"], P_totale_pct=100 * composto(P), **{k: bool(z) for k, z in v.items()}))
        if giro == 4: print("secondi per giro", round((time.time() - t0) / 5, 1), flush=True)
    R = pd.DataFrame(L); R.to_csv(RIS / "caso.csv", index=False)
    print("passa", int(R.passa.sum()), "su", giri, "| A annuo % a caso: mediana", round(R.A_annuo_pct.median(), 2), "p95", round(R.A_annuo_pct.quantile(.95), 2), "massimo", round(R.A_annuo_pct.max(), 2), "| P totale mediana", round(R.P_totale_pct.median(), 1), "| voci superate", R.iloc[:, 5:].sum().to_dict())


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=FutureWarning)
    a = sys.argv[1:]
    if a[0] == "anno": anno(int(a[1]))
    else: {"bersaglio": bersaglio, "conto": conto, "caso": caso}[a[0]]()

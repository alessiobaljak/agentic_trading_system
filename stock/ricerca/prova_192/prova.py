"""Prova 192 (REGOLE.md, letture in AMBIGUITA.md): notte fra azioni se la borsa e' agitata, SPY se e' calma. Uso: python3 -m stock.ricerca.prova_192.prova"""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import conto, riga
from stock.ricerca.prova_180 import prova as P180
QUI = Path(__file__).parent; RIS = QUI / "risultati"
K, N, EPS, CAMBIO, VERSIONI, SV = 1e4, 25, 1e-4, 2e-4, ("V0", "V1", "V2", "V3"), "sviluppo"


# ---------- stati (True = agitata) ----------
def leggi_vix(sedute):
    """Chiusure del VIX; dal primo giorno delle sedute in poi solo i giorni di borsa (Yahoo ha righe anche in alcune feste)."""
    a = pd.read_csv(Q.DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True).Close; b = pd.read_csv(Q.DATI / "chiuso_g1_yahoo_VIX.csv", index_col=0, parse_dates=True).Close
    v = pd.concat([a[a.index <= "2024-12-31"], b[b.index > "2024-12-31"]]).dropna().sort_index()
    return v[(v.index < sedute[0]) | (v.index > sedute[-1]) | v.index.isin(sedute)]


def vix_prima(vix, cal):
    """Per ogni g: ultima chiusura del VIX prima di g, la sua data e la mediana delle 2.520 che finiscono li'."""
    i = vix.index.searchsorted(cal) - 1; med = vix.rolling(2520).median().to_numpy()
    return pd.DataFrame({"vix": vix.to_numpy()[i], "med": med[i], "data": vix.index[i]}, index=cal)


def distanza(Z):
    z = Z[Z.P1 * 1.01 <= K / 2 / N]; f = Q.posizioni(z, z.V2, N); m = f.groupby(["g", "lato"]).V2.mean().unstack(); return m[1] - m[-1]


def movimento(Z):
    return Z.y.abs().groupby(Z.g).mean()


def stati(vix, dist, mov):
    """dist e mov: una riga per notte (indice g). Lo stato di g usa: VIX prima di g; distanza di g contro le 252 notti prima; movimento delle notti prima di g."""
    cal = dist.index; v = vix_prima(vix, cal); assert v.med.notna().all()
    med1 = dist.shift(1).rolling(252).median(); s1 = (dist >= med1) | med1.isna()
    m20 = mov.dropna().rolling(20).mean(); m20 = m20.reindex(cal.union(m20.index)).ffill()          # valore a t = notti fino a t compresa
    M = m20.reindex(cal).shift(1)                                                                  # a g: solo notti prima di g
    med2 = M.shift(1).rolling(252).median(); s2 = (M >= med2) | med2.isna()
    s0 = v.vix >= v.med
    S = pd.DataFrame({"V0": s0, "V1": s1, "V2": s2, "V3": s0}); S.attrs = {}
    return S, pd.DataFrame({"vix": v.vix, "vix_med": v["med"], "vix_data": v.data, "dist": dist, "dist_med": med1, "mov": M, "mov_med": med2})


# ---------- conto ----------
def serie(s, agitato, calmo, costo=CAMBIO):
    """s: array vero/falso; lo SPY si compra o si vende quando lo stato cambia (e il primo giorno se e' calmo)."""
    s = np.asarray(s, bool); spy = ~s; camb = spy != np.r_[False, spy[:-1]]
    return np.where(s, agitato, calmo) - costo * camb, camb


def annuo(x): x = np.asarray(x, float); return 100 * (np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x): q = np.r_[1.0, np.cumprod(1 + np.asarray(x, float))]; return 100 * (q / np.maximum.accumulate(q) - 1).min()


def per_anno(x): return {int(a): 100 * ((1 + v).prod() - 1) for a, v in x.groupby(x.index.year)}


def pezzi():
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    P = {}
    for et, f in TAV.items():
        Z = prudente(pd.read_parquet(f)); Z = Z[Z.g.isin(spy.dropna().index)]; gg = Z.groupby("g").giorni.first(); w = spy.reindex(gg.index); deb = 1 / 2 * P180.DEBITO / 360 * gg
        senza1, x1 = P180.notte(Z, 1, EPS); _, x15 = P180.notte(Z, 1.5, EPS)
        P[et] = pd.DataFrame({"spy": w.fillna(0), "n1": x1.reindex(gg.index).fillna(0), "n15": x15.reindex(gg.index).fillna(0), "somma": (w + senza1 - deb).fillna(0), "dist": distanza(Z).reindex(gg.index), "mov": movimento(Z).reindex(gg.index), "giorni": gg})
        del Z
    return P, spy


BASE = {"V0": "n1", "V1": "n1", "V2": "n1", "V3": "n15"}
GAMBE = {"V0": ("n1", "spy"), "V1": ("n1", "spy"), "V2": ("n1", "spy"), "V3": ("n15", "somma")}


def main():
    pd.set_option("display.width", 250, "display.max_columns", 40); RIS.mkdir(exist_ok=True)
    P, spy = pezzi(); T = pd.concat(P.values()); assert T.index.is_monotonic_increasing and T.index.is_unique
    vix = leggi_vix(spy.index); S, I = stati(vix, T["dist"], T["mov"]); per = pd.Series(np.where(T.index <= "2024-12-31", SV, "chiuso"), index=T.index)
    # sedute: il VIX usato e' della seduta di borsa precedente
    buchi = [str(g.date()) for g in T.index if I.vix_data[g] != spy.index[spy.index.searchsorted(g) - 1]]
    # ----- controllo 1 -----
    atteso = {(SV, "n1"): (30.4, -8.6), (SV, "n15"): (47.7, -12.7), ("chiuso", "n1"): (20.5, -7.7), ("chiuso", "n15"): (31.6, -14.6)}; ok1 = True; R1 = []
    for (et, k), (a, d) in atteso.items():
        ra = annuo(P[et][k]); rd = discesa(P[et][k]); ok = abs(ra - a) <= 0.1 and abs(rd - d) <= 0.1; ok1 &= ok; R1.append(dict(periodo=et, serie=k, annuo=ra, atteso=a, discesa=rd, attesa=d, ok=ok))
    pd.DataFrame(R1).to_csv(RIS / "controllo1.csv", index=False); print("controllo 1:", ok1, [(r["periodo"], r["serie"], round(r["annuo"], 2), round(r["discesa"], 2)) for r in R1]); print("date VIX diverse dalla seduta prima:", len(buchi), buchi[:5]); assert not buchi
    if not ok1: raise SystemExit("controllo 1 fallito")
    # ----- controllo 2 -----
    from stock.ricerca.prova_192.controlli import a_mano
    giorni, err = a_mano(S, I); print("controllo 2: giorni rifatti a mano", giorni, "differenze", len(err), err[:5])
    if err: raise SystemExit("controllo 2 fallito")
    # ----- controllo 3 -----
    q = S.groupby(S.index.year).mean() * 100; q.to_csv(RIS / "controllo3_quote.csv"); tot = S[per == SV].mean() * 100
    fuori = S[(per == SV)].copy(); w1 = I.dist_med.notna(); w2 = I.mov_med.notna(); senza = {"V1": 100 * S.V1[(per == SV) & w1].mean(), "V2": 100 * S.V2[(per == SV) & w2].mean()}
    ogni = {v: [int(a) for a in q.index if a <= 2024 and not 20 <= q[v][a] <= 80] for v in VERSIONI}
    nulle = [v for v in VERSIONI if not 20 <= tot[v] <= 80]
    print("controllo 3: quota agitati 2018-2024", tot.round(1).to_dict(), "| senza riscaldamento", {k: round(v, 1) for k, v in senza.items()}, "| nulle", nulle); print("   anni fuori 20-80 (lettura severa):", ogni); print(q.round(0).T.to_string())
    pd.concat([S.add_prefix("agitata_"), I, per.rename("periodo")], axis=1).to_csv(RIS / "stati.csv.gz")
    # ----- serie -----
    X, camb = {}, {}
    for v in VERSIONI:
        a, c = GAMBE[v]; x, k = serie(S[v], T[a], T[c]); X[v] = pd.Series(x, index=T.index); camb[v] = pd.Series(k, index=T.index)
    X |= {"notte leva 1": T.n1, "notte leva 1,5": T.n15, "SPY": T.spy}
    pd.DataFrame(X).to_csv(RIS / "serie.csv.gz")
    # ----- tabella versioni, anni -----
    R, A = [], []
    for et in TAV:
        for k, x in X.items():
            x = x[per == et]; m = riga(x); d = dict(periodo=et, serie=k, annuo=annuo(x), discesa=discesa(x), sharpe=m["sharpe"], peggiore=100 * x.min(), giorno_peggiore=str(x.idxmin().date()), giorni=len(x))
            if k in VERSIONI: d |= dict(cambi=int(camb[k][per == et].sum()), quota_agitati=100 * S[k][per == et].mean(), notti_ordini_anno=(len(x) if k == "V3" else int(S[k][per == et].sum())) / len(x) * 252)
            elif k != "SPY": d |= dict(notti_ordini_anno=252.0)
            R.append(d)
    R = pd.DataFrame(R); R.to_csv(RIS / "tabella.csv", index=False); print(R.round(2).to_string(index=False))
    for k, x in X.items(): A.append({"serie": k} | per_anno(x))
    A = pd.DataFrame(A); A.to_csv(RIS / "anni.csv", index=False); print(A.round(1).to_string(index=False))
    # ----- sei righe -----
    d = per == SV; con = pd.Series(np.asarray(contanti_giornalieri(T.index)), index=T.index).ffill().fillna(0)
    sh = [E.sharpe((X[v] - con)[d]) for v in VERSIONI]; dif = {v: (X[v] - T[BASE[v]])[d] for v in VERSIONI}; shd = [E.sharpe(dif[v]) for v in VERSIONI]
    dentro = [z for z in sh if abs(z * np.sqrt(d.sum() / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
    rng = np.random.default_rng(192); n = int(d.sum()); salti = rng.integers(60, n - 60 + 1, 1000); L, F = [], {}
    for v in VERSIONI:
        x, b, s = X[v][d], T[BASE[v]][d], T.spy[d]; ex = E.esame(X[v][d], confronto=b, contanti=con, sharpe_versioni=sh, n_versioni=4); ed = E.esame(dif[v], sharpe_versioni=shd, n_versioni=4); m, iv = ex["misure"], ex["in_vigore"]
        pa = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(dentro, 4))
        an, ab = per_anno(x), per_anno(b); meglio = sum(an[a] > ab[a] for a in an); no19 = x.index.year != 2019
        a, c = GAMBE[v]; finte = np.array([annuo(serie(np.roll(S[v][d].to_numpy(), k), T[a][d].to_numpy(), T[c][d].to_numpy())[0]) for k in salti]); F[v] = finte
        y, yb, ys = X[v][~d], T[BASE[v]][~d], T.spy[~d]
        r = dict(versione=v, annuo=annuo(x), annuo_spy=annuo(s), discesa=discesa(x), discesa_spy=discesa(s), annuo_notte=annuo(b), in_piu=annuo(x) - annuo(b),
                 sharpe_oltre=m["sharpe"], sharpe_notte=ex["confronto_spy"]["misure"]["sharpe"], p_sharpe=pa, p_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=ed["esame"]["sconto"]["probabilita"], t_differenza=ed["in_vigore"]["t_robusto"],
                 anni_meglio=meglio, in_piu_senza_2019=annuo(x[no19]) - annuo(b[no19]), finte_battute=int((annuo(x) > finte).sum()), finte_mediana=float(np.median(finte)), finte_95=float(np.quantile(finte, .95)), finte_min=finte.min(), finte_max=finte.max(),
                 annuo_2526=annuo(y), annuo_notte_2526=annuo(yb), discesa_2526=discesa(y), discesa_spy_2526=discesa(ys))
        r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]) + 1e-9); r["c2"] = bool(r["in_piu"] >= 2); r["c3"] = bool(min(pa, r["p_differenza"]) >= .8)
        r["c4"] = bool(meglio >= 4 and r["in_piu_senza_2019"] > 0); r["c5"] = bool(r["finte_battute"] >= 950); r["c6"] = bool(r["annuo_2526"] > r["annuo_notte_2526"] and abs(r["discesa_2526"]) <= abs(r["discesa_spy_2526"]) + 1e-9)
        r["tutte"] = all(r[f"c{i}"] for i in range(1, 7)) and v not in nulle; L.append(r)
    L = pd.DataFrame(L); L.to_csv(RIS / "sei_righe.csv", index=False); pd.DataFrame(F).assign(salto=salti).to_csv(RIS / "stati_scorsi.csv", index=False); print(L.set_index("versione").T.to_string())
    # ----- gruppi -----
    G = []; u = T.giorni.notna()
    for nome, val in (("VIX del giorno prima", I.vix), ("distanza prevista", I.dist)):
        t = val[d & u].quantile([1 / 3, 2 / 3]).to_numpy(); g = pd.Series(np.searchsorted(t, val.to_numpy(), side="left"), index=T.index)
        for et in TAV:
            for j, et_g in enumerate(("basso", "medio", "alto")):
                k = (per == et) & u & (g == j)
                G.append(dict(per=nome, periodo=et, gruppo=et_g, taglio_basso=(None if j == 0 else t[j - 1]), taglio_alto=(None if j == 2 else t[j]), giorni=int(k.sum()), notte_pct=100 * T.n1[k].mean(), notte_oscill_pct=100 * T.n1[k].std(), spy_pct=100 * T.spy[k].mean()))
    G = pd.DataFrame(G); G.to_csv(RIS / "gruppi.csv", index=False); print(G.round(4).to_string(index=False))
    u31 = pd.Timestamp("2024-12-31"); print("31/12/2024: V0 agitata", bool(S.V0[u31]), "rendimento V0 %.3f%% notte %.3f%% spy %.3f%%" % (100 * X["V0"][u31], 100 * T.n1[u31], 100 * T.spy[u31]))
    # ----- varianti -----
    nomi = {"V0": "VIX prima di g >= mediana 2520; calmo SPY; leva 1", "V1": "distanza prevista >= mediana 252 notti; calmo SPY; leva 1", "V2": "movimento 20 notti >= mediana 252; calmo SPY; leva 1", "V3": "come V0; agitato notte 1,5; calmo SPY + notte 1"}
    V = L.merge(pd.DataFrame({"versione": VERSIONI, "regola": [nomi[v] for v in VERSIONI]})); V.insert(0, "prova", 192); V["esito"] = np.where(V.versione.isin(nulle), "nulla", np.where(V.tutte, "passa le sei", "non passa"))
    V.insert(1, "ora_utc", pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")); V.insert(2, "seme", 192); V.insert(3, "impronta", [hashlib.sha256(nomi[v].encode()).hexdigest()[:12] for v in V.versione]); V["giorni_2018_2024"] = int(d.sum()); V["note"] = "scala una notte/un giorno; primo giro con 3 righe di VIX festive nel 2026, risultati identici"
    V.to_csv(QUI / "varianti.csv", index=False)


if __name__ == "__main__": main()

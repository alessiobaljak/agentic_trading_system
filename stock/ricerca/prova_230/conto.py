"""Prova 230: segnale, le tre versioni, il rimescolato, l'informazione (inversione), l'esame. Costi: AMBIGUITA.md. Niente dopo il 31/12/2024."""
import json, sys, warnings
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
import numpy as np, pandas as pd
from universo import calendario, segnali
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, misure, sharpe

SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
PRESTITO, DEBITO, SEME, GIRI = 0.03, 0.0675, 230, 100
BASE = 10000.0

# ---------------------------------------------------------------- dati
def carica():
    G = calendario(); S = segnali(G); U = pd.read_parquet(DATI / "universo.parquet")
    spy = pd.read_csv(RADICE / "stock/ricerca/dati/SPY.csv", parse_dates=["Date"]).set_index("Date").loc["2016-01-01":"2024-12-31"]
    adj = spy["Adj Close"]; merc = adj.pct_change()
    p = pd.read_parquet(DATI / "p1545.parquet").set_index(["s", "sim"]).p
    a = pd.read_parquet(DATI / "aste.parquet").drop_duplicates(["s", "d", "sim"]).set_index(["s", "d", "sim"]).asta
    anni = {}
    for y in range(2016, 2025):
        d = pd.read_parquet(DATI / "barre" / f"{y}.parquet", columns=["sim", "g", "c", "ca"]); d = d[d.sim.isin(set(U[U.s.dt.year == y].sim))]
        CA = d.pivot(index="g", columns="sim", values="ca").reindex(G[(G >= d.g.min()) & (G <= d.g.max())])
        CR = d.pivot(index="g", columns="sim", values="c").reindex(CA.index).astype(float)
        anni[y] = (correggi(CA, mercato=merc), CR)
    return G, S, U, spy, p, a, anni

# ---------------------------------------------------------------- segnale
def pannello_mese(s, G, u, p, CA, CR, W):
    """r e c dei titoli dell'universo del mese."""
    i = G.get_loc(s); s0 = G[max(0, i - 21)]
    sim = list(u.sim); r = np.full(len(sim), np.nan)
    for k, t in enumerate(sim):
        a, b, c = CA.at[s0, t], CA.at[s, t], CR.at[s, t]; q = p.get((s, t), np.nan)
        if a > 0 and b > 0 and c > 0 and q > 0: r[k] = b / a * q / c - 1
    ok = ~np.isnan(r); Wv = W * ok[None, :]; den = Wv.sum(1)
    c = np.where(den > 0, Wv @ np.nan_to_num(r) / np.where(den > 0, den, 1), np.nan)
    return r, c

def panieri(ris, u, quali):
    """Matrice 500x500 dei pesi (le 30 collegate più forti, stesso settore escluso)."""
    N = len(u); ora = ris["ora"]
    if quali == "C":
        ora = ora[ora.cik.isin(ris["vendita"])]
    if not len(ora): return np.zeros((N, N)), 0
    m = ora.pivot(index="cik", columns="i", values="val").reindex(columns=range(N)).fillna(0.0).to_numpy()
    B = (m > 0).astype(float); num = m.T @ B; num = num + num.T; V = m.sum(0); den = V[:, None] + V[None, :]
    S = np.divide(num, den, out=np.zeros_like(num), where=den > 0); np.fill_diagonal(S, 0)
    sic = u.sic2.fillna("").to_numpy(); S[(sic[:, None] == sic[None, :]) & (sic[:, None] != "")] = 0
    W = np.zeros_like(S)
    for i in range(N):
        j = np.argsort(-S[i], kind="stable")[:30]; j = j[S[i, j] > 0]; W[i, j] = S[i, j]
    return W, len(np.unique(ora.cik))

def vendite(ris, s, u, CR_trim, split):
    """Gestori utili le cui quote, ai prezzi del trimestre prima, sono scese di almeno il 10%."""
    ora, prima, per = ris["ora"], ris["prima"], ris["periodo"]; vende = []; mappa = dict(enumerate(u.sim))
    A = dict(tuple(ora.groupby("cik"))); B = dict(tuple(prima.groupby("cik")))
    PR = {}
    for Q in sorted(set(per.values())):
        Q0 = Q - pd.offsets.QuarterEnd(1); cik = [c for c in A if per[c] == Q and c in B]
        if not cik: continue
        o = pd.concat([A[c] for c in cik]); v = pd.concat([B[c] for c in cik])
        prezzo, g = np.full(len(u), np.nan), np.ones(len(u))
        if Q0 >= pd.Timestamp("2016-01-01"):
            for i, t in mappa.items():
                r0, r1 = CR_trim.get((s.year, Q0, t)), CR_trim.get((s.year, Q, t))
                if r0:
                    prezzo[i] = r0[0]
                    if r1 and r0[1] and r1[1]:
                        k = (r1[0] / r1[1]) / (r0[0] / r0[1])             # f(Q)/f(Q-1), f = grezzo / corretto per i frazionamenti
                        if abs(k - 1) > 0.002: g[i] = k
        else:
            imp = (v.val / v.q).groupby(v.i).median(); m = o.merge(v, on=["cik", "i"], suffixes=("", "0")); rap = (m.q / m.q0).groupby(m.i).median()
            prezzo[imp.index] = imp.to_numpy()
            for i, x in rap.items():
                if abs(x - 1) > 0.4: g[i] = 1 / (round(x * 2) / 2) if x > 1 else round(1 / x * 2) / 2
        # quote di oggi riportate alla base del trimestre prima: q_Q * f(Q)/f(Q-1), f = grezzo/corretto
        vo = pd.Series(o.q.to_numpy() * g[o.i.to_numpy()] * prezzo[o.i.to_numpy()], index=o.cik.to_numpy()).groupby(level=0).sum()
        vp = pd.Series(v.q.to_numpy() * prezzo[v.i.to_numpy()], index=v.cik.to_numpy()).groupby(level=0).sum()
        x = (vo.reindex(vp.index).fillna(0) / vp.where(vp > 0) - 1).dropna()
        vende += list(x[x <= -0.10].index)
    return set(vende)

def scelte(r, c, coda="A"):
    ok = np.flatnonzero(~np.isnan(r) & ~np.isnan(c)); n = len(ok) // 3
    o = ok[np.argsort(r[ok], kind="stable")]
    lunghi = o[:n][np.argsort(c[o[:n]], kind="stable")][:50]
    corti = o[len(o) - n:][np.argsort(-c[o[len(o) - n:]], kind="stable")][:50]
    return lunghi, corti

# ---------------------------------------------------------------- conto
def periodi(G, S):
    out = []
    for n, s in enumerate(S):
        d = G[G.get_loc(s) + 1]; d1 = G[G.get_loc(S[n + 1]) + 1] if n + 1 < len(S) else None
        out.append((s, d, d1))
    return out

def serie_prezzi(P, G, anni, a, U):
    """Per ogni periodo: tavola dei rapporti valore/costo di ogni titolo dell'universo, prezzo grezzo d'acquisto, chi si compra."""
    out = {}; conta = dict(asta_mancante_usata_barra=0, non_comprabili=0)
    for s, d, d1 in P:
        CA, CR = anni[s.year]; sim = list(U[U.s == s].sim); fine = d1 if d1 is not None else G[-1]
        giorni = G[(G >= d) & (G <= fine)]
        M = CA.reindex(giorni)[sim].to_numpy(float); R = CR.reindex(giorni)[sim].to_numpy(float)
        def asta(x, riga):
            v = np.array([a.get((s, x, t), np.nan) for t in sim], float)
            return np.where(np.isnan(riga), np.nan, v)
        a0 = asta(d, R[0]); man = np.isnan(a0) & ~np.isnan(R[0]); conta["asta_mancante_usata_barra"] += int(man.sum()); a0 = np.where(man, R[0], a0)
        k = a0 / R[0]; P0 = M[0] * k; comprabile = ~np.isnan(P0) & (P0 > 0); conta["non_comprabili"] += int((~comprabile).sum())
        V = pd.DataFrame(M).ffill().to_numpy() / np.where(comprabile, P0, 1)[None, :]
        V[0] = 1.0
        if d1 is not None:
            a1 = asta(d1, R[-1]); v1 = M[-1] * np.where(np.isnan(a1), 1.0, a1 / R[-1]) / np.where(comprabile, P0, 1)
            V[-1] = np.where(np.isnan(v1), V[-1], v1)
        finite = comprabile & np.isnan(M[-1])
        V[:, ~comprabile] = 1.0
        out[s] = dict(giorni=giorni, V=V, raw=a0, rawv=np.where(comprabile, a0, np.nan), comprabile=comprabile, sim=sim, finite=finite, asta_fine=None)
    return out, conta

def costi_scambio(delta_dollari, prezzo):
    """delta per titolo (positivo = acquisto, negativo = vendita), prezzo grezzo per azione."""
    q = np.abs(delta_dollari) / prezzo; v = delta_dollari < 0
    return float(ASTA * q.sum() + SEC * np.abs(delta_dollari[v]).sum() + np.minimum(FINRA * q[v], FINRA_MAX).sum())

def simula(P, X, spy, lunghi, corti=None, compensato=False, con_spy=False):
    """lunghi/corti: {s: indici nell'universo del mese}. Senza corti: 100% del conto sui lunghi (A, C). Con con_spy: B."""
    E = BASE; serie = {}; prima = {}                       # sim -> (valore $, prezzo grezzo) al momento del cambio
    costo_tot, giro, non_aperte, non_aperte_base, margine, spy_val = 0.0, 0.0, [], [], 0, 0.0
    spy_adj, spy_c = spy["Adj Close"], spy["Close"]; spy_prima = 0.0
    for s, d, d1 in P:
        x = X[s]; sim = x["sim"]; V = x["V"]; raw = x["raw"]; giorni = x["giorni"]
        L = np.array([i for i in lunghi[s] if x["comprabile"][i]], int)
        C = np.array([i for i in corti[s] if x["comprabile"][i]], int) if corti is not None else np.array([], int)
        pesoL = 0.5 if con_spy else 1.0
        tL = np.full(len(L), E * pesoL / len(L)) if len(L) else np.array([])
        nC = np.floor(E * 0.5 / 50 / raw[C]) if len(C) else np.array([])
        if corti is not None:
            non_aperte.append(int((nC == 0).sum())); non_aperte_base.append(int((np.floor(BASE * 0.5 / 50 / raw[C]) == 0).sum()))
        tC = nC * raw[C] if len(C) else np.array([])
        # ordini = obiettivo - posizione attuale, titolo per titolo (lunghi positivi, corti negativi)
        nuovo = {}
        for i, v in zip(L, tL): nuovo[("L", sim[i])] = (v, raw[i])
        for i, v in zip(C, tC): nuovo[("C", sim[i])] = (-v, raw[i])
        nomi = set(prima) | set(nuovo)
        delta = np.array([nuovo.get(k, (0, 0))[0] - prima.get(k, (0, 0))[0] for k in nomi], float)
        prz = np.array([(nuovo.get(k) or prima[k])[1] for k in nomi], float)
        costo = costi_scambio(delta, prz) if len(delta) else 0.0; giro += float(np.abs(delta).sum()) / E
        if con_spy:
            ds = np.array([E - spy_prima]); costo += costi_scambio(ds, np.array([float(spy_c[d])]))
        costo_tot += costo / E
        E_dopo = E - costo; k = E_dopo / E; tL, tC = tL * k, tC * k; spy0 = E_dopo if con_spy else 0.0
        cassa = E_dopo - tL.sum() + tC.sum() - spy0
        if d == P[0][1]: serie[d] = E_dopo
        giornoprima = d; pL, psp, pC, pE = tL.sum(), spy0, tC.sum(), E_dopo
        for t in range(1, len(giorni)):
            g = giorni[t]; vL = tL * V[t, L] if len(L) else np.array([]); vC = tC * V[t, C] if len(C) else np.array([])
            sp = spy0 * spy_adj[g] / spy_adj[d] if con_spy else 0.0
            if con_spy:
                gg = (g - giornoprima).days
                debito = max(0.0, pL + psp - pE - (pC if compensato else 0.0))                    # sulle posizioni della sera prima
                cassa -= (debito * DEBITO + pC * PRESTITO) / 360 * gg
            Et = cassa + vL.sum() + sp - vC.sum()
            if con_spy:
                prezzo_c = raw[C] * V[t, C]
                req = 0.25 * vL.sum() + 0.30 * sp + float(np.where(prezzo_c < 5, np.maximum(2.5 * nC, vC), np.maximum(5 * nC, 0.3 * vC)).sum())
                if Et < req: margine += 1
            serie[g] = Et; giornoprima = g
            pL, psp, pC, pE = vL.sum(), sp, vC.sum(), Et
        E = serie[giorni[-1]]
        prima = {}
        rawfine = raw * V[-1]
        for i, v in zip(L, tL * V[-1, L] if len(L) else []): prima[("L", sim[i])] = (v, rawfine[i])
        for i, v in zip(C, tC * V[-1, C] if len(C) else []): prima[("C", sim[i])] = (-v, rawfine[i])
        spy_prima = spy0 * spy_adj[giorni[-1]] / spy_adj[d] if con_spy else 0.0
    eq = pd.Series(serie).sort_index(); r = eq.pct_change(); r.iloc[1] = eq.iloc[1] / BASE - 1; r = r.iloc[1:]
    info = dict(finale=float(eq.iloc[-1]), costi_scambio_annui=costo_tot / len(r) * 252, giro_mensile=giro / len(P), giorni_sotto_margine=margine)
    if corti is not None:
        info |= dict(corti_non_aperti_medi=float(np.mean(non_aperte)), corti_non_aperti_con_10000=float(np.mean(non_aperte_base)), corti_non_aperti_primo_mese=non_aperte[0])
    return r, info

def totale(r): return float((1 + r).prod() - 1)
def discesa(r):
    e = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())]); return float((e / np.maximum.accumulate(e) - 1).min())
def criterio(r, sp): return bool(totale(r) > totale(sp) and discesa(r) >= discesa(sp))

# ---------------------------------------------------------------- tutto
def main():
    warnings.filterwarnings("ignore")
    G, S, U, spy, p, a, anni = carica(); P = periodi(G, S); ris = pd.read_pickle(DATI / "posizioni.pkl")
    T = pd.read_parquet(DATI / "trimestri.parquet"); T = T.pivot_table(index=["anno", "q", "sim"], columns="agg", values="c")
    CRT = {k: (float(v.raw), float(v.split)) for k, v in T.dropna().iterrows()}
    R, scel = {}, {k: {} for k in ("A", "Bc", "C", "info")}; diag = []
    for s in S:
        u = U[U.s == s].reset_index(drop=True); CA, CR = anni[s.year]; rs = ris[s]
        W, na = panieri(rs, u, "A"); r, c = pannello_mese(s, G, u, p, CA, CR, W)
        rs["vendita"] = vendite(rs, s, u, CRT, None); WC, nc = panieri(rs, u, "C"); _, cC = pannello_mese(s, G, u, p, CA, CR, WC)
        scel["A"][s], scel["Bc"][s] = scelte(r, c); scel["C"][s] = scelte(r, cC)[0]
        ok = np.flatnonzero(~np.isnan(r) & ~np.isnan(c)); o = ok[np.argsort(r[ok], kind="stable")]; scel["info"][s] = o[:50]
        R[s] = (r, c)
        diag.append(dict(s=s, con_r=int((~np.isnan(r)).sum()), con_r_e_c=len(ok), gestori_in_vendita=len(rs["vendita"]), con_c_C=int((~np.isnan(cC) & ~np.isnan(r)).sum()), scelti_A=len(scel["A"][s]), scelti_C=len(scel["C"][s]),
                         comuni_A_C=len(set(scel["A"][s]) & set(scel["C"][s])), comuni_A_info=len(set(scel["A"][s]) & set(scel["info"][s])), collegate_medie=float((W > 0).sum(1).mean())))
    D = pd.DataFrame(diag); D.to_csv(QUI / "diagnosi_mesi.csv", index=False)
    X, conta = serie_prezzi(P, G, anni, a, U)
    serie, info = {}, {}
    serie["A"], info["A"] = simula(P, X, spy, scel["A"])
    serie["B"], info["B"] = simula(P, X, spy, scel["A"], scel["Bc"], con_spy=True)
    serie["C"], info["C"] = simula(P, X, spy, scel["C"])
    serie["info_inversione"], info["info_inversione"] = simula(P, X, spy, scel["info"])
    serie["B_debito_compensato"], info["B_debito_compensato"] = simula(P, X, spy, scel["A"], scel["Bc"], compensato=True, con_spy=True)
    idx = serie["A"].index; sp = spy["Adj Close"].pct_change().reindex(idx); cont = contanti_giornalieri(idx)
    # rimescolato
    rng = np.random.default_rng(SEME); giri = []
    for n in range(GIRI):
        L = {}
        for s in S:
            r, c = R[s]; ok = np.flatnonzero(~np.isnan(r) & ~np.isnan(c))
            while True:
                q = rng.permutation(len(ok))
                if not (q == np.arange(len(ok))).any(): break
            c2 = np.full(len(c), np.nan); c2[ok] = c[ok][q]; L[s] = scelte(r, c2)[0]
        x, _ = simula(P, X, spy, L); giri.append(dict(giro=n, totale=totale(x), discesa=discesa(x), sharpe_oltre_contanti=sharpe(x - cont), passa_criterio=criterio(x, sp)))
    giri = pd.DataFrame(giri); giri.to_csv(QUI / "rimescolato.csv", index=False)
    controlla_serie(pd.DataFrame(serie, index=idx))
    pd.DataFrame(serie).assign(SPY=sp, contanti=cont).to_csv(QUI / "serie_giornaliere.csv", index_label="data")
    # esame
    V = ["A", "B", "C"]; sh = [misure(serie[k] - cont)["sharpe"] for k in V]; dsh = [sharpe(serie[k] - sp) for k in V]
    out = {}
    for k in serie:
        x = serie[k]; e = esame(x, confronto=sp, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        diff = esame(x - sp, sharpe_versioni=dsh, n_versioni=3)
        composto = {int(y): float((1 + g).prod() / (1 + cont.loc[g.index]).prod() - 1) for y, g in x.groupby(x.index.year)}
        assoluto = {int(y): [float((1 + g).prod() - 1), float((1 + sp.loc[g.index]).prod() - 1)] for y, g in x.groupby(x.index.year)}
        j = giudizio(e)
        out[k] = dict(giorni=len(x), totale=totale(x), annuo=float((1 + totale(x)) ** (252 / len(x)) - 1), discesa=discesa(x), sharpe=sharpe(x), sharpe_oltre_contanti=e["misure"]["sharpe"],
                      criterio=criterio(x, sp), prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_scontata=diff["esame"]["sconto"]["probabilita"],
                      t_robusto=e["in_vigore"]["t_robusto"], probabilita=e["in_vigore"]["probabilita"], probabilita_scontata=e["esame"]["sconto"]["probabilita"],
                      per_anno_somma=e["per_anno"], per_anno_composto_oltre=composto, per_anno_conto_e_spy=assoluto, giudizio=j, **info[k])
    out["SPY"] = dict(giorni=len(sp), totale=totale(sp), annuo=float((1 + totale(sp)) ** (252 / len(sp)) - 1), discesa=discesa(sp), sharpe=sharpe(sp), sharpe_oltre_contanti=sharpe(sp - cont))
    out["rimescolato"] = dict(giri=GIRI, passano_criterio=int(giri.passa_criterio.sum()), totale_mediano=float(giri.totale.median()), totale_min=float(giri.totale.min()), totale_max=float(giri.totale.max()),
                              discesa_mediana=float(giri.discesa.median()), sharpe_mediano=float(giri.sharpe_oltre_contanti.median()), quota_sotto_A=float((giri.totale < out["A"]["totale"]).mean()))
    out["conteggi"] = conta | dict(serie_finite_nel_mese_fra_le_scelte_A=int(sum(X[s]["finite"][scel["A"][s]].sum() for s in S)), primo_giorno=str(idx[0].date()), ultimo=str(idx[-1].date()))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print("giorni", len(idx), idx[0].date(), idx[-1].date(), conta)
    for k in ["A", "B", "C", "info_inversione", "B_debito_compensato", "SPY"]:
        o = out[k]; print(k[:14], f"tot {o['totale']:.3f} ann {o['annuo']:.4f} dd {o['discesa']:.3f} sh {o['sharpe']:.3f}", "" if k == "SPY" else f"crit {o['criterio']} pSPY {o['prob_sharpe_sopra_spy']:.3f} pDiff {o['prob_differenza_scontata']:.3f} t {o['t_robusto']:.2f} p {o['probabilita_scontata']:.3f} anni- {o['giudizio']['anni_in_perdita']}")
    print("rimescolato", out["rimescolato"])
    print(D.mean(numeric_only=True).round(1).to_dict())

if __name__ == "__main__":
    main()

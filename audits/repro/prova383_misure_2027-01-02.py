"""Revisione della prova 383: tutte le misure sui conti di A e B, con le previsioni gia' fatte (`prova383_rifai` = dati di casa, `prova383_pieno` = dati completi).

    python3 audits/repro/prova383_misure_2027-01-02.py <cartella> <casa|pieno> <che cosa> [altro]
    che cosa: esame  premio  ritardo  costi  leva  sensi  numeri  rischio  stop  taglio  caso"""
import json, os, pickle, sys, time
D, dati, cosa = sys.argv[1:4]
os.environ["NUMBA_CACHE_DIR"] = os.path.join(D, "nb"); os.environ["OMP_NUM_THREADS"] = "2"; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.programma7 import trecentottantatreesima as m
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
d = pickle.load(open(os.path.join(D, "rif", "contesto.pkl"), "rb")); c = d; d = c["d"]; C = os.path.join(D, "rif" if dati == "casa" else "rif_pieno")
mai = ~np.isfinite(d["pr"]).any(0)
if dati != "casa":
    c = pickle.load(open(os.path.join(C, "contesto.pkl"), "rb")); d["pr"] = np.load(os.path.join(D, "premio_extra.npy")); d["vs"] = np.load(os.path.join(D, "pronti_extra.npy"))
U, righe, out, TK = c["U"], c["righe"], c["out"], c["TK"]; vol = out["vol168"].astype(np.float64); idx = U[righe // 24]
P = {hs: np.load(os.path.join(C, f"previsioni_tutto_{hs[0]}_{hs[1]}.npy")) for hs in ((8, 383), (8, 1), (24, 383), (24, 1))}
ANNI = (2021, 2022, 2023, 2024)
def voto_atteso(r, P=P): return m.guadagno_atteso(r, P, vol)
def corri(k, A=None, r=None, **kw): r = r or m.RICETTE[k]; return m.esegui(d, U, righe, voto_atteso(r) if A is None else A, out, r, scatto=TK, **kw)
def anni(z): g = pd.Series(z["gg"], index=pd.to_datetime(z["giorni"], unit="D")); return {y: round(float(x.sum()) * 100, 1) for y, x in g.groupby(g.index.year)}
def composti(z): g = pd.Series(z["gg"], index=pd.to_datetime(z["giorni"], unit="D")); return {y: round(float((1 + x).prod() - 1) * 100, 0) for y, x in g.groupby(g.index.year)}
def disc(z, da=None): e = z["eq"][z["a"]:]; return round(float(1 - (e / np.maximum.accumulate(e)).min()) * 100, 1)
def voto(z):
    w = m.settimane(z); v = m.voto({"x": w}); return " ".join(f"{q}: t {x['x']['t']:.2f} prob {x['x']['probabilita']:.3f} {x['x']['esito'][:45]}" for q, x in v.items())
def riga(nome, z, v=False): print(f"{nome:38s} somma {anni(z)} composto {composti(z)} discesa {disc(z)}" + (" | " + voto(z) if v else ""), flush=True)


def esame():
    dove = "/home/user/agentic_trading_system/audits/repro/prova383_completi"; os.makedirs(dove, exist_ok=True); tutto = {}; S = {}
    for k in "AB":
        z = corri(k); riga(k, z, True); w = m.settimane(z); S[k] = w; tutto[k] = m.misure(z)
        if dati != "casa":
            w.rename("netto").rename_axis("settimana").to_csv(f"{dove}/completi_settimane_{k}.csv"); pd.Series(z["gg"], index=z["giorni"], name="netto").rename_axis("giorno").to_csv(f"{dove}/completi_giorni_{k}.csv"); m.operazioni(z, d).to_csv(f"{dove}/completi_operazioni_{k}.csv.gz", index=False, float_format="%.6g")
        else:
            v = pd.read_csv(f"{os.path.dirname(m.__file__)}/risultati_trecentottantatreesima/settimane_{k}.csv", index_col=0)["netto"]; print("   contro il consegnato: scarto massimo", float(np.abs(v.to_numpy() - w.to_numpy()).max()))
    tutto["esame"] = m.voto(S)
    if dati != "casa": json.dump(tutto, open(f"{dove}/completi_misure.json", "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({q: {k: {c: x[k][c] for c in ("t", "probabilita", "esito", "per_anno")} for k in x} for q, x in tutto["esame"].items()}, default=str, ensure_ascii=False))


def gruppi(z, chi, nomi):
    o = m.operazioni(z, d); col = {n: i for i, n in enumerate(d["nomi"])}; o["anno"] = pd.to_datetime(o.giorno, unit="D").dt.year; o["g"] = [nomi[chi(int(h) // 24, col[x])] for h, x in zip(o.entrata, o.moneta)]; return (o.pivot_table(index="anno", columns=["g", "lato"], values="sul_conto", aggfunc="sum") * 100).round(0)


def premio():
    pos = np.load(os.path.join(D, "lieve.npz"), allow_pickle=True)["pos"]
    chi = lambda g, j: 2 if mai[j] else int(pos[min(g, len(pos) - 1), j] > 100)
    via = np.where(np.where(idx < 0, False, mai[np.where(idx < 0, 0, idx)]), np.nan, 1.0)
    cento = np.where(pos[(righe // 24)[:, None], np.where(idx < 0, 0, idx)] <= 100, 1.0, np.nan)
    for k in "AB":
        A = voto_atteso(m.RICETTE[k]); z = corri(k); riga(k + " tutte", z, True); print(gruppi(z, chi, ("1-100", "101-150", "88 senza premio in casa")).to_string())
        riga(k + " senza le 88", corri(k, A * via), True); riga(k + " solo le prime 100 del momento", corri(k, A * cento), True)


def ritardo():
    z_ = np.load(os.path.join(D, "dopo.npz")); fonte = z_["fonte"]; op = d["op"].astype(np.float64); G = d["G"]
    chi = lambda g, j: int(fonte[min(g, G - 1), j])
    x = z_["m0"]; q = np.isfinite(x) & np.isfinite(op); amO = np.zeros((G, d["N"]), bool); a, b = np.nonzero(U >= 0); amO[a, U[a, b]] = True; q &= np.repeat(amO, 24, 0); print("apertura dell'ora uguale a quella del primo minuto:", float((np.abs(x[q] / op[q] - 1) < 1e-5).mean()), "su", int(q.sum()))
    for k in "AB":
        for mm in (0, 1, 2, 5, 15, 30):
            p = z_[f"m{mm}"].astype(np.float64); p = np.where(np.isfinite(p) & np.isfinite(op), p, op); z = corri(k, prezzi=p); riga(f"{k} dopo {mm} minuti", z, True); g = gruppi(z, chi, ("senza minuti", "minuti di casa", "minuti scaricati")); print("      dalle monete:", {n: {int(y): float(v) for y, v in x.items()} for n, x in g.T.groupby(level=0).sum().T.items()}, flush=True)
        for s in (1,):
            p = z_["m2"].astype(np.float64); p = np.where(np.isfinite(p) & np.isfinite(op), p, op); riga(f"{k} dopo 2 minuti e uno scatto intero", corri(k, prezzi=p, scatto_x=1.0), True)


def costi():
    for k in "AB":
        for s in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15): riga(f"{k} scarto {s / 100:.2f}% a ordine (piu' 0,05%)", corri(k, scarto_x=s / 2), True)
        riga(f"{k} scarto = meta' di uno scatto, minimo 0,02%", corri(k, scatto_x=.5), True); riga(f"{k} scarto = uno scatto intero", corri(k, scatto_x=1.), True); riga(f"{k} scarto = due scatti", corri(k, scatto_x=2.), True)
        a, b = 2., 40.
        for _ in range(12):
            h = (a + b) / 2; ok = min(composti(corri(k, scarto_x=h / 2)).values()) > 0; a, b = (h, b) if ok else (a, h)
        print(f"{k}: ogni anno in guadagno (conto composto) fino a uno scarto di {a / 100:.3f}% per ordine, cioe' {a / 100 + .05:.3f}% con la commissione", flush=True)
        a, b = 2., 40.
        for _ in range(12):
            h = (a + b) / 2; ok = min(anni(corri(k, scarto_x=h / 2)).values()) > 0; a, b = (h, b) if ok else (a, h)
        print(f"{k}: somma dei giorni positiva ogni anno fino a uno scarto di {a / 100:.3f}%", flush=True)


def leva():
    for k in "AB":
        for x in (1., .75, .5, 1 / 3):
            z = corri(k, r=dict(m.RICETTE[k], leva=m.RICETTE[k]["leva"] * x)); e = z["eq"][z["a"]:]; pk = np.maximum.accumulate(e); b = m.misure(z)["tutto"]; riga(f"{k} posizioni x {x:.2f}", z, True); print("      discesa ai prezzi peggiori", round(b["discesa_peggiore"] * 100, 1), "giorno peggiore", round(b["giorno_peggiore"] * 100, 1), "ordini saltati", b["saltati_per_minimi"], "esposizione", round(b["esposizione"], 2), flush=True)


def sensi():
    for k in "AB":
        r = m.RICETTE[k]; riga(k, corri(k))
        for campo, valori in dict(per_lato=[round(r["per_lato"] * f) for f in (.8, .9, 1.1, 1.2)], vantaggio=[.004, .0045, .0055, .006], calma=[.012, .0135, .0165, .018], pena=[3.2, 3.6, 4.4, 4.8], fascia=[.016, .018, .022, .024], stop=[.24, .27, .33, .36, 0.], tetto=[.096, .108, .132, .144], neutro=[0., .8], pot=[.8, 1.2], ogni=[2, 3, 6, 8] if k == "B" else [2, 4]).items():
            for v in valori: riga(f"{k} {campo} {v}", corri(k, r=dict(r, **{campo: v})))
        for o in ({8: 1.5, 24: 0.}, {8: 0., 24: 1.5}, {8: 1.2, 24: .6}, {8: 1.8, 24: .4}): riga(f"{k} pesi {o}", corri(k, r=dict(r, orizzonti=o)))
        for s in ((383,), (1,)): riga(f"{k} solo il seme {s[0]}", corri(k, r=dict(r, semi=s)))
        if k == "B":
            for f in (1, 2, 3): riga(f"B decisioni spostate di {f} ore", fase(f))


def fase(f):
    A = voto_atteso(m.RICETTE["B"]); B = np.full_like(A, np.nan); B[f:] = A[:-f]                     # stesso segnale, eseguito f ore dopo
    return corri("B", ritardo=f)


def numeri():
    b = d["dc"][:, d["nomi"].index("BTCUSDT")]; rb = pd.Series(np.r_[np.nan, b[1:] / b[:-1] - 1], index=pd.to_datetime(np.arange(d["G"]) + d["t0"], unit="D")); m90 = pd.Series(b, index=rb.index).pct_change(90).shift(1); clima = np.where(m90 > .15, "rialzo", np.where(m90 < -.15, "ribasso", "laterale")); clima = pd.Series(clima, index=rb.index)
    for k in "AB":
        z = corri(k); g = pd.Series(z["gg"], index=pd.to_datetime(z["giorni"], unit="D")); o = m.operazioni(z, d); o["anno"] = pd.to_datetime(o.giorno, unit="D").dt.year; e = z["eq"][z["a"]:]; pk = np.maximum.accumulate(e); sotto = e < pk; lung = mx = 0
        for s in sotto: lung = lung + 1 if s else 0; mx = max(mx, lung)
        print(k, "discesa piu' lunga (giorni)", round(mx / 24), "Sortino", round(float(g.mean() / np.sqrt((np.minimum(g, 0) ** 2).mean()) * np.sqrt(365)), 2))
        for y, x in list(o.groupby("anno")) + [("2023-24", o[o.anno >= 2023])]:
            h = g[g.index.year == y] if y != "2023-24" else g[g.index.year >= 2023]; s = x.sul_conto; gm = h.groupby(h.index.to_period("M")).sum().sort_values()
            print(f"   {y}: op {len(x)} vinte {(s > 0).mean():.3f} profit factor {s[s > 0].sum() / -s[s < 0].sum():.3f} medio {(x.guadagno / x.valore).mean() * 1e4:.1f} (lordo {((x.guadagno + x.commissioni) / x.valore).mean() * 1e4:.1f}) centesimi di punto; Sharpe {h.mean() / h.std() * np.sqrt(365):.2f} Sortino {h.mean() / np.sqrt((np.minimum(h, 0) ** 2).mean()) * np.sqrt(365):.2f}; 5 op migliori {s.nlargest(5).sum() / s.sum():.3f}; 5 giorni migliori {h.nlargest(5).sum() / h.sum():.3f}; 3 mesi migliori {gm.iloc[-3:].sum() / h.sum():.3f}; mesi su {(h.add(1).groupby(h.index.to_period('M')).prod() > 1).sum()}/{h.index.to_period('M').nunique()}; comprate {s[x.lato > 0].sum():.2f} vendute {s[x.lato < 0].sum():.2f}")
        t = pd.DataFrame(dict(g=g, c=clima.reindex(g.index), y=g.index.year)); print((t.pivot_table(index="y", columns="c", values="g", aggfunc=["sum", "size"]) * 1).round(2).to_string()); print("correlazione con Bitcoin", round(g.corr(rb.reindex(g.index)), 3))
        q = o[o.anno >= 2023].groupby("moneta").sul_conto.sum().sort_values(); print("monete 2023-24:", len(q), "in guadagno", round(float((q > 0).mean()), 2), "migliori", q.tail(5).round(2).to_dict(), "peggiori", q.head(5).round(2).to_dict())


def taglio():
    chiavi = ("op", "hi", "lo", "cl", "pr"); giorn = ("qv", "tb", "dc", "vs"); rng = np.random.default_rng(3); date = ["2023-03-08 13", "2023-08-17 05", "2023-12-31 20", "2024-04-13 09", "2024-07-05 16", "2024-11-12 01"]; peggio = 0; n = 0
    for q in date:
        t = int(pd.Timestamp(q + ":00").value // 3_600_000_000_000) - d["t0"] * 24; g = t // 24; a = g - 75; ris = []
        for fine in (g + 1, g + 12):
            e = dict(d, G=fine - a, H=(fine - a) * 24, t0=d["t0"] + a)
            for x in chiavi: e[x] = d[x][a * 24:fine * 24].copy()
            for x in giorn: e[x] = d[x][a:fine].copy()
            e["fu"] = d["fu"][a * 24:fine * 24 + 1].copy(); T = t - a * 24
            if fine == g + 1:                                  # dall'ora t in poi: niente candele, niente funding dopo t, niente dati del giorno
                for x in chiavi: e[x][T:] = np.nan
                e["fu"][T + 1:] = 0
                for x in giorn: e[x][g - a:] = np.nan
            V = m.universo(e); ris.append(m.segnali(e, V, np.array([T])))
        for s in ris[0]:
            x, y = ris[0][s], ris[1][s]; n += x.size; peggio += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
    print("taglio all'ora della decisione:", len(date), "ore,", len(ris[0]), "segnali,", n, "valori, diversi", peggio)


def minuti_di(j, giorno):
    from research.src import lettori
    mese = str(np.datetime64(int(giorno), "D"))[:7]; r = lettori.minuti(d["nomi"][j], mese)
    if r is not None:
        k = np.flatnonzero(r[0] == giorno)
        if len(k): return r[1][k[0]].astype(np.float64)
    f = os.path.join(D, "minuti", f"{d['nomi'][j].partition('_prima_del_')[0]}-{mese}.npz")
    if os.path.exists(f):
        y = np.load(f); i = int(giorno) - int(y["g0"])
        if 0 <= i < len(y["x"]): return y["x"][i, :, :4].astype(np.float64)


def posizioni(z):
    H = z["b"]; Q = np.zeros((H, d["N"])); tr = z["tr"]; np.add.at(Q, (tr[:, 0].astype(int), tr[:, 1].astype(int)), tr[:, 2]); Q = np.cumsum(Q, 0); cl = pd.DataFrame(d["cl"][:H].astype(np.float64)).ffill().to_numpy(); Q[np.abs(Q * np.nan_to_num(cl)) < 1e-4 * 1e-3] = 0; return Q, cl


def rischio():
    for k in "AB":
        z = corri(k); Q, cl = posizioni(z); e = z["eq"]; a = z["a"]; gg = np.arange(a // 24, z["b"] // 24); rap = (z["wo"][a:] / np.r_[z["capitale"], e[a:-1]]).reshape(-1, 24).min(1); peggio = np.argsort(rap)[:40]; R = []; senza = tot = 0
        for g in gg[peggio]:
            t0 = g * 24; E = np.repeat(e[t0:t0 + 24], 60); L = np.zeros(1440)
            for j in np.flatnonzero((Q[t0:t0 + 24] != 0).any(0)):
                x = minuti_di(j, g + d["t0"]); tot += 1; q = np.repeat(Q[t0:t0 + 24, j], 60); c_ = np.repeat(cl[t0:t0 + 24, j], 60)
                if x is None: senza += 1; L += np.abs(q) * c_; continue
                # prezzo sfavorevole del minuto: minimo per le comprate, massimo per le vendute
                p = np.where(q > 0, x[:, 2], x[:, 1]); p = np.where(np.isfinite(p), p, c_); E = E + q * (p - c_); L += np.abs(q) * p
            prima = np.repeat(np.r_[e[t0 - 1] if t0 > a else z["capitale"], e[t0:t0 + 23]], 60); i = int(np.argmin(E / L)); R.append((str(np.datetime64(int(g + d["t0"]), "D")), round(float(E.min() / prima[E.argmin()] - 1) * 100, 1), round(float(L[i] / E[i]), 2), round(float(E[i] / L[i]) * 100, 1)))
        R = pd.DataFrame(R, columns=["giorno", "dentro l'ora, % del conto", "valore posizioni / conto", "conto / valore posizioni, %"]).sort_values("conto / valore posizioni, %"); print(k, "monete-giorno senza minuti", senza, "su", tot); print(R.head(8).to_string(index=False)); print("esposizione massima a fine ora", round(float(z["es"][a:].max()), 2), flush=True)


def stop():
    for k in "AB":
        z = corri(k); tr = z["tr"]; og = m.RICETTE[k]["ogni"]; op, hi = z["op"], d["hi"]; R = []; eq = z["eq"]
        for t, j, dq, px, _, e in tr:
            t, j = int(t), int(j)
            if dq <= 0 or not np.isfinite(hi[t, j]): continue
            r = op[t - t % og if og > 1 else t, j]; r = op[t, j] if og == 1 else r
            if not np.isfinite(r) or abs(px / (max(r * 1.3, op[t, j]) * (1.0001 if d["nomi"][j] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 1.0002)) - 1) > 1e-9 or hi[t, j] < r * 1.3: continue
            x = minuti_di(j, t // 24 + d["t0"]); v = dict(data=str(np.datetime64(int(t // 24 + d["t0"]), "D")), ora=t % 24, moneta=d["nomi"][j], peso=dq * px / eq[t - 1])
            if x is not None:
                y = x[(t % 24) * 60:(t % 24) * 60 + 60]; i = np.flatnonzero(y[:, 1] >= r * 1.3)
                if len(i): i = i[0]; v.update(chiusura=y[i, 3] / px - 1, dopo=(x[min((t % 24) * 60 + i + 1, 1439), 0]) / px - 1, massimo=y[i, 1] / px - 1)
            R.append(v)
        R = pd.DataFrame(R); q = R.dropna(); R["anno"] = R.data.str[:4]
        print(k, "stop", len(R), "con i minuti", len(q), "per anno", R.anno.value_counts().sort_index().to_dict(), "| prezzo in piu' (media): chiusura del minuto", round(q.chiusura.mean() * 100, 2), "% apertura del minuto dopo", round(q.dopo.mean() * 100, 2), "% massimo del minuto", round(q.massimo.mean() * 100, 2), "%, il peggiore", round(q.dopo.max() * 100, 1), "| costo in piu' sul conto, somma in punti:", {y: round(float((x.peso * x.dopo).sum()) * 100, 2) for y, x in q.assign(anno=q.data.str[:4]).groupby("anno")}, "al massimo", {y: round(float((x.peso * x.massimo).sum()) * 100, 2) for y, x in q.assign(anno=q.data.str[:4]).groupby("anno")}, flush=True)


def caso():
    rng = np.random.default_rng(383); n = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    for k in "AB":
        r = m.RICETTE[k]; A = voto_atteso(r); S = []
        for _ in range(n):                                     # ogni giorno le previsioni passano a monete a caso fra quelle del giorno
            B = np.full_like(A, np.nan)
            for g in np.unique(righe // 24):
                s = np.flatnonzero(righe // 24 == g) if False else slice(*np.searchsorted(righe, [g * 24, g * 24 + 24])); u = np.flatnonzero(idx[s][0] >= 0) if idx[s].shape[0] else []
                if len(u): B[s, :][:, u]; X = A[s]; X2 = X.copy(); X2[:, u] = X[:, rng.permutation(u)]; B[s] = X2
            z = corri(k, B); g = pd.Series(z["gg"]); S.append((sum(anni(z).values()), anni(z)[2023], anni(z)[2024]))
        S = np.array(S); z = corri(k); print(k, n, "giri a caso: somma 2021-2024 mediana", np.median(S[:, 0]).round(0), "massimo", S[:, 0].max().round(0), "vera", sum(anni(z).values()), "| 2023 max", S[:, 1].max().round(0), "2024 max", S[:, 2].max().round(0), flush=True)


def vivo():
    for k in "AB":
        z = corri(k); tr = z["tr"]; t = pd.Series(1, index=tr[:, 0].astype(int)).groupby(level=0).sum(); y = pd.to_datetime((np.asarray(t.index) // 24 + d["t0"]), unit="D").year; q = pd.Series(np.abs(tr[:, 2] * tr[:, 3]) / z["eq"][np.maximum(tr[:, 0].astype(int) - 1, z["a"])], index=pd.to_datetime(tr[:, 0] // 24 + d["t0"], unit="D").year)
        for a in (2023, 2024): h = t[np.asarray(y == a)]; print(k, a, "ordini al giorno", round(float(h.sum()) / 365, 1), "per decisione: mediana", int(h.median()), "90%", int(h.quantile(.9)), "massimo", int(h.max()), "| valore di un ordine in % del conto: mediana", round(float(q[q.index == a].median()) * 100, 1), "90%", round(float(q[q.index == a].quantile(.9)) * 100, 1), "massimo", round(float(q[q.index == a].max()) * 100, 1), "| sotto 5 USDT con 1.000:", round(float((q[q.index == a] < .005).mean()), 4), "| giro al giorno", round(float(q[q.index == a].sum()) / 365, 2), flush=True)
    g = d["G"] - 1; a = g - 75; e = dict(d, G=g + 1 - a, H=(g + 1 - a) * 24, t0=d["t0"] + a)
    for x in ("op", "hi", "lo", "cl", "pr"): e[x] = d[x][a * 24:(g + 1) * 24]
    for x in ("qv", "tb", "dc", "vs"): e[x] = d[x][a:g + 1]
    e["fu"] = d["fu"][a * 24:(g + 1) * 24 + 1]; t = time.time(); V = m.universo(e); o = m.segnali(e, V, np.array([75 * 24 + 1])); print("segnali di un'ora dagli ultimi 75 giorni:", round(time.time() - t, 1), "s")


def severo():
    """Le ipotesi cattive tutte insieme: entrata in ritardo, costo doppio, tetto al volume, conto da 10.000, senza i cinque giorni migliori di ogni anno."""
    z_ = np.load(os.path.join(D, "dopo.npz")); op = d["op"].astype(np.float64); pr = lambda mm: np.where(np.isfinite(z_[f"m{mm}"]) & np.isfinite(op), z_[f"m{mm}"].astype(np.float64), op)
    for k in "AB":
        for nome, kw in {"1 minuto, 0,03%": dict(prezzi=pr(1), scarto_x=1.5), "2 minuti, 0,04%": dict(prezzi=pr(2), scarto_x=2.), "2 minuti, 0,05%, 10.000": dict(prezzi=pr(2), scarto_x=2.5, capitale=10000.), "5 minuti, 0,05%": dict(prezzi=pr(5), scarto_x=2.5), "5 minuti, 0,10%": dict(prezzi=pr(5), scarto_x=5.), "tetto 0,5% del volume": dict(capienza=.005), "tetto 0,5% e 2 minuti, 0,04%": dict(capienza=.005, prezzi=pr(2), scarto_x=2.)}.items(): riga(f"{k} {nome}", corri(k, **kw), True)
        for mm in (1, 2, 5):
            a, b = 2., 40.; p = pr(mm)
            for _ in range(11):
                h = (a + b) / 2; a, b = (h, b) if min(composti(corri(k, scarto_x=h / 2, prezzi=p)).values()) > 0 else (a, h)
            print(f"{k} dopo {mm} minuti: ogni anno in guadagno fino a uno scarto di {a / 100:.3f}%", flush=True)
        for y in ANNI: z = corri(k, dal=f"{y}-01-01", al=f"{y}-12-31"); riga(f"{k} conto nuovo nel {y}", z)
        g = pd.Series(corri(k)["gg"]); z = corri(k); g = pd.Series(z["gg"], index=pd.to_datetime(z["giorni"], unit="D")); print(k, "senza i 5 giorni migliori di ogni anno:", {y: round(float(x.sum() - x.nlargest(5).sum()) * 100, 1) for y, x in g.groupby(g.index.year)}, "mesi:", (g.add(1).groupby(g.index.to_period("M")).prod() - 1).mul(100).round(0).astype(int).tolist()[24:], flush=True)


def capienza():
    """Un conto nuovo nel 2023 e nel 2024, di grandezze diverse, mai oltre una parte del volume mediano di un giorno per moneta."""
    for k in "AB":
        for q in (.005, .0005):
            for cap in (1e3, 1e4, 1e5, 1e6): print(k, f"mai oltre {q:.2%} del volume del giorno, conto {cap:,.0f}:", {y: list(anni(corri(k, dal=f"{y}-01-01", al=f"{y}-12-31", capitale=cap, capienza=q)).values())[0] for y in (2023, 2024)}, flush=True)


t = time.time(); globals()[cosa](); print(f"[{dati} {cosa}] {time.time() - t:.0f}s")

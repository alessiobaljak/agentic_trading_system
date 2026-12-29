"""Prova 214 (REGOLE.md, AMBIGUITA.md): vicini di casa. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_214.prova controlli | versioni | rimescolato [giri]"""
import json, sys, warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as CO
from stock.ricerca.prova_214 import dati as X
from stock.ricerca.vault import controlla_serie

RIS = Path(__file__).with_name("risultati"); SEME = 214
SEC, FINRA, PRESTITO = 20.60e-6, 0.000166, 0.03
_D = {}


def carica():
    if _D: return _D
    cal = X.calendario().index; C = pd.read_parquet(X.D / "chiusure.parquet"); CR = pd.read_parquet(X.D / "grezze.parquet")[C.columns]; u = pd.read_parquet(X.D / "universo.parquet")
    controlla_serie(C); A = C.to_numpy("float64"); R = CR.to_numpy("float64"); col = {c: i for i, c in enumerate(C.columns)}
    per = cal.to_period("M"); mesi = sorted(u.mese.unique())
    spy = X.calendario().Close.to_numpy("float64")
    ultimo = {m: np.flatnonzero(per == m)[-1] for m in per.unique()}; primo = {m: np.flatnonzero(per == m)[0] for m in per.unique()}
    M = []
    for m in mesi:
        x = u[u.mese == m]; j = x.sim.map(col).to_numpy(); g = ultimo[m]
        if m - 1 in ultimo: base = A[ultimo[m - 1], j]
        else:
            w = A[: g + 1, j]; base = w[np.isfinite(w).argmax(0), np.arange(len(j))]
        ret = A[g, j] / base - 1
        buco = buchi(A[max(0, g - 25): g + 1, j]); ret[buco] = np.nan
        e = primo[m + 1]
        M.append(dict(m=m, j=j, ret=ret, zona=pd.factorize(x.zona, sort=True)[0], ff=pd.factorize(x.ff, sort=True)[0], cik=x.cik.to_numpy(), posto=x.posto.to_numpy(), e=e))
    # finestre di tenuta: prezzi fermi all'ultimo valore dopo un buco oltre 10 sedute
    fine = [M[i + 1]["e"] if i + 1 < len(M) else len(cal) - 1 for i in range(len(M))]
    _D.update(cal=cal, A=A, R=R, M=M, fine=fine, spy=spy, col=list(C.columns), UR=pd.DataFrame(R).ffill().to_numpy(), U=pd.DataFrame(A).ffill().to_numpy())
    return _D


def buchi(w):
    """Colonne con un buco di oltre 10 sedute fra due prezzi nella finestra."""
    n = np.zeros(w.shape[1], int); visto = np.zeros(w.shape[1], bool); rotto = np.zeros(w.shape[1], bool)
    for r in np.isfinite(w):
        rotto |= r & visto & (n > 10); visto |= r; n = np.where(r, 0, n + 1)
    return rotto


def segnale(d, zona):
    """Media del rendimento dei vicini (stessa zona, settore diverso, almeno 5) meno la media dell'universo."""
    ok = np.isfinite(d["ret"]); r = np.where(ok, d["ret"], 0.0); nz = zona.max() + 1; nf = d["ff"].max() + 1; k = zona * nf + d["ff"]
    sz = np.bincount(zona, r, nz); cz = np.bincount(zona, ok, nz); sk = np.bincount(k, r, nz * nf); ck = np.bincount(k, ok, nz * nf)
    n = cz[zona] - ck[k]
    return np.where(n >= 5, (sz[zona] - sk[k]) / np.maximum(n, 1) - r[ok].mean(), np.nan)


def scelte(d, s):
    D = _D; ok = np.isfinite(s) & np.isfinite(D["A"][d["e"], d["j"]]); i = np.flatnonzero(ok); o = i[np.lexsort((d["cik"][i], -s[i]))]; q = len(o) // 5
    return o[:q], o[::-1][:q], len(o)


def finestra(j, a, b):
    """Prezzi dei titoli j dall'entrata a all'uscita b, fermi all'ultimo valore dopo un titolo sparito o un buco oltre 10 sedute."""
    w = _D["A"][a: b + 1][:, j].copy(); f = np.isfinite(w)
    if not f.all():
        for c in np.flatnonzero(~f.all(0)):
            n = 0
            for t in range(len(w)):
                if f[t, c]: n = 0
                else:
                    n += 1
                    if n > 10: w[t:, c] = np.nan; break
        for t in range(1, len(w)): w[t] = np.where(np.isfinite(w[t]), w[t], w[t - 1])
    return w


def simula(zone, corti, dettagli=False):
    """zone: per ogni mese il vettore delle zone. corti: True = V1, False = V2."""
    D = _D; cal = D["cal"]; M = D["M"]; spy = D["spy"]; e0 = M[0]["e"]; n = len(D["col"])
    V = np.full(len(cal), np.nan); eq = 1.0
    pos = np.zeros(n); spyv = 0.0; tasso = np.full(n, 0.0005); cassa = 1.0
    info = dict(giro=[], spese=0.0, prestito=0.0, margine=0, lunghi=[], corti=[], segnale=[], pl=0.0, ps=0.0)
    giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    for k, d in enumerate(M):
        a, b = d["e"], D["fine"][k]; L, S, ns = scelte(d, segnale(d, zone[k])); S = S if corti else S[:0]
        tgt = np.zeros(n); tgt[d["j"][L]] = 0.3 * eq / len(L)
        if len(S): tgt[d["j"][S]] = -0.3 * eq / len(S)
        tasso[d["j"]] = np.where(d["posto"] < 100, 0.0002, 0.0005)
        dv = tgt - pos; ds = 0.7 * eq - spyv
        vend = np.where(dv < 0, -dv, 0.0); nz = np.flatnonzero(vend)
        costo = float(np.abs(dv) @ tasso) + 0.0002 * abs(ds) + SEC * (vend.sum() + max(-ds, 0)) + FINRA * float((vend[nz] / D["UR"][a, nz]).sum()) + FINRA * max(-ds, 0) / spy[a]
        cassa -= dv.sum() + ds + costo; pos = tgt; spyv = 0.7 * eq; info["spese"] += costo / eq; info["giro"].append(float(np.abs(dv).sum() / eq))
        if k: V[a] = eq - costo
        h = np.flatnonzero(pos); w = finestra(h, a, b); rel = w / w[0]; val = rel * pos[h]; sp = spyv * spy[a: b + 1] / spy[a]
        corto = pos[h] < 0; sval = -val[:, corto].sum(1)
        borsa = np.r_[0.0, np.cumsum(sval[:-1] * PRESTITO * giorni[a + 1: b + 1] / 360)]
        tot = cassa - (0 if k else 0) + val.sum(1) + sp - borsa
        V[a + 1: b + 1] = tot[1:]
        nraw = -pos[h][corto] / D["UR"][a, h][corto]
        serve = 0.25 * (val[:, ~corto].sum(1) + sp) + np.maximum(-val[:, corto], 5 * nraw).sum(1)
        info["margine"] += int((tot < serve).sum()); info["prestito"] += float(borsa[-1] / eq)
        if dettagli:
            info["lunghi"].append(len(L)); info["corti"].append(len(S)); info["segnale"].append(ns)
            info["pl"] += float(val[-1, ~corto].sum() - pos[h][~corto].sum()) / eq; info["ps"] += float(val[-1, corto].sum() - pos[h][corto].sum()) / eq
        cassa -= borsa[-1]; eq = float(tot[-1]); pos = np.zeros(n); pos[h] = val[-1]; spyv = float(sp[-1])
    V = V[e0 + 1:]; assert np.isfinite(V).all()
    x = pd.Series(V / np.r_[1.0, V[:-1]] - 1, index=cal[e0 + 1:])
    return x, info


def serie_spy():
    D = _D; e0 = D["M"][0]["e"]
    return pd.Series(D["spy"], index=D["cal"]).pct_change().iloc[e0 + 1:]


def annuo(x): return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    q = np.r_[1.0, np.cumprod(1 + x.to_numpy())]; return float((q / np.maximum.accumulate(q) - 1).min())


def lettura(v1, v2, spy, cont):
    """Le condizioni 1, 2 e 3 (AMBIGUITA 12) per V1, con gli stessi numeri anche per V2."""
    ser = {"V1": v1, "V2": v2}; sh = [E.sharpe(x - cont) for x in ser.values()]; dif = {k: x - spy for k, x in ser.items()}; shd = [E.sharpe(x) for x in dif.values()]
    out = {}
    for k, x in ser.items():
        ex = E.esame(x, spy, contanti=cont, sharpe_versioni=sh, n_versioni=2); ed = E.esame(dif[k], sharpe_versioni=shd, n_versioni=2)
        m, iv = ex["misure"], ex["in_vigore"]; dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        shs = ex["confronto_spy"]["misure"]["sharpe"]
        p2 = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=shs + CO.soglia_sharpe(dentro, 2))
        a, s, dd, ds = annuo(x), annuo(spy), discesa(x), discesa(spy)
        out[k] = dict(annuo=a, annuo_spy=s, discesa=dd, discesa_spy=ds, cond1=bool(a > s and dd >= ds), prob_sharpe_con_sconto=float(p2), cond2=bool(p2 >= 0.8),
                      prob_differenza_con_sconto=float(ed["esame"]["sconto"]["probabilita"]), cond3=bool(ed["esame"]["sconto"]["probabilita"] >= 0.8),
                      sharpe_oltre_contanti=m["sharpe"], sharpe_spy=shs, prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
                      t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"], prob_non_fortuna=ex["esame"]["sconto"]["probabilita"],
                      esame_intero_motivi=ex["esame"]["motivi"], anni={int(y): float((1 + g).prod() - 1) for y, g in x.groupby(x.index.year)},
                      volatilita=float(x.std() * np.sqrt(252)), beta=float(np.cov(x, spy)[0, 1] / spy.var()))
    return out


def controlli():
    D = carica(); cal = D["cal"]; A = D["A"]; spy = pd.Series(D["spy"], index=cal)
    print("sedute", len(cal), cal[0].date(), cal[-1].date(), "| SPY per anno", {y: round(float(g.iloc[-1] / g.iloc[0] - 1), 3) for y, g in spy.groupby(cal.year)})
    r = D["U"][1:] / D["U"][:-1] - 1
    print("rendimenti giornalieri oltre +200%:", int((r > 2).sum()), "| sotto -70%:", int((r < -0.7).sum()), "su", int(np.isfinite(r).sum()))
    print("rendimento del mese mancante (quota)", round(float(np.mean([np.isnan(d["ret"]).mean() for d in D["M"]])), 4), "| senza barra all'entrata", round(float(np.mean([np.isnan(A[d["e"], d["j"]]).mean() for d in D["M"]])), 4))
    ns = [np.isfinite(segnale(d, d["zona"])).sum() for d in D["M"]]; print("titoli con segnale min/med/max", min(ns), int(np.median(ns)), max(ns))
    X_ = np.abs(r); t, j = np.unravel_index(np.nanargsort(np.where(np.isfinite(X_), -X_, np.inf), axis=None)[:8] if hasattr(np, "nanargsort") else np.argsort(np.where(np.isfinite(X_), -X_, np.inf), axis=None)[:8], r.shape)
    print("mosse più grandi:", [(D["col"][b].split("~")[0], str(cal[a + 1].date()), round(float(r[a, b]), 2)) for a, b in zip(t, j)])


def versioni():
    D = carica(); RIS.mkdir(exist_ok=True); zone = [d["zona"] for d in D["M"]]
    v1, i1 = simula(zone, True, True); v2, i2 = simula(zone, False, True); spy = serie_spy(); cont = contanti_giornalieri(spy.index)
    for x in (v1, v2, spy): controlla_serie(x)
    pd.DataFrame({"V1": v1, "V2": v2, "SPY": spy, "contanti": cont}).to_csv(RIS / "serie.csv.gz")
    L = lettura(v1, v2, spy, cont)
    info = {k: dict(spese_annue=i["spese"] / (len(v1) / 252), prestito_annuo=i["prestito"] / (len(v1) / 252), giro_medio=float(np.mean(i["giro"][1:])), sedute_sotto_margine=i["margine"], lunghi=float(np.mean(i["lunghi"])),
                    corti=float(np.mean(i["corti"])), con_segnale=float(np.mean(i["segnale"])), lunghi_annuo=i["pl"] / (len(v1) / 252), corti_annuo=i["ps"] / (len(v1) / 252)) for k, i in (("V1", i1), ("V2", i2))}
    json.dump(dict(lettura=L, info=info, giorni=len(v1), da=str(v1.index[0].date()), a=str(v1.index[-1].date())), open(RIS / "versioni.json", "w"), indent=1)
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"); f = Path(__file__).with_name("varianti.csv")
    righe = [dict(ora=ora, prova=214, versione=k, parametri="SPY 0,70; lungo 0,30 quinto alto" + ("; corto 0,30 quinto basso" if k == "V1" else ""), giorni=len(v1), seme=SEME,
                  **{c: round(L[k][c], 4) for c in ("annuo", "annuo_spy", "discesa", "discesa_spy", "sharpe_oltre_contanti", "sharpe_spy", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "t_robusto")},
                  cond1=L[k]["cond1"], cond2=L[k]["cond2"], cond3=L[k]["cond3"]) for k in ("V1", "V2")]
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    for k in L: print(k, {c: (round(v, 4) if isinstance(v, float) else v) for c, v in L[k].items() if c not in ("anni", "esame_intero_motivi")}); print(" anni", {y: round(v, 3) for y, v in L[k]["anni"].items()}, L[k]["esame_intero_motivi"])
    print("SPY anni", {int(y): round(float((1 + g).prod() - 1), 3) for y, g in spy.groupby(spy.index.year)}); print({k: {c: round(v, 4) for c, v in i.items()} for k, i in info.items()})


def giro(n):
    warnings.filterwarnings("ignore"); D = carica(); rng = np.random.default_rng([SEME, n]); zone = [d["zona"][rng.permutation(len(d["zona"]))] for d in D["M"]]
    v1, i1 = simula(zone, True); v2, _ = simula(zone, False); spy = serie_spy(); L = lettura(v1, v2, spy, contanti_giornalieri(spy.index))["V1"]
    return dict(giro=n, annuo=L["annuo"], discesa=L["discesa"], cond1=L["cond1"], cond2=L["cond2"], cond3=L["cond3"], prob2=L["prob_sharpe_con_sconto"], prob3=L["prob_differenza_con_sconto"], giro_medio=float(np.mean(i1["giro"][1:])))


def rimescolato(giri=1000):
    carica()
    with ProcessPoolExecutor(3) as p: R = pd.DataFrame(list(p.map(giro, range(giri), chunksize=5)))
    R.to_csv(RIS / "rimescolato.csv", index=False); V = json.load(open(RIS / "versioni.json"))["lettura"]["V1"]
    print("giri", len(R), "| cond1", int(R.cond1.sum()), "| cond 1+2+3", int((R.cond1 & R.cond2 & R.cond3).sum()), "| cond2", int(R.cond2.sum()), "cond3", int(R.cond3.sum()))
    print("annuo rimescolato 5/50/95", R.annuo.quantile([.05, .5, .95]).round(4).tolist(), "| V1 vero", round(V["annuo"], 4), "| quota giri sopra il vero", round(float((R.annuo >= V["annuo"]).mean()), 3))
    print("discesa rimescolata 5/50/95", R.discesa.quantile([.05, .5, .95]).round(4).tolist(), "| giro medio", round(float(R.giro_medio.mean()), 3))


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    if sys.argv[1] == "rimescolato": rimescolato(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
    else: {"controlli": controlli, "versioni": versioni}[sys.argv[1]]()

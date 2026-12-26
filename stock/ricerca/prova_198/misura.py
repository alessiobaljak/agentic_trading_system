"""Misura 198 (REGOLE.md): costo vero di entrata alle 15:58 e di uscita all'apertura sul piano gratuito. Uso: python3 -m stock.ricerca.prova_198.misura scarica | conto"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_197 import prova as P
from stock.ricerca.scarica_opzioni import chiedi
QUI = Path(__file__).parent; RIS = QUI / "risultati"; D = Q.DATI / "p198"; NY = "America/New_York"


def campione():
    F = []
    for et, fi in TAV.items():
        Z = prudente(pd.read_parquet(fi)); g = np.sort(Z.g.unique())
        for v in ("V0", "V1"): F.append(P.scegli(Z[Z.P1 * 1.01 <= 1500], *P.VERS[v])[["g", "sim", "lato"]].assign(v=v, et=et))
    F = pd.concat(F); F["dopo"] = F.g.map(dict(zip(sorted(F.g.unique())[:-1], sorted(F.g.unique())[1:]))); F = F[F.dopo.notna() & ~F.sim.str.contains("~")]; rng = np.random.default_rng(198); notti = []
    for a, x in F.groupby(F.g.dt.year): notti += list(rng.choice(np.sort(x.g.unique()), 10, replace=False))
    return F[F.g.isin(notti)]


def aste(sim, da, a):
    out = {}
    j = chiedi("v2/stocks/auctions", dict(symbols=",".join(sim), start=f"{da:%Y-%m-%d}", end=f"{a:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip"))
    for s, L in (j.get("auctions") or {}).items():
        for r in L:
            for k in ("o", "c"):
                y = [x for x in (r.get(k) or []) if x.get("p", 0) > 0 and (k == "o" or x["t"][:10] == r["d"])]
                if y: x = max(y, key=lambda z: z.get("s", 0)); out[(s, r["d"], k)] = (x["p"], pd.Timestamp(x["t"]))
    return out


def quota(sim, t, minuti=.5):
    """Prima quotazione valida da t in poi."""
    try: L = (chiedi(f"v2/stocks/{sim}/quotes", dict(start=t.isoformat(), end=(t + pd.Timedelta(minuti * 60, "s")).isoformat(), limit=50, feed="sip")).get("quotes") or [])
    except Exception as e: return (np.nan, np.nan, type(e).__name__)       # noqa: BLE001 - si conta fra le mancanti
    for x in L:
        if x["bp"] > 0 and x["ap"] > x["bp"] and x["ap"] / x["bp"] - 1 < .2: return (x["bp"], x["ap"], "")
    return (np.nan, np.nan, "non valida" if L else "vuota")


def uno(a):
    sim, g, dopo, A = a; r = dict(sim=sim, g=g); c, o = A.get((sim, f"{g:%Y-%m-%d}", "c")), A.get((sim, f"{dopo:%Y-%m-%d}", "o"))
    if not c or not o: return {**r, "nota": "senza asta"}
    if c[1].tz_convert(NY).hour < 15: return {**r, "nota": "seduta corta"}
    r.update(ch=c[0], ap=o[0], ritardo=(o[1].tz_convert(NY) - pd.Timestamp(f"{dopo:%Y-%m-%d} 09:30", tz=NY)).total_seconds())
    for k, t in (("entra", pd.Timestamp(f"{g:%Y-%m-%d} 15:58", tz=NY)), ("nove", pd.Timestamp(f"{dopo:%Y-%m-%d} 09:30", tz=NY) + pd.Timedelta(300, "ms")), ("asta", o[1] + pd.Timedelta(300, "ms")), ("minuto", o[1] + pd.Timedelta(60, "s"))): r[k + "_b"], r[k + "_a"], r[k + "_n"] = quota(sim, t.tz_convert("UTC"))
    return r


def scarica():
    D.mkdir(parents=True, exist_ok=True); F = campione(); F.to_parquet(D / "campione.parquet"); t0 = time.time()
    for g, x in F.groupby("g"):
        f = D / f"{g:%Y%m%d}.parquet"
        if f.exists(): continue
        S = sorted(x.sim.unique()); dopo = x.dopo.iloc[0]; A = aste(S, g, dopo)
        with ThreadPoolExecutor(4) as ex: R = pd.DataFrame(list(ex.map(uno, [(s, g, dopo, A) for s in S])))
        R.to_parquet(f); print(g.date(), len(R), "buone", int(R.get("asta_b", pd.Series(dtype=float)).notna().sum()), round(time.time() - t0), flush=True)
    print("FINITO", flush=True)


def conto_():
    F = pd.read_parquet(D / "campione.parquet"); R = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("2*.parquet"))]); x = F.merge(R, on=["sim", "g"]); print("righe", len(x), "note", R.get("nota", pd.Series(dtype=str)).value_counts().to_dict(), {k: R[k + "_n"].value_counts().to_dict() for k in ("entra", "nove", "asta", "minuto")}); print("ritardo dell'asta d'apertura, secondi:", R.ritardo.describe(percentiles=[.1, .5, .9]).round(1).to_dict())
    x["entra"] = np.where(x.lato > 0, x.entra_a / x.ch - 1, 1 - x.entra_b / x.ch)
    for k in ("nove", "asta", "minuto"): x[k] = np.where(x.lato > 0, 1 - x[k + "_b"] / x.ap, x[k + "_a"] / x.ap - 1); x[k + "_f"] = (x[k + "_a"] - x[k + "_b"]) / (x[k + "_a"] + x[k + "_b"])
    x["entra_f"] = (x.entra_a - x.entra_b) / (x.entra_a + x.entra_b); V = ["entra", "nove", "asta", "minuto"]; T = {}
    for v, y in x.groupby("v"):
        m = y.groupby("g")[V].mean(); T[v] = pd.DataFrame({"media %": 100 * m.mean(), "errore": 100 * m.sem(), "mediana": 100 * y[V].median(), "mezza forbice media": 100 * pd.Series({k: y[k + "_f"].mean() for k in V}), "comprati": 100 * y[y.lato > 0][V].mean(), "venduti": 100 * y[y.lato < 0][V].mean()}); print(v); print(T[v].round(3).to_string())
    a = 100 * x[x.v == "V0"].groupby(x.g.dt.year)[V].mean(); print("V0 per anno, media %"); print(a.round(3).to_string()); pd.concat(T).to_csv(RIS / "costi.csv"); a.to_csv(RIS / "costi_per_anno.csv"); x.drop(columns=[c for c in x if c.endswith("_n")]).to_csv(RIS / "righe.csv.gz", index=False); R = {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, fi in TAV.items():
        Z = prudente(pd.read_parquet(fi)); w = spy.reindex(np.sort(Z.g.unique())).dropna(); Z = Z[Z.g.isin(w.index)]; R[et, "SPY"] = {"annuo": P.ann(w), "discesa": P.dis(w)}
        for v in ("V0", "V1"):
            n, nt = P.VERS[v]
            for k in ("prezzo ufficiale", "nove", "asta", "minuto"):
                for q in (1, .5):
                    e, u = q * T[v].loc["entra", "media %"] / 100, 0 if k == "prezzo ufficiale" else q * T[v].loc[k, "media %"] / 100; s, _ = P.serie(Z, n, nt, K=1e4, entra=e, esce=u, per_azione=0); R[et, f"{v}, uscita {k}, costo x{q:g}"] = {"annuo": P.ann(s), "discesa": P.dis(s)}
    R = pd.DataFrame(R).T; R.to_csv(RIS / "conto.csv"); print(R.unstack(0).round(1).to_string())


if __name__ == "__main__": scarica() if sys.argv[1] == "scarica" else conto_()

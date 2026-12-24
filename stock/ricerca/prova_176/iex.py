"""Si puo' decidere davvero alle 15:45 con il piano gratuito? I prezzi in diretta gratuiti sono solo quelli della borsa IEX. Si rifa' il 2025-2026 di T5 con P1 di IEX (15:30-15:44, ultimo prezzo medio per minuto) al posto di
quello di tutte le borse: stessi modelli, stesse aste. Uso: python3 -m stock.ricerca.prova_176.iex scarica | conto"""
import glob, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.scarica_opzioni import chiedi, NY
from stock.ricerca.scarica_chiuso_aste import CORTE
from stock.ricerca.prova_176.prova import finestre
DATI = Q.DATI; CART = DATI / "iex"


def scarica():
    CART.mkdir(exist_ok=True); t0 = time.time(); L = []
    for n in (175, 176):
        z = pd.read_parquet(DATI / f"p{n}_chiuso.parquet", columns=["g", "sim"]); z = z[z.g >= "2025-01-01"]; L += [(n, g, sorted(x.sim)) for g, x in z.groupby("g")]
    def uno(a):
        n, g, S = a; f = CART / f"{n}_{g:%Y-%m-%d}.parquet"
        if f.exists(): return
        h = 12 if str(g.date()) in CORTE else 15; da, fi = (pd.Timestamp(f"{g:%Y-%m-%d} {h}:{m}", tz=NY).isoformat() for m in ("30", "44")); R, tok = [], None
        while True:
            p = dict(symbols=",".join(S), timeframe="1Min", start=da, end=fi, limit=10000, adjustment="raw", feed="iex", **({"page_token": tok} if tok else {})); j = chiedi("v2/stocks/bars", p)
            for s, B in (j.get("bars") or {}).items(): R += [(s, pd.Timestamp(x["t"]).minute, x["vw"], x["v"]) for x in B]
            tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["sim", "m", "vw", "v"]).to_parquet(f)
    with ThreadPoolExecutor(6) as ex:
        for k, _ in enumerate(ex.map(uno, L)):
            if k % 100 == 0: print(k, len(L), round(time.time() - t0), flush=True)
    print("fatto")


def conto():
    import joblib
    pd.set_option("display.width", 240, "display.max_columns", 30); R = {}; S = {}
    for n, nome in ((175, "grandi"), (176, "medie")):
        Z = pd.read_parquet(DATI / f"p{n}_chiuso.parquet"); Z = Z[Z.g >= "2025-01-02"].reset_index(drop=True); P = []
        for g in Z.g.unique():
            d = pd.read_parquet(CART / f"{n}_{pd.Timestamp(g):%Y-%m-%d}.parquet"); d = d.sort_values("m"); a = d[d.m >= 40].assign(pv=lambda x: x.vw * x.v).groupby("sim")[["pv", "v"]].sum(); p = (a.pv / a.v).reindex(d.sim.unique()); p = p.fillna(d.groupby("sim").vw.last()); P.append(pd.DataFrame({"g": g, "sim": p.index, "Pi": p.to_numpy()}))
        Z = Z.merge(pd.concat(P), on=["g", "sim"], how="left"); s = Z.Pi / Z.P1 - 1; print(nome, "con prezzo IEX", round(Z.Pi.notna().mean(), 3), "scarto mediano pb", round(1e4 * s.abs().median(), 1), "90esimo", round(1e4 * s.abs().quantile(.9), 1))
        w = Z[Z.Pi.notna()].copy(); posto = lambda x: x.groupby(w.g).rank(pct=True) - .5; giu0 = w.giu.copy()
        # si rifanno i dati d'ingresso che usano P1: oggi (contro l'asta d'apertura vera), variazione da ieri, mosse a 15 e 30 minuti, posto del prezzo
        mi = pd.MultiIndex.from_frame(w[["g", "sim"]]); V = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ap"]) for k in ("aste500", "aste500c", "aste1500", "aste1500c") for f in glob.glob(str(DATI / k / "*.parquet"))]); V = V[V.g >= "2025-01-01"].drop_duplicates(["g", "sim"]).set_index(["g", "sim"]).ap
        q = finestre("quartic" if n == 175 else "quarti_1500c", {15: (28, 29, 1), 30: (13, 14, 1)}); w["oggi"] = posto(pd.Series(w.Pi.to_numpy() / V.reindex(mi).to_numpy() - 1, index=w.index)); w["giu"] = (1 + giu0) * w.Pi / w.P1 - 1; w["giu_r"] = posto(w.giu); w["prezzo"] = posto(w.Pi); w["T"] = 0.0; Z["T0"] = 0.0
        for k in (15, 30): w[f"q{k}"] = posto(pd.Series(-(w.Pi.to_numpy() / q[k].stack().reindex(mi).to_numpy() - 1), index=w.index)).fillna(0)
        for a in (2025, 2026): L = joblib.load(DATI / "p176" / f"m_{a}.joblib"); r = w.g.dt.year == a; w.loc[r, "T"] = sum(m.predict(w.loc[r, T.F].astype("float32")) for m in L) / 5
        for a in (2025, 2026): L = joblib.load(DATI / "p176" / f"m_{a}.joblib"); r = Z.g.dt.year == a; Z.loc[r, "T0"] = sum(m.predict(Z.loc[r, T.F].astype("float32")) for m in L) / 5
        for k, z, c in (("tutte le borse", Z, "T0"), ("solo IEX", w, "T")): x = Q.rend(Q.posizioni(z, z[c], 25), 25); R[f"{nome}, {k}"] = {**Q.riga(x), **{str(y): round(100 * v, 1) for y, v in x.groupby(x.index.year).sum().items()}}; S[(nome, k)] = x
    for k in ("tutte le borse", "solo IEX"): x = (S[("grandi", k)] + S[("medie", k)]).dropna() / 2; R[f"meta' e meta', {k}"] = {**Q.riga(x), **{str(y): round(100 * v, 1) for y, v in x.groupby(x.index.year).sum().items()}}
    R = pd.DataFrame(R).T; R.to_csv(Path(__file__).with_name("risultati") / "iex_chiuso.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())


if __name__ == "__main__": {"scarica": scarica, "conto": conto}[sys.argv[1]]()

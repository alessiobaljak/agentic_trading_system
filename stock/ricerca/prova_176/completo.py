"""Controllo chiesto dal revisore: il 2025-2026 della V2 con le societa' che mancavano dall'elenco (uscite dalla borsa, cambi di nome), dall'elenco completo della prova 140.
Stessi modelli, stesse regole: cambia solo l'universo. Uso: python3 -m stock.ricerca.prova_176.completo elenco | scarica | conto"""
import glob, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, scarica_aste, scarica_grezze
from stock.ricerca.scarica_opzioni import chiedi, NY
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
DATI, RIS = Q.DATI, Path(__file__).with_name("risultati"); E = DATI / "p176_mancanti.csv"; C = DATI / "p176x"
FONDO = re.compile(r"\bETF|\bETN|\bFund\b|iShares|ProShares|Direxion|SPDR|Vanguard|Invesco|WisdomTree|VanEck|Global X|First Trust|Grayscale|Bitwise|\bShares\b.*\bTrust\b|\bTrust Shares|T-Rex|GraniteShares|Defiance|YieldMax|Roundhill|Tradr|Leverage Shares|2X |3X |Bitcoin Trust|Ether|Preferred|Depositary Shares|Notes|Warrant|Rights?\b|Units?\b|When.?Issued|Schwab .* (Bond|Equity)", re.I)


def elenco():
    import requests
    from stock.ricerca.prova_140 import comune as co
    N = {}
    for s in ("inactive", "active"):
        for x in requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status=s, asset_class="us_equity"), timeout=90).json(): N[x["symbol"]] = x["name"]
    a = pd.concat([pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"vw": [""]}) for f in glob.glob(str(co.QUI / "dati_chiuso" / "mensili_noti*.csv.gz"))]); a["dol"] = a.v * a.vw.fillna(a.c); a["m"] = pd.to_datetime(a["data"]).dt.to_period("M"); a = a[a.c >= 5].groupby(["simbolo", "m"]).dol.max().reset_index()
    o = co.mensili_vecchi("chiuso"); o["m"] = o.ora.dt.to_period("M"); o["dol"] = o.Volume * o.PrezzoMedio.fillna(o.Close); o = o[o.m >= "2024-11"]; u = pd.read_csv(DATI / "univ_chiuso.csv", dtype={"simbolo": str}, keep_default_na=False)
    lim = {n: o.groupby("m").dol.apply(lambda s: s.nlargest(n).min()) for n in (500, 1500)}; a = a[a.dol >= a.m.map(lim[1500]).fillna(1e18)]; ha = o[["simbolo", "m"]].assign(c=1); a = a.merge(ha, on=["simbolo", "m"], how="left"); a = a[a.c.isna()]; a["nome"] = a.simbolo.map(N).fillna("?")
    a["fondo"] = a.nome.str.contains(FONDO); b = a[~a.fondo & a.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")].copy(); b["mese"] = (b.m + 1).dt.to_timestamp(); b["gruppo"] = np.where(b.dol >= b.m.map(lim[500]), 500, 1500); b = b[b.mese <= "2026-12-01"]
    b[["mese", "simbolo", "gruppo", "dol", "nome"]].to_csv(E, index=False); print("mancanti:", b.simbolo.nunique(), "titoli,", len(b), "titoli-mese;", b.groupby("gruppo").size().to_dict()); print(b.sort_values("dol", ascending=False).drop_duplicates("simbolo")[["simbolo", "nome"]].head(40).to_string()); (DATI / "p176x.txt").write_text("\n".join(sorted(b.simbolo.unique())))


def scarica():
    b = pd.read_csv(E, dtype={"simbolo": str}, keep_default_na=False, parse_dates=["mese"]); S = sorted(b.simbolo.unique()); C.mkdir(exist_ok=True); f = str(DATI / "p176x.txt"); scarica_grezze.main(f, "2023-09-01", "2026-12-12", "grezze1500x"); R = []
    for i in range(0, len(S), 50):
        tok = None
        while True:
            j = chiedi("v2/stocks/bars", dict(symbols=",".join(S[i:i + 50]), timeframe="1Day", start="2023-09-01", end="2026-12-12", limit=10000, adjustment="all", feed="sip", **({"page_token": tok} if tok else {})))
            for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["o"], x["c"], x["v"]) for x in L]
            tok = j.get("next_page_token")
            if not tok: break
    pd.DataFrame(R, columns=["simbolo", "ora", "Open", "Close", "Volume"]).to_parquet(C / "giorni.parquet"); print("giorni", len(R), flush=True); scarica_aste.main(f, "2023-12-01", "2026-12-12", "aste1500x")
    from stock.ricerca.scarica_chiuso_aste import CORTE
    G = [pd.Timestamp(Path(x).stem) for x in sorted(glob.glob(str(DATI / "ore1545c" / "*.parquet")))]
    def uno(a):
        g, k, h1, h2 = a; dest = C / f"{k}_{g:%Y-%m-%d}.parquet"; s = sorted(b.simbolo[b.mese == g.to_period("M").to_timestamp()])
        if dest.exists() or not s: return
        d3 = pd.Timedelta(hours=3 if str(g.date()) in CORTE else 0); j = chiedi("v2/stocks/bars", dict(symbols=",".join(s), timeframe="1Min", start=(pd.Timestamp(f"{g:%Y-%m-%d} {h1}", tz=NY) - d3).isoformat(), end=(pd.Timestamp(f"{g:%Y-%m-%d} {h2}", tz=NY) - d3).isoformat(), limit=10000, adjustment="raw", feed="sip"))
        pd.DataFrame([(x, pd.Timestamp(y["t"]).minute, y["vw"], y["v"]) for x, L in (j.get("bars") or {}).items() for y in L], columns=["sim", "min", "vw", "v"]).to_parquet(dest)
    with ThreadPoolExecutor(6) as ex: list(ex.map(uno, [(g, *z) for g in G for z in (("p1", "15:40", "15:44"), ("q", "15:13", "15:29"))]))
    print("fatto", flush=True)


def conto():
    from stock.ricerca import chiuso_gruppo1 as cg, dati_comuni as dc
    from stock.ricerca.prova_170 import prova as M0
    from stock.ricerca.prova_176 import insieme as I, prova as P6
    import joblib
    b = pd.read_csv(E, dtype={"simbolo": str}, keep_default_na=False, parse_dates=["mese"]); g2 = P6.gruppo("chiuso").assign(gruppo=1500); g1 = pd.read_csv(DATI / "univ_chiuso.csv", dtype={"simbolo": str}, keep_default_na=False).assign(gruppo=500); u0 = pd.concat([g1, g2]); u0["mese"] = pd.to_datetime(u0.mese); u0["nuovo"] = False; u = pd.concat([u0, b[["mese", "simbolo", "gruppo"]].assign(nuovo=True)]).drop_duplicates(["mese", "simbolo"])
    d5 = dc.giornalieri_universo(500).rename(columns={}); d5 = d5[["simbolo", "ora", "Open", "Close", "Volume"]]; d5["ora"] = pd.to_datetime(d5.ora); d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p176" / "g_*.parquet")))] + [pd.read_parquet(C / "giorni.parquet")]); d["ora"] = pd.to_datetime(d.ora); d = pd.concat([d5[d5.ora >= "2023-09-01"], d]); d = d[d.simbolo.isin(set(u.simbolo))].drop_duplicates(["ora", "simbolo"], keep="last")
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); spy = spy[spy.index >= "2023-09-01"]; K = spy.index; P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close", "Volume")}; col = P["Close"].columns; ix = dict(index=K, columns=col)
    G = aste.leggi_grezze(("grezze1500", "grezze1500c", "grezze500c", "grezze1500x")).reindex(**ix); A = aste.pannelli(P, ("aste1500", "aste500", "aste500c", "aste1500c", "aste1500x"), grezze=G)
    def fin(coppie, vecchie, nuovo):
        W = {k: [P6.finestre(v, {k: c})[k] for v in vecchie] for k, c in coppie.items()}
        for k, (x, y, n) in coppie.items():
            r = []
            for f in sorted(glob.glob(str(C / f"{nuovo}_*.parquet"))): z = pd.read_parquet(f); z = z[(z["min"] >= x) & (z["min"] <= y)]; z = z.assign(pv=z.vw.astype(float) * z.v).groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); z = z[z.n >= n]; r.append((z.pv / z.v).rename(pd.Timestamp(f[-18:-8])))
            W[k].append(pd.DataFrame(r))
        out = {}
        for k, L in W.items():
            m = L[0].reindex(**ix)
            for x in L[1:]: m = m.combine_first(x.reindex(**ix))
            out[k] = m
        return out
    P1 = fin({"p": (40, 44, 2)}, ("ore1545c", "ore1545_1500c"), "p1")["p"]; q = fin({15: (28, 29, 1), 30: (13, 14, 1)}, ("quartic", "quarti_1500c"), "q"); pre = Q.leggi1545().reindex(**ix); P1 = P1.combine_first(pre)
    R, S = {}, {}
    for nome, uu in (("elenco di prima", u0), ("elenco completo", u)):
        T_ = []
        for gr in (500, 1500):
            x = uu[uu.gruppo == gr]; ins = pd.DataFrame(False, **ix); me = K.to_period("M").to_timestamp()
            for m, y in x.groupby("mese"): ins.loc[me == m, [s for s in y.simbolo if s in col]] = True
            el = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); Z, _ = M0.pannello(P, spy, el, P1, A); Z = Z[Z.g >= "2025-01-10"].reset_index(drop=True); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D: D.stack().reindex(mi).to_numpy(); p = lambda v: v.groupby(Z.g).rank(pct=True) - .5
            Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
            for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k]) - 1), index=Z.index)).fillna(0)
            Z["yb"] = pr(A["notte_barre"].shift(-1)); T_.append(Z)
        Z = pd.concat(T_, ignore_index=True); Z["V2"] = 0.0
        for a in (2025, 2026): r = Z.g.dt.year == a; L = joblib.load(DATI / "p176" / f"v2_{a}.joblib"); Z.loc[r, "V2"] = sum(m.predict(Z.loc[r, T.F].to_numpy("float32")) for m in L) / 5
        Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0; Z[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "V2", "ch", "P1"]].to_parquet(C / f"tavola_{nome.split()[1]}.parquet"); f = Q.posizioni(Z, Z.V2, 25); s = Q.rend(f, 25); S[nome] = s; nu = set(b.simbolo) - set(u0.simbolo); h = f[f.sim.isin(nu)]; R[nome] = {**Q.riga(s), **{str(a): round(100 * v, 1) for a, v in s.groupby(s.index.year).sum().items()}, "titoli_giorno": len(Z) / Z.g.nunique(), "quota_nuovi": len(h) / len(f), "senza_prezzo_dopo": int(f.y.isna().sum())}
        if len(h): h = h.assign(r=h.lato * h.y.fillna(0)); print("posizioni nuove", len(h), "pb per lato", (1e4 * h.groupby("lato").r.mean()).round(1).to_dict()); print(h.reindex(h.r.abs().sort_values(ascending=False).index)[["g", "sim", "lato", "y"]].head(12).to_string())
        z = f[f.y.isna()]; print(nome, "in mano senza prezzo il giorno dopo:", z[["g", "sim", "lato"]].head(10).to_string() if len(z) else "nessuno")
    pd.set_option("display.width", 240, "display.max_columns", 30); R = pd.DataFrame(R).T; R.to_csv(RIS / "completo_chiuso.csv"); pd.DataFrame(S).to_csv(RIS / "serie_completo_chiuso.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())


if __name__ == "__main__": {"elenco": elenco, "scarica": scarica, "conto": conto}[sys.argv[1]]()

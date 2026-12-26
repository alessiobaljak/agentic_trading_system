"""Prova 199: barre al minuto del mattino dopo e ora dell'asta d'apertura per i titoli scelti; forbice alle 10:30 sulle notti della misura 198. Uso: python3 -m stock.ricerca.prova_199.scarica barre | forbice"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.scarica_opzioni import chiedi, NY
D = Q.DATI / "p199"


def pagine(percorso, chiave, par):
    tok = None
    while True:
        j = chiedi(percorso, {**par, **({"page_token": tok} if tok else {})}); yield j.get(chiave) or {}; tok = j.get("next_page_token")
        if not tok: return


def notte(a):
    g, dopo, sim = a; f = D / f"{g:%Y%m%d}.parquet"
    if f.exists(): return 0
    z = lambda h: pd.Timestamp(f"{dopo:%Y-%m-%d} {h}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"); R, O = [], {}
    for vecchi in (False, True):                                  # col segno ~ : simbolo di allora, letto alla data della notte; gli altri: simbolo di oggi
        mp = {s.split("~")[0]: s for s in sim if ("~" in s) == vecchi}
        if not mp: continue
        ex = {"asof": f"{dopo:%Y-%m-%d}"} if vecchi else {}; S = ",".join(sorted(mp))
        for p in pagine("v2/stocks/bars", "bars", dict(symbols=S, timeframe="1Min", start=z("09:30"), end=z("15:59"), limit=10000, adjustment="raw", feed="sip", **ex)):
            for s, L in p.items(): R += [(mp[s], x["t"], x["h"], x["l"], x["c"], x["vw"], x["v"]) for x in L]
        for p in pagine("v2/stocks/auctions", "auctions", dict(symbols=S, start=f"{dopo:%Y-%m-%d}", end=f"{dopo:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip", **ex)):
            for s, L in p.items():
                y = [x for r in L for x in (r.get("o") or []) if x.get("p", 0) > 0]
                if y: x = max(y, key=lambda q: q.get("s", 0)); O[mp[s]] = (x["p"], x["t"])
    b = pd.DataFrame(R, columns=["sim", "t", "h", "l", "c", "vw", "v"]); t = pd.to_datetime(b.t, utc=True).dt.tz_convert(NY); b["m"] = (t.dt.hour * 60 + t.dt.minute).astype("int16"); b = b.drop(columns="t").astype({c: "float32" for c in ("h", "l", "c", "vw", "v")}); b["sim"] = b.sim.astype("category")
    o = pd.DataFrame([(s, p, t) for s, (p, t) in O.items()], columns=["sim", "ap", "t"]); t = pd.to_datetime(o.t, utc=True, format="ISO8601").dt.tz_convert(NY); o["sec"] = t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second + t.dt.microsecond / 1e6 if len(o) else 0.0
    b.to_parquet(D / f"{g:%Y%m%d}.parziale"); o.drop(columns="t").to_parquet(D / f"{g:%Y%m%d}.aste"); (D / f"{g:%Y%m%d}.parziale").rename(f); return 1


def barre():
    D.mkdir(parents=True, exist_ok=True); A = []; sp = pd.read_csv(Q.DATI / "alpaca_SPY_1Day_2016-01-01_2026-12-12_all.csv.gz"); cal = pd.DatetimeIndex(pd.to_datetime(sp.iloc[:, 0], utc=True).dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()); dopo = dict(zip(cal, [*cal[1:], pd.Timestamp("2026-12-14")]))
    for et in ("sviluppo", "chiuso"): f = pd.read_parquet(Q.DATI / f"p199_scelte_{et}.parquet", columns=["g", "sim"]); A += [(g, dopo[g], sorted(x.sim)) for g, x in f.groupby("g")]
    assert cal[-1] == pd.Timestamp("2026-12-11") and dopo[pd.Timestamp("2024-12-31")] == pd.Timestamp("2025-01-02"), cal[-3:]
    t0 = time.time(); fatte = 0
    with ThreadPoolExecutor(5) as ex:
        for i, k in enumerate(ex.map(notte, A), 1):
            fatte += k
            if i % 100 == 0: print(i, len(A), "nuove", fatte, "secondi", round(time.time() - t0), flush=True)
    print("FINITO barre", len(A), flush=True)


def forbice():
    from stock.ricerca.prova_198.misura import quota
    F = pd.read_parquet(Q.DATI / "p198" / "campione.parquet"); F = F[F.v == "V0"][["g", "dopo", "sim", "lato"]]
    def uno(r): b, a, n = quota(r.sim, pd.Timestamp(f"{r.dopo:%Y-%m-%d} 10:30", tz=NY).tz_convert("UTC"), 1); return (r.g, r.sim, r.lato, b, a, n)
    with ThreadPoolExecutor(4) as ex: R = pd.DataFrame(list(ex.map(uno, F.itertuples())), columns=["g", "sim", "lato", "b", "a", "nota"])
    R["mezza"] = (R.a - R.b) / (R.a + R.b); R.to_parquet(Q.DATI / "p199_forbice.parquet"); m = R.groupby("g").mezza.mean(); print("FINITO forbice", len(R), "media", round(100 * m.mean(), 4), "errore", round(100 * m.sem(), 4), "mediana", round(100 * R.mezza.median(), 4), R.nota.value_counts().to_dict(), "per anno", (100 * R.groupby(R.g.dt.year).mezza.mean()).round(3).to_dict())


if __name__ == "__main__": {"barre": barre, "forbice": forbice}[sys.argv[1]]()

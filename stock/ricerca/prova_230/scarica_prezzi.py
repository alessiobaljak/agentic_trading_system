"""Barre giornaliere Alpaca per anno di segnali (asof = 31/12 dell'anno), grezze e aggiustate, e tabella simbolo-CUSIP dai «fails to deliver». Niente dopo il 2024."""
import re, sys, zipfile, time
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.simboli import simboli_noti

def ftd():
    f = DATI / "ftd.parquet"
    if f.exists(): return pd.read_parquet(f)
    P = []
    for z in sorted(FTD.glob("cnsfails*.zip")):
        with zipfile.ZipFile(z) as zz:
            x = pd.read_csv(zz.open(zz.namelist()[0]), sep="|", dtype=str, encoding="latin-1", quoting=3, on_bad_lines="skip", usecols=[0, 1, 2, 4])
        x.columns = ["g", "cusip", "sim", "nome"]; x = x.dropna(subset=["g", "cusip", "sim"]); x = x[x.g.str.fullmatch(r"20\d{6}")]
        x["mese"] = x.g.str[:6]; P.append(x.drop_duplicates(["mese", "sim", "cusip"], keep="last"))
    d = pd.concat(P); d["g"] = pd.to_datetime(d.g); d = d[d.g <= "2024-12-31"].sort_values("g").drop_duplicates(["mese", "sim", "cusip"], keep="last"); d.to_parquet(f, index=False); return d

def barre(sim, i, f, asof, agg):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), timeframe="1Day", start=i, end=f, limit=10000, adjustment=agg, feed="sip", asof=asof)
        if tok: p["page_token"] = tok
        try: j = chiedi("v2/stocks/bars", p)
        except RuntimeError as e:
            if str(e).startswith("400") and not tok:
                if len(sim) == 1: return []
                m = len(sim) // 2; return barre(sim[:m], i, f, asof, agg) + barre(sim[m:], i, f, asof, agg)
            raise
        for s, L in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["c"], b["v"], b.get("vw")) for b in L if b["v"] > 0]          # le barre a volume zero si buttano
        tok = j.get("next_page_token")
        if not tok: return R

if __name__ == "__main__":
    F = ftd(); noti = set(simboli_noti()); t0 = time.time()
    for Y in range(2016, 2025):
        out = DATI / "barre" / f"{Y}.parquet"
        if out.exists(): continue
        i = "2016-01-01" if Y == 2016 else f"{Y-1}-09-15"; f = min(f"{Y+1}-02-10", "2024-12-31"); asof = f"{Y}-12-31"
        extra = {s for s in F.sim[(F.g >= i) & (F.g <= f)].unique() if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", s)}
        S = sorted(noti | extra); G = [S[k:k + 100] for k in range(0, len(S), 100)]; T = {}
        for agg in ("raw", "all"):
            with ThreadPoolExecutor(4) as ex: R = [r for L in ex.map(lambda g: barre(g, i, f, asof, agg), G) for r in L]
            T[agg] = pd.DataFrame(R, columns=["sim", "g", "c", "v", "vw"])
        d = T["raw"].merge(T["all"][["sim", "g", "c"]].rename(columns={"c": "ca"}), on=["sim", "g"])
        d["g"] = pd.to_datetime(d.g); d = d[d.g <= "2024-12-31"]
        for k in ("c", "v", "vw", "ca"): d[k] = d[k].astype("float32" if k != "ca" else "float64")
        d.to_parquet(out, index=False); print(Y, "simboli chiesti", len(S), "con barre", d.sim.nunique(), "righe", len(d), "min", round((time.time() - t0) / 60, 1), flush=True)
    print("FINITO")

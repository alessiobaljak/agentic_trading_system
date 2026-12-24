"""Dati 2025-2026 per le prove con le aste ufficiali (162, 167, 168, 169): aste, prezzi 15:40-15:44 e finestra 9:20-9:35. Solo scarico: il calcolo resta chiuso
finché `vault.segna_apertura` non registra la prova. Uso: python3 -m stock.ricerca.scarica_chiuso_aste aste|1545|finestra"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from stock.ricerca import chiuso_gruppo1 as cg, dati_comuni as dc, scarica_aste
from stock.ricerca.scarica_opzioni import chiedi, NY
D = Path(__file__).with_name("dati"); FIN = "2026-12-23"
CORTE = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}


def universo():
    f = D / "univ_chiuso.csv"
    if not f.exists():
        cg.attiva(); u = dc.universo_mensile(500); u[pd.to_datetime(u.mese) >= "2024-12-01"].to_csv(f, index=False)
    return pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)


def finestra(a):
    g, S, h1, h2, dest = a[:5]; tf = a[5] if len(a) > 5 else "1Min"
    if dest.exists(): return
    da, fi = (pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in (h1, h2)); base = pd.Timestamp(da); m0 = int(h1[:2]) * 60 + int(h1[3:]); R, tok = [], None
    while True:
        p = dict(symbols=",".join(S), timeframe=tf, start=da, end=fi, limit=10000, adjustment="raw", feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p)
        for s, L in (j.get("bars") or {}).items(): R += [(s, int((pd.Timestamp(x["t"]) - base).total_seconds() // 60) + m0, x["vw"], x["v"], x["o"], x["l"], x["h"]) for x in L]
        tok = j.get("next_page_token")
        if not tok: break
    pd.DataFrame(R, columns=["sim", "min", "vw", "v", "o", "l", "h"]).to_parquet(dest)


if __name__ == "__main__":
    u = universo(); u["m"] = pd.to_datetime(u["mese"]).dt.to_period("M"); U = {m: sorted(x["simbolo"]) for m, x in u.groupby("m")}; print({str(k): len(v) for k, v in list(U.items())[-3:]})
    if sys.argv[1] == "aste":
        f = D / "univ_chiuso.txt"; f.write_text("\n".join(sorted(set(u["simbolo"])))); scarica_aste.main(str(f), "2024-12-20", FIN, "aste500c")
    elif sys.argv[1] == "sviluppo1559":              # sviluppo, prova 171: 15:50-15:59 (12:50-12:59 nelle sedute corte)
        from stock.ricerca.prova_162.scarica import CORTE as C0
        u = dc.universo_mensile(500); u["m"] = pd.to_datetime(u["mese"]).dt.to_period("M"); U = {m: sorted(x["simbolo"]) for m, x in u.groupby("m")}; c = D / "ore1559"; c.mkdir(parents=True, exist_ok=True); t0 = time.time()
        G = [g for g in pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True).index if pd.Timestamp("2016-02-01") <= g <= pd.Timestamp("2024-12-31") and g.to_period("M") in U]
        L = [(g, U[g.to_period("M")], *(("12:50", "12:59") if str(g.date()) in C0 else ("15:50", "15:59")), c / f"{g:%Y-%m-%d}.parquet") for g in G]
        with ThreadPoolExecutor(6) as ex:
            for n, _ in enumerate(ex.map(finestra, L)):
                if n % 100 == 0: print(n, len(L), round(time.time() - t0), flush=True)
        print("fatto", round(time.time() - t0))
    elif sys.argv[1] in ("p1_1500", "p1_1500c", "q_1500", "q_1500c"):       # prova 176: 15:40-15:44 (e 15:13-15:29) dei titoli dal 501 al 1.500
        from stock.ricerca.prova_162.scarica import CORTE as C0
        dev = not sys.argv[1].endswith("c"); q = sys.argv[1][0] == "q"; c = D / (("quarti_1500" if q else "ore1545_1500") + ("" if dev else "c")); c.mkdir(parents=True, exist_ok=True); t0 = time.time(); cor = set(C0) | CORTE
        if not dev: cg.attiva()
        per = lambda n: {m: set(x["simbolo"]) for m, x in (lambda v: v.assign(m=pd.to_datetime(v["mese"]).dt.to_period("M")))(dc.universo_mensile(n)).groupby("m")}
        V, W = per(1500), per(500); U = {m: sorted(V[m] - W.get(m, set())) for m in V}
        G = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True).index if dev else pd.DatetimeIndex(sorted(pd.Timestamp(f.stem) for f in (D / "ore1545c").glob("*.parquet")))
        L = [(g, U[g.to_period("M")], *((("12:13", "12:29") if str(g.date()) in cor else ("15:13", "15:29")) if q else (("12:40", "12:44") if str(g.date()) in cor else ("15:40", "15:44"))), c / f"{g:%Y-%m-%d}.parquet") for g in G if g.to_period("M") in U and (g <= pd.Timestamp("2024-12-31")) == dev and g >= pd.Timestamp("2018-01-02" if q else "2016-02-01")]
        with ThreadPoolExecutor(6) as ex:
            for n, _ in enumerate(ex.map(finestra, L)):
                if n % 100 == 0: print(n, len(L), round(time.time() - t0), flush=True)
        print("fatto", round(time.time() - t0))
    elif sys.argv[1] in ("quarti", "quartic"):         # prova 172: barre al minuto 15:13-15:29 (12:13-12:29 nelle sedute corte), sviluppo o 2025-2026
        from stock.ricerca.prova_162.scarica import CORTE as C0
        dev = sys.argv[1] == "quarti"; c = D / ("quarti" if dev else "quartic"); c.mkdir(parents=True, exist_ok=True); t0 = time.time(); cor = set(C0) | CORTE
        if dev: u = dc.universo_mensile(500); u["m"] = pd.to_datetime(u["mese"]).dt.to_period("M"); U = {m: sorted(x["simbolo"]) for m, x in u.groupby("m")}
        G = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True).index if dev else pd.DatetimeIndex(sorted(pd.Timestamp(f.stem) for f in (D / "ore1545c").glob("*.parquet")))
        G = [g for g in G if g.to_period("M") in U and (g <= pd.Timestamp("2024-12-31")) == dev and g >= pd.Timestamp("2016-02-01")]
        L = [(g, U[g.to_period("M")], *(("12:13", "12:29") if str(g.date()) in cor else ("15:13", "15:29")), c / f"{g:%Y-%m-%d}.parquet") for g in G]
        with ThreadPoolExecutor(6) as ex:
            for n, _ in enumerate(ex.map(finestra, L)):
                if n % 100 == 0: print(n, len(L), round(time.time() - t0), flush=True)
        print("fatto", round(time.time() - t0))
    else:
        from stock.ricerca.scarica_opzioni import barre_azione
        G = barre_azione("SPY", "2025-01-01", FIN + "T23:59:00Z", "1Day")["t"].dt.tz_localize(None).dt.normalize(); c = D / {"1545": "ore1545c", "1559": "ore1559", "finestra": "p168"}[sys.argv[1]]; c.mkdir(parents=True, exist_ok=True); t0 = time.time()
        L = [(g, U[g.to_period("M")], *{"1545": ("12:40", "12:44") if str(g.date()) in CORTE else ("15:40", "15:44"), "1559": ("12:50", "12:59") if str(g.date()) in CORTE else ("15:50", "15:59"), "finestra": ("09:20", "09:35")}[sys.argv[1]], c / f"{g:%Y-%m-%d}.parquet") for g in G if g.to_period("M") in U]
        with ThreadPoolExecutor(5) as ex:
            for n, _ in enumerate(ex.map(finestra, L)):
                if n % 100 == 0: print(n, len(L), round(time.time() - t0), flush=True)
        print("fatto", round(time.time() - t0))

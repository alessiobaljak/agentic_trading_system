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
    g, S, h1, h2, dest = a
    if dest.exists(): return
    da, fi = (pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in (h1, h2)); base = pd.Timestamp(da); m0 = int(h1[:2]) * 60 + int(h1[3:]); R, tok = [], None
    while True:
        p = dict(symbols=",".join(S), timeframe="1Min", start=da, end=fi, limit=10000, adjustment="raw", feed="sip")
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
    else:
        from stock.ricerca.scarica_opzioni import barre_azione
        G = barre_azione("SPY", "2025-01-01", FIN + "T23:59:00Z", "1Day")["t"].dt.tz_localize(None).dt.normalize(); c = D / ("ore1545c" if sys.argv[1] == "1545" else "p168"); c.mkdir(parents=True, exist_ok=True); t0 = time.time()
        L = [(g, U[g.to_period("M")], *((("12:40", "12:44") if str(g.date()) in CORTE else ("15:40", "15:44")) if sys.argv[1] == "1545" else ("09:20", "09:35")), c / f"{g:%Y-%m-%d}.parquet") for g in G if g.to_period("M") in U]
        with ThreadPoolExecutor(5) as ex:
            for n, _ in enumerate(ex.map(finestra, L)):
                if n % 100 == 0: print(n, len(L), round(time.time() - t0), flush=True)
        print("fatto", round(time.time() - t0))

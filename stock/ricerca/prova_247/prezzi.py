"""Barre giornaliere di Alpaca (grezze, corrette per frazionamenti, corrette per tutto) delle due societa' di ogni accordo, con asof = data del segnale. Circa 55 richieste al minuto."""
import time
from pathlib import Path
import pandas as pd, requests
QUI = Path(__file__).parent; D = QUI.parent / "dati" / "p247" / "prezzi"; ultimo = [0.0]
def chiedi(percorso, par):
    for k in range(60):
        time.sleep(max(0, 1.1 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=60)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(3 + k); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")
def barre(sim, inizio, asof, agg):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), timeframe="1Day", start=inizio, end="2024-12-31", limit=10000, adjustment=agg, feed="sip", asof=asof)
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p)
        for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["o"], x["c"], x["v"]) for x in L]
        tok = j.get("next_page_token")
        if not tok: break
    return pd.DataFrame(R, columns=["sim", "g", "o_" + agg, "c_" + agg, "v_" + agg])
def main():
    D.mkdir(parents=True, exist_ok=True); T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str})
    for r in T.itertuples():
        f = D / f"{r.sim}_{r.simc}_{r.acc[:8]}.parquet"
        if f.exists(): continue
        q = pd.Timestamp(r.acc[:8]); d = None
        for agg in ("raw", "split", "all"):
            x = barre([r.sim, r.simc], str((q - pd.Timedelta(130, "D")).date()), str(q.date()), agg); d = x if d is None else d.merge(x, on=["sim", "g"], how="outer")
        d.to_parquet(f)
    print("fatto", len(list(D.glob("*.parquet"))))
if __name__ == "__main__": main()

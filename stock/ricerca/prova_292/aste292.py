"""Passo 5: aste di chiusura ufficiali delle matricole (giorni 1-14) e di IWM, più le barre non corrette di IWM. Al massimo 20 richieste al minuto."""
import time
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_292.sec import D


def lente(percorso, par):
    time.sleep(3.05); return chiedi(percorso, par)


def aste(sim, i, f):
    R, tok = [], None
    while True:
        p = dict(symbols=sim, start=i, end=f + "T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = lente("v2/stocks/auctions", p)
        for r in (j.get("auctions") or {}).get(sim, []):
            R.append((r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
        tok = j.get("next_page_token")
        if not tok: return R


def main():
    if not (D / "iwm_grezze.parquet").exists():
        R, tok = [], None
        while True:
            p = dict(symbols="IWM", timeframe="1Day", start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, adjustment="raw", feed="sip")
            if tok: p["page_token"] = tok
            j = lente("v2/stocks/bars", p); R += j["bars"]["IWM"]; tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame([(r["t"][:10], r["o"], r["c"]) for r in R], columns=["g", "o", "c"]).to_parquet(D / "iwm_grezze.parquet")
        pd.DataFrame(aste("IWM", "2016-01-01", "2024-12-31"), columns=["g", "ch"]).assign(sim="IWM").to_parquet(D / "aste_iwm.parquet")
    e = pd.read_parquet(D / "eventi_tutti.parquet"); e = e[e.motivo == ""]
    f = D / "aste.parquet"; fatto = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["col", "g", "ch"])
    R = fatto.values.tolist(); gia = set(fatto.col); errori = 0
    for n, r in enumerate(e.itertuples()):
        if r.col in gia: continue
        fine = min(r.d0 + pd.Timedelta(14, "D"), pd.Timestamp("2024-12-31"))
        try: L = aste(r.simbolo, str(r.d0.date()), str(fine.date()))
        except RuntimeError: errori += 1; L = []
        R += [(r.col, g, c) for g, c in L] or [(r.col, "", None)]
        if n % 25 == 0: pd.DataFrame(R, columns=["col", "g", "ch"]).to_parquet(f); print(n, len(e), errori, flush=True)
    pd.DataFrame(R, columns=["col", "g", "ch"]).to_parquet(f); print("FINE errori", errori)


if __name__ == "__main__":
    main()

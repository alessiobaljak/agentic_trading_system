"""Controllo dei dati con una seconda fonte: Alpaca storico (solo lettura), fino al 31/12/2024. Nessun rendimento della strategia."""
import requests
import pandas as pd
import dati


def alpaca(s: str) -> pd.Series:
    f = dati.MIEI / f"alpaca_{s}.csv"
    if not f.exists():
        righe, pagina = [], None
        while True:
            par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": "2025-01-01", "limit": 10000, "adjustment": "all", "feed": "sip"}
            if pagina:
                par["page_token"] = pagina
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
            r.raise_for_status()
            j = r.json(); righe += j["bars"].get(s, []); pagina = j.get("next_page_token")
            if not pagina:
                break
        d = pd.DataFrame(righe)
        pd.DataFrame({"data": pd.to_datetime(d["t"]).dt.date, "c": d["c"]}).to_csv(f, index=False)
    x = pd.read_csv(f, parse_dates=["data"]).set_index("data")["c"]
    return x[x.index <= "2024-12-31"]


if __name__ == "__main__":
    p = dati.carica()
    out = []
    for s in ["XLU", "VTI", "SSO", "SPY"]:
        a = alpaca(s); y = p[s]["AdjClose"].reindex(a.index)
        gy, ga = y.pct_change().dropna(), a.pct_change().dropna()
        diff = gy - ga
        anni = len(gy) / 252
        out.append({"fondo": s, "giorni": len(a), "mancanti_yahoo": int(y.isna().sum()), "annuo_yahoo_meno_alpaca_punti": ((y.iloc[-1] / y.iloc[0]) ** (1 / anni) - (a.iloc[-1] / a.iloc[0]) ** (1 / anni)) * 100,
                    "giorni_scarto_oltre_0,3%": int((diff.abs() > 0.003).sum()), "scarto_massimo_%": diff.abs().max() * 100})
    t = pd.DataFrame(out)
    t.to_csv(dati.QUI / "controllo_seconda_fonte.csv", index=False)
    print(t.round(3).to_string(index=False))

"""Liste delle soglie (Reg SHO) di Nasdaq, NYSE, NYSE Arca e NYSE American nei giorni degli ordini. Solo informazione. Meno di 1 richiesta al secondo."""
import time
import pandas as pd, requests
from stock.ricerca.prova_281.conto import OUT

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
NY = "https://www.nyse.com/api/regulatory/threshold-securities/download"


def indirizzi(g):
    yield "NASDAQ", f"https://www.nasdaqtrader.com/dynamic/symdir/regsho/nasdaqth{g:%Y%m%d}.txt", None
    for m in ("NYSE", "NYSE Arca", "NYSE American"):
        yield m, NY, {"selectedDate": f"{g:%d-%b-%Y}", "market": m}


def main():
    giorni = sorted(pd.read_parquet(OUT / "universo.parquet", columns=["giorno"]).giorno.unique())
    f = OUT / "soglie.parquet"
    R = list(pd.read_parquet(f).itertuples(index=False, name=None)) if f.exists() else []
    R = [r for r in R if r[3] != "errore"]                       # le richieste fallite si ritentano
    fatte = {(g, m) for g, m, _, _ in R}
    for n, g in enumerate(pd.to_datetime(giorni)):
        for m, url, par in indirizzi(g):
            if (g, m) in fatte:
                continue
            time.sleep(1.05)
            try:
                r = requests.get(url, params=par, headers=UA, timeout=30)
            except requests.RequestException:
                R.append((g, m, "", "errore")); continue
            if r.status_code != 200 or not r.text.startswith("Symbol|"):
                R.append((g, m, "", "errore")); continue
            s = [x.split("|")[0] for x in r.text.splitlines()[1:] if "|" in x]
            R += [(g, m, z, "ok") for z in s] or [(g, m, "", "ok")]
        if n % 20 == 0 or n == len(giorni) - 1:
            pd.DataFrame(R, columns=["g", "borsa", "sim", "stato"]).to_parquet(f, index=False)
    d = pd.DataFrame(R, columns=["g", "borsa", "sim", "stato"]); d.to_parquet(f, index=False)
    print("giorni", d.g.nunique(), "| righe", len(d), "| richieste fallite", int((d.stato == "errore").sum()), d[d.stato == "errore"].borsa.value_counts().to_dict())


if __name__ == "__main__":
    main()

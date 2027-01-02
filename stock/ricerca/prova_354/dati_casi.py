"""Prova 354: per ogni debutto dell'universo le barre giornaliere (grezze e corrette, con il minimo) e le aste ufficiali
delle prime 31 sedute; le stesse cose per IWM 2016-2024. Alpaca, sola lettura, 30 richieste al minuto, si può riprendere.
Uso: python3 dati_casi.py"""
import pandas as pd
import debutti as D
from stock.ricerca.scarica_aste import scegli

CASI = D.CASA / "casi"; CASI.mkdir(exist_ok=True)
FINE = D.FINE


def pagine(percorso, par):
    tok = None
    while True:
        j = D.chiedi(dict(par, **({"page_token": tok} if tok else {})), percorso)
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def barre(sim, i, f, adj, asof):
    par = dict(symbols=sim, timeframe="1Day", start=i, end=f, limit=10000, feed="sip", adjustment=adj, **({"asof": asof} if asof else {}))
    R = [b for j in pagine("v2/stocks/bars", par) for b in (j.get("bars") or {}).get(sim, [])]
    return pd.DataFrame(R, columns=["t", "o", "h", "l", "c", "v", "vw"])


def aste(sim, i, f, asof):
    par = dict(symbols=sim, start=i, end=f + "T23:59:00Z", limit=10000, feed="sip", **({"asof": asof} if asof else {}))
    R = []
    for j in pagine("v2/stocks/auctions", par):
        for r in (j.get("auctions") or {}).get(sim, []):
            R.append((r["d"], scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
    return pd.DataFrame(R, columns=["data", "ap", "ch"]).drop_duplicates("data", keep="last")


def scrivi(dest, sim, i, f, asof):
    r, a = barre(sim, i, f, "raw", asof), barre(sim, i, f, "all", asof)
    x = r.merge(a[["t", "c"]].rename(columns={"c": "c_a"}), on="t"); x = x[x.v > 0]
    x = pd.DataFrame(dict(data=x.t.str[:10], o=x.o, l=x.l, c=x.c, c_a=x.c_a, dollari=x.v * x.vw))
    x = x.merge(aste(sim, i, f, asof), on="data", how="left")
    x.to_csv(dest, index=False)
    return x


def main():
    d = pd.read_csv(D.CASA / "debutti.csv", keep_default_na=False, na_values=[""])
    d = d[d.universo]
    iwm = CASI / "IWM.csv"
    if not iwm.exists():
        scrivi(iwm, "IWM", "2016-01-01", str(FINE.date()), None)
    male = []
    for n, r in enumerate(d.itertuples()):
        dest = CASI / (r.file.split("/")[-1] + ".csv")
        if dest.exists():
            continue
        p = pd.Timestamp(r.primo)
        i, f = str(p.date()), str(min(p + pd.Timedelta(70, "D"), FINE).date())
        asof = str(min(pd.Timestamp(r.deposito) + pd.Timedelta(15, "D"), FINE).date())
        prove = [(r.simbolo, asof), (r.col.split("~")[0], None), (r.col.split("~")[0], asof)]
        for sim, quando in prove:
            if not isinstance(sim, str) or not sim:
                continue
            x = scrivi(dest, sim, i, f, quando)
            # controllo: la chiusura della 10a seduta torna con la serie del file
            if len(x) >= 10 and abs(x.c.iloc[9] / r.decima - 1) < 0.02 and x.data.iloc[0] == r.primo:
                break
        else:
            male.append((r.file, r.simbolo, r.col))
        if n % 100 == 0:
            print(n, len(d), flush=True)
    pd.DataFrame(male, columns=["file", "simbolo", "col"]).to_csv(D.CASA / "tmp" / "non_tornano.csv", index=False)
    print("fatto; serie che non tornano con il file", len(male))


if __name__ == "__main__":
    main()

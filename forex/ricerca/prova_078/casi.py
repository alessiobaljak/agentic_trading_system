"""Prova 078: i casi dal calendario e i due controlli sulle date. Non legge prezzi. Il risultato va in dati/p078 (fuori dal repository)."""
import numpy as np
import pandas as pd
from pathlib import Path

RADICE = Path("/home/user/agentic_trading_system/forex/ricerca")
DATI = RADICE / "dati" / "p078"
EVENTI = {"USD": ["Federal Funds Rate"], "EUR": ["Main Refinancing Rate"], "GBP": ["Official Bank Rate"], "JPY": ["BOJ Policy Rate"], "AUD": ["Cash Rate"],
          "NZD": ["Official Cash Rate"], "CAD": ["Overnight Rate"], "CHF": ["SNB Policy Rate", "Libor Rate"]}
BANCHE = {"FED": "USD", "BCE": "EUR", "BOE": "GBP", "BOJ": "JPY", "RBA": "AUD", "SNB": "CHF"}
ATTESI = {2016: 8, 2017: 5, 2018: 8, 2019: 9, 2020: 3, 2021: 3, 2022: 43, 2023: 27, 2024: 18}
ATTESI_C = {2016: 8, 2017: 7, 2018: 8, 2019: 9, 2020: 11, 2021: 1, 2022: 39, 2023: 35, 2024: 18}


def numero(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype("string").str.replace("%", "").str.replace("<", "").str.split("|").str[0].str.strip(), errors="coerce")


def righe() -> pd.DataFrame:
    f = pd.read_csv(DATI / "tmp" / "ff.csv")
    out = []
    for c, nomi in EVENTI.items():
        x = f[(f.Currency == c) & f.Event.isin(nomi)].copy()
        x["D"] = (pd.to_datetime(x.DateTime.str[:19]) + pd.Timedelta(hours=1)).dt.normalize()
        x = x[x.D <= "2024-12-31"].sort_values("DateTime")
        doppie = int(x.D.duplicated().sum())
        x = x.drop_duplicates("D", keep="last")
        x["pub"], x["prev"], x["att"] = numero(x.Actual), numero(x.Previous), numero(x.Forecast)
        x["doppie"] = doppie
        x["prima"] = (x.pub - x.prev).shift(1)
        out.append(x.assign(valuta=c)[["valuta", "D", "att", "prev", "pub", "prima", "doppie"]])
    return pd.concat(out).reset_index(drop=True)


def casi():
    r = righe()
    a = r[((r.att - r.prev).abs() > 0.001) & (r.D >= "2016-01-01")].assign(verso=lambda x: np.sign(x.att - x.prev).astype(int))
    c = r[(r.prima.abs() > 0.001) & (r.D >= "2016-01-01")].assign(verso=lambda x: np.sign(x.prima).astype(int))
    return r, a[["valuta", "D", "verso"]], c[["valuta", "D", "verso"]]


def main() -> None:
    r, a, c = casi()
    print("righe doppie nello stesso giorno:", r.groupby("valuta").doppie.first().sum())
    for nome, x, att in (("A", a, ATTESI), ("C", c, ATTESI_C)):
        n = x.D.dt.year.value_counts().sort_index().to_dict()
        print(nome, len(x), n, "scarto totale", sum(abs(n.get(k, 0) - v) for k, v in att.items()))
    bc = pd.read_csv(RADICE / "banche_centrali.csv", parse_dates=["data"])
    date = {v: pd.DatetimeIndex(bc[bc.banca == b].data) for b, v in BANCHE.items()}

    def correggi(x, nome):
        x = x.copy(); x["D_cal"] = x.D; x["esito"] = "senza elenco"
        for i, k in x.iterrows():
            if k.valuta not in date: continue
            d = date[k.valuta]; dist = np.abs((d - k.D).days)
            if dist.min() == 0: x.loc[i, "esito"] = "coincide"
            elif dist.min() <= 2: x.loc[i, ["D", "esito"]] = [d[dist.argmin()], "spostato"]
            else: x.loc[i, "esito"] = "fuori elenco"
        x.to_csv(DATI / f"casi_{nome}.csv", index=False)
        y = x[x.esito != "senza elenco"]
        t = y.groupby("valuta").esito.apply(lambda s: f"{(s == 'coincide').sum()}/{len(s)}").to_dict()
        print(nome, "coincidenza", round(float((y.esito == "coincide").mean()) * 100, 1), t)
        for _, k in y[y.esito != "coincide"].iterrows(): print("  ", nome, k.valuta, k.D_cal.date(), k.esito, k.D.date())

    correggi(a, "A"); correggi(c, "C")


if __name__ == "__main__":
    main()

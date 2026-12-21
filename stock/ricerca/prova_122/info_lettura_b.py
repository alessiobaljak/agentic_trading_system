"""Solo informazione (non entra nell'esame): la V1 con lo scarto nella lettura (b) (mezza ampiezza meno la mediana del mese prima, minimo zero)."""
import json
import pandas as pd
from stock.ricerca.prova_122 import prova as Q
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure

c = pd.read_csv(Q.RIS / "casi_minuto.csv.gz", parse_dates=["g_ent", "g_usc"], dtype={"simbolo": str}, keep_default_na=False,
                na_values={k: [""] for k in ("ent1", "ent2", "usc1", "usc2", "sEnt1", "sEnt2", "sUsc1", "sUsc2", "rawC", "rawO", "notte13")})
ch, ap, _ = Q.tabelle_minuto()
for col, gcol, tab in (("sEnt1", "g_ent", ch), ("sUsc1", "g_usc", ap)):
    t = tab["s1"].dropna().reset_index(); t["mese"] = t["giorno"].dt.to_period("M")
    med = t.groupby(["simbolo", "mese"])["s1"].median(); med.index = pd.MultiIndex.from_arrays([med.index.get_level_values(0), med.index.get_level_values(1) + 1])
    cc_ = c.assign(mm=c[gcol].dt.to_period("M")).join(med.rename("med"), on=["simbolo", "mm"])
    c[col] = (c[col] - cc_["med"].fillna(0.0)).clip(lower=0.0)
P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna(); spy_n = (spy["Open"] / spy["Close"].shift(1) - 1).dropna(); cc = contanti_giornalieri(cal)
df = Q.serie_da_casi(c, cal, 1, "m", 0)
e = Q.valuta(df, spy_cc, spy_n, cc)
out = {"sharpe": e["misure"]["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": e["esame"]["anni_non_positivi"],
       "conto": e["conto"], "costo_medio_giorno": float((df["lordo"] - df["netto"]).mean())}
json.dump(out, open(Q.RIS / "info_lettura_b.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("sharpe", "t_robusto", "anni_non_positivi", "costo_medio_giorno")}, default=str), {k: round(v["annuo"], 3) for k, v in out["conto"].items()})

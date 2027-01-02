"""Prova 078: letture accanto, dai soli file di questa prova."""
import numpy as np
import pandas as pd
from forex.ricerca.prova_078 import casi, motore as M

Q = M.QUI
r = casi.righe()
r15 = r[(r.D >= "2015-01-01") & (r.D <= "2015-02-10")]
for nome, col, ingressi in (("A o B", None, (5, 10)), ("C", "prima", (10,))):
    for _, k in r15.iterrows():
        verso = (k.att - k.prev) if col is None else k.prima
        if not abs(verso) > 0.001: continue
        d = np.datetime64(k.D.date())
        for n in ingressi:
            if np.busday_offset(d, -n, roll="forward") <= np.datetime64("2015-01-15") <= np.busday_offset(d, -1, roll="forward"):
                print("15 gen 2015", nome, "caso aperto", k.valuta, k.D.date(), n, int(np.sign(verso)))
print("salti", pd.read_csv(M.DATI / "salti.csv")[["coppia", "D"]].values.tolist())
for v in "ABC":
    t = pd.read_csv(Q / f"operazioni_{v}.csv.gz"); t["p"] = t.peso * t.netto
    m = t.entrata_utc.str.startswith("2020-03")
    x = pd.read_csv(Q / f"serie_{v}.csv", index_col=0, parse_dates=True).netto
    z = x[x.index.year != 2022]
    print(v, "peso0", int((t.peso < 1e-9).sum()), "ops marzo 2020", int(m.sum()), round(t.p[m].sum() * 100, 3), "somma", round(t.p.sum() * 100, 3),
          "annuo senza 2022", round(((1 + z).prod() ** (260 / len(z)) - 1) * 100, 3))
c = pd.read_csv(M.DATI / "casi_C.csv")
print(c[c.D_cal.str.startswith("2020-03")][["valuta", "D_cal", "esito", "verso"]].values.tolist())
p = pd.read_csv(Q / "per_coppia.csv")
print("coppie positive", int((p["rendimento_annuo_%"] > 0).sum()), "passano", int((p.esame == "esame intero: passa").sum()))
col = ["coppia", "rendimento_annuo_%", "operazioni", "t", "probabilita_su_28"]
print(p[col].head(5).round(2).to_string(index=False)); print(p[col].tail(5).round(2).to_string(index=False))
b = pd.read_csv(Q / "per_banca.csv")
print(b.drop(columns=["operazioni", "discesa_%"]).round(3).to_string(index=False))
bc = pd.read_csv(M.RADICE / "banche_centrali.csv")
print("BOE set 2022 nel secondo elenco", bc[(bc.banca == "BOE") & bc.data.str.startswith("2022-09")].data.tolist())

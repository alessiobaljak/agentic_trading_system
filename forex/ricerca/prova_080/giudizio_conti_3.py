import os, pickle
os.environ["FOREX_GIUDIZIO"] = "80"
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_080 import ricette as R

S = "forex/ricerca/dati/p080/"; z = pickle.load(open(S + "stato.pkl", "rb")); a = pickle.load(open(S + "acc.pkl", "rb"))
serie, det, F, ops = z["serie"], z["det"], z["fuori"], a["ops"]
comp = lambda x: float((1 + x).prod() - 1) * 100
valute = sorted({c[:3] for c in R.COPPIE} | {c[3:] for c in R.COPPIE}); out = []
riun = ar.riunioni(); fed = pd.to_datetime(riun[riun.banca == "FED"].data)
tardi = [d for d in fed if (d + pd.Timedelta(hours=14)).tz_localize("America/New_York").tz_convert("Europe/London").hour == 18]
for n in (1, 2, 3):
    s, P = serie[n], F[n]["perc"]
    print(f"######## ricetta {n}; somma netto {s.sum()*100:.1f} somma coppie {P.values.sum()*100:.1f}")
    for nome, (da, al) in {"2016-2024": ("2016", "2024"), "2021-2024": ("2021", "2024")}.items():
        p = P[da:al].sum() * 100; tot = p.sum()
        v = pd.Series({k: p[[c for c in p.index if k in (c[:3], c[3:])]].sum() for k in valute}).sort_values()
        print(nome, "totale", round(tot, 1), "| valute (coppie che la contengono):", " ".join(f"{k} {x:.1f}" for k, x in v.items()))
        senza = (tot - v).drop("USD"); print(nome, "totale senza la valuta migliore (dollaro escluso):", v.drop("USD").idxmax(), round(senza[v.drop('USD').idxmax()], 1), "| coppie col dollaro", round(p[[c for c in p.index if 'USD' in c]].sum(), 1), "incroci", round(p[[c for c in p.index if 'USD' not in c]].sum(), 1))
        o = p.sort_values(); print(nome, "coppie peggiori", {k: round(x, 1) for k, x in o.head(4).items()}, "migliori", {k: round(x, 1) for k, x in o.tail(4).items()}, "in guadagno", int((o > 0).sum()), "su", int((o != 0).sum()))
        for c, x in p.items(): out.append(dict(ricetta=n, periodo=nome, tipo="coppia", nome=c, somma_netto_pct=round(x, 4)))
        for c, x in v.items(): out.append(dict(ricetta=n, periodo=nome, tipo="valuta", nome=c, somma_netto_pct=round(x, 4)))
    for nome, x in (("2016-2024", s), ("2021-2024", s["2021":])):
        m = x.sort_values(ascending=False); print(nome, f"10 giorni migliori somma {m.head(10).sum()*100:.1f} su {x.sum()*100:.1f}; composto senza {comp(x.drop(m.index[:10])):.1f}; 10 peggiori {m.tail(10).sum()*100:.1f}")
        print("   ", " ".join(f"{d.date()} {v*100:.1f}" for d, v in m.head(10).items()))
    for d in ("2016-10-07", "2019-01-03", "2024-08-02", "2024-08-05", "2024-08-06"):
        e = F[n]["W"].loc[d]; jpy = sum(e[c] * (1 if c[:3] == "JPY" else -1) for c in R.COPPIE if "JPY" in (c[:3], c[3:])); p = P.loc[d] * 100
        print("giorno", d, f"netto {s.get(pd.Timestamp(d), 0)*100:.2f} lordo {det[n].lordo.get(pd.Timestamp(d),0)*100:.2f} yen netto alla sera {jpy:.2f} leva {det[n].leva.get(pd.Timestamp(d),0):.2f}", "peggiori:", {k: round(x, 2) for k, x in p.sort_values().head(2).items()}, "dentro giorno", round(a["intra"][n].get(pd.Timestamp(d), 0) * 100, 2))
    t = s[s.index.isin(tardi)]
    for nome, x in (("2016-2020", t[:"2020"]), ("2021-2024", t["2021":])): print("giorni FED con annuncio alle 18:00", nome, len(x), "somma netto", round(x.sum() * 100, 2), {str(d.date()): round(v * 100, 2) for d, v in x.items()} if n == 1 else "")
    buco = (s.index >= "2023-02-20") & (s.index <= "2023-07-28"); mancanti = [c for c in R.COPPIE if not (ar.DATI / "riempiti" / f"{c}_2023.parquet").exists()]
    y = s["2023"]; print(f"2023: dentro 20 feb-28 lug {y[buco[s.index.year==2023]].sum()*100:.2f} fuori {y[~buco[s.index.year==2023]].sum()*100:.2f}; coppie non riempite nella finestra {P.loc['2023-02-20':'2023-07-28', mancanti].values.sum()*100:.2f} (anno {P.loc['2023', mancanti].values.sum()*100:.2f}); 9-14 marzo", {str(d.date()): round(v * 100, 2) for d, v in s["2023-03-09":"2023-03-14"].items()})
    sl = a["slit"][n]; print("slittate:", len(sl))
    g = {}
    for d, ora, c, x, ore in sl: g.setdefault((str(d.date()), ora), []).append((c, x, ore))
    for (d, ora), v in g.items(): print(f"   {d} {ora} posizioni {len(v)} guadagno {sum(x for _,x,_ in v)*100:.2f}% ritardo massimo ore {max(o for *_, o in v):.1f} netto del giorno {s.get(pd.Timestamp(d),0)*100:.2f}", ",".join(c for c, *_ in v)[:80])
    print("pendenze", {k: round(v, 3) for k, v in F[n]["pend"].items()})
    o = ops[n]; print("ordine mediano $", round(float(o.dollari.median())), "ordini/giorno", round(len(o) / len(s), 1))
print("coppie non riempite nel 2023:", mancanti)
pd.DataFrame(out).to_csv(R.QUI / "giudizio_coppie.csv", index=False)
# controllo della ricostruzione minuto per minuto
T = a["T"]; print(T[["ricetta", "periodo", "rendimento_pct", "annuo_pct", "prima_spese_pct", "discesa_pct", "mesi_in_guadagno_su_100", "ordini", "per_giro_prima_pb", "per_giro_dopo_pb", "spese_doppie_ricalcolo_pct"]].round(1).to_string(index=False))

"""Prova 081, giudizio: legge le serie delle ricette congelate, fa l'esame e i conti di contorno. Non cambia niente delle ricette.
`FOREX_GIUDIZIO=81 PYTHONPATH=. python3 -m forex.ricerca.prova_081.giudizio CARTELLA_DEI_FILE_2016_2020` scrive `giudizio.csv` e stampa il resto."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.base import tavola
from forex.ricerca.prova_081.conto import operazioni

QUI, PRIMA = Path(__file__).parent, Path(sys.argv[1])
R = []


def scrivi(n, voce, periodo, valore): R.append((n, voce, str(periodo), round(float(valore), 6)))
def annuo(s): return np.prod(1 + s) ** (260 / len(s)) - 1
def discesa(s): c = np.cumprod(1 + s.to_numpy()); return (c / np.maximum(1, np.maximum.accumulate(c)) - 1).min()
def t_di(s): v = s.to_numpy(); return esame.sharpe(v) * np.sqrt(esame.giorni_efficaci(v) / 260)
def leggi(n): return pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]


S = {n: leggi(n) for n in (1, 2, 3)}
SH = [esame.sharpe(S[n].to_numpy()) for n in (1, 2, 3)]
chiusure = tavola("chiusura").ffill().reindex(rc.CAL); eta = tavola("eta").reindex(rc.CAL)
for n in (1, 2, 3):
    print(f"\n===== RICETTA {n}")
    # 2016-2020 identico
    v = pd.read_csv(PRIMA / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]; d_ = (S[n].reindex(v.index) - v).abs()
    print("identita serie: giorni", len(v), "max differenza", d_.max(), "giorni diversi", int((d_ > 1e-9).sum()))
    gv = pd.read_csv(PRIMA / f"giorni_ricetta_{n}.csv.gz", index_col=0, parse_dates=True); gn = pd.read_csv(QUI / f"giorni_ricetta_{n}.csv.gz", index_col=0, parse_dates=True)
    print("identita giorni: max differenza", (gn.reindex(gv.index) - gv).abs().max().max())
    ov = pd.read_csv(PRIMA / f"operazioni_ricetta_{n}.csv.gz"); on = pd.read_csv(QUI / f"operazioni_ricetta_{n}.csv.gz"); k = ["entrata", "coppia"]
    chiuse = ov[~ov.ancora_aperta]; m = chiuse.merge(on, on=k, suffixes=("", "_n"), how="left")
    print("identita operazioni: chiuse nel 2016-2020", len(chiuse), "diverse", int((~((m.uscita == m.uscita_n) & ((m.netto_conto - m.netto_conto_n).abs() < 1e-6))).sum()), "aperte a fine 2020", int(ov.ancora_aperta.sum()))
    e = esame.esame(S[n], SH); g = esame.giudizio(S[n])
    print("ESAME", e["scritta"]); print("MOTIVI", e["motivi"]); print({k_: round(e[k_], 4) for k_ in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno")}, "versioni", e["versioni"])
    print("GIUDIZIO passa", g["passa"], "motivi", g["motivi"], {k_: round(g[k_], 4) for k_ in ("probabilita", "sharpe", "t_robusto", "rendimento_annuo")})
    for k_ in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno"): scrivi(n, "esame " + k_, "2016-2024", e[k_])
    for k_ in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo"): scrivi(n, "giudizio " + k_, "2021-2024", g[k_])
    # conto completo
    s, d, G = rc.ricetta(n); o = operazioni(d, G, rc.ORA)
    assert (s - S[n]).abs().max() < 1e-8
    assert (d[["prezzo", "differenza", "scarto", "notte_incassata", "notte_pagata"]].sum(axis=1) - s).abs().max() < 1e-9
    anni_ = d.index.year
    for a in range(2016, 2025):
        x, q = s[anni_ == a], d[anni_ == a]; oa = o[pd.to_datetime(o.entrata).dt.year == a]
        for voce, val in (("netto", np.prod(1 + x) - 1), ("prima delle spese (solo prezzo)", np.prod(1 + q.prezzo) - 1), ("dopo differenza e scarto, senza interessi", np.prod(1 + q.prezzo + q.differenza + q.scarto) - 1),
                          ("differenza fra i prezzi", q.differenza.sum()), ("scarto", q.scarto.sum()), ("interessi incassati", q.notte_incassata.sum()), ("interessi pagati", q.notte_pagata.sum()),
                          ("discesa nell anno", discesa(x)), ("mesi in guadagno su 100", esame.mesi_in_guadagno(x)), ("operazioni", len(oa)),
                          ("media operazione prima, centesimi di percento", oa.lordo_bp.mean()), ("media operazione dopo, centesimi di percento", oa.netto_bp.mean()),
                          ("media operazione prima, percento del conto", oa.lordo_conto.mean() * 100), ("media operazione dopo, percento del conto", oa.netto_conto.mean() * 100),
                          ("leva media", q.leva.mean()), ("leva massima alla chiusura", q.leva.max()), ("leva massima all apertura", q.leva_apertura.max()), ("rimandati", q.rimandati.sum()), ("giorni con rimandati", (q.rimandati > 0).sum())):
            scrivi(n, voce, a, val)
    for nome, da, a_ in (("2016-2020", "2016", "2020"), ("2021-2022", "2021", "2022"), ("2023-2024", "2023", "2024"), ("2021-2024", "2021", "2024"), ("2016-2024", "2016", "2024")):
        x, q = s[da:a_], d[da:a_]; ent = pd.to_datetime(o.entrata); oa = o[(ent.dt.year >= int(da)) & (ent.dt.year <= int(a_))]; meg = x.nlargest(10)
        for voce, val in (("annuo netto", annuo(x)), ("annuo prima delle spese", annuo(q.prezzo)), ("sharpe", esame.sharpe(x.to_numpy())), ("t", t_di(x)), ("discesa", discesa(x)), ("mesi in guadagno su 100", esame.mesi_in_guadagno(x)),
                          ("operazioni", len(oa)), ("media operazione prima, centesimi di percento", oa.lordo_bp.mean()), ("media operazione dopo, centesimi di percento", oa.netto_bp.mean()),
                          ("differenza l anno", q.differenza.sum() * 260 / len(q)), ("scarto l anno", q.scarto.sum() * 260 / len(q)), ("interessi incassati l anno", q.notte_incassata.sum() * 260 / len(q)), ("interessi pagati l anno", q.notte_pagata.sum() * 260 / len(q)),
                          ("leva media", q.leva.mean()), ("leva massima alla chiusura", q.leva.max()), ("somma dei giorni", x.sum()), ("somma dei 10 giorni migliori", meg.sum()), ("annuo senza i 10 giorni migliori", annuo(x.drop(meg.index)))):
            scrivi(n, voce, nome, val)
    print("10 giorni migliori 2016-2024:", {str(i.date()): round(float(val), 3) for i, val in s.nlargest(10).items()})
    # resistenza
    for nome, kw in (("differenza doppia", {"doppia": True}), ("un giorno di ritardo", {"ritardo": 1})):
        y = rc.ricetta(n, **kw)[0]
        for a in range(2016, 2025): scrivi(n, nome + ": netto", a, np.prod(1 + y[str(a)]) - 1)
        for per, x in (("2016-2024", y), ("2021-2024", y["2021":])):
            for voce, val in (("annuo netto", annuo(x)), ("t", t_di(x)), ("discesa", discesa(x))): scrivi(n, f"{nome}: {voce}", per, val)
        print(nome, esame.esame(y, SH)["scritta"], "| 2021-2024 probabilita", round(esame.giudizio(y)["probabilita"], 3))
    # per coppia e per valuta
    netto = G["prezzo"] + G["differenza"] + G["scarto"] + G["notte"]; usate = [c for c in netto if G["posizione"][c].abs().sum() > 0]
    for per, da in (("2016-2024", "2016"), ("2021-2024", "2021")):
        t = netto[usate][da:].sum().sort_values(); 
        for c, val in t.items(): scrivi(n, "netto per coppia " + c, per, val)
        print(per, "coppie usate", len(usate), "migliori", t.tail(4).round(3).to_dict(), "peggiori", t.head(4).round(3).to_dict())
    esp = pd.DataFrame(0.0, index=rc.CAL, columns=sorted({c[:3] for c in usate} | {c[3:] for c in usate}))
    for c in usate: esp[c[:3]] += G["posizione"][c]; esp[c[3:]] -= G["posizione"][c]
    usd = pd.DataFrame({v: (chiusure[v + "USD"] if v + "USD" in chiusure else 1 / chiusure["USD" + v]) if v != "USD" else 1.0 for v in esp}, index=rc.CAL)
    contr = (esp.shift(1) * usd.pct_change()).fillna(0.0).drop(columns="USD")
    for per, da in (("2016-2024", "2016"), ("2021-2024", "2021")):
        t = contr[da:].sum(); 
        for c, val in t.items(): scrivi(n, "prezzo per valuta contro dollaro " + c, per, val)
        scrivi(n, "prezzo per valuta, totale", per, t.sum()); scrivi(n, "prezzo vero (somma dei giorni)", per, d.prezzo[da:].sum())
        print(per, "per valuta", t.round(3).to_dict(), "totale", round(t.sum(), 3), "vero", round(d.prezzo[da:].sum(), 3))
    # giorni speciali
    for g_ in ("2016-10-07", "2019-01-03", "2024-08-02", "2024-08-05", "2024-08-06"):
        t = pd.Timestamp(g_); prima = esp.loc[:t].iloc[-2]; scrivi(n, "netto del giorno", g_, s[t])
        print(g_, "netto", round(float(s[t]), 4), "esposizione la sera prima", {k_: round(float(val), 2) for k_, val in prima.items() if abs(val) > .05}, "sulla coppie, peggiore", netto.loc[t].idxmin(), round(float(netto.loc[t].min()), 4))
    # rimandati e 2023
    r = d.rimandati[d.rimandati > 0]; print("giorni con scambi rimandati", len(r), "per anno", r.groupby(r.index.year).size().to_dict()); print("date 2021-2024:", " ".join(f"{i.date()}({int(val)})" for i, val in r["2021":].items()))
    buco = s["2023-02-20":"2023-07-28"]; tenute = G["posizione"].loc["2023"].abs() > 0.01; vecchie = (eta.loc["2023", netto.columns] > 30) & tenute
    ven = [c for c in usate if vecchie[c].any()]; print("2023 finestra 20/2-28/7: netto", round(float(np.prod(1 + buco) - 1), 4), "resto del 2023", round(float(np.prod(1 + s["2023"].drop(buco.index)) - 1), 4),
          "| chiusure piu vecchie di 30 minuti su coppie tenute:", int(vecchie.sum().sum()), "su", int(tenute.sum().sum()), {c: int(vecchie[c].sum()) for c in ven})
    for g_, val in (("netto 20/2-28/7", np.prod(1 + buco) - 1), ("netto resto", np.prod(1 + s["2023"].drop(buco.index)) - 1)): scrivi(n, "2023 " + g_, 2023, val)
    for g_ in ("2023-03-10", "2023-03-13"): print(g_, "netto", round(float(s[pd.Timestamp(g_)]), 4))
pd.DataFrame(R, columns=["ricetta", "voce", "periodo", "valore"]).to_csv(QUI / "giudizio.csv", index=False)
print("righe in giudizio.csv", len(R))

"""Prova 209: dagli annunci alle operazioni (filtro alla seduta di deposito, AMBIGUITA.md 5-6). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_209.operazioni"""
import numpy as np, pandas as pd
from stock.ricerca.prova_209 import eventi as V


def filtro(grezzo, volume, i):
    """(chiusura grezza alla seduta i, mediana del controvalore delle 63 sedute fino a i compresa). Niente dopo i."""
    w = (grezzo * volume).iloc[max(i - 62, 0):i + 1]
    return float(grezzo.iat[i]), float(w.median()) if len(w) == 63 and w.notna().all() else np.nan


def costruisci():
    cal = V.calendario(); A = pd.read_csv(V.RIS / "annunci2.csv"); A = A[A.stato == "ok"].copy()
    e = pd.read_csv(V.RIS / "frazionamenti.csv")[["sim", "giorno", "nome", "fonte_cik"]]
    A = A.merge(e, on=["sim", "giorno"]); R = []
    for r in A.sort_values(["data", "sim"]).itertuples():
        d, split = pd.Timestamp(r.data), pd.Timestamp(r.giorno)
        dep = int(cal.searchsorted(d, "right")) - 1; ent = dep + 1
        o = dict(sim=r.sim, nome=r.nome, cik=r.cik, fattore=r.fattore, deposito=r.data, frazionamento=r.giorno, adsh=r.adsh, file=r.file, tipo=r.tipo, fonte_cik=r.fonte_cik, stato="ok")
        g, a = V.leggi(r.sim, "raw"), V.leggi(r.sim, "all")
        if ent >= len(cal): o["stato"] = "entrata dal 2025"; R.append(o); continue
        g, a = g.reindex(cal), a.reindex(cal)
        o["prezzo"], o["mediana"] = filtro(g.Close, g.Volume, dep)
        o["seduta_deposito"], o["entrata"] = str(cal[dep].date()), str(cal[ent].date())
        o["sedute_al_frazionamento"] = int(cal.searchsorted(split)) - ent
        if not (o["prezzo"] >= 20 and o["mediana"] >= 2e7): o["stato"] = "non operabile"
        elif not (a.Close.iat[ent] > 0): o["stato"] = "senza barra all'entrata"
        R.append(o)
    o = pd.DataFrame(R); o.to_csv(V.RIS / "eventi_operabili2.csv", index=False)
    ok = o[o.stato == "ok"]
    print(o.stato.value_counts().to_dict()); print("operabili per anno di entrata", ok.entrata.str[:4].value_counts().sort_index().to_dict(), "| entrata non prima del frazionamento", int((ok.sedute_al_frazionamento <= 0).sum()))
    gg = (pd.to_datetime(ok.frazionamento) - pd.to_datetime(ok.deposito)).dt.days
    print("giorni fra deposito e frazionamento", gg.quantile([0, .1, .5, .9, 1]).tolist(), "| tipi", ok.tipo.value_counts().head(6).to_dict())


if __name__ == "__main__": costruisci()

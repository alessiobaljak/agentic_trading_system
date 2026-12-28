"""Prova 207: il conteggio della V0 dipende dalle scelte di lettura? Solo conteggi, nessun rendimento.
Per ogni evento si provano tutti i simboli visti nei moduli (anche quelli scartati) e tutte e due le letture, con la regola più larga possibile.
Uso: python3 -m stock.ricerca.prova_207.sensibilita"""
import re, warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_207 import dati as X, scarica as S
from stock.ricerca.prova_207.eventi import D


def main():
    cal = X.V.calendario(); e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False); conta = {}
    for r in e.itertuples():
        simboli = {x.rsplit(":", 1)[0] for x in r.visti.split()} | ({r.simbolo} - {""})
        simboli = sorted(s for s in simboli if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s) and s not in ("NONE", "NA"))
        g = pd.Timestamp(r.accettato).normalize(); i0 = X.seduta_zero(r.accettato, cal)
        asof = str(min(g + pd.Timedelta(days=120), pd.Timestamp("2024-12-31")).date())
        for s in simboli:
            for lettura, a in (("allora", asof), ("oggi", None)):
                nome = f"{r.acc}_raw_{lettura}.csv.gz" if s == r.simbolo else f"{r.acc}_raw_{lettura}_{s}.csv.gz"
                S.barre(s, str(g.date()), "raw", nome, a)
                for zeri in ("senza barre vuote", "con barre vuote"):
                    d = pd.read_csv(D / "barre" / nome); d.index = pd.DatetimeIndex(pd.to_datetime(d.ora)); d = d[~d.index.duplicated()]
                    if zeri == "senza barre vuote": d = d[d.Volume > 0]
                    x = d.reindex(cal); c, v = x.Close.to_numpy(float), x.Volume.to_numpy(float)
                    stato, i, med = X.operabile(21, i0, c, v, len(cal))
                    conta.setdefault((zeri, "operabile"), set())
                    conta.setdefault((zeri, "con una barra il giorno d'ingresso"), set())
                    if stato == "ok": conta[(zeri, "operabile")].add(r.Index)
                    if i is not None and np.isfinite(c[i]): conta[(zeri, "con una barra il giorno d'ingresso")].add(r.Index)
    for k, v in conta.items(): print(k, len(v))


if __name__ == "__main__":
    warnings.filterwarnings("ignore"); main()

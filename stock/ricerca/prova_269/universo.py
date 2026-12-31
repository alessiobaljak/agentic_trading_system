"""Prova 269, passo 1: candidati all'universo (solo chiusure e volumi grezzi, nessun rendimento).
Uso: python3 -m stock.ricerca.prova_269.universo"""
import os
import re

import pandas as pd

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.simboli import simboli_noti

P = DATI / "p269"
FONDO = (r"\bETF\b|\bETFs\b|\bETN\b|\bETNs\b|\bETP\b|\bFund\b|iShares|\bSPDR\b|ProShares|Direxion|PowerShares|Invesco (QQQ|DB)|Vanguard|WisdomTree|VanEck|"
         r"Market Vectors|Global X|Xtrackers|\b[1-4]X\b|Leveraged|\bInverse\b|Select Sector|VelocityShares|iPath|ETRACS|Exchange[- ]Traded|"
         r"Gold Trust|Silver Trust|Gold Shares|Oil Fund|Term Trust|Municipal|Closed[- ]End|Grayscale|Bitcoin|United States (Oil|Natural)|CurrencyShares|QQQ")
NON_AZIONE = r"American Depositar|\bADRs?\b|\bADSs?\b|Preferred|Warrants?\b|\bRights?\b|\bUnits?\b|Notes? due|Debenture|Depositary Shares|Depositary Receipt"
INIZIO, FINE = "2016-01-01", "2024-12-31"


def barre_grezze() -> pd.DataFrame:
    """sim, g, c, v (grezzi) di tutti i simboli noti: prima i file in casa, poi quelli mancanti scaricati da un altro giro (solo dati)."""
    noti = set(simboli_noti())
    file = {}
    for f in os.listdir(DATI):
        m = re.match(r"alpaca_(.+?)_1Day_(2015|2016)-01-01_(2024-12-31|2026-12-12)_raw\.csv\.gz$", f)
        if m and m.group(1) in noti:
            s = m.group(1)
            if s not in file or "2024-12-31" in f:
                file[s] = f
    pezzi = []
    for s, f in file.items():
        d = pd.read_csv(DATI / f, usecols=["ora", "Close", "Volume"])
        g = d.ora.astype(str).str[:10]
        k = (g >= INIZIO) & (g <= FINE)
        pezzi.append(pd.DataFrame({"sim": s, "g": g[k], "c": d.Close[k], "v": d.Volume[k]}))
    a = pd.concat(pezzi, ignore_index=True)
    a["g"] = pd.to_datetime(a.g)
    b = pd.read_parquet(DATI / "p233" / "barre_mancanti.parquet")
    b = b[~b.sim.isin(file) & b.sim.isin(noti) & (b.g >= INIZIO) & (b.g <= FINE)]
    d = pd.concat([a, b], ignore_index=True)
    return d[(d.v > 0) & (d.c > 0)].drop_duplicates(["sim", "g"])


def nomi() -> pd.DataFrame:
    n = pd.read_csv(DATI / "p233" / "nomi_titoli.csv", keep_default_na=False)
    return n.sort_values("stato").drop_duplicates("sim").set_index("sim")      # «active» prima


def main():
    P.mkdir(exist_ok=True)
    d = barre_grezze()
    n = nomi()
    escl = n.index[n.nome.str.contains(FONDO, case=False, regex=True) | n.nome.str.contains(NON_AZIONE, case=False, regex=True)]
    d = d[~d.sim.isin(set(escl))]
    d["mese"] = d.g.dt.to_period("M")
    d["dol"] = d.c * d.v
    m = d.sort_values("g").groupby(["sim", "mese"]).agg(dol=("dol", "sum"), c=("c", "last"), ug=("g", "last")).reset_index()
    D = m.pivot(index="mese", columns="sim", values="dol").fillna(0)
    D3 = D.rolling(3, min_periods=1).sum()
    fine_mese = d.groupby("mese").g.max()
    righe = []
    for mese in D3.index:
        if mese < pd.Period("2016-03", "M"):
            continue
        x = m[m.mese == mese]
        x = x[(x.c >= 5) & (x.ug == fine_mese[mese])]                  # quota l'ultimo giorno del mese
        t = D3.loc[mese].reindex(x.sim).sort_values(ascending=False).head(900)
        righe += [{"mese": str(mese), "sim": s, "dol3": v} for s, v in t.items()]
    c = pd.DataFrame(righe)
    c.to_parquet(P / "candidati.parquet")
    sims = sorted(c.sim.unique())
    d[d.sim.isin(sims)][["sim", "g", "c", "v"]].to_parquet(P / "grezze_candidati.parquet")
    senza = [s for s in sims if s not in n.index]
    (P / "senza_nome.txt").write_text(" ".join(senza))
    print("simboli con barre", d.sim.nunique(), "candidati (primi 900 di ogni mese)", len(sims), "mesi", c.mese.nunique(), "senza nome", len(senza))
    primi = c[c.groupby("mese").dol3.rank(ascending=False) <= 650].sim.unique()
    print("senza nome nei primi 650:", " ".join(s for s in senza if s in set(primi)))


if __name__ == "__main__":
    main()

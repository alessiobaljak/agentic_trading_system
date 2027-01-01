"""Prova 331: segnali, universo e serie di prezzi. Nessun rendimento. Letture in AMBIGUITA.md. Uso: python3 -m stock.ricerca.prova_331.dati  (scrive dati/p331/segnali.parquet)."""
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.rettifiche import ELENCO

warnings.filterwarnings("ignore")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
P = D / "p331"
IWM_F = D / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz"
CAL = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(IWM_F).ora.str[:10]))
RETT = pd.read_csv(ELENCO, keep_default_na=False)
FONDO = re.compile(r"\b(ETF|ETN|ETFs|Fund|iShares|SPDR|ProShares|Direxion|Closed[- ]End|Municipal|Income Trust|Term Trust|Dividend Trust|Opportunit(y|ies) Trust)\b", re.I)
PROVA = ("CBX", "IGZ", "ZBZX")


def nomi():
    return pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome


def fondo(nome, h):
    """Il nome è quello di oggi: vale solo per le serie vive a fine 2024 (una serie finita prima ha un simbolo riusato). OPI è una società immobiliare."""
    return bool(FONDO.search(str(nome))) and h.index[-1] >= pd.Timestamp("2024-12-20") and "Office Properties" not in str(nome)


def barre(cols=None):
    B = pd.read_parquet(D / "barre_tutte.parquet", filters=[("col", "in", list(cols))] if cols is not None else None)
    B = B[(B.dollari > 0) & (B.data <= "2024-12-31")]
    base = B.col.str.split("~").str[0]
    return B[~base.isin(PROVA) & ~((base == "IBO") & (B.data < "2019-01-01"))]


def serie(h, col):
    """Barre di una serie con le rettifiche degli scorpori sbagliati."""
    h = h.set_index("data")[["o_a", "c_a", "c_r", "dollari"]].sort_index()
    for g, k, nota in RETT[RETT.simbolo == col.split("~")[0]][["giorno", "fattore", "nota"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g not in h.index:
            continue
        if str(nota).startswith("un giorno solo"):
            h.loc[g, ["o_a", "c_a"]] /= float(k)
            continue
        prima = h.c_a[:g - pd.Timedelta(days=1)]
        if len(prima):
            f = h.o_a[g] / prima.iloc[-1]
            h.loc[h.index < g, ["o_a", "c_a"]] *= f
    return h


def regali():
    """Righe di cessione (D) di dirigenti, consiglieri e soci oltre il 10%, senza le ripetizioni delle rettifiche."""
    g = pd.read_parquet(P / "regali.parquet")
    n = {"righe_G": len(g)}
    g = g[g.TRANS_ACQUIRED_DISP_CD == "D"]
    n["cessioni"] = len(g)
    g = g[g.ruolo.str.contains("Director|Officer|TenPercentOwner", na=False)].copy()
    n["di_chi_comanda"] = len(g)
    g["az"] = pd.to_numeric(g.TRANS_SHARES, errors="coerce")
    g["cik"] = g.ISSUERCIK.astype(int)
    prima_az = g.groupby(["cik", "chi", "fatto", "az"]).dep.transform("min")
    prima = g.groupby(["cik", "chi", "fatto"]).dep.transform("min")
    rip = (g.dep > prima_az) | (g.DOCUMENT_TYPE.str.endswith("/A") & (g.dep > prima))
    g = g[~rip]
    n["senza_ripetizioni"] = len(g)
    return g, n


def depositi(g, minimo_giorni=None):
    """Una riga per deposito: azioni date via (per V2 solo quelle depositate almeno 30 giorni dopo il regalo)."""
    if minimo_giorni:
        g = g[(g.dep - g.fatto).dt.days >= minimo_giorni]
    return g.groupby(["ACCESSION_NUMBER", "cik", "dep"], as_index=False).az.sum()


def collega(d):
    """Per ogni (società, giorno di deposito) la serie di prezzi più scambiata che passa l'universo nel giorno di borsa prima dell'entrata."""
    L = pd.read_parquet(D / "legame_tutte.parquet")
    L = L[L.cik.isin(set(d.cik))]
    B = barre(set(L.col))
    S = {c: serie(h, c) for c, h in B.groupby("col", observed=True)}
    per = {c: x for c, x in L.groupby("cik")}
    nm = nomi()
    conta = dict(senza_serie=0, fondo=0, prezzo=0, scambi=0, sotto_1milione=0, senza_barra_entrata=0)
    righe = []
    fondi = set()
    for (cik, dep), x in d.groupby(["cik", "dep"]):
        i = int(CAL.searchsorted(dep, side="right"))
        if i < 1 or i >= len(CAL):
            continue
        t, vig = CAL[i], CAL[i - 1]
        scelte, motivo = [], "senza_serie"
        for r in per.get(cik, pd.DataFrame()).itertuples():
            h = S.get(r.col)
            if h is None or not (r.da <= vig <= r.a) or vig not in h.index:
                continue
            nome = nm.get(r.col.split("~")[0], "")
            if fondo(nome, h):
                fondi.add((r.col, nome))
                motivo = "fondo"
                continue
            p = h.loc[:vig]
            if not 5 <= p.c_r.iloc[-1] <= 250:
                motivo = "prezzo"
                continue
            if len(p) < 20 or p.dollari.iloc[-20:].median() < 5e6:
                motivo = "scambi"
                continue
            prec = h.c_r.loc[dep - pd.Timedelta(days=10):dep - pd.Timedelta(days=1)]
            if not len(prec):
                motivo = "senza_serie"
                continue
            scelte.append((float(p.dollari.iloc[-20:].median()), r.col, float(prec.iloc[-1])))
        if not scelte:
            conta[motivo] += 1
            continue
        med, col, prezzo = max(scelte)
        valore = float((x.az * prezzo).max())
        if valore < 1e6:
            conta["sotto_1milione"] += 1
            continue
        righe.append(dict(cik=cik, dep=dep, i=i, col=col, dol=med, valore=valore, forza=valore / med))
    return pd.DataFrame(righe), S, conta, fondi


def segnali():
    g, n = regali()
    out = []
    for v, d in (("V1", depositi(g)), ("V2", depositi(g, 30))):
        C, _, conta, fondi = collega(d)
        C["versione"] = v
        out.append(C)
        n[v] = dict(societa_giorni=len(C), scartati=conta, per_anno=C.dep.dt.year.value_counts().sort_index().to_dict())
        if v == "V1":
            v3 = C[C.valore >= 5e6].assign(versione="V3")
            out.append(v3)
            n["V3"] = dict(societa_giorni=len(v3))
            n["fondi_esclusi"] = sorted(fondi)
    return pd.concat(out, ignore_index=True), n


if __name__ == "__main__":
    C, n = segnali()
    C.to_parquet(P / "segnali.parquet", index=False)
    import json
    (Path(__file__).parent / "conteggi.json").write_text(json.dumps(n, indent=1, default=str))
    for k in ("righe_G", "cessioni", "di_chi_comanda", "senza_ripetizioni", "V1", "V2", "V3"):
        print(k, n[k])
    print("fondi esclusi", len(n["fondi_esclusi"]), [f[0] for f in n["fondi_esclusi"]][:30])
    v = C[C.versione == "V1"]
    print("serie", v.col.nunique(), "valore/scambi mediani", round(v.forza.median(), 2), "max valore (mld)", round(v.valore.max() / 1e9, 1), "oltre 500 milioni", int((v.valore > 5e8).sum()))
    nm = nomi()
    sosp = sorted({(c, nm.get(c.split("~")[0], "")) for c in v.col if re.search(r"Trust|Shares|Portfolio|Capital Corp", str(nm.get(c.split("~")[0], "")))})
    (P / "sospetti_fondi.txt").write_text("\n".join(f"{a} {b}" for a, b in sosp))
    print("nomi con Trust o simili", len(sosp))

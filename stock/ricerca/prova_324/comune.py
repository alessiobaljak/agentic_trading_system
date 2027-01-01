"""Prova 324: calendario, serie di prezzi e candidati (tutti i filtri che non leggono la copertina). Solo dati fino al 31/12/2024. Letture in AMBIGUITA.md."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_324")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); P = DATI / "p324"
IWMF = DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz"
CAL = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(IWMF).ora.str[:10]))
APERTURE = (CAL + pd.Timedelta("09:30:00")).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
RETT = pd.read_csv(ELENCO, keep_default_na=False)


def barre(cols=None):
    B = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("col", "in", list(cols))] if cols is not None else None)
    return B[(B.dollari > 0) & (B.data <= "2024-12-31")]


def serie(B):
    """col -> barre del titolo, con gli scorpori sbagliati resi neutri (rettifiche)."""
    out = {}
    for col, h in B.groupby("col", observed=True):
        h = h.set_index("data")[["o_a", "c_a", "c_r", "dollari"]].sort_index()
        for g in pd.to_datetime(RETT.giorno[RETT.simbolo == col.split("~")[0]]):
            prima = h.c_a[:g - pd.Timedelta(days=1)]
            if g in h.index and len(prima):
                f = h.o_a[g] / prima.iloc[-1]; h.loc[h.index < g, ["o_a", "c_a"]] *= f
        out[col] = h
    return out


def seduta_entrata(pub_utc):
    """Indice in CAL della prima seduta che apre almeno 30 minuti dopo la pubblicazione."""
    return int(APERTURE.searchsorted(pub_utc + pd.Timedelta(minutes=30), side="left"))


def registrazioni():
    """Una riga per fascicolo: primo EFFECT (mai visto), primo deposito, e l'elenco dei depositi prima dell'EFFECT."""
    d = pd.read_csv(P / "depositi.csv", names=["cik", "fn", "form", "acc", "utc", "data", "doc"], keep_default_na=False).drop_duplicates(["cik", "fn", "acc", "form"])
    d["utc"] = pd.to_datetime(d.utc); R = []
    for (cik, fn), x in d.groupby(["cik", "fn"]):
        x = x.sort_values("utc"); e = x[x.form == "EFFECT"]; f = x[x.form != "EFFECT"]
        if e.empty or f.empty: continue
        pub = e.utc.iloc[0]; prima = f[(f.utc < pub) & f.form.isin(["S-1", "S-1/A", "S-3", "S-3/A"])]
        if prima.empty or f.form.iloc[0] == "S-3ASR": continue
        R.append(dict(cik=cik, fn=fn, pub=pub, primo=f.utc.iloc[0], modulo=prima.form.iloc[-1], depositi=[(a, b) for a, b in zip(prima.acc[::-1], prima["doc"][::-1])]))
    return pd.DataFrame(R)


def candidati():
    R = registrazioni(); n = dict(fascicoli_con_effect=len(R))
    R = R[(R.pub >= "2016-01-01") & (R.pub < "2025-01-01")].copy(); n["effect_2016_2024"] = len(R)
    R["i"] = [seduta_entrata(t) for t in R.pub]; R = R[R.i < len(CAL)]
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[L.cik.isin(set(R.cik))]
    S = serie(barre(set(L.col))); soc = pd.read_csv(P / "societa.csv", names=["cik", "nome", "settore"], keep_default_na=False).drop_duplicates("cik").set_index("cik")
    righe = []; conta = dict(senza_prezzi=0, meno_126_sedute=0, meno_20_sedute=0, sotto_3=0, sotto_1milione=0)
    per = {c: x for c, x in L.groupby("cik")}
    for r in R.itertuples():
        t = CAL[r.i]; vig = CAL[r.i - 1] if r.i else None; scelte = []; motivo = "senza_prezzi"
        for x in per.get(r.cik, pd.DataFrame()).itertuples():
            h = S.get(x.col)
            if h is None or vig is None or not (x.da <= vig <= x.a + pd.Timedelta(days=7)) or vig not in h.index: continue
            p = h.loc[:vig]; primo = r.primo.normalize()
            if not (len(h.loc[:primo - pd.Timedelta(days=1)]) >= 126 or h.index[0] <= pd.Timestamp("2016-01-08")): motivo = "meno_126_sedute"; continue
            if len(p) < 20: motivo = "meno_20_sedute"; continue
            if p.c_r.iloc[-1] < 3: motivo = "sotto_3"; continue
            med = float(p.dollari.iloc[-20:].median())
            if med < 1e6: motivo = "sotto_1milione"; continue
            scelte.append((med, x.col))
        if not scelte: conta[motivo] += 1; continue
        med, col = max(scelte)
        s = soc.loc[r.cik] if r.cik in soc.index else None
        righe.append(dict(cik=r.cik, fn=r.fn, pub=r.pub, primo=r.primo, modulo=r.modulo, depositi=r.depositi, i=r.i, entrata=t, col=col, dol=med,
                          nome="" if s is None else s["nome"], settore="" if s is None else str(s["settore"])))
    n.update(conta); C = pd.DataFrame(righe); n["da_leggere_la_copertina"] = len(C)
    return C, S, n

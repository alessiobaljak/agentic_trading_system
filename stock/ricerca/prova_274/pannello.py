"""Prova 274: il pannello dei prezzi giornalieri (2016-2024). Uso: python3 -m stock.ricerca.prova_274.pannello scarica   (solo i simboli del legame che mancano)."""
import io, sys, contextlib
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_272 import completa as K
from stock.ricerca.legame import legame, attacca
from stock.ricerca.dati_comuni import elenco_titoli
from stock.ricerca import rettifiche

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p274"
FONDI = (r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|"
         r"Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b")
COL = ["sim", "col", "g", "o_a", "c_a", "c_r", "dol"]


def scarica():
    S = pd.read_parquet(C / "segnali.parquet")
    ck = set(S[(S.rs > 0) & (S.ricavi >= 25e6) & (S.depositato >= "2013-01-01")].cik)
    L = legame()
    have = set(pd.read_parquet(D / "p176d_barre.parquet", columns=["simbolo"]).simbolo)
    m = sorted(set(L[L.cik.isin(ck) & ~L.sim.isin(have) & (L.a >= "2016-01-01")].sim))
    m = [s for s in m if __import__("re").fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", s)]
    print("simboli da chiedere", len(m))
    for adj in ("raw", "all"):
        f = C / f"extra_{adj}.parquet"
        if f.exists():
            continue
        R = []
        for i in range(0, len(m), 100):
            R += K.barre(m[i:i + 100], "1Day", adj)
        d = pd.DataFrame(R, columns=K.COL)
        d = d[(d.g <= "2024-12-31") & (d.v > 0)]
        d.to_parquet(f)
        print(adj, len(d), "barre", d.sim.nunique(), "simboli")


def _lunghe(d):
    d = d[(d.g <= "2024-12-31") & (d.v > 0)].copy()
    d["g"] = pd.to_datetime(d.g)
    d["dol"] = d.v * d.vw_r
    return d


def pannello():
    p = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari", "v_a"])
    p = p[p.v_a > 0].rename(columns={"simbolo": "sim", "data": "g", "dollari": "dol"})[COL]
    p["col"] = p.col.astype(str); p["g"] = pd.to_datetime(p.g)
    note = {}
    # buchi di p272: solo i giorni che mancano, riportati sulla correzione del pannello
    m = pd.read_parquet(D / "p272" / "giorni_mancanti.parquet")
    m = m[m.v > 0].copy(); m["g"] = pd.to_datetime(m.g); m["dol"] = m.v * m.vw
    nuovi = []
    for s, x in m.groupby("sim"):
        v = p[p.sim == s]
        y = x[~x.g.isin(set(v.g))].copy()
        if y.empty:
            continue
        com = x.merge(v[["g", "c_a"]], on="g", suffixes=("", "_p")).sort_values("g")
        if len(com):
            fatt = (com.c_a_p / com.c_a)
            y["o_a"] *= fatt.iloc[0]; y["c_a"] *= fatt.iloc[0]
            y["col"] = v.col.iloc[-1]
        else:
            y["col"] = s + "~m"
        nuovi.append(y[["sim", "col", "g", "o_a", "c_a", "c_r", "dol"]])
    note["righe da p272"] = int(sum(map(len, nuovi)))
    p = pd.concat([p] + nuovi, ignore_index=True)
    # simboli del legame scaricati da questa prova
    r, a = (pd.read_parquet(C / f"extra_{k}.parquet") for k in ("raw", "all"))
    e = a[["sim", "g", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"}).merge(r[["sim", "g", "c", "v", "vw"]].rename(columns={"c": "c_r"}), on=["sim", "g"])
    e = e[e.v > 0].copy(); e["g"] = pd.to_datetime(e.g); e["dol"] = e.v * e.vw; e["col"] = e.sim + "~e"
    e = e[~e.sim.isin(set(p.sim))][COL]
    # doppioni: la stessa serie sotto un altro nome (stessa chiusura grezza lo stesso giorno) toglie la serie vecchia in quei giorni
    k = e[["g", "c_r", "sim"]].merge(p[["g", "c_r", "col"]], on=["g", "c_r"])
    n = k.groupby(["sim", "col"]).size()
    lung = p.groupby("col").size(); lung_e = e.groupby("sim").size()
    doppi = [(s, c) for (s, c), v in n.items() if v >= 60 and v >= .9 * min(lung[c], lung_e[s])]
    via = pd.MultiIndex.from_frame(e[["sim", "g"]].merge(pd.DataFrame(doppi, columns=["sim", "col"]), on="sim")[["col", "g"]])
    prima = len(p)
    p = p[~pd.MultiIndex.from_frame(p[["col", "g"]]).isin(via)]
    note.update({"serie aggiunte dal legame": int(e.sim.nunique()), "serie doppie sotto altro nome": len(doppi), "righe doppie tolte": prima - len(p)})
    p = pd.concat([p, e], ignore_index=True).drop_duplicates(["col", "g"]).sort_values(["col", "g"]).reset_index(drop=True)
    # correzioni di Alpaca nel verso sbagliato: solo dove il salto è ancora nella serie
    el = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
    fatte = 0
    for s, g in el[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        for c in p.col[(p.sim == s) & (p.g == g)].unique():
            x = p[p.col == c]
            q = x[x.g < g]
            if q.empty or abs(np.log(float(x.c_a[x.g == g].iloc[0]) / float(q.c_a.iloc[-1]))) <= .15:
                continue
            tab = x.set_index("g")
            with contextlib.redirect_stdout(io.StringIO()):
                Cn, On = rettifiche.correggi(tab[["c_a"]].rename(columns={"c_a": s}), tab[["o_a"]].rename(columns={"o_a": s}))
            p.loc[x.index, "c_a"] = Cn[s].to_numpy(); p.loc[x.index, "o_a"] = On[s].to_numpy(); fatte += 1
    note["correzioni applicate"] = fatte
    return p, note


def con_societa(p):
    """Media in dollari di 63 barre, fine mese, fondi fuori, prime 2.500, prezzo >= 5 $, società dal legame."""
    p["dv"] = p.groupby("col", sort=False).dol.rolling(63, min_periods=63).mean().to_numpy()
    giorni = pd.Series(np.sort(p.g.unique()))
    fm = giorni.groupby(giorni.dt.to_period("M")).max()
    x = p[p.g.isin(set(fm)) & p.dv.notna()].copy()
    nomi = elenco_titoli().set_index("simbolo").nome.astype(str)
    x = x[~x.sim.isin(set(nomi[nomi.str.contains(FONDI, case=False, regex=True)].index))]
    x["posto"] = x.groupby("g").dv.rank(ascending=False, method="first")
    x = x[(x.posto <= 2500) & (x.c_r >= 5)]
    return attacca(x[["g", "sim", "col", "dv", "c_r"]])


if __name__ == "__main__":
    if sys.argv[1] == "scarica":
        scarica()

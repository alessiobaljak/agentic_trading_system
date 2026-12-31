"""Prova 268: prezzi a tavole, date dei cambi, segnale (pressione) e scelta dei titoli. Nessun rendimento di conto. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_268.segnale  ->  dati/p268/segnali.pkl (tutto quello che serve a aste.py e conto.py)"""
import pickle
from collections import defaultdict
import numpy as np, pandas as pd
from stock.ricerca.prova_268 import abbina as a
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie

FONDI = ("XBI", "XHB", "XOP", "XRT", "KRE", "XME"); CAMBI = (3, 6, 9, 12)


def calendario():
    s = pd.read_csv(a.D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-12-31") & (s.index <= "2024-12-31")]


def venerdi(anno, mese, n):
    return [g for g in pd.date_range(f"{anno}-{mese:02d}-01", periods=28) if g.weekday() == 4][n - 1]


def prima(K, g): return K[K.searchsorted(g, "right") - 1]
def dopo(K, g): return K[K.searchsorted(g, "left")]


def eventi(K):
    R, ultimo = [], None
    for anno in range(2016, 2025):
        for mese in range(1, 13):
            f2, f3 = venerdi(anno, mese, 2), venerdi(anno, mese, 3); vero = mese in CAMBI; v3 = prima(K, f3)
            if ultimo is not None:
                i = K.get_loc(v3)
                R.append(dict(nome=f"{anno}-{mese:02d}", vero=vero, v2=prima(K, f2), lun=dopo(K, f2 + pd.Timedelta(days=3)), mer=prima(K, f3 - pd.Timedelta(days=2)), v3=v3,
                              v3p=K[i + 5] if i + 5 < len(K) else None, base=ultimo))
            if vero: ultimo = v3
    return R


def tavole(t, K):
    b = a.barre(); b = b[b.col.isin(set(t.col.dropna()))].drop_duplicates(["col", "data"]); controlla_serie(pd.DatetimeIndex(b.data.unique()))
    sim = b.drop_duplicates("col").set_index("col").simbolo
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(K) for k in ("c_a", "o_a", "c_r", "dollari")}
    # correggi() vuole il simbolo come nome di colonna: un giro per volta con simboli tutti diversi
    giro = sim.groupby(sim).cumcount()
    for j in sorted(giro.unique()):
        col = list(giro[giro == j].index); nomi = {c: sim[c] for c in col}
        C, O = correggi(T["c_a"][col].rename(columns=nomi), T["o_a"][col].rename(columns=nomi))
        T["c_a"][col] = C[[nomi[c] for c in col]].to_numpy()
    # la stessa società su due serie (nome vecchio e nuovo) conta una volta: resta la più lunga
    R = T["c_r"].round(2); n = R.notna().sum().sort_values(ascending=False); visti = {}; uno = {}
    firme = defaultdict(list)
    for c in n.index:
        x = R[c].dropna(); chiavi = list(zip(x.index, x.to_numpy(), (T["dollari"][c].reindex(x.index) / 1e3).round()))
        comuni = pd.Series([visti[k] for k in chiavi if k in visti], dtype=object).value_counts()
        if len(comuni) and comuni.iloc[0] >= 0.9 * len(chiavi): uno[c] = comuni.index[0]; continue
        uno[c] = c
        for k in chiavi: visti[k] = c
    return T, sim, uno


def scegli(press):
    p = press.dropna()
    return list(p[p > 0].sort_values(ascending=False).head(10).index), list(p[p < 0].sort_values().head(10).index)


def pressioni(e, r=None):
    """e: evento preparato. r: lista di vettori di rendimenti per fondo (per il rimescolato)."""
    ordini = defaultdict(float)
    for k, f in enumerate(e["fondi"]):
        x = f["r"] if r is None else r[k]; o = f["A"] / f["N"] * (1 - (1 + x) / (1 + x).mean())
        for c, v in zip(f["col"], o): ordini[c] += v
    return pd.Series({c: v / e["adv"][c] for c, v in ordini.items() if c in e["adv"]}, dtype=float)


def main():
    t = pd.read_parquet(a.P / "abbinati.parquet"); E = pd.read_csv(a.Q / "elenchi.csv", dtype={"periodo": str, "deposito": str})
    E = E.drop_duplicates(["fondo", "periodo", "deposito"]); S = calendario(); K = S.index
    T, sim, uno = tavole(t, K); C, Cr, D = T["c_a"], T["c_r"], T["dollari"]
    t = t.assign(col=t.col.map(uno)); R = []; salti = []
    for e in eventi(K):
        v2 = e["v2"]; j = K.get_loc(v2); ult = D.iloc[max(0, j - 19):j + 1]
        adv = ult.mean()[ult.count() >= 10]; e["fondi"] = []
        for fondo in FONDI:
            x = E[(E.fondo == fondo) & (pd.to_datetime(E.deposito) < v2)].sort_values(["deposito", "periodo"]).iloc[-1]
            y = t[(t.fondo == fondo) & (t.periodo == x.periodo) & (t.deposito == x.deposito)].drop_duplicates(["nome", "cusip", "azioni", "valore"])
            quota = y.valore[y.col.notna()].sum() / y.valore.sum()
            if quota < 0.90: salti.append((fondo, e["nome"], round(float(quota), 4), "sotto 0,90")); continue
            col = list(y[y.col.notna()].sort_values("valore", ascending=False).col.drop_duplicates())
            r = (C.loc[v2, col] / C.loc[e["base"], col] - 1).dropna()
            e["fondi"].append(dict(fondo=fondo, col=list(r.index), r=r.to_numpy(float), A=float(x.patrimonio), N=len(y)))
        tutti = {c for f in e["fondi"] for c in f["col"]}
        e["adv"] = {c: float(adv[c]) for c in tutti if c in adv.index and Cr.at[v2, c] >= 5}
        p = pressioni(e); e["pressione"] = p; e["compre"], e["vendite"] = scegli(p)
        R.append(e)
    # le 100 più scambiate di ogni giorno di segnale (per lo scarto quando manca l'asta)
    b = pd.read_parquet(a.D / "barre_complete.parquet", columns=["simbolo", "data", "dollari"]); giorni = {e["v2"] for e in R}
    b = b[b.data.isin(giorni)].sort_values("dollari", ascending=False); cento = {g: set(x.simbolo.head(100)) for g, x in b.groupby("data")}
    usati = sorted({c for e in R for c in e["adv"]})
    pickle.dump(dict(eventi=R, K=K, spy=S, C=C[usati], Cr=Cr[usati], sim=sim.reindex(usati), cento=cento, salti=salti), open(a.P / "segnali.pkl", "wb"))
    v = [e for e in R if e["vero"]]; f = [e for e in R if not e["vero"]]
    tutti = pd.concat([e["pressione"] for e in v]).abs(); sel = pd.concat([e["pressione"].reindex(e["compre"] + e["vendite"]) for e in v]).abs()
    print("eventi veri", len(v), "finti", len(f), "| coppie saltate per copertura", len(salti), "| titoli per evento vero", int(np.median([len(e["adv"]) for e in v])))
    print("lati con meno di 10: compre", sum(len(e["compre"]) < 10 for e in R), "vendite", sum(len(e["vendite"]) < 10 for e in R))
    print("pressione oltre il 10% degli scambi medi: tutti", int((tutti > .1).sum()), "di", len(tutti), "| scelti", int((sel > .1).sum()), "di", len(sel))
    w = pd.read_csv(ELENCO, keep_default_na=False); W = {(s, pd.Timestamp(g)) for s, g in zip(w.simbolo, w.giorno)}
    n = sum(any((sim.get(c), g) in W for g in K[K.get_loc(e["base"]) + 1:K.get_loc(e["v3"]) + 6]) for e in R for c in e["adv"])
    print("titoli-evento con un giorno di correzione sbagliata nella finestra:", n)


if __name__ == "__main__": main()

"""Prova 309: prezzi, universo ed eventi (nessun rendimento). Uso: python3 -m stock.ricerca.prova_309.dati -> conta gli eventi."""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import taglia

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p309"; QUI = Path(__file__).parent
FINE = pd.Timestamp("2024-12-31")
NON_AZIONE = re.compile(r"\bETF\b|\bETN\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Acquisition Corp|Acquisition Co\b|Acquisition Company|"
                        r"Blank Check|Depositary|\bADR\b|\bADS\b|Preferred|Warrants?\b|\bRights\b|Notes due", re.I)


def prezzi():
    """Tavole giorni x serie (float32 per risparmiare memoria): apertura e chiusura corrette, chiusura grezza, dollari."""
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.o_a > 0) & (p.data <= FINE) & (p.data >= "2015-01-01")]
    nome = p.groupby("col").simbolo.first()
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)).astype("float64" if k in ("o_a", "c_a") else "float32") for k in ("o_a", "c_a", "c_r", "dollari")}
    del p
    R = pd.read_csv(ELENCO, keep_default_na=False); K = T["c_a"].index
    per_simbolo = nome.reset_index().groupby("simbolo").col.apply(list).to_dict()
    inv = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in per_simbolo.get({"UTX": "RTX"}.get(s, s), []):
                if T["c_r"].at[g, c] > 0: inv.setdefault(s, c)
    if inv:
        cc = pd.DataFrame({s: T["c_a"][c] for s, c in inv.items()}); oo = pd.DataFrame({s: T["o_a"][c] for s, c in inv.items()})
        cc2, oo2 = correggi(cc, oo)
        for s, c in inv.items(): T["c_a"][c] = cc2[s]; T["o_a"][c] = oo2[s]
    return T, nome


def prepara():
    T, nome = prezzi()
    K = T["c_a"].index; cols = np.array(T["c_a"].columns)
    med = T["dollari"].fillna(0).rolling(20, min_periods=20).median()
    rango = med.rank(axis=1, ascending=False, method="first")
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    brutti = {s for s, n in tit.items() if NON_AZIONE.search(n)}
    soc = pd.read_parquet(D / "societa.parquet")
    finte = set(soc.cik[soc.nome.str.contains("PRODUCTION DATA IN QA|CHANGE APPLICANT", case=False)]) | {1068125, 1068126, 1068127, 1068128}
    veicoli = set(soc.cik[soc.settore == "6770"])
    settore = {c: s[:1] for c, s in zip(soc.cik, soc.settore) if s}
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    L = L[~L.cik.isin(finte | veicoli) & ~L.simbolo.isin(brutti) & L.col.isin(cols)].copy()
    ind = {c: i for i, c in enumerate(cols)}; L["j"] = L.col.map(ind)
    # ammesso[t, j]: il giorno t (vigilia) il titolo passa prezzo e scambi
    ok = ((T["c_r"] >= 5) & (med >= 1e6)).to_numpy()
    d = pd.read_parquet(D / "depositi.parquet")
    d = d[~d.cik.isin(finte)].copy()
    ny = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    giorno = ny.dt.normalize() + pd.to_timedelta(np.where(ny.dt.hour >= 9, 1, 0), "D")
    d["t"] = K.searchsorted(giorno)                       # prima seduta >= giorno
    d = d[(giorno <= FINE) & (d.t < len(K))]
    return dict(T=T, K=K, cols=cols, med=med.to_numpy(), rango=rango.to_numpy(), L=L, ok=ok, depositi=d, settore=settore, veicoli=veicoli, finte=finte)


def serie_di(G, t):
    """cik -> colonna migliore (più scambiata) fra le serie ammesse al giorno prima di t."""
    v = t - 1
    if v < 0: return {}
    g = G["K"][v]; L = G["L"]
    x = L[(L.da <= g) & (L.a >= g)]
    x = x[G["ok"][v, x.j.to_numpy()]]
    x = x.assign(m=G["med"][v, x.j.to_numpy()]).sort_values("m", ascending=False).drop_duplicates("cik")
    return dict(zip(x.cik.astype(int), x.j.astype(int)))


def eventi(G):
    """Un evento per società e giorno d'ingresso, con la serie scelta. sola = nessun comunicato del gruppo aveva la voce 2.02."""
    d = G["depositi"]; K = G["K"]
    d = d[d.t > 0].assign(con202=lambda x: x.voci.str.split(",").map(lambda v: "2.02" in v))
    R = []
    for t, g in d.groupby("t"):
        if K[t].year < 2016: continue
        m = serie_di(G, t)
        for cik, x in g.groupby("cik"):
            if cik in m: R.append((int(t), int(cik), m[cik], not x.con202.any()))
    return pd.DataFrame(R, columns=["t", "cik", "j", "sola"])


if __name__ == "__main__":
    G = prepara(); E = eventi(G); K = G["K"]
    E.assign(data=K[E.t], simbolo=G["cols"][E.j]).to_csv(QUI / "eventi.csv", index=False)
    print("eventi dopo i filtri", len(E), "società", E.cik.nunique(), "senza 2.02", int(E.sola.sum()))
    print("per anno", pd.Series(K[E.t].year).value_counts().sort_index().to_dict())
    print("comunicati dal 2016 senza prove SEC", int((G["depositi"].utc >= "2016").sum()), "società", G["depositi"].cik.nunique())
    print("società con comunicato ma senza alcuna serie nel legame", len(set(G["depositi"].cik) - set(G["L"].cik.astype(int))))

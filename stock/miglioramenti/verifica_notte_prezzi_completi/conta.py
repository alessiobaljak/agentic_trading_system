"""Conteggio prima delle regole (voce 6): in quali giorni le società scaricate da prova_272/completa.py mancano dalla tavola della 176 V2.
Nessun rendimento: della tavola si leggono solo giorno, titolo, chiusura e prezzo delle 15:45. Solo fino al 31/12/2024. Nessuna richiesta in rete.
Uso: python3 -m stock.miglioramenti.verifica_notte_prezzi_completi.conta"""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_140 import comune as co

QUI = Path(__file__).parent
D = dc.DATI
FINE = pd.Timestamp("2024-12-31")


def nuove():
    """Le barre giornaliere scaricate dalla 272 (31 simboli)."""
    e = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "p272" / "giorni_*.parquet")))]).drop_duplicates(["sim", "g"])
    e = e[(e.v > 0) & (e.g <= "2024-12-31")].copy()
    e["data"] = pd.to_datetime(e.g)
    e["dol"] = e.v * e.vw
    return e.sort_values(["sim", "data"])


def universo_nuovo(e):
    """La regola della 176 con in più i mesi delle società nuove che le barre mensili non hanno sotto quel simbolo."""
    s = pd.read_parquet(D / "p176d_scoperti.parquet")
    s["mese"] = pd.PeriodIndex(s.mese, freq="M")
    base = pd.concat([co.mensili_vecchi("sviluppo"), co.righe_mensili(s)], ignore_index=True)
    ha = set(zip(base.simbolo, pd.to_datetime(base.ora).dt.to_period("M")))
    m = e.groupby(["sim", e.data.dt.to_period("M")]).agg(Close=("c_r", "last"), dol=("dol", "sum")).reset_index()
    m = m[[(a, b) not in ha for a, b in zip(m.sim, m.data)]]
    extra = pd.DataFrame(dict(simbolo=m.sim, ora=m.data.dt.to_timestamp(), Close=m.Close, Volume=1.0, PrezzoMedio=m.dol))
    vecchia = dc.mensili_tutti
    dc.mensili_tutti = lambda *a, **k: pd.concat([base, extra], ignore_index=True)
    try:
        u15, u5 = dc.universo_mensile(1500), dc.universo_mensile(500)
    finally:
        dc.mensili_tutti = vecchia
    u15["gruppo"] = np.where(pd.MultiIndex.from_frame(u15[["mese", "simbolo"]]).isin(pd.MultiIndex.from_frame(u5[["mese", "simbolo"]])), 500, 1500)
    return u15[u15.mese >= "2017-12-01"], len(extra)


def presenti(giorni, sim):
    out = set()
    for f in giorni:
        d = pd.read_parquet(f, columns=[sim, "g"])
        out |= set(zip(d[sim], pd.to_datetime(d.g)))
    return out


def main():
    e = nuove()
    S = sorted(e.sim.unique())
    u, n_extra = universo_nuovo(e)
    vecchio = pd.read_csv(D / "p176d" / "elenco.csv", parse_dates=["mese"], keep_default_na=False)
    kn, kv = set(zip(u.mese, u.simbolo)), set(zip(vecchio.mese, vecchio.simbolo))
    entrati, usciti = kn - kv, kv - kn
    T = pd.read_parquet(D / "p176d" / "tavola.parquet", columns=["g", "sim", "ch", "P1"])
    assert T.g.max() <= FINE
    cal = pd.DatetimeIndex(np.sort(T.g.unique()))
    # giorni in cui la società sarebbe idonea: nell'universo del mese, chiusura vera almeno 5 $, 60 sedute di storia
    e["storia"] = e.groupby("sim").cumcount() + 1
    e["mese"] = e.data.dt.to_period("M").dt.to_timestamp()
    x = e.merge(u[["mese", "simbolo", "gruppo"]], left_on=["mese", "sim"], right_on=["mese", "simbolo"])
    x = x[x.data.isin(cal) & (x.c_r >= 5) & (x.storia >= 60)]
    # stesso simbolo nella tavola
    base = T.sim.str.split("~").str[0]
    stesso = set(zip(base[base.isin(S)], T.g[base.isin(S)]))
    x["come"] = np.where([(a, b) in stesso for a, b in zip(x.sim, x.data)], "stesso simbolo", "")
    # altro simbolo: stessa chiusura (entro 0,2%) in almeno metà dei giorni
    y = x[x.come == ""][["sim", "data", "c_r"]]
    j = y.merge(T[T.g.isin(set(y.data))][["g", "sim", "ch"]].rename(columns={"sim": "altro", "g": "data"}), on="data")
    j = j[(j.ch / j.c_r - 1).abs() < 0.002]
    n = j.groupby(["sim", "altro"]).size()
    tot = y.groupby("sim").size()
    alias = {}
    for (s, a), k in n.items():
        if k >= 20 and k >= 0.3 * tot[s]:
            alias.setdefault(s, []).append(a)
    sotto = set()
    for s, L in alias.items():
        q = j[(j.sim == s) & j.altro.isin(L)]
        sotto |= set(zip(q.sim, q.data))
    x.loc[[c == "" and (s, d) in sotto for s, d, c in zip(x.sim, x.data, x.come)], "come"] = "altro simbolo"
    x.loc[x.come == "", "come"] = "manca"
    m = x[x.come == "manca"]
    x[["sim", "data", "gruppo", "come"]].to_csv(QUI / "giorni_idonei.csv", index=False)
    t = x.groupby(["sim", "come"]).size().unstack(fill_value=0)
    t["mesi mancanti"] = m.groupby("sim").mese.nunique()
    t["sotto"] = [" ".join(alias.get(s, [])) for s in t.index]
    t.fillna({"mesi mancanti": 0}).to_csv(QUI / "conteggio.csv")
    print("simboli scaricati", len(S), "| mesi-simbolo aggiunti alle barre mensili", n_extra, "| universo: entrati", len(entrati), "usciti", len(usciti))
    print("giorni-società idonei", len(x), x.come.value_counts().to_dict())
    print("società che mancano in almeno un giorno", m.sim.nunique(), "| mesi-società", len(m[["sim", "mese"]].drop_duplicates()), "| mesi di calendario", m.mese.nunique(), "| gruppo 500", round((m.gruppo == 500).mean(), 2) if len(m) else 0)
    print("mancanti per anno (giorni)", m.groupby(m.data.dt.year).size().to_dict(), "| società al giorno", round(len(m) / len(cal), 1))
    print("righe della tavola", len(T), "| giorni", len(cal), cal.min().date(), cal.max().date())
    print("per società (giorni mancanti):", m.groupby("sim").size().sort_values(ascending=False).to_dict())
    print("trovate sotto altro simbolo:", alias)
    # che cosa c'è già in casa per i giorni mancanti
    giorni = set(zip(m.sim, m.data))
    aste = presenti(glob.glob(str(D / "aste1500" / "*.parquet")) + glob.glob(str(D / "aste500" / "*.parquet")) + glob.glob(str(D / "p176d" / "aste_*.parquet")), "sim")
    dopo = {(s, cal[i + 1]) for s, d in giorni for i in [cal.get_loc(d)] if i + 1 < len(cal)}
    print("aste mancanti: chiusura del giorno", len(giorni - aste), "di", len(giorni), "| apertura del giorno dopo", len(dopo - aste), "di", len(dopo))
    for nome, cart, pref in (("15:45", ("ore1545_1500",), "p1"), ("15:30", ("quarti", "quarti_1500"), "q")):
        gg = {d for _, d in giorni}
        L = [f for c in cart for f in glob.glob(str(D / c / "*.parquet")) if pd.Timestamp(Path(f).stem) in gg] + [f for f in glob.glob(str(D / "p176d" / f"{pref}_*.parquet")) if pd.Timestamp(f[-18:-8]) in gg]
        ha = set()
        for f in L:
            g = pd.Timestamp(f[-18:-8])
            ha |= {(s, g) for s in pd.read_parquet(f, columns=["sim"]).sim.unique()}
        if pref == "p1":
            v = pd.concat([pd.read_csv(f, usecols=["giorno", "simbolo"], keep_default_na=False, parse_dates=["giorno"]) for f in glob.glob(str(D / "ore1545" / "p1545_*.csv.gz"))])
            v = v[v.simbolo.isin(S)]
            ha |= set(zip(v.simbolo, v.giorno))
        man = giorni - ha
        print("minuti delle", nome, "mancanti", len(man), "di", len(giorni), "| giorni di borsa da chiedere", len({d for _, d in man}))


if __name__ == "__main__":
    main()

"""Prova 221: prezzi, legame e universo di ogni seduta (AMBIGUITA 10-13). Solo fino al 31/12/2024. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_221.pannello"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import attacca
from stock.ricerca.rettifiche import correggi
from stock.ricerca.vault import FINE_SVILUPPO as FINE, controlla_serie
from stock.ricerca.prova_214.dati import lega, vietati          # codice riusato: legame sul pannello e filtro dei nomi

DATI = Path(__file__).resolve().parents[1] / "dati"; D = DATI / "p221"


def spy():
    """SPY con rendimento totale da Yahoo (README, 30 dicembre 2026)."""
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    d = d[(d.index >= "2016-01-04") & (d.index <= FINE)]
    return pd.DataFrame({"O": d.Open * d["Adj Close"] / d.Close, "C": d["Adj Close"], "OR": d.Open, "CR": d.Close})


def costruisci():
    s = spy(); cal = s.index; controlla_serie(s)
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "v_a", "dollari"])
    d = d[(d.data <= FINE) & (d.data >= cal[0]) & (d.v_a > 0) & (d.c_a > 0) & (d.c_r > 0)]
    d = d[~d.simbolo.isin(vietati()) & d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")]
    assert not d.duplicated(["col", "data"]).any() and d.data.isin(cal).all()
    T = {k: d.pivot(index="data", columns="col", values=c).reindex(cal).astype("float64") for k, c in (("C", "c_a"), ("O", "o_a"), ("CR", "c_r"), ("DOL", "dollari"))}
    T["O"] = T["O"].where(T["O"] > 0)
    L = lega(T["CR"]); L.to_parquet(D / "legame.parquet", index=False)
    med = T["DOL"].rolling(20, min_periods=20).median().shift(1); amm = (T["CR"].shift(1) >= 5) & (med >= 1e7)
    cols = [c for c in T["C"].columns if amm[c].any()]
    nomi = pd.Series([c.split("~")[0] for c in cols], index=cols); gruppo = nomi.groupby(nomi).cumcount(); mercato = s.C.pct_change()
    for k in sorted(gruppo.unique()):
        cc = gruppo.index[gruppo == k]
        C, O = correggi(T["C"][cc].set_axis(nomi[cc].to_numpy(), axis=1), T["O"][cc].set_axis(nomi[cc].to_numpy(), axis=1), mercato=mercato)
        T["C"][cc], T["O"][cc] = C.to_numpy(), O.to_numpy()
    i, j = np.nonzero(amm[cols].to_numpy())
    u = pd.DataFrame({"i": i, "j": j, "g": cal[i], "sim": np.array(cols)[j], "med": med[cols].to_numpy()[i, j]})
    u["posto"] = u.groupby("i").med.rank(ascending=False, method="first").astype("int32")
    u["g"] = u.g.astype("datetime64[ns]"); u = attacca(u, L)
    u.to_parquet(D / "universo.parquet", index=False)
    for k in ("C", "O", "CR"):
        T[k][cols].astype("float32").to_parquet(D / f"barre_{k}.parquet", compression="zstd")
    n = u.groupby("i").size(); l = u.dropna(subset=["cik"])
    print("serie", len(cols), "| ammesse per seduta mediana", int(n.median()), "| con societa'", round(len(l) / len(u), 3))
    print("con societa' per anno", l.groupby(l.g.dt.year).size().div(u.groupby(u.g.dt.year).size()).round(3).to_dict())


if __name__ == "__main__":
    costruisci()

"""Prova 330: grandezza media dello scambio, movimento e scelte di ogni giorno. Nessun rendimento di strategia.
Uso: python3 -m stock.ricerca.prova_330.grandezza"""
import glob
from pathlib import Path
import numpy as np, pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p330")
N = 4


def matrici():
    return {k: pd.read_parquet(D / f"m_{k}.parquet") for k in ("o_a", "c_a", "c_r", "dollari")}


def unisci(solo_prima=False):
    """Barre grezze scaricate appoggiate ai giorni delle serie dell'universo; `torna` = chiusura e controvalore combaciano."""
    T = matrici(); cols = sorted(pd.read_parquet(D / "universo.parquet", columns=["col"]).col.unique())
    nome = pd.read_parquet(D / "nomi.parquet").simbolo
    cr = T["c_r"][cols]; dol = T["dollari"][cols]
    i, j = np.nonzero(~np.isnan(cr.to_numpy()))
    x = pd.DataFrame(dict(data=cr.index[i], col=np.array(cols, dtype=object)[j], c_r=cr.to_numpy("float64")[i, j], dollari=dol.to_numpy("float64")[i, j]))
    x["simbolo"] = nome.reindex(x.col).to_numpy(); x["data"] = x.data.astype("datetime64[ns]")

    def appoggia(cartella):
        f = sorted(glob.glob(str(D / cartella / "*.parquet")))
        if not f: return None
        b = pd.concat([pd.read_parquet(z) for z in f]); b["data"] = b.data.astype("datetime64[ns]")
        b = b[(b.v > 0)].drop_duplicates(["simbolo", "data"], keep="last")
        m = x[["simbolo", "data"]].merge(b, on=["simbolo", "data"], how="left")
        ok = ((m.c.to_numpy("float64") / x.c_r.to_numpy() - 1).__abs__() <= 0.01) & ((m.v.to_numpy() * m.vw.to_numpy("float64") / x.dollari.to_numpy() - 1).__abs__() <= 0.05)
        return m, ok

    m, ok = appoggia("barre")
    for k in ("o", "c", "v", "vw", "n"): x[k] = m[k].to_numpy()
    x["torna"] = ok
    if not solo_prima:
        r = appoggia("ripasso")
        if r is not None:
            m, ok2 = r; usa = ~x.torna.to_numpy() & ok2
            for k in ("o", "c", "v", "vw", "n"): x.loc[usa, k] = m[k].to_numpy()[usa]
            x.loc[usa, "torna"] = True
    return x


def scelte_del_giorno(mov, gra, quali):
    """mov, gra: vettori dei titoli del giorno in un universo. Rende gli indici: lunghi, corti per `quali`."""
    n = len(mov); q = n // 5
    ordine = np.argsort(mov, kind="stable"); scesi, saliti = ordine[:q], ordine[n - q:]
    ha = lambda v: v[~np.isnan(gra[v])]
    piccoli = lambda v, k: ha(v)[np.argsort(gra[ha(v)], kind="stable")[:k]]
    grossi = lambda v, k: ha(v)[np.argsort(-gra[ha(v)], kind="stable")[:k]]
    if quali == "v1": return piccoli(scesi, N), piccoli(saliti, N)
    if quali == "v2": return np.r_[piccoli(scesi, 2), grossi(saliti, 2)], np.r_[piccoli(saliti, 2), grossi(scesi, 2)]
    if quali == "senza": return scesi[:N], saliti[::-1][:N]
    raise ValueError(quali)


def main():
    x = unisci()
    u = pd.read_parquet(D / "universo.parquet")
    print("righe barre", len(x), "tornano", round(float(x.torna.mean()), 4))
    x["s"] = np.where(x.torna & (x.n > 0), x.v * x.vw.astype("float64") / x.n.where(x.n > 0), np.nan)
    x = x.sort_values(["col", "data"])
    T = matrici(); ca = T["c_a"]
    i = ca.index.get_indexer(x.data); j = ca.columns.get_indexer(x.col)
    x["c_a"] = ca.to_numpy()[i, j]
    g = x.groupby("col", sort=False)
    recente = g.s.transform(lambda s: s.rolling(5, min_periods=4).mean())
    base = g.s.transform(lambda s: s.rolling(60, min_periods=48).median().shift(5))
    x["gra"] = recente / base
    x["mov"] = x.c_a / g.c_a.shift(5) - 1
    x["calo"] = (x.c_a / g.c_a.shift(1) - 1) <= -0.10 + 1e-9
    u["data"] = u.data.astype("datetime64[ns]")
    u = u.merge(x[["col", "data", "gra", "mov", "calo"]], on=["col", "data"], how="left")
    assert u.mov.notna().all()
    u = u.sort_values(["data", "posto"]).reset_index(drop=True)
    u[["data", "col", "simbolo", "posto", "c_r", "gra", "mov", "calo"]].to_parquet(D / "segnale.parquet", index=False, compression="zstd")
    print("senza grandezza: primi 500", round(float(u[u.posto <= 500].gra.isna().mean()), 4), "501-1500", round(float(u[u.posto > 500].gra.isna().mean()), 4))
    servono = []
    for data, y in u.groupby("data"):
        a = y[y.posto <= 500]; q = len(a) // 5; o = np.argsort(a.mov.to_numpy(), kind="stable")
        s = list(a.simbolo.to_numpy()[np.r_[o[:q], o[-q:]]])
        b = y[y.posto > 500]
        l, c = scelte_del_giorno(b.mov.to_numpy(), b.gra.to_numpy(), "v1")
        s += list(b.simbolo.to_numpy()[np.r_[l, c]])
        servono += [(data, z) for z in s]
    s = pd.DataFrame(servono, columns=["data", "simbolo"]); s.to_parquet(D / "servono.parquet", index=False)
    print("coppie giorno-titolo per le aste", len(s))


if __name__ == "__main__":
    main()

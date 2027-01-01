"""Prova 330: prezzi (matrici giorni x serie) e universo di ogni giorno (posti 1-1500). Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_330.universo"""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.prova_327.comune import prezzi
from stock.ricerca.prova_329.universo import FONDI, FONDI_A_MANO, RIUSATI

QUI = Path(__file__).resolve().parent; DATI = QUI.parent / "dati"; D = DATI / "p330"; TMP = D / "tmp"
FINE = pd.Timestamp("2024-12-31")
# fondi usciti dalla borsa, senza nome in titoli_alpaca.csv, visti scorrendo i simboli senza nome dell'universo (data check, nessun rendimento)
FONDI_PIU = {"BNO", "FNDF", "OIL", "SPTS", "UNG", "USL", "WEAT", "PCI"}
PROVA_BORSA = re.compile(r"^(Z[A-Z]ZZT|ZTST|ZTEST|ZVV|ZEXIT|ZIEXT|ZXIET|ATEST|CTEST|PTEST|NTEST|MTEST|CBO|CBX|IBO|IGZ)(\.[A-Z]+)?$")


def carica_prezzi():
    f = [D / f"m_{k}.parquet" for k in ("o_a", "c_a", "c_r", "dollari")]
    if not all(x.exists() for x in f):
        T, nome = prezzi()
        for x, k in zip(f, ("o_a", "c_a", "c_r", "dollari")): T[k].to_parquet(x, compression="zstd")
        nome.rename("simbolo").to_frame().to_parquet(D / "nomi.parquet")
    return {k: pd.read_parquet(x) for x, k in zip(f, ("o_a", "c_a", "c_r", "dollari"))}, pd.read_parquet(D / "nomi.parquet").simbolo


def esclusi(nome):
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = ({s for s, n in t.items() if FONDI.search(n)} - RIUSATI) | FONDI_A_MANO | FONDI_PIU
    return np.array([nome[c] in fondo or bool(PROVA_BORSA.match(nome[c]) and not (nome[c] == "IBO" and c.startswith("IBO~2024"))) for c in nome.index])


def universo():
    T, nome = carica_prezzi(); K = T["c_a"].index; cols = T["c_a"].columns
    nome = nome.reindex(cols)
    dol = T["dollari"].to_numpy("float64"); cr = T["c_r"].to_numpy("float64")
    med = np.full(dol.shape, np.nan, "float32"); conta = np.zeros(dol.shape, "int32")
    for j in range(len(cols)):                                     # sulle barre della serie, non sui giorni di calendario
        i = np.flatnonzero(~np.isnan(dol[:, j]))
        if len(i) < 65: continue
        med[i, j] = pd.Series(dol[i, j]).rolling(20).median().to_numpy(); conta[i, j] = np.arange(1, len(i) + 1)
    no = esclusi(nome)
    ok = ~np.isnan(med) & (conta >= 65) & (cr >= 5 - 1e-9) & (cr <= 250 + 1e-9) & ~no[None, :]
    i, j = np.nonzero(ok)
    u = pd.DataFrame(dict(data=K[i], col=cols[j], i=i.astype("int32"), j=j.astype("int32"), med=med[i, j], c_r=cr[i, j], dollari=dol[i, j]))
    n = len(u); u = u.assign(_d=u.dollari.round(0), _c=u.c_r.round(2), _o=u.col.map(u.col.value_counts()))
    u = u.sort_values("_o", kind="stable").drop_duplicates(["data", "_c", "_d"], keep="last").drop(columns=["_d", "_c", "_o"])
    print("doppioni nome vecchio/nuovo tolti", n - len(u))
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    L = L[L.col.isin(set(cols))].sort_values("da"); u = u.sort_values("data", kind="stable")
    u = pd.merge_asof(u, L[["col", "da", "a", "cik"]].rename(columns={"da": "data"}).assign(data=lambda x: x.data.astype("datetime64[ns]")),
                      on="data", by="col")
    u["cik"] = u.cik.where(u.data <= u.a).fillna(-1).astype("int64")
    u = u.drop(columns="a").sort_values(["data", "med"], ascending=[True, False], kind="stable")
    n = len(u); u = u[(u.cik < 0) | ~u.duplicated(["data", "cik"])]
    print("seconde classi della stessa società tolte", n - len(u))
    u["posto"] = u.groupby("data").cumcount() + 1
    u = u[u.posto <= 1500].copy(); u["simbolo"] = nome.reindex(u.col).to_numpy()
    u.to_parquet(D / "universo.parquet", index=False, compression="zstd")
    n = u.groupby("data").size(); print("giorni", len(n), n.index[0].date(), n.index[-1].date(), "titoli al giorno", int(n.min()), int(n.max()), "serie", u.col.nunique(), "nei primi 500", u[u.posto <= 500].col.nunique())
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    s = u[u.posto <= 500].groupby("simbolo").agg(giorni=("data", "size"), cik=("cik", "max"), med=("med", "median"))
    s = s[s.cik < 0].sort_values("giorni", ascending=False); s["nome"] = t.reindex(s.index).fillna("?"); s.to_csv(TMP / "senza_societa_primi500.csv")
    print("primi 500 senza società: simboli", len(s), "quota dei posti", round(float(s.giorni.sum() / (u.posto <= 500).sum()), 4))


if __name__ == "__main__":
    TMP.mkdir(parents=True, exist_ok=True)
    universo()

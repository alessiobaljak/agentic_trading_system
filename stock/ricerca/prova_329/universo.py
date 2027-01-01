"""Prova 329: universo di ogni giorno (V1/V3) e candidati della V2. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_329.universo"""
import re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p329"; FINE = pd.Timestamp("2024-12-31")
FONDI = re.compile(r"\bETFs?\b|\bETNs?\b|\bETP\b|\bFunds?\b|\bFd\b|Exchange[- ]Traded|ProShares|Direxion|iShares|\bSPDR\b|PowerShares|VelocityShares|\biPath\b|MicroSectors|GraniteShares|WisdomTree (?!, Inc)|VanEck|Global X|"
                   r"First Trust |Invesco (QQQ|DB|CurrencyShares)|Grayscale|Bitwise|Sprott Physical|abrdn|Aberdeen Standard|Teucrium|Tidal Trust|T-Rex|Defiance|YieldMax|Roundhill|Tradr|Leverage Shares|Bitcoin Trust|Gold (Mini )?(Shares|Trust)|Silver Trust|\bWarrants?\b|\bRights?\b|\bPreferred\b|Notes due|Debentures", re.I)
RIUSATI = {"BITA", "AAAP", "INFO", "SDC", "ULTI", "WT"}                          # simboli di società oggi presi da un fondo
FONDI_A_MANO = {"DWTI", "UWTI", "SPYU", "ETH", "MSTX"}
PROVA_BORSA = {"IGZ", "CBX", "CBO", "IBO"}                                         # titoli di prova della borsa (IBO solo prima del 2024)


def barre():
    d = pd.read_parquet(D / "barre_tutte.parquet"); d = d[(d.dollari > 0) & (d.c_r > 0) & (d.c_a > 0) & (d.data <= FINE)]
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = {s for s, n in nomi.items() if FONDI.search(n)} - RIUSATI
    via = d.simbolo.isin(fondo | FONDI_A_MANO) | (d.simbolo.isin(PROVA_BORSA) & ~((d.simbolo == "IBO") & (d.data >= "2024-01-01")))
    d = d[~via].sort_values(["col", "data"]).reset_index(drop=True)
    return d


def prepara():
    d = barre()
    # scorpori corretti nel verso sbagliato: correggi() sui soli titoli dell'elenco
    e = pd.read_csv(ELENCO, keep_default_na=False); tocca = d.simbolo.isin(set(e.simbolo))
    x = d[tocca]; uno = x.drop_duplicates(["simbolo", "data"], keep="last")
    Ct = uno.pivot(index="data", columns="simbolo", values="c_a"); Ot = uno.pivot(index="data", columns="simbolo", values="o_a")
    C2, O2 = correggi(Ct, Ot)
    for nome, T in (("c_a", C2), ("o_a", O2)):
        s = T.stack().rename("v"); k = pd.MultiIndex.from_arrays([x.data, x.simbolo]); v = s.reindex(k).to_numpy()
        d.loc[x.index, nome] = np.where(np.isfinite(v), v, d.loc[x.index, nome])
    g = d.groupby("col", sort=False)
    d["med"] = g.dollari.transform(lambda s: s.rolling(20, min_periods=20).median())
    d["med_prima"] = g.med.shift(1); d["ca_prima"] = g.c_a.shift(1); d["cr_prima"] = g.c_r.shift(1); d["g_prima"] = g.data.shift(1)
    d["k"] = d.c_a / d.c_r
    return d


def senza_doppioni(u):
    n = len(u); u = u.assign(_d=u.dollari.round(0)).drop_duplicates(["data", "c_r", "_d"], keep="last").drop(columns="_d")
    print("doppioni nome/vecchio nome tolti", n - len(u)); return u


def universi():
    d = prepara()
    u = d[d.med.notna() & d.c_r.between(5, 250)]; u = senza_doppioni(u)
    u = u.sort_values(["data", "med"], ascending=[True, False], kind="stable"); u = u[u.groupby("data").cumcount() < 500]
    v = d[d.med_prima.notna() & d.cr_prima.between(3, 400)]; v = senza_doppioni(v)
    v = v.sort_values(["data", "med_prima"], ascending=[True, False], kind="stable"); v = v[v.groupby("data").cumcount() < 560]
    return d, u, v


if __name__ == "__main__":
    C.mkdir(parents=True, exist_ok=True)
    d, u, v = universi()
    u.to_parquet(C / "u1.parquet", index=False); v.to_parquet(C / "u2.parquet", index=False)
    chiavi = pd.concat([u[["col"]], v[["col"]]]).col.unique()
    d[d.col.isin(chiavi)][["col", "simbolo", "data", "o_a", "c_a", "c_r", "k"]].to_parquet(C / "barre.parquet", index=False, compression="zstd")
    n = u.groupby("data").size(); print("giorni", len(n), n.index[0].date(), n.index[-1].date(), "titoli al giorno", int(n.min()), int(n.max()), "V2", len(v), "serie", len(chiavi))

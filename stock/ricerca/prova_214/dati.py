"""Prova 214: universo mensile, sedi, settori e prezzi (REGOLE.md, AMBIGUITA.md). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_214.dati"""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import legame as LG
from stock.ricerca.rettifiche import correggi

DATI = Path(__file__).resolve().parents[1] / "dati"; D = DATI / "p214"; FINE = pd.Timestamp("2024-12-31")
K = dict(dtype={"simbolo": str}, keep_default_na=False)
FONDI = r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b"
ALTRI = r"\bWarrants?\b|\bUnits?\b|\bRights?\b|Preferred|Depositary"
FF = {"NoDur": [(100, 999), (2000, 2399), (2700, 2749), (2770, 2799), (3100, 3199), (3940, 3989)],
      "Durbl": [(2500, 2519), (2590, 2599), (3630, 3659), (3710, 3711), (3714, 3714), (3716, 3716), (3750, 3751), (3792, 3792), (3900, 3939), (3990, 3999)],
      "Manuf": [(2520, 2589), (2600, 2699), (2750, 2769), (3000, 3099), (3200, 3569), (3580, 3629), (3700, 3709), (3712, 3713), (3715, 3715), (3717, 3749), (3752, 3791), (3793, 3799), (3830, 3839), (3860, 3899)],
      "Enrgy": [(1200, 1399), (2900, 2999)], "Chems": [(2800, 2829), (2840, 2899)], "BusEq": [(3570, 3579), (3660, 3692), (3694, 3699), (3810, 3829), (7370, 7379)],
      "Telcm": [(4800, 4899)], "Utils": [(4900, 4949)], "Shops": [(5000, 5999), (7200, 7299), (7600, 7699)], "Hlth": [(2830, 2839), (3693, 3693), (3840, 3859), (8000, 8099)], "Money": [(6000, 6999)]}


def ff12(sic):
    if pd.isna(sic): return ""
    s = int(sic)
    return next((k for k, v in FF.items() if any(a <= s <= b for a, b in v)), "Other")


def calendario():
    d = pd.read_csv(DATI / "alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz"); d.index = pd.to_datetime(d.ora.str[:10])
    return d[d.index <= FINE][["Close", "Volume"]]


def sedi():
    s = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "sub_*.parquet")))])
    s["data"] = pd.to_datetime(s.filed, format="%Y%m%d"); s = s[s.data <= FINE]; s["cik"] = s.cik.astype("int64")
    return s.sort_values(["data", "adsh"])


def pannello_lungo():
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "c_a", "c_r", "v_a", "dollari"])
    return d[(d.data <= FINE) & (d.v_a > 0) & (d.c_a > 0) & (d.c_r > 0)]


def vietati():
    t = pd.read_csv(DATI / "titoli_alpaca.csv", **K).set_index("simbolo"); nomi = t.nome.astype(str)
    return set(nomi[nomi.str.contains(FONDI, case=False, regex=True) | nomi.str.contains(ALTRI, case=False, regex=True)].index)


def lega(C):
    """legame.impronte + legame.scegli sulle serie del pannello (colonne «SIM~n»), con i moduli fino al 31/12/2024."""
    from stock.ricerca.prova_184.scarica import moduli
    op = pd.concat([pd.read_parquet(f, columns=["cik", "giorno", "prezzo"]) for f in sorted(glob.glob(str(DATI / "p196" / "ins" / "*.parquet")))])
    op = op[op.giorno <= FINE].groupby(["cik", "giorno"], as_index=False).prezzo.median()
    m = moduli(); m = m[m.data <= FINE]
    # legame.scegli scarta i simboli oltre 6 lettere: ogni serie prende un nome corto; i moduli con simboli senza serie restano (danno la vita della società)
    corto = {c: f"c{i}" for i, c in enumerate(C.columns)}
    cols = pd.DataFrame({"col": list(corto.values()), "sim": [c.split("~")[0] for c in C.columns]})
    j = m[["data", "cik", "sim"]].merge(cols, on="sim", how="left"); j["sim"] = j.col.fillna(j.sim)
    L = LG.scegli(LG.impronte(op, C.rename(columns=corto)), j[["data", "cik", "sim"]])
    L = L[L.sim.isin(set(corto.values()))]
    return L.assign(sim=L.sim.map({v: k for k, v in corto.items()}))


def pannello():
    """Chiusure corrette e grezze (giorni x serie), legame e candidati di ogni mese del segnale."""
    d = pannello_lungo(); cal = calendario().index
    d = d[~d.simbolo.isin(vietati()) & d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")]
    assert not d.duplicated(["col", "data"]).any()
    CR = d.pivot(index="data", columns="col", values="c_r").reindex(cal)
    L = lega(CR); L.to_parquet(D / "legame_pannello.parquet", index=False)
    d = d.assign(mese=d.data.dt.to_period("M"))
    ultimo = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    W = d.pivot_table(index="mese", columns="col", values="dollari", aggfunc="sum").reindex(ultimo.index)
    R = W.fillna(0).rolling(12, min_periods=1).sum().where(W.notna())
    x = R.stack().rename("dol12").reset_index(); x.columns = ["mese", "sim", "dol12"]
    x = x[x.mese <= pd.Period("2024-11")]; x["g"] = x.mese.map(ultimo).astype("datetime64[ns]")
    px = CR.stack().rename("grezzo").reset_index(); px.columns = ["g", "sim", "grezzo"]; px["g"] = px.g.astype("datetime64[ns]")
    x = x.merge(px, on=["g", "sim"])
    x = x[x.grezzo >= 5].reset_index(drop=True)
    x = LG.attacca(x, L)
    senza = x[x.cik.isna()]
    x = x[x.cik.notna()].copy(); x["cik"] = x.cik.astype("int64"); x["fine_mese"] = x.mese.dt.to_timestamp("M").dt.normalize().astype("datetime64[ns]")
    s = sedi()[["cik", "data", "sic", "countryba", "zipba"]].copy(); s["data"] = s.data.astype("datetime64[ns]")
    x = pd.merge_asof(x.sort_values("fine_mese", kind="stable"), s, left_on="fine_mese", right_on="data", by="cik")
    con10 = x.data.notna()
    x = x[(x.countryba == "US") & x.zipba.astype(str).str.match(r"\d{3}")].copy()
    x["zona"] = x.zipba.astype(str).str[:3]; x["ff"] = x.sic.map(ff12); x = x[x.ff != ""]
    x = x.sort_values(["mese", "dol12", "sim"], ascending=[True, False, True]).drop_duplicates(["mese", "cik"])
    u = x.groupby("mese").head(1500).copy(); u["posto"] = u.groupby("mese").cumcount()
    u.drop(columns=["fine_mese"]).to_parquet(D / "universo.parquet", index=False)
    cols = sorted(u.sim.unique())
    C = d[d.col.isin(cols)].pivot(index="data", columns="col", values="c_a").reindex(cal)[cols]
    # correggi() lavora per simbolo: si passa a gruppi in cui ogni simbolo compare una volta
    nomi = pd.Series([c.split("~")[0] for c in cols], index=cols); gruppo = nomi.groupby(nomi).cumcount()
    mercato = calendario().Close.pct_change()
    for k in sorted(gruppo.unique()):
        cc = gruppo.index[gruppo == k]; y = correggi(C[cc].set_axis(nomi[cc].to_numpy(), axis=1), mercato=mercato); C[cc] = y.to_numpy()
    C.to_parquet(D / "chiusure.parquet", compression="zstd"); CR[cols].astype("float32").to_parquet(D / "grezze.parquet", compression="zstd")
    n = u.groupby("mese").size()
    print("universo per mese min/med/max", n.min(), int(n.median()), n.max(), "| serie", len(cols), "| senza cik (quota righe)", round(len(senza) / (len(senza) + len(con10)), 3), "| con cik senza 10-K/Q", round(float((~con10).mean()), 3))
    print("legame:", L.tipo.value_counts().to_dict())
    z = senza.assign(r=senza.groupby("mese").dol12.rank(ascending=False))
    lim = u.groupby("mese").dol12.min(); g = senza[senza.dol12 > senza.mese.map(lim)]
    print("senza cik ma fra i più scambiati, al mese", round(len(g) / 107, 1), "|", g.groupby("sim").dol12.sum().sort_values(ascending=False).head(25).index.str.split("~").str[0].tolist())


if __name__ == "__main__":
    pannello()

"""Prova 257: bilanci al loro giorno, pannello dei prezzi, universo di fine mese e segnale. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_257.dati  -> scrive universo.parquet, conteggio.csv e controlli.txt in prova_257/ (pannello di passaggio nello scratchpad)."""
import glob
import os
import re
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.legame import attacca, legame
from stock.ricerca.rettifiche import correggi
from stock.ricerca.dati_comuni import elenco_titoli
from stock.ricerca.prova_257.scarica_prezzi import serie_utili

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
P = DATI / "p257"
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_257")
PASSAGGIO = Path("/tmp/claude-0/s/783908924507/scratchpad/p257_pannello.pkl")

FONDI_MIEI = set("""SPY IVV VOO VTI QQQ IWM DIA IWB IWD IWF IWN IWO IJH IJR MDY RSP EEM EFA VWO VEA IEMG IEFA AGG BND TLT IEF SHY LQD HYG JNK TIP MUB EMB BIL SHV
GLD IAU SLV USO UNG DBC GDX GDXJ XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY SMH SOXX IBB XBI KRE KBE XOP XHB ITB XRT XME OIH IYR VNQ ARKK ARKG ARKW ARKF
VXX VIXY UVXY SVXY TQQQ SQQQ QLD QID SSO SDS UPRO SPXU SPXL SPXS TNA TZA SOXL SOXS LABU LABD FAS FAZ NUGT DUST JNUG JDST YINN YANG TMF TMV UCO SCO BOIL KOLD
FXI KWEB ASHR EWJ EWZ EWW EWY EWT EWH EWG EWU INDA VGK EZU VIG VYM SCHD DVY SPLV USMV MTUM QUAL VLUE SIZE SCHB SCHX SCHA VB VO VV VUG VTV PFF BKLN SRLN
AMLP MLPA ICLN TAN LIT JETS MJ HACK SKYY BOTZ FDN VGT VHT VFH VDE MCHI EWC EWA RSX ERX ERY GUSH DRIP UDOW SDOW SH PSQ RWM DOG TBT TBF UUP FXE FXY""".split())
NOMI_FONDI = r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion"
NOMI_ALTRI = r"\bWarrants?\b|\bUnits?\b|Preferred|\bRights\b"
CASSA = "CashAndCashEquivalentsAtCarryingValue"
INVEST = ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
          "DebtSecuritiesCurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent"]
SENZA_DIVISIONE = ["MarketableSecurities", "AvailableForSaleSecuritiesDebtSecurities"]
FLUSSO = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
AZIONI = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
          "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding"]


def depositi():
    """Una riga per modulo: cassa, investimenti, flusso (cumulato dell'anno, dell'anno prima, mesi), azioni."""
    n = pd.concat([pd.read_parquet(f) for k in ("sec", "sec_extra") for f in sorted(glob.glob(str(P / k / "*.parquet")))], ignore_index=True)
    n = n[n.filed <= "20241231"]
    s = n.drop_duplicates("adsh")[["adsh", "cik", "name", "sic", "form", "period", "filed"]].copy()
    s["period"] = pd.to_datetime(s.period, format="%Y%m%d", errors="coerce")
    s["filed"] = pd.to_datetime(s.filed, format="%Y%m%d", errors="coerce")
    s = s.dropna(subset=["period", "filed"]).set_index("adsh")
    n["ddate"] = pd.to_datetime(n.ddate, format="%Y%m%d", errors="coerce")
    n = n[["adsh", "tag", "ddate", "qtrs", "uom", "value"]].dropna(subset=["ddate"]).join(s[["period"]], on="adsh", how="inner")
    qui = n.ddate == n.period
    usd = n.uom == "USD"

    def primo(tag, maschera):
        x = n[maschera & (n.tag == tag)].drop_duplicates("adsh").set_index("adsh").value
        return x.reindex(s.index)

    s["cassa"] = primo(CASSA, qui & usd & (n.qtrs == 0))
    def massimo(tags):
        return pd.concat([primo(t, qui & usd & (n.qtrs == 0)) for t in tags], axis=1).max(axis=1)

    s["inv"] = massimo(INVEST).fillna(massimo(SENZA_DIVISIONE)).fillna(0.0)
    # flusso: per modulo il cumulato piu' lungo che finisce alla chiusura del periodo, e lo stesso un anno prima
    f = n[usd & n.tag.isin(FLUSSO) & (n.qtrs >= 1) & (n.qtrs <= 4)].copy()
    f["ordine"] = f.tag.map({t: i for i, t in enumerate(FLUSSO)})
    f = f.sort_values(["adsh", "ordine"], kind="stable")
    ora = f[f.ddate == f.period].sort_values(["adsh", "ordine", "qtrs"], ascending=[True, True, False], kind="stable").drop_duplicates("adsh").set_index("adsh")
    s["k"] = ora.qtrs.reindex(s.index).astype("float")
    s["flusso_ora"] = ora.value.reindex(s.index)
    g = f.join(ora[["qtrs", "tag"]].rename(columns={"qtrs": "k", "tag": "tag_ora"}), on="adsh", how="inner")
    delta = (g.period - g.ddate).dt.days
    g = g[(g.qtrs == g.k) & (g.tag == g.tag_ora) & delta.between(330, 400)].drop_duplicates("adsh").set_index("adsh")
    s["flusso_prima"] = g.value.reindex(s.index)
    az = None
    fonte = None
    sh = n[n.uom == "shares"]
    for t in AZIONI:
        x = sh[sh.tag == t]
        if t != AZIONI[0]:
            x = x[x.ddate == x.period]
        x = x.sort_values(["adsh", "ddate", "qtrs"], ascending=[True, False, True], kind="stable").drop_duplicates("adsh").set_index("adsh")
        v = x.value.reindex(s.index).where(lambda z: z > 0)
        g2 = x.ddate.reindex(s.index)
        if az is None:
            az, fonte = v, g2.where(v.notna())
        else:
            nuovo = az.isna() & v.notna()
            az = az.where(~nuovo, v)
            fonte = fonte.where(~nuovo, g2)
    s["azioni"] = az
    s["giorno_azioni"] = fonte
    return s.reset_index()


def flusso_12(s):
    """Flusso degli ultimi 12 mesi, con i soli moduli depositati entro il modulo stesso."""
    anni = s[(s.form == "10-K") & (s.k == 4)].sort_values("filed")[["cik", "filed", "period", "flusso_ora"]]
    per = {c: g for c, g in anni.groupby("cik")}
    out = np.full(len(s), np.nan)
    for i, r in enumerate(s.itertuples(index=False)):
        if r.form == "10-K":
            if r.k == 4:
                out[i] = r.flusso_ora
            continue
        if not (r.k in (1, 2, 3)) or not np.isfinite(r.flusso_ora) or not np.isfinite(r.flusso_prima):
            continue
        g = per.get(r.cik)
        if g is None:
            continue
        atteso = r.period - pd.DateOffset(months=int(3 * r.k))
        g = g[(g.filed <= r.filed) & ((g.period - atteso).abs() <= pd.Timedelta(days=40))]
        if len(g):
            out[i] = g.flusso_ora.iloc[-1] + r.flusso_ora - r.flusso_prima
    return out


def azioni_conti(adsh):
    """Numero di azioni dalle voci di dati/conti/ per i bilanci dati, nell'ordine di AZIONI."""
    out = []
    for f in sorted(glob.glob(str(DATI / "conti" / "20[12]*.parquet"))):
        if Path(f).stem < "2014q1":
            continue
        x = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "period"], filters=[("uom", "==", "shares")])
        out.append(x[x.adsh.isin(adsh) & x.tag.isin(AZIONI) & (x.value > 0)])
    x = pd.concat(out, ignore_index=True)
    x = x[(x.tag == AZIONI[0]) | (x.ddate == x.period)].copy()
    x["ordine"] = x.tag.map({t: i for i, t in enumerate(AZIONI)})
    x = x.sort_values(["adsh", "ordine", "ddate", "qtrs"], ascending=[True, True, False, True], kind="stable").drop_duplicates("adsh").set_index("adsh")
    return x.value, pd.to_datetime(x.ddate, format="%Y%m%d", errors="coerce")


def _leggi(s):
    T = []
    for adj in ("raw", "all"):
        try:
            d = pd.read_csv(DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{adj}.csv.gz", usecols=["ora", "Open", "Close", "Volume"])
        except (FileNotFoundError, ValueError, pd.errors.EmptyDataError):
            return None
        d["g"] = d.ora.str[:10]
        T.append(d.set_index("g"))
    r, a = T
    j = r[["Open", "Close", "Volume"]].join(a[["Open", "Close"]], rsuffix="_a", how="inner")
    j.columns = ["ro", "rc", "v", "ao", "ac"]
    j["sim"] = s
    return j.reset_index()


def pannello():
    """Tavole giorni x serie: ro, rc (grezze), ao, ac (corrette), v."""
    S = serie_utili()
    F = set(os.listdir(DATI))
    casa = [s for s in S if all(f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{a}.csv.gz" in F for a in ("raw", "all"))]
    with Pool(4) as p:
        L = [x for x in p.map(_leggi, casa, chunksize=20) if x is not None and len(x)]
    nuovi = {}
    for adj in ("raw", "all"):
        nuovi[adj] = pd.concat([pd.read_parquet(f).astype({"sim": str}) for f in sorted(glob.glob(str(P / "barre" / f"{adj}_*.parquet")))], ignore_index=True)
    j = nuovi["raw"].merge(nuovi["all"][["sim", "g", "o", "c"]], on=["sim", "g"], suffixes=("", "_a"))
    j.columns = ["sim", "g", "ro", "rc", "v", "ao", "ac"]
    d = pd.concat(L, ignore_index=True)
    d["g"] = pd.to_datetime(d.g)
    d = pd.concat([d, j[~j.sim.isin(set(casa))]], ignore_index=True)
    d = d[(d.v > 0) & (d.rc > 0) & (d.ac > 0) & (d.g >= "2016-01-01") & (d.g <= "2024-12-31")].drop_duplicates(["sim", "g"])
    T = {k: d.pivot(index="g", columns="sim", values=k).astype("float32") for k in ("ro", "rc", "ao", "ac", "v")}
    return T, S


def main():
    D = depositi()
    D["flusso"] = flusso_12(D)
    ok = D.cassa.notna() & D.flusso.notna()
    D["mesi"] = np.where(ok & (D.flusso < 0), (D.cassa + D.inv) / (-D.flusso.where(D.flusso < 0)) * 12, np.nan)
    D.to_parquet(P / "depositi.parquet", index=False)
    print("moduli", len(D), "societa", D.cik.nunique(), "con cassa e flusso", round(float(ok.mean()), 3), flush=True)
    T, S = pannello()
    giorni = T["rc"].index
    print("serie con barre", T["rc"].shape[1], "giorni", len(giorni), flush=True)
    ac0 = T["ac"].copy()
    T["ac"], T["ao"] = correggi(T["ac"], T["ao"])
    E = elenco_titoli()
    nomi = E.set_index("simbolo").nome.astype(str)
    via = set(nomi[nomi.str.contains(NOMI_FONDI, case=False, regex=True) | nomi.str.contains(NOMI_ALTRI, case=False, regex=True)].index)
    via |= FONDI_MIEI | {s for s in T["rc"].columns if re.search(r"\.(WS|U|RT|WT|PR)[A-Z]?$", s)}
    dv = (T["rc"] * T["v"]).rolling(20, min_periods=15).median()
    fine = pd.Series(giorni, index=giorni).groupby(giorni.to_period("M")).last()
    Ts = list(fine)
    base = []
    for t in Ts:
        i = giorni.get_loc(t)
        c, m = T["rc"].iloc[i], dv.iloc[i]
        s = c.index[(c >= 5) & (m >= 5e6)]
        s = [x for x in s if x not in via]
        base.append(pd.DataFrame({"g": t, "prima": giorni[i - 1], "sim": s, "prezzo": c[s].to_numpy(float), "dv": m[s].to_numpy(float)}))
    U = pd.concat(base, ignore_index=True)
    U = attacca(U, legame())
    U = U[U.cik.notna()].copy()
    U["cik"] = U.cik.astype("int64")
    fatt = (T["rc"] / ac0).ffill().bfill()
    A = pd.read_parquet(DATI / "azioni_frontespizio.parquet")
    A["data"] = pd.to_datetime(A.data)
    A["giorno_dep"] = A.depositato.dt.normalize()
    A = A.sort_values(["data", "giorno_dep"], kind="stable")
    L = legame()
    nonfin = D[pd.to_numeric(D.sic, errors="coerce").notna() & ~pd.to_numeric(D.sic, errors="coerce").between(6000, 6999) & ~D.name.str.contains(NOMI_FONDI, case=False, regex=True)]
    senza = []
    for t in Ts:
        prima = giorni[giorni.get_loc(t) - 1]
        f = nonfin[(nonfin.filed <= prima) & (nonfin.period >= t - pd.Timedelta(days=200))].sort_values(["period", "filed"], kind="stable").drop_duplicates("cik", keep="last")
        f = f[f.mesi < 12]
        c = T["rc"].loc[t].dropna()
        v = attacca(pd.DataFrame({"g": t, "sim": c.index}), L).cik.dropna()
        senza.append({"g": t, "segnale": len(f), "senza_prezzi": int((~f.cik.isin(set(v.astype("int64")))).sum()), "cik_senza": set(f.cik[~f.cik.isin(set(v.astype("int64")))]), "cik": set(f.cik)})
    S0 = pd.DataFrame(senza)
    V = pd.DataFrame([{"anno": a, "media_al_mese_col_segnale": round(x.segnale.mean(), 1), "media_al_mese_senza_prezzi": round(x.senza_prezzi.mean(), 1),
                       "societa_nell_anno": len(set().union(*x.cik)), "di_cui_mai_con_prezzi": len(set().union(*x.cik_senza) - set().union(*[a - b for a, b in zip(x.cik, x.cik_senza)]))}
                      for a, x in S0.groupby(S0.g.dt.year)])
    V.to_csv(QUI / "senza_prezzi.csv", index=False)
    righe = []
    for t, u in U.groupby("g"):
        f = D[(D.filed <= u.prima.iloc[0]) & (D.period >= t - pd.Timedelta(days=200))]
        f = f.sort_values(["period", "filed"], kind="stable").drop_duplicates("cik", keep="last")
        x = u.merge(f[["cik", "adsh", "name", "sic", "form", "period", "filed", "cassa", "inv", "flusso", "mesi"]], on="cik")
        prima = u.prima.iloc[0]
        a = A[((A.giorno_dep <= prima) | (A.depositato.isna() & (A.data <= t - pd.Timedelta(days=75)))) & (A.data >= t - pd.Timedelta(days=250)) & (A.data <= prima)]
        a = a.drop_duplicates("cik", keep="last").set_index("cik")
        x["azioni"] = a.azioni.reindex(x.cik).to_numpy()
        x["giorno_azioni"] = a.data.reindex(x.cik).to_numpy()
        righe.append(x)
    U = pd.concat(righe, ignore_index=True)
    sic = pd.to_numeric(U.sic, errors="coerce")
    U = U[sic.notna() & ~sic.between(6000, 6999) & ~U.name.str.contains(NOMI_FONDI, case=False, regex=True)].copy()
    valore, giorno = azioni_conti(set(U.adsh[U.azioni.isna()]))
    manca = U.azioni.isna()
    U["fonte_azioni"] = np.where(manca, "conti", "frontespizio")
    U.loc[manca, "azioni"] = valore.reindex(U.adsh[manca]).to_numpy()
    U.loc[manca, "giorno_azioni"] = giorno.reindex(U.adsh[manca]).to_numpy()
    # azioni riportate alla scala di T se in mezzo c'e' un frazionamento
    col = {s: j for j, s in enumerate(fatt.columns)}
    F = fatt.to_numpy("float64")
    ig = giorni.get_indexer(U.g)
    ia = np.clip(giorni.searchsorted(U.giorno_azioni.fillna(U.period), side="right") - 1, 0, len(giorni) - 1)
    js = U.sim.map(col).to_numpy()
    r = F[ia, js] / F[ig, js]
    r = np.where(np.isfinite(r) & ((r > 1.3) | (r < 1 / 1.3)), r, 1.0)
    U["fraz"] = r
    U["valore"] = U.prezzo * U.azioni * r
    U = U[U.valore >= 3e8]
    U = U.sort_values(["g", "cik", "dv"], ascending=[True, True, False]).drop_duplicates(["g", "cik"]).reset_index(drop=True)
    U.drop(columns=["prima"]).to_parquet(QUI / "universo.parquet", index=False)
    g = U.assign(s12=U.mesi < 12, s24=U.mesi < 24, val=U.flusso.notna() & U.cassa.notna()).groupby("g")
    C = pd.DataFrame({"universo": g.size(), "valutabili": g.val.sum(), "sotto12": g.s12.sum(), "sotto24": g.s24.sum()})
    C.to_csv(QUI / "conteggio.csv")
    tieni = sorted(U.sim.unique())
    pd.to_pickle({k: T[k][tieni] for k in ("ro", "rc", "ao", "ac")}, PASSAGGIO)
    # copertura: quante societa' non finanziarie con moduli hanno una serie con barre
    nf = D[~pd.to_numeric(D.sic, errors="coerce").between(6000, 6999)]
    L = legame()
    legate = set(L.cik[L.sim.isin(set(T["rc"].columns))])
    cop = nf.assign(anno=nf.filed.dt.year, legata=nf.cik.isin(legate), breve=nf.mesi < 12).drop_duplicates(["anno", "cik", "breve"])
    t = cop.groupby(["anno", "breve"]).legata.mean().unstack().round(3)
    with open(QUI / "controlli.txt", "w") as h:
        h.write("quota di societa' non finanziarie con un modulo nell'anno che hanno una serie di prezzi (colonne: autonomia sotto 12 mesi no / si')\n")
        h.write(t.to_string() + "\n")
        h.write(f"serie chieste o in casa {len(S)}, con barre {T['rc'].shape[1]}; giorni {len(giorni)} dal {giorni[0].date()} al {giorni[-1].date()}\n")
        h.write(f"azioni dal frontespizio {float((U.fonte_azioni == 'frontespizio').mean()):.3f}\n")
        h.write(f"righe universo {len(U)}, valore oltre 4000 miliardi {int((U.valore > 4e12).sum())}, frazionamenti riportati {int((U.fraz != 1).sum())}\n")
    print("mediana sotto12", C.sotto12.median(), "min", C.sotto12.min(), "max", C.sotto12.max(), "| sotto24", C.sotto24.median(), "| universo mediano", C.universo.median(), "valutabili", C.valutabili.median())
    print(C.sotto12.groupby(C.index.year).median().to_dict())


if __name__ == "__main__":
    main()

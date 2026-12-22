"""Prova 149: serie per società, bilanci e tabella dei segnali di fine mese. NESSUN rendimento. Letture in AMBIGUITA.md.
  python3 -B -W ignore -m stock.ricerca.prova_149.segnali"""
import gzip
import json
import pickle

import numpy as np
import pandas as pd
import yfinance as yf

from stock.ricerca import vault
from stock.ricerca.prova_149 import frazionamenti as F, lega as L

QUI = L.QUI
RIS = QUI / "risultati"
DBV, NABRIVA = 1613780, 1641640          # ricevute americane pari a meno di un'azione ordinaria (AMBIGUITA.md, punto 23)
CAMPI = ["o", "c", "v", "o_s", "c_s", "o_a", "c_a"]
MODULI = ("10-K", "10-Q", "10-K/A", "10-Q/A", "10-KT", "10-QT", "10-KT/A", "10-QT/A")


def fondo(s: str) -> pd.DataFrame:
    """SPY, SSO, XBI da Yahoo, fino al 31/12/2024, con apertura rettificata."""
    f = L.DATI / f"yahoo_{s}.csv"
    if not f.exists():
        d = yf.download(s, start="2014-06-01", end="2025-01-01", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        vault.taglia(d).to_csv(f)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
    d["o_a"] = d["Open"] * d["Adj Close"] / d["Close"]
    d["c_a"] = d["Adj Close"]
    return d


def calendario() -> pd.DatetimeIndex:
    c = fondo("SPY").index
    return c[c >= "2015-12-01"]


def serie_societa(cal) -> tuple[dict, pd.DataFrame]:
    """{cik: DataFrame sul calendario (NaN dove non c'è barra)}; unisce i simboli confermati della stessa società."""
    leg = pd.read_csv(RIS / "legami.csv", dtype={"simbolo": str, "al": str, "dal": str}, keep_default_na=False)
    ok = leg[leg["confermato"] & ~leg["scartato_conteso"]]
    ok = ok[~ok["simbolo"].str.fullmatch(r"[A-Z]{4}[WRUP]")]               # warrant, diritti, unità, privilegiate
    out, scarti, corretti = {}, [], []
    cambi, divisioni = F.leggi()
    for cik, g in ok.groupby("cik"):
        pezzi = []
        for r in g.itertuples():
            t = L.leggi_barre(r.simbolo, r.al)
            if t is None:
                continue
            t = t[(t["v"] > 0) & (t["c"] > 0)]
            t = t[~t.index.duplicated()].reindex(cal).dropna(subset=["c"])
            if len(t):
                pezzi.append((r.confronti, len(t), r.simbolo, pd.Timestamp(r.dal), pd.Timestamp(r.al), t))
        if not pezzi:
            continue
        pezzi.sort(key=lambda p: (-p[0], -p[1]))                                  # prima la serie con più conferme
        base = pezzi[0][5]
        nomi = [pezzi[0][2]]
        for p in pezzi[1:]:
            t = p[5]
            comuni = base.index.intersection(t.index)
            if len(comuni):
                uguali = (np.abs(t.loc[comuni, "c"] / base.loc[comuni, "c"] - 1) < 0.01).mean()
                if uguali < 0.9:                                                   # un altro titolo della stessa società
                    scarti.append({"cik": cik, "simbolo": p[2], "tenuto": nomi[0], "giorni_comuni": len(comuni), "uguali": round(float(uguali), 3)})
                    continue
            nuovi = t.loc[t.index.difference(base.index)].copy()
            if len(nuovi):
                # ogni richiesta ha il suo fattore di rettifica: i giorni aggiunti si portano sulla scala della serie tenuta
                for col in ("_s", "_a"):
                    if len(comuni):
                        k = float(np.median(base.loc[comuni, "c" + col] / t.loc[comuni, "c" + col]))
                    else:
                        j = min(max(base.index.searchsorted(nuovi.index[0]), 1), len(base)) - 1
                        i = min(t.index.searchsorted(base.index[j]), len(t) - 1)
                        k = float((base["c" + col].iat[j] / base["c"].iat[j]) / (t["c" + col].iat[i] / t["c"].iat[i]))
                    nuovi[["o" + col, "c" + col]] *= k
                base = pd.concat([base, nuovi]).sort_index()
                nomi.append(p[2])
        d = F.correggi(base.reindex(cal).astype(float), F.azioni_della_societa(g, cambi, divisioni), cik, corretti)
        d.attrs["simboli"] = nomi
        out[cik] = d
    pd.DataFrame(corretti).to_csv(RIS / "raggruppamenti_corretti.csv", index=False)
    return out, pd.DataFrame(scarti)


def primo_valore(tab, nomi):
    for n in nomi:
        if n in tab:
            return tab[n]
    return None


def bilanci(cik) -> pd.DataFrame:
    """Una riga per modulo 10-K/10-Q: data di deposito, data di bilancio, cassa netta, azioni."""
    j = json.load(gzip.open(L.DATI / "fatti" / f"{cik}.json.gz", "rt"))
    per = {}
    for tag, v in j["usgaap"].items():
        for x in v:
            if x.get("form") in MODULI and "start" not in x:
                per.setdefault(x["accn"], {"filed": x["filed"], "v": {}})["v"].setdefault(x["end"], {})[tag] = x["val"]
    azioni = {}
    for x in j["dei"].get("EntityCommonStockSharesOutstanding", []):
        if x.get("form") in MODULI and x["val"] > 0:
            azioni.setdefault(x["accn"], {}).setdefault(x["end"], set()).add(x["val"])
    righe = []
    for accn, q in per.items():
        date = [e for e, t in q["v"].items() if e <= q["filed"] and ("Assets" in t or "Liabilities" in t)]
        if not date:
            continue
        fine = max(date)
        t = q["v"][fine]
        cassa = primo_valore(t, ["CashAndCashEquivalentsAtCarryingValue", "Cash", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"])
        brevi = primo_valore(t, ["ShortTermInvestments", "MarketableSecuritiesCurrent"])
        if brevi is None:
            afs = max((t[k] for k in ("AvailableForSaleSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
                                      "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent") if k in t), default=None)
            htm = max((t[k] for k in ("HeldToMaturitySecuritiesCurrent",
                                      "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent") if k in t), default=None)
            brevi = None if afs is None and htm is None else (afs or 0) + (htm or 0)
        totale = t.get("CashCashEquivalentsAndShortTermInvestments")
        if brevi is None and totale is not None:
            liquidi = totale
        elif cassa is None:
            liquidi = totale
        else:
            liquidi = cassa + (brevi or 0)
        passivo = t.get("Liabilities")
        if passivo is None:
            pn = primo_valore(t, ["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity"])
            attivo = primo_valore(t, ["Assets", "LiabilitiesAndStockholdersEquity"])
            if pn is not None and attivo is not None:
                passivo = attivo - pn
        a = azioni.get(accn)
        sh = cover = None
        if a:
            cover = max(a)
            sh = sum(a[cover])
        cso = t.get("CommonStockSharesOutstanding")
        righe.append({"accn": accn, "filed": q["filed"], "fine": fine, "liquidi": liquidi, "passivo": passivo,
                      "cassa_netta": None if liquidi is None or passivo is None else liquidi - passivo, "azioni": sh, "copertina": cover, "cso": cso})
    d = pd.DataFrame(righe)
    if len(d):
        d["filed"] = pd.to_datetime(d["filed"])
        d["copertina"] = pd.to_datetime(d["copertina"])
        d = d.sort_values(["filed", "fine"]).reset_index(drop=True)
    return d


def fattore(d: pd.DataFrame):
    f = (d["c"] / d["c_s"]).dropna()
    return lambda g: float(f.iloc[max(0, f.index.searchsorted(g, side="right") - 1)])


def frazionamento_a_ridosso(d: pd.DataFrame, copertina) -> bool:
    """Alpaca segna un salto del rapporto grezzo/rettificato entro 10 giorni dalla data di copertina."""
    f = (d["c"] / d["c_s"]).dropna()
    x = f[(f.index >= copertina - pd.Timedelta(days=10)) & (f.index <= copertina + pd.Timedelta(days=15))]
    return len(x) > 1 and float(x.max() / x.min()) > 1.3


def moduli_del_settore() -> set:
    s = L.SC.indice()
    return set(s.loc[s["sic"].isin(L.SC.SETTORI), "adsh"])


def segnali(cal, serie) -> pd.DataFrame:
    """Una riga per società e fine mese con bilancio recente e prezzo: valore di borsa / cassa netta."""
    mesi = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).max()
    decisioni = [t for t in mesi if pd.Timestamp("2016-01-01") <= t <= pd.Timestamp("2024-12-31")]
    righe = []
    settore = moduli_del_settore()
    for cik, d in serie.items():
        b = bilanci(cik)
        if not len(b):
            continue
        ft = fattore(d)
        dollari = (d["c"] * d["v"]).fillna(0.0).rolling(20, min_periods=20).mean()
        for T in decisioni:
            if np.isnan(d.at[T, "c"]):
                continue
            x = b[(b["filed"] <= T) & (b["filed"] >= T - pd.Timedelta(days=120)) & b["cassa_netta"].notna()]
            if not len(x):
                continue
            q = x.sort_values(["fine", "filed"]).iloc[-1]
            if q["accn"] not in settore:                                          # codice di settore del momento
                continue
            r = {"cik": cik, "T": T, "simbolo": d.attrs["simboli"][0], "prezzo": d.at[T, "c"], "volume_dollari": dollari.at[T],
                 "filed": q["filed"], "fine": q["fine"], "cassa_netta": q["cassa_netta"], "azioni_dichiarate": q["azioni"], "motivo": ""}
            if pd.isna(q["azioni"]):
                r["motivo"] = "senza azioni"
                righe.append(r)
                continue
            k = ft(q["copertina"]) / ft(T)
            if abs(k - 1) < 0.02:
                k = 1.0
            prima = b[(b["filed"] < q["filed"]) & b["azioni"].notna()]
            if k < 1 and len(prima) and frazionamento_a_ridosso(d, q["copertina"]) and q["azioni"] / prima.iloc[-1]["azioni"] <= 1.5 * k:
                k, r["motivo_fattore"] = 1.0, "azioni già dopo il raggruppamento"
            sh = q["azioni"] * k
            if cik == DBV or (cik == NABRIVA and T < pd.Timestamp("2017-07-01")):
                r["motivo"] = "ricevute che valgono una frazione di azione"
            r["fattore"], r["azioni"] = k, sh
            if len(prima):
                p = prima.iloc[-1]
                sh_p = p["azioni"] * ft(p["copertina"]) / ft(T)
                r["su_precedente"] = sh / sh_p
                if sh / sh_p < 0.2:
                    r["motivo"] = "unità: sotto un quinto del modulo precedente"
            if not pd.isna(q["cso"]) and q["cso"] > 0:
                z = q["azioni"] / q["cso"]
                z2 = z * ft(q["copertina"]) / ft(q["fine"])
                if min(max(z, 1 / z), max(z2, 1 / z2)) > 20:
                    r["motivo"] = "unità: oltre 20 volte CommonStockSharesOutstanding"
            r["rapporto"] = d.at[T, "c"] * sh / q["cassa_netta"] if q["cassa_netta"] > 0 else np.nan
            righe.append(r)
    return pd.DataFrame(righe)


def main():
    cal = calendario()
    serie, scarti = serie_societa(cal)
    scarti.to_csv(RIS / "serie_scartate.csv", index=False)
    pickle.dump((cal, serie), open(L.DATI / "serie.pkl", "wb"))
    s = segnali(cal, serie)
    s.to_csv(L.DATI / "segnali.csv.gz", index=False)
    liq = s[(s["prezzo"] >= 1) & (s["volume_dollari"] >= 200000)]
    valido = liq["motivo"].fillna("") == ""
    print("società con serie:", len(serie), "righe società-mese con bilancio recente:", len(s), "liquide:", len(liq))
    print("motivi di scarto:", liq["motivo"].value_counts().to_dict())
    for nome, m in (("sotto 0,75", liq["rapporto"] < 0.75), ("sotto 0,5", liq["rapporto"] < 0.5), ("fra 1 e 2", liq["rapporto"].between(1, 2))):
        g = liq[valido & m]
        print(nome, "per anno:", g.groupby(pd.to_datetime(g["T"]).dt.year).size().to_dict(), "società", g["cik"].nunique())


if __name__ == "__main__":
    main()

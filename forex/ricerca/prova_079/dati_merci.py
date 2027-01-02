"""Prova 079: scarica quote delle esportazioni 2014, prezzi delle merci, indice della paura e oro (solo fino al 31/12/2024) e fa i controlli sui dati.

  python3 -m forex.ricerca.prova_079.dati_merci scarica
  python3 -m forex.ricerca.prova_079.dati_merci controlla
"""
from __future__ import annotations
import io, json, sys, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import scarica
from forex.ricerca.dati import pulisci

D = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p079")
PAESI = {"AUD": 36, "CAD": 124, "NOK": 579, "NZD": 554, "ZAR": 710, "MXN": 484}
MINIMI = {"AUD": 6, "CAD": 8, "NOK": 4, "NZD": 4, "ZAR": 5, "MXN": 4}
GAS = {"AUD": "PNGASJPUSDM", "CAD": "PNGASUSUSDM", "MXN": "PNGASUSUSDM", "NOK": "PNGASEUUSDM", "NZD": "PNGASEUUSDM", "ZAR": "PNGASEUUSDM"}
MERCI = {"petrolio": (["2709", "2710"], "POILBREUSDM"), "gas": (["2711"], None), "carbone": (["2701"], "PCOALAUUSDM"), "ferro": (["2601"], "PIORECRUSDM"),
         "rame": (["2603", "7403"], "PCOPPUSDM"), "alluminio": (["2606", "7601", "281820"], "PALUMUSDM"), "nichel": (["2604", "7502"], "PNICKUSDM"),
         "zinco": (["2608", "7901"], "PZINCUSDM"), "oro": (["7108"], "XAUUSD"), "grano": (["1001"], "PWHEAMTUSDM"), "mais": (["1005"], "PMAIZMTUSDM"),
         "soia": (["1201"], "PSOYBUSDM"), "manzo": (["0201", "0202"], "PBEEFUSDM"), "agnello": (["0204"], "PLAMBUSDM"), "tronchi": (["4403"], "PLOGOREUSDM"),
         "legname": (["4407"], "PSAWMALUSDM"), "pesce": (["0302", "0303", "0304"], "PSALMUSDM"), "lana": (["5101"], "PWOOLCUSDM")}


def prendi(url: str) -> bytes:
    for giro in range(6):
        try:
            b = urllib.request.urlopen(url, timeout=90).read()          # senza nome di programma proprio: con quello la fonte dei prezzi chiude la linea
            time.sleep(3); return b
        except (urllib.error.URLError, OSError) as e:
            errore = e; time.sleep(5 * (giro + 1))
    raise RuntimeError(f"{url}: {errore}")


def serie_di(paese: str, merce: str) -> str:
    return GAS[paese] if merce == "gas" else MERCI[merce][1]


def comtrade(paese: str, codici: str, nome: str) -> None:
    f = D / f"quote_{nome}.json"
    if f.exists(): return
    url = ("https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=%d&period=2014&partnerCode=0&flowCode=X&cmdCode=%s"
           "&partner2Code=0&customsCode=C00&motCode=0" % (PAESI[paese], codici))
    j = json.loads(prendi(url)); righe = [{"cmd": r["cmdCode"], "valore": r["primaryValue"], "anno": r["period"]} for r in j["data"]]
    f.write_text(json.dumps(righe))


def scarica_tutto() -> None:
    D.mkdir(parents=True, exist_ok=True)
    tutti = ",".join(c for cod, _ in MERCI.values() for c in cod)
    for p in PAESI: comtrade(p, tutti, p)
    for p in ("NZD", "ZAR"): comtrade(p, "04,7110,TOTAL", f"fuori_{p}")
    for s in sorted({serie_di(p, m) for p in PAESI for m in MERCI} - {"XAUUSD"}) + ["VIXCLS"]:
        f = D / f"{s}.csv"
        if not f.exists(): f.write_bytes(prendi(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2010-01-01&coed=2024-12-31"))
    for a in range(2010, 2025):
        f = D / f"oro_{a}.csv"
        if f.exists(): continue
        b = scarica._prendi(f"{scarica.BASE}/1-minute-bar-quotes/xauusd/{a}", {"date": a, "datemonth": a, "platform": "ASCII", "timeframe": "M1", "fxpair": "XAUUSD"})
        if b is None: raise RuntimeError(f"oro {a}: la fonte non lo dà")
        d = scarica._csv(b, ["t", "o", "h", "l", "c", "v"], ";")
        d.index = scarica.ora_vera(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S")); d = d[d.index.notna()]
        d = pulisci(d.drop(columns="v"))
        g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        out = pd.DataFrame({"c": d["c"].groupby(g).last(), "minuti": d["c"].groupby(g).size()})
        out = out[(out.index.dayofweek < 5) & (out["minuti"] >= 60) & (out.index.year == a)]
        out.rename_axis("giorno").to_csv(f)


def pesi() -> pd.DataFrame:
    """righe = paesi, colonne = merci, valore 2014 in dollari."""
    out = {}
    for p in PAESI:
        r = pd.DataFrame(json.loads((D / f"quote_{p}.json").read_text()))
        assert set(r["anno"].astype(str)) == {"2014"} and not r["cmd"].duplicated().any()
        v = r.set_index("cmd")["valore"].astype(float)
        out[p] = {m: float(v.reindex(cod).fillna(0).sum()) for m, (cod, _) in MERCI.items()}
    return pd.DataFrame(out).T


def serie_mensili() -> dict:
    out = {}
    for s in sorted({serie_di(p, m) for p in PAESI for m in MERCI} - {"XAUUSD"}):
        d = pd.read_csv(D / f"{s}.csv", index_col=0, parse_dates=True, na_values=".")
        out[s] = d.iloc[:, 0].astype(float)
    o = pd.concat([pd.read_csv(D / f"oro_{a}.csv", index_col=0, parse_dates=True) for a in range(2010, 2025)])
    out["XAUUSD"] = o["c"].resample("MS").mean()
    return out


def prezzi() -> tuple[pd.DataFrame, dict]:
    """mensili da gennaio 2010 a dicembre 2024, buchi riempiti col precedente; anche i mesi mancanti fra 2010-12 e 2024-11."""
    s = serie_mensili(); idx = pd.date_range("2010-01-01", "2024-12-01", freq="MS")
    t = pd.DataFrame({k: v.reindex(idx) for k, v in s.items()})
    mancanti = {k: [d.strftime("%Y-%m") for d in t.loc["2010-12-01":"2024-11-01"].index[t.loc["2010-12-01":"2024-11-01", k].isna()]] for k in t}
    return t.ffill(), mancanti


def segnali() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """z e variazione per paese (indice = primo giorno del mese m), pesi."""
    v = pesi(); w = v.div(v.sum(axis=1), axis=0); t, _ = prezzi(); r = np.log(t).diff()
    var = pd.DataFrame({p: sum(w.loc[p, m] * r[serie_di(p, m)] for m in MERCI if w.loc[p, m] > 0) for p in PAESI})
    z = var / var.rolling(60, min_periods=60).std(ddof=1)
    return z.loc["2015-12-01":"2024-11-01"], var, w


def paura() -> pd.Series:
    """vero nei mesi m in cui la media dell'indice della paura è sopra la mediana delle 60 medie fino a m."""
    d = pd.read_csv(D / "VIXCLS.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].astype(float).dropna()
    m = d.resample("MS").mean()
    return (m > m.rolling(60, min_periods=60).median()).loc["2015-12-01":"2024-11-01"]


def controlla() -> None:
    v = pesi(); male = []
    for p in PAESI:
        n = int((v.loc[p] > 0).sum()); print(p, "merci con valore:", n, "minimo", MINIMI[p])
        if n < MINIMI[p]: male.append(p)
    w = v.div(v.sum(axis=1), axis=0); _, mancanti = prezzi()
    w.round(4).T.to_csv("/home/user/agentic_trading_system/forex/ricerca/prova_079/pesi_2014.csv")
    for s, m in mancanti.items():
        peso = max([w.loc[p, k] for p in PAESI for k in MERCI if serie_di(p, k) == s] + [0])
        if m: print("mancanti", s, len(m), m[:6], "peso massimo %.3f" % peso)
        if peso > 0.05 and len(m) > 3: male.append(s)
    print("serie controllate:", len(mancanti), "con almeno un mese mancante:", sum(1 for m in mancanti.values() if m))
    for p in ("NZD", "ZAR"):
        r = pd.DataFrame(json.loads((D / f"quote_fuori_{p}.json").read_text())).set_index("cmd")["valore"]
        for c in ("04", "7110"):
            x = float(r.get(c, 0)); print(p, "codice", c, "su paniere %.3f, su totale %.3f" % (x / v.loc[p].sum(), x / r["TOTAL"]))
        print(p, "paniere su totale %.3f" % (v.loc[p].sum() / r["TOTAL"]))
    t, _ = prezzi(); r = np.log(t).diff().loc["2011-01-01":"2024-11-01"]
    pd.DataFrame({"massimo_salto": r.abs().max(), "mesi_fermi": (r == 0).sum()}).round(3).to_csv(D / "controllo_serie.csv")
    d = pd.read_csv(D / "VIXCLS.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna()
    print("paura: mesi con dati", d.resample("MS").count().gt(10).sum(), "di", 180, "| ultimo", d.index[-1].date())
    print("CONTROLLI:", "FALLITI " + str(male) if male else "passati")


if __name__ == "__main__":
    {"scarica": scarica_tutto, "controlla": controlla}[sys.argv[1]]()

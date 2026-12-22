"""Prova 151: scarico e preparazione dei dati (nessun rendimento). Passi, ognuno riprende da dove era:
  base      universo del mese (prova 140, V1), barre giornaliere (archivio della 13 + 134), eventi candidati |salto| >= 4%
  cik       elenchi SEC dei moduli 3/4/5 (simbolo -> CIK nel tempo) e company_tickers
  moduli    submissions della SEC: data e ora di accettazione dei moduli 8-K e 6-K
  minuti    barre al minuto di Alpaca 9:30-10:05 dei soli giorni di evento (piu' SPY)
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_151.scarica <passo>
"""
from __future__ import annotations

import gzip
import io
import json
import re
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault

QUI = Path(__file__).resolve().parent
RIC = QUI.parent
DATI = QUI / "dati"
P134 = RIC / "prova_134" / "dati"
SOGLIA = 0.04
NY = "America/New_York"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
SEC = requests.Session()
SEC.headers.update(UA)
_ultima = [0.0]


def sec(url, pausa=0.25, tipo="content"):
    """Una richiesta alla SEC, al massimo 4 al secondo; su 403/429 si aspetta."""
    for _ in range(40):
        time.sleep(max(0.0, _ultima[0] + pausa - time.time()))
        _ultima[0] = time.time()
        try:
            r = SEC.get(url, timeout=120)
        except requests.RequestException:
            time.sleep(15)
            continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        print(r.status_code, "attendo", url[-50:], flush=True)
        time.sleep(90 if r.status_code in (403, 429) else 10)
    raise RuntimeError("la SEC rifiuta: " + url)


def alpaca(url, par):
    for t in range(80):
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(3 + 2 * t, 20))
            continue
        return r
    raise RuntimeError("Alpaca: richiesta fallita")


def barre(simboli, intervallo, inizio, fine, asof=None):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": inizio, "end": fine, "limit": 10000,
               "adjustment": "raw", "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        r = alpaca("https://data.alpaca.markets/v2/stocks/bars", par)
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], intervallo, inizio, fine, asof) + barre(simboli[m:], intervallo, inizio, fine, asof)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def universo() -> pd.DataFrame:
    u = pd.read_csv(RIC / "prova_140" / "risultati" / "universo_V1_sviluppo.csv.gz", parse_dates=["mese"],
                    dtype={"simbolo": str}, keep_default_na=False)
    u["rango"] = u.groupby("mese").cumcount() + 1          # l'ordine del file e' quello degli scambi del mese prima
    return u


def societarie() -> dict:
    ca = json.loads(gzip.open(P134 / "azioni_societarie.json.gz", "rt").read())
    frazione, dividendo, scorporo = {}, {}, set()
    for x in ca.get("forward_splits", []) + ca.get("reverse_splits", []):
        k = (x.get("symbol"), (x.get("ex_date") or x.get("process_date")))
        frazione[k] = frazione.get(k, 1.0) * x["new_rate"] / x["old_rate"]
    for x in ca.get("stock_dividends", []):
        k = (x.get("symbol"), x.get("ex_date"))
        r = float(x.get("rate") or 0)
        frazione[k] = frazione.get(k, 1.0) * (r if r > 1 else 1 + r)
    for x in ca.get("cash_dividends", []):
        k = (x.get("symbol"), x.get("ex_date"))
        dividendo[k] = dividendo.get(k, 0.0) + float(x.get("rate") or 0)
    for x in ca.get("spin_offs", []):
        scorporo.add((x.get("source_symbol"), x.get("ex_date")))
    return {"fraz": frazione, "div": dividendo, "scorporo": scorporo,
            "cambi": [(x.get("old_symbol"), x.get("new_symbol"), x.get("process_date"), x.get("old_cusip"), x.get("new_cusip"))
                      for x in ca.get("name_changes", [])]}


def base():
    DATI.mkdir(exist_ok=True)
    u = universo()
    calendario = pd.read_csv(dc.DATI / "SPY.csv", parse_dates=["Date"])["Date"]
    calendario = pd.DatetimeIndex(calendario[(calendario >= "2015-12-31") & (calendario <= vault.FINE_SVILUPPO)])
    precedente = dict(zip(calendario[1:], calendario[:-1]))
    colonne = sorted(u["simbolo"].unique())
    vecchi = [s for s in colonne if "~" not in s]
    nuovi = [s for s in colonne if "~" in s]

    # --- barre aggiunte dalla 134 (pulite)
    z = pd.read_pickle(P134 / "pulito.pkl")
    b, cal, alias = z["barre"], z["cal"], z["alias"]
    segs = {int(c.split("~")[1]): c for c in nuovi}
    b = b[b["seg"].isin(segs)].copy()
    del z
    b["col"] = b["seg"].map(segs)
    assert (b["col"].str.split("~").str[0] == b["simbolo"].astype(str)).all()
    b["data"] = cal[b["p"].to_numpy()]
    agg = b[["col", "ent", "data", "o_a", "c_a", "c_r"]].copy()
    del b
    ents = set(agg["ent"])
    pezzi = []
    for ch in pd.read_csv(P134 / "giornalieri_raw.csv.gz", usecols=["ent", "data", "o", "c"], chunksize=500_000, parse_dates=["data"]):
        pezzi.append(ch[ch["ent"].isin(ents)])
    r = pd.concat(pezzi).drop_duplicates(["ent", "data"]).rename(columns={"o": "o_r", "c": "c_r2"})
    agg = agg.merge(r, on=["ent", "data"], how="left")

    # --- barre vecchie: rettificate dall'archivio della 13, non rettificate da Alpaca
    d = dc.giornalieri_universo(500)
    d = d[d["simbolo"].isin(set(vecchi))][["simbolo", "ora", "Open", "Close"]].rename(columns={"ora": "data", "Open": "o_a", "Close": "c_a"})
    f = DATI / "giornalieri_raw_vecchi.csv.gz"
    if not f.exists():
        righe = []
        for i in range(0, len(vecchi), 50):
            righe += barre(vecchi[i:i + 50], "1Day", "2016-01-01", "2024-12-31")
            if i % 500 == 0:
                print("raw", i, "/", len(vecchi), flush=True)
        g = pd.DataFrame(righe, columns=["simbolo", "t", "o_r", "h", "l", "c_r", "v"])
        g["data"] = pd.to_datetime(g["t"].str[:10])
        g[["simbolo", "data", "o_r", "c_r"]].to_csv(f, index=False)
    g = pd.read_csv(f, parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    d = d.merge(g, on=["simbolo", "data"], how="left").rename(columns={"simbolo": "col"})
    d["ent"] = -1
    agg["c_r"] = agg["c_r"].astype(float)
    agg = agg.drop(columns="c_r2")
    tutto = pd.concat([d, agg], ignore_index=True)
    tutto = tutto[tutto["data"] <= vault.FINE_SVILUPPO].sort_values(["col", "data"]).drop_duplicates(["col", "data"])
    g_ = tutto.groupby("col")
    tutto["data_prima"] = g_["data"].shift()
    tutto["c_a_prima"] = g_["c_a"].shift()
    tutto["c_r_prima"] = g_["c_r"].shift()
    tutto = tutto[tutto["data_prima"] == tutto["data"].map(precedente)]

    # --- solo titoli nell'universo del mese
    tutto["mese"] = tutto["data"].dt.to_period("M").dt.to_timestamp()
    x = tutto.merge(u.rename(columns={"simbolo": "col"}), on=["mese", "col"])
    x["salto"] = x["o_a"] / x["c_a_prima"] - 1
    print("titoli-giorno nell'universo", len(x), "senza chiusura grezza", int(x["c_r_prima"].isna().sum()), flush=True)
    x = x[x["c_r_prima"] >= 5.0]
    x = x[x["salto"].abs() >= SOGLIA - 1e-12].copy()

    ca = societarie()
    x["simbolo"] = x["col"].str.split("~").str[0]
    gruppi = {e: alias[e].split() for e in x["ent"].unique() if e >= 0}
    spiegato, sc_ = [], []
    for t in x.itertuples():
        nomi = gruppi.get(t.ent, [t.simbolo])
        g_d = str(t.data.date())
        fr = next((ca["fraz"][(s, g_d)] for s in nomi if (s, g_d) in ca["fraz"]), 1.0)
        dv = next((ca["div"][(s, g_d)] for s in nomi if (s, g_d) in ca["div"]), 0.0)
        spiegato.append((t.o_r * fr + dv) / t.c_r_prima - 1)
        sc_.append(any((s, g_d) in ca["scorporo"] for s in nomi))
    x["salto_spiegato"] = spiegato
    x["scorporo"] = sc_
    x["errore_dato"] = x["scorporo"] | ((x["salto"] - x["salto_spiegato"]).abs() > 0.01) | x["o_r"].isna()
    x["alias"] = [alias[e] if e >= 0 else s for e, s in zip(x["ent"], x["simbolo"])]
    cols = ["data", "data_prima", "col", "simbolo", "alias", "ent", "rango", "salto", "salto_spiegato", "scorporo", "errore_dato",
            "o_r", "c_r", "c_r_prima", "o_a", "c_a", "c_a_prima"]
    x[cols].sort_values(["data", "rango"]).to_csv(DATI / "eventi_candidati.csv.gz", index=False)
    print("eventi candidati", len(x), "scartati per dato", int(x["errore_dato"].sum()), "(scorporo", int(x["scorporo"].sum()),
          ") giu'", int(((~x["errore_dato"]) & (x["salto"] < 0)).sum()), "su", int(((~x["errore_dato"]) & (x["salto"] > 0)).sum()))


# ------------------------------------------------------------------ SEC: simbolo -> CIK
def cik():
    cart = DATI / "form345"
    cart.mkdir(parents=True, exist_ok=True)
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = cart / f"{a}q{q}.csv.gz"
            if f.exists() or (a == 2015 and q < 3):
                continue
            r = sec(f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{a}q{q}_form345.zip", pausa=1.0)
            if r is None:
                print("manca", a, q, flush=True)
                continue
            with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
                nome = [n for n in zf.namelist() if n.upper().endswith("SUBMISSION.TSV")][0]
                t = pd.read_csv(zf.open(nome), sep="\t", dtype=str, keep_default_na=False,
                                usecols=["FILING_DATE", "ISSUERCIK", "ISSUERNAME", "ISSUERTRADINGSYMBOL"], quoting=3)
            t["FILING_DATE"] = pd.to_datetime(t["FILING_DATE"], format="%d-%b-%Y")
            t = t[t["FILING_DATE"] <= vault.FINE_SVILUPPO]
            t.to_csv(f, index=False)
            print(a, q, len(t), flush=True)
    f = DATI / "company_tickers.json"
    if not f.exists():
        r = sec("https://www.sec.gov/files/company_tickers.json", pausa=1.0)
        f.write_bytes(r.content)
    print("FINITO", flush=True)


# ------------------------------------------------------------------ SEC: moduli 8-K e 6-K
def leggi_sub(c: int):
    """{cik, moduli: [[form, acceptanceDateTime, filingDate, accession, items]], giorni: [date di qualsiasi deposito 2015-2024]}"""
    out = {"cik": c, "nome": "", "moduli": [], "giorni": []}
    r = sec(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
    if r is None:
        return out
    j = r.json()
    out["nome"] = j.get("name", "")
    giorni = set()

    def aggiungi(bl):
        for i, f in enumerate(bl["form"]):
            g = bl["filingDate"][i]
            if "2015-06-01" <= g <= "2024-12-31":
                giorni.add(g)
                if f in ("8-K", "6-K", "8-K/A", "6-K/A"):
                    out["moduli"].append([f, bl["acceptanceDateTime"][i], g, bl["accessionNumber"][i], bl.get("items", [""] * len(bl["form"]))[i]])
    aggiungi(j["filings"]["recent"])
    for p in j["filings"].get("files", []):
        if p.get("filingTo", "9999") >= "2015-06-01" and p.get("filingFrom", "0000") <= "2024-12-31":
            x = sec("https://data.sec.gov/submissions/" + p["name"])
            if x is not None:
                aggiungi(x.json())
    out["giorni"] = sorted(giorni)
    return out


def moduli(ciks: list[int] | None = None):
    cart = DATI / "moduli"
    cart.mkdir(parents=True, exist_ok=True)
    if ciks is None:
        ciks = sorted(set(pd.read_csv(DATI / "candidati_cik.csv")["cik"]))
    manca = [c for c in ciks if not (cart / f"{c:010d}.json.gz").exists()]
    print("CIK", len(ciks), "da scaricare", len(manca), flush=True)
    for n, c in enumerate(manca):
        with gzip.open(cart / f"{c:010d}.json.gz", "wt") as f:
            json.dump(leggi_sub(int(c)), f)
        if n % 100 == 0:
            print(n, "/", len(manca), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", flush=True)


# ------------------------------------------------------------------ barre al minuto
def minuti():
    cart = DATI / "minuti"
    cart.mkdir(parents=True, exist_ok=True)
    x = pd.read_csv(DATI / "eventi_candidati.csv.gz", parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    x = x[~x["errore_dato"]]
    anni = sorted(x["data"].dt.year.unique())
    for anno in anni:
        f = cart / f"{anno}.csv.gz"
        if f.exists():
            continue
        righe = []
        giorni = x[x["data"].dt.year == anno].groupby("data")
        for n, (g, ev) in enumerate(giorni):
            ini = pd.Timestamp(f"{g.date()} 09:30", tz=NY).isoformat()
            fin = pd.Timestamp(f"{g.date()} 10:05", tz=NY).isoformat()
            vecchi = sorted(set(ev.loc[ev["ent"] < 0, "simbolo"]) | {"SPY"})
            nuovi = ev.loc[ev["ent"] >= 0]
            for i in range(0, len(vecchi), 100):
                for r in barre(vecchi[i:i + 100], "1Min", ini, fin):
                    righe.append((str(g.date()), r[0], r[1], r[2], r[5], r[6], "oggi"))
            if len(nuovi):
                ss = sorted(set(nuovi["simbolo"]))
                for r in barre(ss, "1Min", ini, fin, asof=str(g.date())):
                    righe.append((str(g.date()), r[0], r[1], r[2], r[5], r[6], "asof"))
                for r in barre(ss, "1Min", ini, fin):
                    righe.append((str(g.date()), r[0], r[1], r[2], r[5], r[6], "nuovi_oggi"))
            if n % 50 == 0:
                print(anno, n, len(righe), time.strftime("%H:%M:%S"), flush=True)
        d = pd.DataFrame(righe, columns=["data", "simbolo", "t", "o", "c", "v", "fonte"])
        d["ora"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert(NY).dt.strftime("%H:%M")
        d.drop(columns="t").to_csv(f, index=False)
    print("FINITO", flush=True)


if __name__ == "__main__":
    {"base": base, "cik": cik, "moduli": moduli, "minuti": minuti}[sys.argv[1]]()

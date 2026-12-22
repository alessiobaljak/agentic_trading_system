"""Prova 149: legame fra società (SEC) e simbolo dai file «fails» (prova 144) e conferma sui prezzi Alpaca. Nessun rendimento.
  python3 -B -m stock.ricerca.prova_149.lega candidati   # candidati per nome
  python3 -B -m stock.ricerca.prova_149.lega prezzi      # barre Alpaca (raw, split, all) dei candidati, fino al 31/12/2024
  python3 -B -m stock.ricerca.prova_149.lega conferma    # tiene i legami che concordano col prezzo dei «fails»"""
import gzip
import json
import re
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_149 import scarica as SC

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
FTD = QUI.parent / "prova_144" / "dati" / "ftd"
FINE = "2024-12-31"
GENERICHE = {"INC", "CORP", "CORPORATION", "CO", "LTD", "LIMITED", "PLC", "HOLDING", "HOLDINGS", "HLDGS", "HLDG", "THE", "SA", "NV", "AG",
             "LLC", "LP", "GROUP", "INCORPORATED", "DE", "NEW", "A", "S", "AS"}
ABBR = [(r"PHARMA(CEUTICALS?|CEUTCLS?|CEUTIC\w*|CTLS?|CEUT\w*|C)?$", "PHARM"), (r"THERA(PEUTICS?|PEUT\w*|PTCS?|P)?$", "THER"),
        (r"(BIOSCIENCES?|BIOSCI\w*)$", "BIOSCI"), (r"(BIOTECHNOLOG\w*|BIOTECH\w*)$", "BIOTECH"), (r"(TECHNOLOG\w*|TECH)$", "TECH"),
        (r"(SCIENCES?|SCIS?)$", "SCI"), (r"(LABORATOR\w*|LABS?)$", "LAB"), (r"(MEDICINES?)$", "MED"), (r"(MEDICAL|MED)$", "MED"),
        (r"(INTERNATIONAL|INTL)$", "INTL"), (r"(BIOLOGICS?|BIOLOG\w*)$", "BIOL")]
NON_AZIONE = re.compile(r"\bWTS?\b|WARRANT|\bRTS?\b|\bRIGHTS?\b|\bUNITS?\b|\bUTS?\b|PFD|PREF|\bNOTES?\b|%|DEBENTURE|\bCVR\b", re.I)
TITOLO = re.compile(r"\b(COM|CMN|COMMON|CL [A-Z]\b|CLASS [A-Z]\b|ORD|ORDINARY|SHS|SHARES|SPON|SPONSORED|ADR|ADS|AMERICAN|NEW|STK|PAR|USD\d)\b.*")


def parole(nome, da_fails=False) -> tuple:
    s = str(nome).upper()
    s = re.sub(r"\(.*?(\)|$)|/[A-Z ]{1,6}/?|\\[A-Z]{1,4}\\?", " ", s)
    if da_fails:
        s = re.sub(r"(?<=\s)" + TITOLO.pattern, " ", s)
    s = s.replace("&", " AND ").replace("'", "")
    s = re.sub(r"[^A-Z0-9]", " ", s)
    fuori = []
    for w in s.split():
        if w in GENERICHE and fuori:
            continue
        for m, n in ABBR:
            if re.match(m, w):
                w = n
                break
        fuori.append(w)
    return tuple(fuori)


def leggi_fails() -> pd.DataFrame:
    f = DATI / "fails.csv.gz"
    if f.exists():
        return pd.read_csv(f, dtype={"data": str, "cusip": str, "simbolo": str, "nome": str}, keep_default_na=False, na_values={"prezzo": [""]})
    pezzi = []
    for z in sorted(FTD.glob("cnsfails*.zip")):
        a = zipfile.ZipFile(z)
        righe = [r.split("|") for r in a.read(a.namelist()[0]).decode("latin1").splitlines()[1:]]
        pezzi.append(pd.DataFrame([(r[0], r[1], r[2], r[4], r[5]) for r in righe if len(r) == 6 and r[0].isdigit()],
                                  columns=["data", "cusip", "simbolo", "nome", "prezzo"]))
    d = pd.concat(pezzi, ignore_index=True)
    d = d[d["data"] <= "20241231"]
    d["prezzo"] = pd.to_numeric(d["prezzo"], errors="coerce")
    d.to_csv(f, index=False)
    return d


def societa() -> pd.DataFrame:
    """Una riga per società del settore: nomi, simboli dai nomi dei file, primo e ultimo deposito."""
    s = SC.indice()
    s["cik"] = s["cik"].astype(int)
    ciks = set(s.loc[s["sic"].isin(SC.SETTORI), "cik"])
    s = s[s["cik"].isin(ciks)]
    righe = []
    for c, g in s.groupby("cik"):
        nomi = {n for n in list(g["name"]) + list(g["former"]) if n}
        f = DATI / "fatti" / f"{c}.json.gz"
        if f.exists():
            j = json.load(gzip.open(f, "rt"))
            if j.get("nome"):
                nomi.add(j["nome"])
        pref = set()
        for x in g.loc[g["form"].str.match("10-[KQ]"), "instance"]:
            m = re.match(r"^([a-z]{1,5})[-_]?(20\d{6})", str(x).lower())
            if m:
                pref.add(m.group(1).upper())
        d10 = g[g["form"].str.match("10-[KQ]")]
        righe.append({"cik": c, "nomi": sorted(nomi), "prefissi": pref, "primo": g["filed"].min(), "ultimo": g["filed"].max(),
                      "ha10": bool(len(d10))})
    return pd.DataFrame(righe)


def candidati():
    soc, f = societa(), leggi_fails()
    f = f[f["simbolo"].str.fullmatch(r"[A-Z]{1,5}") & ~f["nome"].str.contains(NON_AZIONE)]
    g = f.groupby(["cusip", "simbolo", "nome"]).agg(dal=("data", "min"), al=("data", "max"), n=("data", "size")).reset_index()
    g["par"] = [parole(n, True) for n in g["nome"]]
    g["emittente"] = g["cusip"].str[:6]
    per_emittente = {k: list(v.itertuples()) for k, v in g.groupby("emittente")}
    coppie = {k: (h["data"].min(), h["data"].max(), len(h), h["nome"].iloc[-1]) for k, h in f.groupby(["cusip", "simbolo"])}
    per_prima, per_sim = {}, {}
    for r in g.itertuples():
        if r.par:
            per_prima.setdefault(r.par[0], []).append(r)
        per_sim.setdefault(r.simbolo, []).append(r)
    out = []
    for q in soc[soc["ha10"]].itertuples():
        inizio = str(int(q.primo) - 10000)
        fine = str(int(q.ultimo) + 20000)
        nomi = [parole(n) for n in q.nomi]
        nomi = [p for p in nomi if p]
        trovati = {}
        for p in nomi:
            unito = "".join(p)
            for r in per_prima.get(p[0], []):
                u = "".join(r.par)
                # uguale, oppure la descrizione dei «fails» è troncata (almeno 14 lettere uguali)
                if u == unito or set(p) == set(r.par) or (len(u) >= 14 and unito.startswith(u)) or (len(unito) >= 14 and u.startswith(unito)):
                    if r.al >= inizio and r.dal <= fine:
                        trovati[(r.cusip, r.simbolo)] = "nome"
        for s in q.prefissi:
            for r in per_sim.get(s, []):
                if r.par and any(p[0] == r.par[0] for p in nomi) and r.al >= inizio and r.dal <= fine:
                    trovati.setdefault((r.cusip, r.simbolo), "prefisso+parola")
        # stesso emittente (CUSIP a 6 lettere): simboli prima e dopo un cambio di nome
        emit = {c[:6] for c, _ in trovati}
        if emit:
            for e in emit:
                for r in per_emittente.get(e, []):
                    if r.al >= inizio and r.dal <= fine:
                        trovati.setdefault((r.cusip, r.simbolo), "cusip")
        for (cus, sim), come in trovati.items():
            dal, al, n, nf = coppie[(cus, sim)]
            out.append({"cik": q.cik, "cusip": cus, "simbolo": sim, "come": come, "dal": dal, "al": al, "n": n, "nome_sec": q.nomi[0],
                        "nome_fails": nf})
    d = pd.DataFrame(out)
    d.to_csv(DATI / "candidati.csv", index=False)
    print("società con 10-K/Q:", int(soc["ha10"].sum()), "con almeno un candidato:", d["cik"].nunique(), "coppie:", len(d))


# ------------------------------------------------------------------ prezzi
S = requests.Session()


def barre(simbolo, asof, agg):
    righe, pagina = [], None
    while True:
        par = {"symbols": simbolo, "timeframe": "1Day", "start": "2015-12-01", "end": FINE, "limit": 10000, "adjustment": agg,
               "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        r = S.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5)
            continue
        if r.status_code in (400, 422):
            return []
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(simbolo, [])
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def chiave(sim, al):
    return f"{sim}_{al}"


def prezzi():
    d = pd.read_csv(DATI / "candidati.csv", dtype=str, keep_default_na=False)
    (DATI / "barre").mkdir(exist_ok=True)
    da = sorted({(r.simbolo, r.al) for r in d.itertuples() if r.al >= "20160101"})

    def uno(x):
        sim, al = x
        f = DATI / "barre" / f"{chiave(sim, al)}.csv.gz"
        if f.exists():
            return
        asof = f"{al[:4]}-{al[4:6]}-{al[6:]}"
        tab = {}
        for agg in ("raw", "split", "all"):
            b = barre(sim, asof, agg)
            if not b:
                break
            tab[agg] = pd.DataFrame(b).assign(data=lambda t: t["t"].str[:10]).set_index("data")[["o", "c", "v"]]
        if len(tab) == 3:
            t = tab["raw"].join(tab["split"][["o", "c"]].add_suffix("_s")).join(tab["all"][["o", "c"]].add_suffix("_a"))
            t = t[t.index <= FINE]
        else:
            t = pd.DataFrame(columns=["o", "c", "v", "o_s", "c_s", "o_a", "c_a"])
        t.to_csv(f, index_label="data")

    print("serie:", len(da), flush=True)
    with ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(uno, da)):
            if i % 300 == 0:
                print(i, flush=True)
    print("FINITO", flush=True)


def leggi_barre(sim, al):
    f = DATI / "barre" / f"{chiave(sim, al)}.csv.gz"
    if not f.exists():
        return None
    t = pd.read_csv(f, parse_dates=["data"], index_col="data")
    return t if len(t) else None


def conferma():
    d = pd.read_csv(DATI / "candidati.csv", dtype={"simbolo": str, "cusip": str, "dal": str, "al": str}, keep_default_na=False)
    f = leggi_fails()
    f = f[(f["data"] >= "20160101") & (f["prezzo"] > 0)]
    f = f.assign(giorno=pd.to_datetime(f["data"]))
    per = {k: g for k, g in f.groupby(["cusip", "simbolo"])}
    righe = []
    for r in d.itertuples():
        t = leggi_barre(r.simbolo, r.al)
        g = per.get((r.cusip, r.simbolo))
        n = ok = 0
        if t is not None and g is not None:
            giorni = t.index.values
            i = np.searchsorted(giorni, g["giorno"].values, side="left") - 1     # chiusura del giorno di borsa prima
            v = (i >= 0)
            i, pz, gg = i[v], g["prezzo"].to_numpy()[v], g["giorno"].values[v]
            recente = (gg - giorni[i]) <= np.timedelta64(5, "D")
            i, pz = i[recente], pz[recente]
            n = len(i)
            ok = int((np.abs(t["c"].to_numpy()[i] / pz - 1) <= 0.05).sum())
        righe.append({**r._asdict(), "confronti": n, "concordi": ok, "quota": ok / n if n else 0.0})
    x = pd.DataFrame(righe).drop(columns="Index")
    x["confermato"] = (x["confronti"] >= 1) & (x["quota"] >= 0.80)
    # simbolo conteso: stesso simbolo e periodi sovrapposti fra due società
    x["scartato_conteso"] = False
    y = x[x["confermato"]]
    for _, g in y.groupby("simbolo"):
        if g["cik"].nunique() < 2:
            continue
        for a in g.itertuples():
            altri = g[(g["cik"] != a.cik) & (g["dal"] <= a.al) & (g["al"] >= a.dal)]
            if len(altri) and (a.come != "nome" or (altri["come"] == "nome").any()):
                x.loc[a.Index, "scartato_conteso"] = True
    x.to_csv(QUI / "risultati" / "legami.csv", index=False)
    ok = x[x["confermato"] & ~x["scartato_conteso"]]
    print("coppie:", len(x), "confermate:", len(ok), "società confermate:", ok["cik"].nunique(), "contese scartate:", int(x["scartato_conteso"].sum()))
    print(ok["come"].value_counts().to_dict())


if __name__ == "__main__":
    {"candidati": candidati, "prezzi": prezzi, "conferma": conferma}[sys.argv[1]]()

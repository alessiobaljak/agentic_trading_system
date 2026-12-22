"""Prova 138: scarico dei dati (Alpaca, giornalieri 2016-2024). Le chiavi le mette il proxy. Niente dopo il 31/12/2024.

Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_138.scarica
Passo 1: barre non rettificate di tutti i simboli di società; si tengono solo i simboli con un pezzo di serie che comincia dopo il
1/7/2016 (prima barra o dopo un buco di oltre 60 sedute) e, per i costi, le 100 più scambiate di ogni mese.
Passo 2: barre rettificate (all) dei soli simboli tenuti.
"""
from __future__ import annotations

import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
P131 = QUI.parent / "prova_131" / "dati"
INIZIO, FINE = "2016-01-01", "2024-12-31"
SIMBOLO = r"[A-Z]{1,5}(\.[A-Z])?"
NON_SOCIETA = re.compile(
    r"\bETFs?\b|\bETNs?\b|Exchange.Traded|\bFunds?\b|\biShares|SPDR|ProShares|Direxion|VanEck|(?<!American )Vanguard|PowerShares|\biPath\b|VelocityShares|"
    r"WisdomTree|Global X|First Trust|\b[23]X\b|Leveraged|\bDaily\b(?! Journal)|Warrants?\b|\bRights?\b|Preferred|\bPfd\b|\bNotes?\b|Debenture|"
    r"\bdue 2\d{3}|(Income|Municipal|Term|Opportunit\w+|Credit|Dividend|Bond|Equity) Trust|\bUnits?\b(?!.*(Partner|Limited Liability))|"
    r"NextShares|CONTRA|Acquisitions? (Corp|Company|Co\b|Inc|Ltd|Limited|Holdings)|Blank Check|\bSPAC\b|Nuveen|"
    r"BlackRock .*Trust|Eaton Vance|PIMCO|Gabelli .*(Trust|Fund)|Closed.End", re.I)
_lock = threading.Lock()
_ultima = [0.0]


def get(url, par):
    for t in range(60):
        with _lock:                      # al massimo circa 170 richieste al minuto (altre prove usano lo stesso limite)
            attesa = 0.35 - (time.time() - _ultima[0])
            if attesa > 0:
                time.sleep(attesa)
            _ultima[0] = time.time()
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(30, 3 + t))
            continue
        if r.status_code == 400:
            return None
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi " + url)


def non_societa(nome: str) -> bool:
    """Il testo delle ADR («each representing the right to...») non conta."""
    return bool(NON_SOCIETA.search(re.split(r"American Depositary", nome)[0] or nome))


def elenco() -> pd.DataFrame:
    righe = []
    for s in ("active", "inactive"):
        for a in json.loads((P131 / f"assets_{s}.json").read_text()):
            righe.append((a["symbol"], a.get("name") or "", a.get("exchange") or "", s, bool(a.get("easy_to_borrow"))))
    d = pd.read_csv(P131 / "dolt_symbol.csv", dtype=str, keep_default_na=False)
    righe += [(x.act_symbol, x.security_name, x.listing_exchange, "dolt", False) for x in d.itertuples()]
    op = json.loads((P131 / "operazioni.json").read_text())
    for v in op.values():
        for e in v:
            for k in ("symbol", "old_symbol", "new_symbol", "acquiree_symbol", "acquirer_symbol", "source_symbol"):
                if e.get(k):
                    righe.append((e[k], "", "", "operazioni", False))
    t = pd.DataFrame(righe, columns=["simbolo", "nome", "borsa", "fonte", "facile"])
    t = t[t["simbolo"].str.fullmatch(SIMBOLO) & ~t["simbolo"].str.contains(r"\.(?:U|W|R)$")]
    out = []
    for s, g in t.groupby("simbolo"):
        nomi = [n for n in g["nome"] if n]
        a = g[g["fonte"].isin(["active", "inactive"])]
        fuori = bool(nomi and all(non_societa(n) for n in nomi)) or bool(len(a) and a["borsa"].isin(["ARCA", "BATS"]).all())
        facile = bool(a[(a["fonte"] == "active")]["facile"].any())
        out.append((s, " | ".join(dict.fromkeys(nomi))[:200], int(fuori), int(facile)))
    return pd.DataFrame(out, columns=["simbolo", "nome", "non_societa", "facile_oggi"])


def barre(simboli, agg):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": INIZIO, "end": FINE, "limit": 10000,
               "adjustment": agg, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        j = get("https://data.alpaca.markets/v2/stocks/bars", par)
        if j is None:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], agg) + barre(simboli[m:], agg)
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def in_quadro(righe) -> pd.DataFrame:
    x = pd.DataFrame(righe, columns=["simbolo", "data", "chiusura", "volume"])
    assert not len(x) or x["data"].max() <= FINE
    x = x[x["volume"] > 0]
    x["data"] = pd.to_datetime(x["data"])
    return x


def calendario() -> pd.DatetimeIndex:
    x = in_quadro(barre(["SPY"], "raw"))
    return pd.DatetimeIndex(x["data"].sort_values())


def pezzi_nuovi(g: pd.DataFrame, cal) -> bool:
    pos = cal.searchsorted(g["data"].to_numpy())
    inizi = [0] + list(np.flatnonzero(np.diff(pos) > 60) + 1)
    return any(g["data"].iloc[i] > pd.Timestamp("2016-07-01") for i in inizi)


def main():
    DATI.mkdir(exist_ok=True)
    el = elenco()
    el.to_csv(DATI / "elenco.csv", index=False)
    cal = calendario()
    pd.Series(cal, name="data").to_csv(DATI / "calendario.csv", index=False)
    simboli = sorted(el[el["non_societa"] == 0]["simbolo"])
    print("simboli", len(el), "società da chiedere", len(simboli), flush=True)
    f_raw = DATI / "raw.csv.gz"
    if not f_raw.exists():
        lotti = [simboli[i:i + 100] for i in range(0, len(simboli), 100)]
        tenuti, mese = [], []
        fatti = 0

        def uno(lotto):
            x = in_quadro(barre(lotto, "raw"))
            x = x.sort_values(["simbolo", "data"])
            x["dol"] = x["chiusura"] * x["volume"]
            m = x.groupby(["simbolo", x["data"].dt.strftime("%Y-%m")])["dol"].sum().reset_index()
            nuovi = [g.drop(columns="dol") for _, g in x.groupby("simbolo") if pezzi_nuovi(g, cal)]
            return (pd.concat(nuovi) if nuovi else None), m

        with ThreadPoolExecutor(3) as ex:
            for t, m in ex.map(uno, lotti):
                if t is not None:
                    tenuti.append(t)
                mese.append(m)
                fatti += 1
                if fatti % 20 == 0:
                    print("lotti", fatti, "/", len(lotti), flush=True)
        m = pd.concat(mese)
        m = m.sort_values(["data", "dol"], ascending=[True, False]).groupby("data").head(100)
        m.to_csv(DATI / "prime100.csv", index=False)
        pd.concat(tenuti).to_csv(f_raw, index=False)
    raw = pd.read_csv(f_raw, dtype={"simbolo": str}, keep_default_na=False, parse_dates=["data"])
    s2 = sorted(set(raw["simbolo"]))
    print("con un pezzo nuovo", len(s2), "righe", len(raw), flush=True)
    f_all = DATI / "all.csv.gz"
    if not f_all.exists():
        lotti = [s2[i:i + 50] for i in range(0, len(s2), 50)]
        with ThreadPoolExecutor(3) as ex:
            parti = list(ex.map(lambda l: in_quadro(barre(l, "all")), lotti))
        pd.concat(parti).to_csv(f_all, index=False)
    f_f = DATI / "fondi.csv"
    if not f_f.exists():
        for agg in ("all",):
            in_quadro(barre(["SPY", "IWM"], agg)).to_csv(f_f, index=False)
    for f in (f_raw, f_all, f_f):
        vault.controlla_serie(pd.DatetimeIndex(pd.read_csv(f, usecols=["data"], parse_dates=["data"])["data"]))
    print("FINITO")


if __name__ == "__main__":
    main()

"""Prova 128: eventi (segnali) e prezzi Alpaca. Due insiemi di barre giornaliere (non rettificate e rettificate):
 1. per gli eventi: per anno Y del deposito, i simboli con un segnale, con asof = 30/6/Y (il titolo che portava quel simbolo allora,
    seguito attraverso i cambi di nome); dove il prezzo non combacia con quello del modulo si riprova con asof = data del primo deposito;
 2. per i 200 portafogli a caso: tutti i simboli di NYSE, NASDAQ e AMEX (anche usciti), senza asof.
Uscita in dati/: eventi.csv.gz, ev_<Y>_<agg>.csv.gz, rip_<agg>.csv.gz, rip_elenco.csv, tutti_<agg>.csv.gz.
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.scarica_entita"""
from __future__ import annotations

import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_128.scarica_prezzi import DATI, acquisti_con_carica

ELENCO = DATI.parents[1] / "dati" / "titoli_alpaca.csv"
SIMBOLO = r"[A-Z]{1,5}(\.[A-Z])?"
FONDI_NOME = (r"\bETF\b|\bETN\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|VelocityShares|"
              r"\bMuni(cipal)?\b.*\b(Trust|Income)\b|\bTerm Trust\b|\bIncome Trust\b|\bClosed[- ]End\b")
FINE = "2024-12-31"
COL = ["simbolo", "data", "chiusura", "volume"]


def eventi(d: pd.DataFrame | None = None) -> pd.DataFrame:
    """Tutti gli eventi GRUPPO e CAPO: simbolo, giorno di deposito, ora dell'ultimo deposito, valore, prezzo del modulo, data operazione."""
    d = acquisti_con_carica() if d is None else d
    d = d.sort_values("fd", kind="stable")
    chiave = ["simbolo", "Insider Name", "Trade Date", "Qty", "Price"]
    corretto = d["X"].str.contains("A") & d.duplicated(chiave, keep="first")     # modulo corretto di un acquisto già visto
    d = d[~corretto & d["simbolo"].str.fullmatch(SIMBOLO) & ~d["Company Name"].str.contains(FONDI_NOME, case=False, regex=True)].copy()
    d["prezzo"] = pd.to_numeric(d["Price"].str.replace(r"[\$,+]", "", regex=True), errors="coerce")
    d["op"] = pd.to_datetime(d["Trade Date"])
    d["capo"] = d["Title"].str.contains(r"\b(?:CEO|CFO)\b", regex=True)
    out = []
    for s, g in d.groupby("simbolo"):
        giorno, nomi, val, fd = g["giorno"].to_numpy(), g["Insider Name"].to_numpy(), g["valore"].to_numpy(), g["fd"].to_numpy()
        prezzo, op, capo = g["prezzo"].to_numpy(float), g["op"].to_numpy(), g["capo"].to_numpy(bool)
        for x in np.unique(giorno):
            oggi = giorno == x
            m = (giorno <= x) & (giorno > x - np.timedelta64(30, "D"))
            if len(set(nomi[m])) >= 2 and val[m].sum() >= 1e5:
                out.append(("GRUPPO", s, x, fd[oggi].max(), val[m].sum(), np.nanmedian(prezzo[oggi]), op[oggi].max()))
            c = oggi & capo
            if c.any():
                v = pd.Series(val[c]).groupby(nomi[c]).sum().max()
                if v >= 5e4:
                    out.append(("CAPO", s, x, fd[c].max(), v, np.nanmedian(prezzo[c]), op[c].max()))
    return pd.DataFrame(out, columns=["segnale", "simbolo", "giorno", "fd", "valore", "prezzo_modulo", "data_op"])


def barre(simboli, aggiustamento, inizio, fine, asof=None):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": inizio, "end": fine, "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5)
            continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return (barre(simboli[:m], aggiustamento, inizio, fine, asof) + barre(simboli[m:], aggiustamento, inizio, fine, asof))
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def salva(f: Path, simboli, agg, inizio, fine, asof=None, cartella_fine=FINE):
    if f.exists():
        return
    righe = []
    for i in range(0, len(simboli), 100):
        righe += barre(simboli[i:i + 100], agg, inizio, fine, asof)
    x = pd.DataFrame(righe, columns=COL)
    assert not len(x) or x["data"].max() <= cartella_fine
    x.to_csv(f, index=False)
    print(f.name, len(simboli), "chiesti", x["simbolo"].nunique(), "con barre", len(x), flush=True)


def leggi(f: Path) -> pd.DataFrame:
    return pd.read_csv(f, dtype={"simbolo": str, "data": str}, keep_default_na=False)


def rapporto_prezzo(e: pd.DataFrame, raw: pd.DataFrame) -> np.ndarray:
    """Chiusura non rettificata al giorno dell'operazione (ultima entro 5 giorni) divisa per il prezzo del modulo. NaN = nessuna barra."""
    r = raw.assign(data=pd.to_datetime(raw["data"])).sort_values("data")
    q = e[["simbolo", "data_op"]].assign(_i=np.arange(len(e))).sort_values("data_op")
    q["data_op"] = q["data_op"].astype(r["data"].dtype)
    m = pd.merge_asof(q, r, left_on="data_op", right_on="data", by="simbolo", tolerance=pd.Timedelta(days=7)).sort_values("_i")
    return m["chiusura"].to_numpy(float) / e["prezzo_modulo"].to_numpy(float)


def main():
    f = DATI / "eventi.csv.gz"
    e = eventi()
    e.to_csv(f, index=False)
    e["anno"] = e["giorno"].dt.year
    for y in range(2016, 2025):
        s = sorted(e.loc[e["anno"] == y, "simbolo"].unique())
        for agg in ("raw", "all"):
            salva(DATI / f"ev_{y}_{agg}.csv.gz", s, agg, max("2016-01-01", f"{y - 1}-09-01"), min(FINE, f"{y + 1}-12-31"), f"{y}-06-30")
    # seconda passata: (simbolo, anno) senza barre o con prezzo che non combacia
    elenco_rip = DATI / "rip_elenco.csv"
    if not elenco_rip.exists():
        cattivi = []
        for y in range(2016, 2025):
            g = e[(e["anno"] == y) & (e["data_op"] >= "2016-01-04")]
            q = pd.Series(rapporto_prezzo(g, leggi(DATI / f"ev_{y}_raw.csv.gz")), index=g.index)
            male = ~q.between(0.5, 2.0)
            for s, x in g[male].groupby("simbolo"):
                cattivi.append((y, s, str(x["giorno"].min().date())))
        pd.DataFrame(cattivi, columns=["anno", "simbolo", "asof"]).to_csv(elenco_rip, index=False)
    rip = pd.read_csv(elenco_rip, dtype={"simbolo": str, "asof": str}, keep_default_na=False)
    for agg in ("raw", "all"):
        f = DATI / f"rip_{agg}.csv.gz"
        if f.exists():
            continue
        righe = []
        # per asof arrotondato al primo del mese successivo al deposito: stesso titolo, poche richieste
        rip["asof_m"] = [str((pd.Timestamp(a) + pd.offsets.MonthBegin(1)).date()) for a in rip["asof"]]
        for (y, a), g in rip.groupby(["anno", "asof_m"]):
            s = sorted(g["simbolo"])
            for i in range(0, len(s), 100):
                righe += [(int(y),) + t for t in barre(s[i:i + 100], agg, max("2016-01-01", f"{y - 1}-09-01"), min(FINE, f"{y + 1}-12-31"), a)]
        pd.DataFrame(righe, columns=["anno"] + COL).to_csv(f, index=False)
        print(f.name, len(rip), "coppie", len(righe), "righe", flush=True)
    # tutti i titoli (per i portafogli a caso)
    el = pd.read_csv(ELENCO, dtype={"simbolo": str}, keep_default_na=False)
    el = el[el["simbolo"].str.fullmatch(SIMBOLO) & ~el["nome"].str.contains(FONDI_NOME, case=False, regex=True)]
    s = sorted(set(el["simbolo"]) | {"SPY", "IWM"})
    for agg in ("all", "raw"):
        salva(DATI / f"tutti_{agg}.csv.gz", s, agg, "2016-01-01", FINE)
    print("fatto")


if __name__ == "__main__":
    main()

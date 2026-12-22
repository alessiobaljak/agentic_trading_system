"""Prova 135: scarica i dati (tutti fino al 31/12/2024) in stock/ricerca/prova_135/dati/ e costruisce date_annunci.csv.
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_135.scarica
Fonti delle date (REGOLE.md): ALFRED rid=10 (prezzi al consumo) e rid=50 (lavoro): date EFFETTIVE di pubblicazione; federalreserve.gov
(pagine fomchistorical<ANNO> e fomccalendars): sole riunioni programmate. Nessun dato dal 2025 salvato.
"""
from __future__ import annotations

import io
import re
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).parent
DATI = QUI / "dati"
INIZIO, FINE = pd.Timestamp("1997-01-01"), vault.FINE_SVILUPPO
UA = {"User-Agent": "Mozilla/5.0"}
MESI = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def _get(url: str, f: Path) -> str:
    if not f.exists():
        r = requests.get(url, headers=UA, timeout=90)
        r.raise_for_status()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(r.text)
    return f.read_text()


def alfred(rid: int) -> pd.DatetimeIndex:
    """Date dell'elenco ALFRED dal 1997 al 2024 (il file grezzo resta com'è; le date dal 2025 non vengono usate)."""
    f = DATI / f"alfred_rid{rid}.txt"
    t = _get(f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt", f)
    righe = [x.strip() for x in t.split("Release Dates:")[1].splitlines()]
    tenute = [x for x in righe if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) and x <= "2024-12-31"]
    f.write_text(t.split("Release Dates:")[0] + "Release Dates:\n----------\n" + "\n".join(tenute) + "\n")
    d = pd.DatetimeIndex(tenute)
    return d[(d >= INIZIO) & (d <= FINE)]


def filtra_mensile(d: pd.DatetimeIndex, tipo: str) -> pd.DataFrame:
    """Un solo comunicato per mese. Lavoro: la prima data del mese (le altre sono revisioni). Prezzi: nei mesi con due date, la seconda
    (la prima è la revisione dei fattori stagionali), salvo 2000-02 e 2000-09 (la seconda è la correzione)."""
    fuori = []
    for per, g in pd.Series(d, index=d).groupby(d.to_period("M")):
        date = sorted(g)
        if tipo == "lavoro" or str(per) in ("2000-02", "2000-09"):
            scelta = date[0]
        else:
            scelta = date[-1]
        fuori.append({"data": scelta, "tipo": tipo, "scartate": " ".join(str(x.date()) for x in date if x != scelta)})
    return pd.DataFrame(fuori)


def fed() -> pd.DataFrame:
    """Riunioni PROGRAMMATE: ultimo giorno. Escluse telefonate, non programmate, cancellate, voti per iscritto."""
    righe = []
    for anno in range(1997, 2021):
        h = _get(f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{anno}.htm", DATI / "fed" / f"{anno}.htm")
        for tit in re.findall(r"<h5[^>]*>(.*?)</h5>", h, flags=re.S):
            tit = re.sub(r"<[^>]+>", "", tit).strip()
            m = re.match(r"([A-Za-z/]+)\s+([\d\-]+)(.*?)-\s*(\d{4})$", tit)
            if not m or "Meeting" not in m.group(3) or re.search(r"unscheduled|cancelled|notation|Conference", m.group(3), re.I):
                continue
            mesi = m.group(1).split("/")
            giorni = [int(x) for x in m.group(2).split("-") if x]
            mese = MESI[mesi[-1][:3].lower()]
            if len(mesi) == 1 and len(giorni) > 1 and giorni[-1] < giorni[0]:
                mese = mese % 12 + 1
            righe.append({"data": pd.Timestamp(int(m.group(4)), mese, giorni[-1]), "titolo": tit})
    h = _get("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", DATI / "fed" / "calendario.htm")
    for blocco in re.split(r"(?=\d{4} FOMC Meetings)", h):
        a = re.match(r"(\d{4}) FOMC Meetings", blocco)
        if not a or not 2021 <= int(a.group(1)) <= 2024:
            continue
        for mm, gg in re.findall(r"fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<", blocco, flags=re.S):
            if re.search(r"notation|unscheduled|cancelled", gg, re.I):
                continue
            mesi = mm.strip().split("/")
            giorni = [int(x) for x in re.findall(r"\d+", gg)]
            righe.append({"data": pd.Timestamp(int(a.group(1)), MESI[mesi[-1][:3].lower()], giorni[-1]), "titolo": f"{mm} {gg} - {a.group(1)}"})
    # nel file salvato restano solo le riunioni 2021-2024 (periodo chiuso: niente dal 2025)
    blocchi = [b for b in re.split(r"(?=\d{4} FOMC Meetings)", h) if re.match(r"202[1-4] FOMC Meetings", b)]
    (DATI / "fed" / "calendario.htm").write_text("".join(b.split("<footer")[0] for b in blocchi))
    d = pd.DataFrame(righe).sort_values("data").drop_duplicates("data").reset_index(drop=True)
    # due giorni consecutivi elencati come due riunioni (2003: 15 e 16 settembre): il comunicato è nel secondo
    d = d[~((d["data"].shift(-1) - d["data"]).dt.days == 1)]
    d["tipo"], d["scartate"] = "fed", ""
    return d[["data", "tipo", "scartate", "titolo"]]


def yahoo(s: str) -> None:
    f = DATI / f"yahoo_{s}.csv"
    if f.exists():
        return
    import yfinance as yf
    d = yf.download(s, start="1993-01-01", end="2025-01-01", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
    if d.empty:
        raise RuntimeError(f"Yahoo non ha dato dati per {s}")
    d.index.name = "Date"
    d.to_csv(f)


def main():
    DATI.mkdir(exist_ok=True)
    for s in ("SPY", "IWM"):
        yahoo(s)
    t = _get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=1996-01-01&coed=2024-12-31", DATI / "fred_DTB3_1996.csv")
    tut = pd.concat([filtra_mensile(alfred(10), "prezzi"), filtra_mensile(alfred(50), "lavoro"), fed()], ignore_index=True)
    tut = tut.sort_values(["data", "tipo"])
    vault.controlla_serie(tut.set_index("data"))
    tut.to_csv(DATI / "date_annunci.csv", index=False)
    c = tut.assign(anno=tut["data"].dt.year).pivot_table(index="anno", columns="tipo", values="data", aggfunc="count")
    c.to_csv(DATI / "conteggio_date.csv")
    print("righe DTB3", len(pd.read_csv(io.StringIO(t))))
    print("per anno (min,max):", {k: (int(c[k].min()), int(c[k].max())) for k in c.columns})


if __name__ == "__main__":
    main()

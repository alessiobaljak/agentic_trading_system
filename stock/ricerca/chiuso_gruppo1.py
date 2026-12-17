"""Periodo chiuso 2025-2026 per il gruppo 1 di prove (3, 4, 5, 6, 7, 8, 10-15): dati comuni estesi e misure.
Decisione del proprietario del 17 dicembre 2026 (ricerca/CHIUSO_TUTTE.md). Le prove non si modificano: qui si sposta solo la fine dei dati
(vault.FINE_SVILUPPO = 11 dicembre 2026) e si estendono i caricatori comuni con gli stessi dati e le stesse fonti (Alpaca, Yahoo, FRED).

    from stock.ricerca import chiuso_gruppo1 as cg
    cg.attiva()                 # DOPO vault.segna_apertura(n, ...)
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault

FINE = pd.Timestamp("2026-12-11")
INIZIO = pd.Timestamp("2025-01-02")
DATI = dc.DATI
GIORNI = 252
MOTIVO = "decisione del proprietario del 17 dicembre 2026; versione fissata in ricerca/CHIUSO_TUTTE.md"
_orig_barre = dc.barre_alpaca


def apri(n: int) -> None:
    """Segna l'apertura una volta sola (prima di leggere dati dal 2025)."""
    if not vault.aperta(n):
        vault.segna_apertura(n, MOTIVO)


# ------------------------------------------------------------------ dati comuni estesi
def barre_alpaca_est(simbolo, intervallo, inizio, fine, aggiustamento="all"):
    """Come dc.barre_alpaca, ma ogni fine di fine 2024 / inizio 2025 diventa l'11 dicembre 2026 (+1 giorno)."""
    if str(fine)[:10] in ("2024-12-31", "2025-01-01"):
        fine = "2026-12-12"
    return _orig_barre(simbolo, intervallo, inizio, fine, aggiustamento)


def mensili_tutti_est(inizio: str = "2016-01-01", fine: str = "2026-12-12") -> pd.DataFrame:
    f = DATI / "chiuso_mensili_tutti.csv.gz"
    if f.exists():
        return pd.read_csv(f, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    vecchio = pd.read_csv(DATI / "mensili_tutti.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False,
                          na_values={"PrezzoMedio": [""]})
    simboli = [s for s in dc.elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]
    righe = []
    for i in range(0, len(simboli), 100):
        righe += dc._barre_molti(simboli[i:i + 100], "1Month", "2025-01-01", "2026-12-12")
    nuovo = pd.DataFrame(righe)
    nuovo["ora"] = pd.to_datetime(nuovo["ora"], utc=True).dt.tz_localize(None)
    d = pd.concat([vecchio, nuovo], ignore_index=True)
    d = d[d["ora"] <= FINE]
    d.to_csv(f, index=False)
    return d


def giornalieri_universo_est(n: int = 500) -> pd.DataFrame:
    f = DATI / f"chiuso_giornalieri_universo_{n}.csv.gz"
    if f.exists():
        return pd.read_csv(f, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    simboli = sorted(dc.universo_mensile(n)["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        righe += dc._barre_molti(simboli[i:i + 50], "1Day", "2016-01-01", "2026-12-12")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= FINE]
    d.to_csv(f, index=False)
    return d


def giornalieri_yahoo_est(simboli: list[str], inizio: str = dc.INIZIO_YAHOO) -> dict[str, pd.DataFrame]:
    """Come dc.giornalieri_yahoo (auto_adjust=False, AdjOpen = Open x AdjClose/Close) ma fino all'11 dicembre 2026, stessa fonte (Yahoo,
    API del grafico con «Mozilla/5.0»). Riscarica tutta la storia di ogni simbolo, cosi' i prezzi aggiustati hanno la stessa base."""
    import requests

    fuori = {}
    for sim in simboli:
        f = DATI / f"chiuso_yahoo_{sim}.csv"
        if f.exists():
            d = pd.read_csv(f, index_col=0, parse_dates=True)
        else:
            a = int(pd.Timestamp(inizio).timestamp()); b = int(pd.Timestamp("2026-12-12").timestamp())
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sim}",
                             params={"period1": a, "period2": b, "interval": "1d", "events": "div,splits"},
                             headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            r.raise_for_status()
            j = r.json()["chart"]["result"][0]
            ts = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
            q = j["indicators"]["quote"][0]
            d = pd.DataFrame({"AdjClose": j["indicators"]["adjclose"][0]["adjclose"], "Close": q["close"], "High": q["high"],
                              "Low": q["low"], "Open": q["open"], "Volume": q["volume"]}, index=ts)
            d.index.name = "Date"
            d = d[~d.index.duplicated()].dropna(subset=["Close"])
            d.to_csv(f)
        d = d[d.index <= FINE].copy()
        d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
        fuori[sim] = d
    return fuori


def attiva() -> None:
    """Sposta la fine dei dati all'11 dicembre 2026 e sostituisce i caricatori comuni con quelli estesi."""
    vault.FINE_SVILUPPO = FINE
    dc.barre_alpaca = barre_alpaca_est
    dc.mensili_tutti = mensili_tutti_est
    dc.giornalieri_universo = giornalieri_universo_est
    dc.giornalieri_yahoo = giornalieri_yahoo_est


# ------------------------------------------------------------------ contanti e SPY
def fred_dtb3() -> pd.Series:
    f = DATI / "chiuso_fred_DTB3.csv"
    if not f.exists():
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2024-06-01&coed=2026-12-11"
        out = subprocess.run(["curl", "-sS", "-f", "-L", "-A", "Mozilla/5.0", url], capture_output=True, text=True, timeout=120)
        if out.returncode != 0 or "DTB3" not in out.stdout:
            raise RuntimeError("FRED DTB3 non scaricato: " + out.stderr[:200])
        f.write_text(out.stdout)
    d = pd.read_csv(f)
    d.columns = ["data", "tasso"]
    s = pd.to_numeric(d["tasso"], errors="coerce")
    s.index = pd.to_datetime(d["data"])
    return s.dropna()


def contanti(indice) -> pd.Series:
    """Come contanti.contanti_giornalieri: tasso del giorno di borsa prima / 100 / 252 (nessuno sguardo avanti)."""
    indice = pd.DatetimeIndex(indice)
    t = fred_dtb3()
    t = t.reindex(t.index.union(indice)).ffill().shift(1)
    return (t.reindex(indice) / 100.0 / GIORNI).fillna(0.0)


def spy_ret() -> pd.Series:
    """Rendimento giornaliero dello SPY tenuto (chiusura aggiustata su chiusura aggiustata), Alpaca 'all'."""
    s = barre_alpaca_est("SPY", "1Day", "2023-01-01", "2026-12-12")
    s.index = s.index.tz_localize(None).normalize()
    return s["Close"].pct_change().dropna()


# ------------------------------------------------------------------ misure comuni
def _sh(x) -> float:
    x = pd.Series(x).dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * np.sqrt(GIORNI)) if len(x) > 2 and sd > 0 else 0.0


def misura_serie(x: pd.Series, tipo: str = "E") -> dict:
    """x = serie giornaliera della prova sui giorni 2 gennaio 2025 - 11 dicembre 2026.
    tipo E: la serie e' gia' oltre i contanti (in pari o in giornata): conto = x + contanti.
    tipo C: la serie e' sul conto con fuori = 0: oltre i contanti = x - contanti."""
    x = x[(x.index >= INIZIO) & (x.index <= FINE)].dropna()
    c = contanti(x.index)
    ecc, conto = (x, x + c) if tipo == "E" else (x - c, x)
    eq = (1 + conto).cumprod()
    nz = ecc[ecc != 0]
    anni = {a: float((1 + g).prod() - 1) for a, g in conto.groupby(conto.index.year)}
    return {"giorni": int(len(x)), "primo": str(x.index[0].date()), "ultimo": str(x.index[-1].date()),
            "sharpe_oltre_contanti": _sh(ecc), "annuo_conto": float(eq.iloc[-1] ** (GIORNI / len(x)) - 1),
            "discesa_max": float((eq / eq.cummax() - 1).min()),
            "giorni_in_guadagno": float((nz > 0).mean()) if len(nz) else float("nan"),
            "anno_2025": anni.get(2025, float("nan")), "anno_2026": anni.get(2026, float("nan"))}


def misura_spy(indice) -> dict:
    r = spy_ret().reindex(pd.DatetimeIndex(indice)).dropna()
    c = contanti(r.index)
    anni = {a: float((1 + g).prod() - 1) for a, g in r.groupby(r.index.year)}
    return {"spy_giorni": int(len(r)), "spy_sharpe": _sh(r - c), "spy_2025": anni.get(2025, float("nan")), "spy_2026": anni.get(2026, float("nan"))}


def scrivi(cartella: Path, prova: str, versione: str, serie: pd.Series, tipo: str = "E", note: str = "", extra: dict | None = None) -> dict:
    ris = cartella / "risultati"
    ris.mkdir(exist_ok=True)
    m = misura_serie(serie, tipo)
    s = misura_spy(serie[(serie.index >= INIZIO) & (serie.index <= FINE)].index)
    riga = {"prova": prova, "versione": versione, **{k: m[k] for k in ("sharpe_oltre_contanti", "annuo_conto", "discesa_max",
                                                                        "giorni_in_guadagno", "anno_2025", "anno_2026", "giorni")}, **s}
    pd.DataFrame([riga]).to_csv(ris / "chiuso_2025_2026.csv", index=False)
    x = serie[(serie.index >= INIZIO) & (serie.index <= FINE)]
    x.to_frame("serie").to_csv(ris / "chiuso_2025_2026_serie.csv")
    pc = lambda v: f"{v * 100:+.1f}%"
    testo = f"""# Prova {prova}: periodo chiuso 2025-2026 (17 dicembre 2026)

Aperto per decisione del proprietario del 17 dicembre 2026 (`ricerca/CHIUSO_TUTTE.md`, versione fissata prima: **{versione}**).
Stesso codice della prova, nessun ritocco ai parametri; spostata solo la fine dei dati all'11 dicembre 2026 (`ricerca/chiuso_gruppo1.py`).
Periodo: {m['primo']} - {m['ultimo']}, {m['giorni']} giorni di borsa. Contanti: DTB3 di FRED (`dati/chiuso_fred_DTB3.csv`), tasso del giorno prima.

| | {versione} | SPY tenuto (stessi giorni) |
|---|---|---|
| Sharpe oltre i contanti | {m['sharpe_oltre_contanti']:.2f} | {s['spy_sharpe']:.2f} |
| Annuo sul conto (interessi compresi) | {pc(m['annuo_conto'])} | |
| Discesa massima | {pc(m['discesa_max'])} | |
| Giorni in guadagno (su quelli con rendimento oltre i contanti diverso da zero) | {m['giorni_in_guadagno'] * 100:.1f}% | |
| 2025 (sul conto, composto) | {pc(m['anno_2025'])} | {pc(s['spy_2025'])} |
| 2026 fino all'11 dicembre | {pc(m['anno_2026'])} | {pc(s['spy_2026'])} |

Tipo di serie: {'gia\' oltre i contanti (in pari o in giornata): conto = serie + contanti' if tipo == 'E' else 'sul conto con fuori = 0: oltre i contanti = serie - contanti'} (come in `prova_076/universo.csv`).
{note}
File: `risultati/chiuso_2025_2026.csv` (una riga), `risultati/chiuso_2025_2026_serie.csv` (serie giornaliera).
"""
    (cartella / "CHIUSO_2025_2026.md").write_text(testo, encoding="utf-8")
    return riga


def non_rifatta(cartella: Path, prova: str, versione: str, motivo: str) -> None:
    (cartella / "CHIUSO_2025_2026.md").write_text(
        f"# Prova {prova}: periodo chiuso 2025-2026, NON RIFATTA (17 dicembre 2026)\n\nVersione fissata: {versione}.\n\nMotivo: {motivo}\n", encoding="utf-8")

"""Aiuti per aprire il periodo chiuso 2025-2026 (17 dicembre 2026, ricerca/CHIUSO_TUTTE.md): gruppo prove 31-45.
Non modifica nessun file di prova: sposta solo a runtime la fine dei dati (vault.FINE_SVILUPPO) e misura la serie oltre i contanti.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

INI = pd.Timestamp("2025-01-02")
FIN = pd.Timestamp("2026-12-11")
GIORNI = 252


def sposta_fine() -> None:
    """Unico cambiamento al codice delle prove: la fine dei dati passa all'11 dicembre 2026 (a runtime)."""
    vault.FINE_SVILUPPO = FIN


def tassi() -> pd.Series:
    """DTB3: file del periodo chiuso (chiuso_fred_DTB3.csv, dal dicembre 2024) completato con lo storico (p6c_fred_DTB3.csv, identico dove si sovrappongono)."""
    out = []
    for f in ("chiuso_fred_DTB3.csv", "p6c_fred_DTB3.csv"):
        d = pd.read_csv(DATI / f)
        d.columns = ["data", "tasso"]
        s = pd.to_numeric(d["tasso"], errors="coerce")
        s.index = pd.to_datetime(d["data"])
        out.append(s.dropna())
    t = out[0].combine_first(out[1]).sort_index()
    return t


def contanti(indice) -> pd.Series:
    """Stessa formula di contanti.py: tasso pubblicato fino al giorno prima / 100 / 252."""
    indice = pd.DatetimeIndex(indice)
    t = tassi()
    t = t.reindex(t.index.union(indice)).ffill().shift(1)
    return (t.reindex(indice) / 100.0 / GIORNI).fillna(0.0)


def yahoo(simbolo: str, inizio: str = "2007-06-01") -> pd.DataFrame:
    """Giornalieri Yahoo fino all'11/12/2026 (auto_adjust=False), colonne AdjClose, Close, High, Low, Open, Volume; copia in dati/chiuso_g1_yahoo_<simbolo>.csv."""
    f = DATI / f"chiuso_g1_yahoo_{simbolo.replace('^', '')}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    import yfinance as yf
    d = yf.download(simbolo, start=inizio, end="2026-12-12", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.rename(columns={"Adj Close": "AdjClose"})
    d.index = pd.DatetimeIndex(d.index).tz_localize(None)
    d.to_csv(f)
    return d


ALIAS = DATI / "chiuso_g1_alias"


def alias(nome_file: str, simbolo: str, adj: str = "AdjClose", inizio: str = "2007-06-01") -> None:
    """Scrive in dati/chiuso_g1_alias/<nome_file> lo storico Yahoo fino all'11/12/2026 con le stesse colonne del file della prova
    (adj = «Adj Close» o «AdjClose»): così il codice della prova gira senza modifiche puntando DATI alla cartella alias."""
    ALIAS.mkdir(exist_ok=True)
    d = yahoo(simbolo, inizio).rename(columns={"AdjClose": adj})
    d = d[[adj, "Close", "High", "Low", "Open", "Volume"]]
    d.index.name = "Date"
    d.to_csv(ALIAS / nome_file)


def universo_alias() -> None:
    """Prepara in dati/chiuso_g1_alias/ i file che dati_comuni.universo_mensile legge (titoli_alpaca.csv e mensili_tutti.csv.gz) con le barre mensili
    di Alpaca (le stesse di dati_comuni.mensili_tutti, stesso elenco di simboli) fino a novembre 2026, e punta dati_comuni.DATI alla cartella alias.
    Il file mensili_tutti.csv.gz dell'alias = quello della prova (2016-2024) + i mesi nuovi. Non tocca i file della prova."""
    import re
    import shutil
    from stock.ricerca import dati_comuni as dc
    ALIAS.mkdir(exist_ok=True)
    f = ALIAS / "mensili_tutti.csv.gz"
    if not f.exists():
        shutil.copy(DATI / "titoli_alpaca.csv", ALIAS / "titoli_alpaca.csv")
        vecchio = pd.read_csv(DATI / "mensili_tutti.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
        simboli = [s for s in dc.elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]
        righe = []
        for i in range(0, len(simboli), 100):
            righe += dc._barre_molti(simboli[i:i + 100], "1Month", "2025-01-01", "2026-12-11")
        n = pd.DataFrame(righe)
        n["ora"] = pd.to_datetime(n["ora"], utc=True).dt.tz_localize(None)
        n = n[(n["ora"] <= FIN)]
        pd.concat([vecchio, n], ignore_index=True).to_csv(f, index=False)
    dc.DATI = ALIAS
    if not (ALIAS / "titoli_alpaca.csv").exists():
        shutil.copy(DATI / "titoli_alpaca.csv", ALIAS / "titoli_alpaca.csv")


def giorni_top(n_top: int = 100) -> list:
    """Come prova_037.scarica.insiemi() (stessa logica) ma con la fine dei dati all'11/12/2026 e solo i giorni del periodo chiuso:
    per ogni giorno di borsa del 2025-2026 (calendario = giorni dello SPY) i n_top titoli piu' scambiati in dollari del mese prima. Richiede universo_alias()."""
    from stock.ricerca import dati_comuni as dc
    u = dc.universo_mensile(500)
    top = {m: list(x["simbolo"].iloc[:n_top]) for m, x in u.groupby("mese")}
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2026-12-11")
    cal = vault.taglia(spy).index.tz_localize(None).normalize()
    return [(d, top.get(d.to_period("M").to_timestamp(), [])) for d in cal if INI <= d <= FIN]


def scrivi_md(riga: dict, cartella, come: str) -> None:
    pc = lambda v: "n/d" if v != v else f"{v * 100:+.1f}%"
    t = (f"# Prova {riga['prova']}: periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026)\n\n"
         f"Versione fissata in `ricerca/CHIUSO_TUTTE.md`: **{riga['versione']}**. Tipo di serie: {riga['tipo']} "
         f"({'già oltre i contanti: conto = serie + contanti' if riga['tipo'] == 'E' else 'sul conto: oltre i contanti = serie - contanti'}).\n"
         f"Periodo: {riga['inizio']} - {riga['fine']}, {riga['giorni']} giorni di borsa. Nessun ritocco ai parametri.\n\n"
         "| | Prova | SPY tenuto |\n|---|---|---|\n"
         f"| Sharpe oltre i contanti | {riga['sharpe_oltre_contanti']:.2f} | {riga['spy_sharpe_oltre_contanti']:.2f} |\n"
         f"| Annuo sul conto | {pc(riga['annuo_conto'])} | |\n| Discesa massima | {pc(riga['discesa_max'])} | |\n"
         f"| Giorni in guadagno (con posizione, oltre i contanti) | {riga['giorni_in_guadagno'] * 100:.1f}% | |\n"
         f"| 2025 | {pc(riga['anno_2025'])} | {pc(riga['spy_anno_2025'])} |\n| 2026 (fino all'11 dicembre) | {pc(riga['anno_2026'])} | {pc(riga['spy_anno_2026'])} |\n\n"
         f"## Come\n{come}\n\nNota: {riga['nota']}\n\nSerie giornaliera: `risultati/chiuso_2025_2026_giornaliero.csv`; riga: `risultati/chiuso_2025_2026.csv`. "
         "Contanti: DTB3 (FRED) con la formula di `contanti.py` (tasso del giorno prima / 100 / 252). SPY: Adj Close Yahoo, stessi giorni.\n")
    (cartella / "CHIUSO_2025_2026.md").write_text(t, encoding="utf-8")


def spy_rend() -> pd.Series:
    d = pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)
    return d["AdjClose"].astype(float).pct_change()


def _m(x: pd.Series, c: pd.Series, tipo: str) -> dict:
    """tipo E: la serie e' gia' oltre i contanti (conto = serie + contanti); tipo C0/C1: la serie e' sul conto (oltre i contanti = serie - contanti).
    Stesse convenzioni di prova_076/INVENTARIO.md e di ELENCO_PROVE.md."""
    x = x.dropna()
    cc = c.reindex(x.index).fillna(0.0)
    pos = x != 0                      # giorni con una posizione (rendimento della prova diverso da zero)
    if tipo == "E":
        e, x = x, x + cc
    else:
        e = x - cc
    sd = e.std(ddof=1)
    eq = (1 + x).cumprod()
    nz = e[pos]
    return {
        "giorni": int(len(x)),
        "sharpe_oltre_contanti": float(e.mean() / sd * math.sqrt(GIORNI)) if sd > 0 else float("nan"),
        "annuo_conto": float(eq.iloc[-1] ** (GIORNI / len(x)) - 1),
        "discesa_max": float((eq / eq.cummax() - 1).min()),
        "giorni_in_guadagno": float((nz > 0).mean()) if len(nz) else float("nan"),
        "anno_2025": float((1 + x[x.index.year == 2025]).prod() - 1) if (x.index.year == 2025).any() else float("nan"),
        "anno_2026": float((1 + x[x.index.year == 2026]).prod() - 1) if (x.index.year == 2026).any() else float("nan"),
    }


def misura(x: pd.Series, prova, versione: str, cartella, tipo: str, spy: pd.Series | None = None, nota: str = "") -> dict:
    """Misura la serie netta (già sul conto, senza interessi dentro) sul 2025-2026 e scrive risultati/chiuso_2025_2026.csv."""
    x = pd.Series(x).copy()
    x.index = pd.DatetimeIndex(x.index).tz_localize(None) if pd.DatetimeIndex(x.index).tz is not None else pd.DatetimeIndex(x.index)
    x = x[(x.index >= INI) & (x.index <= FIN)].dropna()
    sp = spy_rend() if spy is None else spy
    sp = sp.reindex(x.index)
    c = contanti(x.index.union(sp.dropna().index))
    m = _m(x, c, tipo)
    ms = _m(sp.dropna(), c, "C0")
    riga = {"prova": prova, "versione": versione, "tipo": tipo, **m, "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
            "spy_sharpe_oltre_contanti": ms["sharpe_oltre_contanti"], "spy_anno_2025": ms["anno_2025"], "spy_anno_2026": ms["anno_2026"],
            "spy_giorni": ms["giorni"], "nota": nota}
    r = cartella / "risultati"
    r.mkdir(exist_ok=True)
    pd.DataFrame([riga]).to_csv(r / "chiuso_2025_2026.csv", index=False)
    x.rename("netto").to_csv(r / "chiuso_2025_2026_giornaliero.csv")
    return riga

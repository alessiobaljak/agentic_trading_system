"""Strumenti comuni per aprire il periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026), gruppo delle prove
16, 17, 18, 19, 20, 21, 22, 23, 26, 27, 28, 29. Non modifica nessun codice di prova: sposta solo la fine dei dati (vault.FINE_SVILUPPO)
all'11 dicembre 2026 e misura la serie scelta in ricerca/CHIUSO_TUTTE.md.

Convenzione (la stessa di ELENCO_PROVE.md e di prova_076/universo.csv, riga per riga): tipo E = la serie è già oltre i contanti (lunghi e corti in pari,
coperta con lo SPY, o aperta e chiusa nello stesso giorno): conto = serie + contanti. Tipo C0 = serie sul conto con fuori = 0 (nessun interesse dentro):
oltre i contanti = serie − contanti, conto = serie. Contanti = DTB3, tasso del giorno di borsa prima / 100 / 252. Lo SPY tenuto: SPY − contanti.
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import contanti as _c
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

INIZIO = pd.Timestamp("2025-01-02")
FINE = pd.Timestamp("2026-12-11")
MOTIVO = "decisione del proprietario del 17 dicembre 2026; versione fissata in ricerca/CHIUSO_TUTTE.md"
FILE_DTB3 = DATI / "chiuso_fred_DTB3.csv"
FILE_SPY = DATI / "p40c_yahoo_SPY.csv"   # Yahoo SPY (Mozilla/5.0), fino all'11 dicembre 2026, scaricato per la prova 40
GIORNI = 252


def apri(prova: int) -> None:
    """1) segna l'apertura (una volta sola, PRIMA di leggere dati dal 2025); 2) sposta la fine dei dati all'11 dicembre 2026."""
    for _ in range(5):
        if not vault.aperta(prova):
            vault.segna_apertura(prova, MOTIVO)
        time.sleep(0.2)
        if vault.aperta(prova):   # più sessioni scrivono lo stesso file: si ricontrolla che la riga ci sia
            break
    assert vault.aperta(prova), "apertura non registrata"
    vault.FINE_SVILUPPO = FINE


def contanti(indice) -> pd.Series:
    """Come contanti.contanti_giornalieri, con i tassi DTB3 fino all'11 dicembre 2026 (senza toccare contanti.py)."""
    vecchio = _c._leggi()
    n = pd.read_csv(FILE_DTB3)
    n.columns = ["data", "tasso"]
    nuovo = pd.to_numeric(n["tasso"], errors="coerce")
    nuovo.index = pd.to_datetime(n["data"])
    nuovo = nuovo.dropna()
    s = pd.concat([vecchio, nuovo[nuovo.index > "2024-12-31"]])
    s = s[~s.index.duplicated()].sort_index()
    indice = pd.DatetimeIndex(indice)
    tasso = s.reindex(s.index.union(indice)).ffill().shift(1)
    return (tasso.reindex(indice) / 100.0 / GIORNI).fillna(0.0)


def spy_tenuto() -> pd.Series:
    d = pd.read_csv(FILE_SPY, index_col=0, parse_dates=True)
    return d["AdjClose"].astype(float).pct_change()


def sharpe(x) -> float:
    x = pd.Series(x).dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(GIORNI)) if len(x) > 2 and sd > 0 else float("nan")


def _anno(x: pd.Series, a: int) -> float:
    y = x[x.index.year == a]
    return float((1 + y).prod() - 1) if len(y) else float("nan")


def misura(serie: pd.Series, spy: pd.Series, prova: int, versione: str, tipo: str = "E", alt: bool = False) -> dict:
    """alt=True: aggiunge le stesse misure con l'altra lettura del tipo (colonne *_lettura_alt), per le serie dove il tipo di universo.csv e' dubbio."""
    serie = serie.dropna()
    serie = serie[(serie.index >= INIZIO) & (serie.index <= FINE)]
    c = contanti(serie.index)
    ecc, conto = (serie, serie + c) if tipo == "E" else (serie - c, serie)
    sp = spy.reindex(serie.index)
    sp_ecc = sp - c
    eq = (1 + conto).cumprod()
    diverso = ecc[ecc != 0]
    out = {
        "prova": prova, "versione": versione,
        "sharpe_oltre_contanti": sharpe(ecc),
        "annuo_conto": float(eq.iloc[-1] ** (GIORNI / len(serie)) - 1) if eq.iloc[-1] > 0 else float("nan"),
        "discesa_max": float((eq / eq.cummax() - 1).min()),
        "giorni_in_guadagno": float((diverso > 0).mean()) if len(diverso) else float("nan"),
        "anno_2025": _anno(conto, 2025), "anno_2026": _anno(conto, 2026), "tipo": tipo,
        "spy_sharpe_oltre_contanti": sharpe(sp_ecc), "spy_anno_2025": _anno(sp, 2025), "spy_anno_2026": _anno(sp, 2026),
        "giorni": int(len(serie)), "giorni_con_rendimento_diverso_da_zero": int(len(diverso)),
        "inizio": str(serie.index[0].date()), "fine": str(serie.index[-1].date()),
    }
    if alt:
        a = misura(serie, spy, prova, versione, "C0" if tipo == "E" else "E", alt=False)
        out["tipo_lettura_alt"] = a["tipo"]
        for k in ("sharpe_oltre_contanti", "annuo_conto", "discesa_max", "anno_2025", "anno_2026"):
            out[k + "_lettura_alt"] = a[k]
    return out


def salva(m: dict, cartella: Path) -> None:
    ris = cartella / "risultati"
    ris.mkdir(exist_ok=True)
    pd.DataFrame([m]).to_csv(ris / "chiuso_2025_2026.csv", index=False)
    print(f"prova {m['prova']} {m['versione']} | Sharpe oltre contanti {m['sharpe_oltre_contanti']:.3f} | 2025 {m['anno_2025']*100:.1f}% 2026 {m['anno_2026']*100:.1f}% | "
          f"SPY 2025 {m['spy_anno_2025']*100:.1f}% 2026 {m['spy_anno_2026']*100:.1f}% (Sharpe {m['spy_sharpe_oltre_contanti']:.3f}) | discesa {m['discesa_max']*100:.1f}% | giorni {m['giorni']}")


def scrivi_md(m: dict, cartella: Path, come: str) -> None:
    ALT = ("" if "tipo_lettura_alt" not in m else
           f"Lettura alternativa del tipo ({m['tipo_lettura_alt']}), per la sola ragione che il tipo di `universo.csv` e' dubbio per questa serie: Sharpe oltre i contanti {m['sharpe_oltre_contanti_lettura_alt']:.3f}, "
           f"annuo sul conto {m['annuo_conto_lettura_alt']*100:.1f}%, discesa {m['discesa_max_lettura_alt']*100:.1f}%, 2025 {m['anno_2025_lettura_alt']*100:.1f}%, 2026 {m['anno_2026_lettura_alt']*100:.1f}%. "
           f"I numeri principali restano quelli del tipo della tabella (come in ELENCO_PROVE.md).\n")
    t = f"""# Prova {m['prova']}: periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026)

Versione fissata prima (`ricerca/CHIUSO_TUTTE.md`): **{m['versione']}**. Un solo calcolo, nessun ritocco ai parametri. Periodo {m['inizio']} – {m['fine']} ({m['giorni']} giorni di borsa).
Apertura registrata con `vault.segna_apertura` prima di leggere dati del 2025. Codice: `chiuso_2025_2026.py` (usa `ricerca/chiuso_misure_a.py`).

| | prova | SPY tenuto |
|---|---|---|
| Sharpe oltre i contanti | {m['sharpe_oltre_contanti']:.3f} | {m['spy_sharpe_oltre_contanti']:.3f} |
| rendimento annuo sul conto | {m['annuo_conto']*100:.1f}% | |
| discesa più grande | {m['discesa_max']*100:.1f}% | |
| giorni in guadagno (fra quelli con rendimento oltre i contanti diverso da zero: {m['giorni_con_rendimento_diverso_da_zero']}) | {m['giorni_in_guadagno']*100:.1f}% | |
| 2025 (composto sul conto) | {m['anno_2025']*100:.1f}% | {m['spy_anno_2025']*100:.1f}% |
| 2026 fino all'11 dicembre (composto sul conto) | {m['anno_2026']*100:.1f}% | {m['spy_anno_2026']*100:.1f}% |

## Come è stato ottenuto
{come}

Contanti: DTB3 (FRED, scaricato con curl in `dati/chiuso_fred_DTB3.csv`), tasso del giorno di borsa prima / 100 / 252, come `contanti.py` (non modificato).
Tipo della serie: {'E (già oltre i contanti: conto = serie + contanti; Sharpe sulla serie)' if m['tipo'] == 'E' else 'C0 (sul conto con fuori = 0: oltre i contanti = serie − contanti; conto = serie)'} (come in `prova_076/universo.csv`).
Annuo sul conto, discesa e anni sono sul conto (interessi compresi, come in ELENCO_PROVE.md). SPY tenuto = Yahoo, chiusura aggiustata (`dati/p40c_yahoo_SPY.csv`), sugli stessi giorni, stessi contanti tolti.
{ALT}Dati del 2025-2026: stessa fonte della prova. Questo rapporto non dà un verdetto: la credibilità la valuta il revisore.
"""
    (cartella / "CHIUSO_2025_2026.md").write_text(t, encoding="utf-8")

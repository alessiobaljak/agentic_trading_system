"""Misure comuni per le prove 62-75 sul periodo chiuso (17 dicembre 2026). Riusa chiuso_misure_a (non modificato); aggiunge la maschera dei
giorni con una posizione aperta. tipo "E" = gia' oltre i contanti (conto = serie + contanti); tipo "C" = interessi dentro o fuori a zero:
oltre i contanti = serie - contanti (tolti una volta al giorno), conto = serie."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from stock.ricerca import chiuso_misure_a as A

GIORNI = 252


def misura(serie: pd.Series, spy: pd.Series, prova: int, versione: str, tipo: str, posizione: pd.Series | None = None,
           inizio=A.INIZIO, fine=A.FINE) -> dict:
    serie = serie.dropna()
    serie = serie[(serie.index >= inizio) & (serie.index <= fine)]
    c = A.contanti(serie.index)
    ecc, conto = (serie, serie + c) if tipo == "E" else (serie - c, serie)
    sp = spy.reindex(serie.index)
    eq = (1 + conto).cumprod()
    if posizione is None:
        pos = (ecc != 0) & (serie != 0)
    else:
        pos = posizione.reindex(serie.index).fillna(False).astype(bool)
    return {
        "prova": prova, "versione": versione, "tipo": tipo,
        "sharpe_oltre_contanti": A.sharpe(ecc),
        "annuo_conto": float(eq.iloc[-1] ** (GIORNI / len(serie)) - 1) if eq.iloc[-1] > 0 else float("nan"),
        "discesa_max": float((eq / eq.cummax() - 1).min()),
        "giorni_in_guadagno": float((ecc[pos] > 0).mean()) if pos.sum() else float("nan"),
        "giorni_con_posizione": int(pos.sum()),
        "anno_2025": A._anno(conto, 2025), "anno_2026": A._anno(conto, 2026),
        "spy_sharpe_oltre_contanti": A.sharpe(sp - c), "spy_anno_2025": A._anno(sp, 2025), "spy_anno_2026": A._anno(sp, 2026),
        "giorni": int(len(serie)), "inizio": str(serie.index[0].date()), "fine": str(serie.index[-1].date()),
    }


def controllo_sviluppo(serie, spy, tipo, posizione=None) -> dict:
    """Stessa misura sul 2016-2024 (serie salvata), da confrontare con la riga di ELENCO_PROVE.md: conferma la lettura del tipo."""
    s = serie.dropna()
    return misura(s, spy, 0, "sviluppo", tipo, posizione, inizio=s.index[0], fine=pd.Timestamp("2024-12-31"))


def salva(m: dict, cartella, come: str, extra: str = "") -> None:
    cartella = Path(cartella)
    ris = cartella / "risultati"; ris.mkdir(exist_ok=True)
    pd.DataFrame([m]).to_csv(ris / "chiuso_2025_2026.csv", index=False)
    lettura = ("E (gia' oltre i contanti: conto = serie + contanti)" if m["tipo"] == "E" else
               "interessi dentro o fuori a zero: oltre i contanti = serie - contanti (DTB3 del giorno prima / 252); conto = serie")
    t = f"""# Prova {m['prova']}: periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026)

Versione fissata (`ricerca/CHIUSO_TUTTE.md` e note di `ELENCO_PROVE.md`): **{m['versione']}**. Un solo calcolo, nessun ritocco ai parametri.
Periodo {m['inizio']} - {m['fine']} ({m['giorni']} giorni di borsa). Apertura registrata con `vault.segna_apertura` prima di leggere dati del 2025.
Codice: `chiuso_2025_2026.py` (riusa il codice della prova senza modificarlo; sposta solo la fine dei dati all'11 dicembre 2026).

| | prova | SPY tenuto |
|---|---|---|
| Sharpe oltre i contanti | {m['sharpe_oltre_contanti']:.3f} | {m['spy_sharpe_oltre_contanti']:.3f} |
| annuo sul conto | {m['annuo_conto']*100:.1f}% | |
| discesa piu' grande | {m['discesa_max']*100:.1f}% | |
| giorni in guadagno (fra {m['giorni_con_posizione']} giorni con una posizione aperta) | {m['giorni_in_guadagno']*100:.1f}% | |
| 2025 sul conto | {m['anno_2025']*100:.1f}% | {m['spy_anno_2025']*100:.1f}% |
| 2026 fino all'11 dicembre sul conto | {m['anno_2026']*100:.1f}% | {m['spy_anno_2026']*100:.1f}% |

Lettura del tipo usata: {lettura}.
{come}
{extra}
Contanti: DTB3 (FRED) come `contanti.py`. SPY tenuto = Yahoo, chiusura aggiustata, stessi giorni, stessi contanti tolti. Nessun verdetto: la credibilita' la valuta il revisore.
"""
    (cartella / "CHIUSO_2025_2026.md").write_text(t, encoding="utf-8")
    print(f"prova {m['prova']} {m['versione']} | Sharpe {m['sharpe_oltre_contanti']:.2f} | 2025 {m['anno_2025']*100:.1f}% 2026 {m['anno_2026']*100:.1f}% | "
          f"SPY 2025 {m['spy_anno_2025']*100:.1f}% 2026 {m['spy_anno_2026']*100:.1f}% | dd {m['discesa_max']*100:.1f}% | gg+ {m['giorni_in_guadagno']*100:.1f}% su {m['giorni_con_posizione']}")

"""Il file storico di un fondo di ProShares (schede I106 e I107 del banco di prova): per ogni giorno il valore netto, le quote in
circolazione e il patrimonio. Lo stesso file di `proshares.py` (scheda I105), gratuito e senza chiave:

    https://accounts.profunds.com/etfdata/ByFund/SSO-historical_nav.csv

**Il formato** (controllato l'8 dicembre 2026 sui file dei 46 fondi delle due schede, con una richiesta leggera tenuta fuori dal repository
e le righe dal 2025 tolte appena lette): Date (mese/giorno/anno), ProShares Name, Ticker, NAV, Prior NAV, NAV Change (%), NAV Change ($),
Shares Outstanding (000), Assets Under Management. Tutti i 46 file ci sono e arrivano al 31 dicembre 2024; il più giovane comincia il 19
gennaio 2010 (UBT).

**I frazionamenti sono già nel file.** Il valore netto e le quote sono rettificati all'indietro per i frazionamenti e i raggruppamenti
(per esempio QID nel luglio 2006 vale 448.000 dollari a quota con 0,02 migliaia di quote): in tutti i 46 file il patrimonio è il valore
netto per le quote ogni giorno (entro l'arrotondamento), il valore netto non ha mai il salto di un frazionamento e nessun giorno ha la
firma di un frazionamento non rettificato (le quote moltiplicate per 2, 3, 4, 5, 10, 20 o 25, o divise, entro il 2%, con il patrimonio
fermo entro il 15%). Le schede vogliono le quote «corrette per i frazionamenti»: lo sono già, e correggerle ancora con le azioni
societarie di Alpaca le sbaglierebbe. Se un giorno ha quella firma (`frazionamenti_non_rettificati`), la lettura si ferma: il file non è
più quello controllato e la regola va riscritta prima del calcolo.

**Le quote** si leggono come patrimonio / valore netto / 1000 (in migliaia): sono le quote del file senza il suo arrotondamento a due
decimali di migliaia, che dopo i raggruppamenti all'indietro diventa grande nei primi anni (QID il 13 luglio 2006: 0,02 nel file, 0,0234
dal patrimonio). In ogni riga dei 46 file la differenza dalla colonna delle quote è sotto 0,0051 migliaia (l'arrotondamento); una riga
con una differenza più grande, o senza il patrimonio o il valore netto, prende la colonna delle quote (contata in `incoerenti`). Una quota
zero (il primo giorno di alcuni fondi) resta zero: chi la usa non la divide.

Tutto quello che viene dal 1° gennaio 2025 si toglie appena letto, prima della cache; la cache sta fuori dal repository
(`archivio.cartella_dati`, cartella `proshares_storico`).
"""
from __future__ import annotations

import io
from datetime import date

import numpy as np
import pandas as pd

from stock.dati import archivio, proshares

FINO = date(2024, 12, 31)
COLONNE = ("Date", "NAV", "Shares Outstanding (000)", "Assets Under Management")
RAPPORTI = (2.0, 3.0, 4.0, 5.0, 10.0, 20.0, 25.0)
ARROTONDAMENTO = 0.0051                  # metà dell'ultima cifra (0,01 migliaia) delle quote del file, più un poco


def _numeri(x: pd.Series) -> np.ndarray:
    return pd.to_numeric(x.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce").to_numpy(float)


def frazionamenti_non_rettificati(nav: np.ndarray, quote: np.ndarray) -> list[int]:
    """Le posizioni dei giorni con la firma di un frazionamento non rettificato: le quote del giorno sono quelle del giorno prima per uno
    dei rapporti soliti (o divise), entro il 2%, e il patrimonio (valore netto × quote) è fermo entro il 15%."""
    out = []
    for i in range(1, len(nav)):
        a, b, n0, n1 = quote[i - 1], quote[i], nav[i - 1], nav[i]
        if not (a > 0 and b > 0 and n0 > 0 and n1 > 0):
            continue
        r = b / a
        if any(abs(r / x - 1) < 0.02 or abs(r * x - 1) < 0.02 for x in RAPPORTI) and abs((n1 * b) / (n0 * a) - 1) < 0.15:
            out.append(i)
    return out


def leggi(testo: str, simbolo: str) -> tuple[pd.DataFrame, int]:
    """La tabella del fondo per giorno (colonne `quote`, in migliaia, `quote_file`, `nav`, `patrimonio`), **solo fino al 31 dicembre
    2024** (le righe dopo si tolgono appena lette), e il numero delle righe in cui le quote vengono dalla colonna del file. Un'intestazione
    diversa, una data illeggibile o doppia, o un frazionamento non rettificato fermano la lettura."""
    d = pd.read_csv(io.StringIO(testo), dtype=str)
    d.columns = [str(c).strip() for c in d.columns]
    if any(c not in d.columns for c in COLONNE):
        raise ValueError(f"ProShares {simbolo}: intestazione inattesa {list(d.columns)}")
    giorni = pd.to_datetime(d["Date"].astype(str).str.strip(), format="%m/%d/%Y", errors="coerce")
    if giorni.isna().any():
        raise ValueError(f"ProShares {simbolo}: {int(giorni.isna().sum())} date illeggibili (atteso mese/giorno/anno)")
    tieni = (giorni <= pd.Timestamp(FINO)).to_numpy()
    d, giorni = d[tieni], giorni[tieni]                     # il periodo chiuso si toglie appena letto
    ordine = np.argsort(giorni.to_numpy(), kind="stable")
    d, giorni = d.iloc[ordine], giorni.iloc[ordine]
    nav, q_file, patr = _numeri(d["NAV"]), _numeri(d["Shares Outstanding (000)"]), _numeri(d["Assets Under Management"])
    with np.errstate(divide="ignore", invalid="ignore"):
        q_patr = patr / nav / 1000.0
    buone = np.isfinite(q_patr) & (nav > 0) & np.isfinite(q_file) & (np.abs(q_patr - q_file) <= ARROTONDAMENTO)
    quote = np.where(buone, q_patr, q_file)
    incoerenti = int((~buone & np.isfinite(q_file)).sum())
    indice = pd.Index(giorni.dt.date, dtype=object)
    if indice.duplicated().any():
        raise ValueError(f"ProShares {simbolo}: date doppie nel file")
    salti = frazionamenti_non_rettificati(nav, quote)
    if salti:
        raise SystemExit(f"ProShares {simbolo}: {len(salti)} giorni con la firma di un frazionamento non rettificato (il primo "
                         f"{indice[salti[0]]}): il file non è quello controllato l'8 dicembre 2026, la regola va riscritta prima del calcolo")
    out = pd.DataFrame({"quote": quote, "quote_file": q_file, "nav": nav, "patrimonio": patr}, index=indice)
    out = out[np.isfinite(out["quote"].to_numpy(float))]
    if len(out) and max(out.index) > FINO:
        raise SystemExit(f"ProShares {simbolo}: restano date del periodo chiuso")
    return out, incoerenti


def incoerenti_di(tab: pd.DataFrame) -> int:
    """Le righe della tabella in cui le quote vengono dalla colonna del file (senza il patrimonio o il valore netto, o con la differenza
    oltre l'arrotondamento)."""
    nav, patr, q_file = (tab[c].to_numpy(float) for c in ("nav", "patrimonio", "quote_file"))
    with np.errstate(divide="ignore", invalid="ignore"):
        q_patr = patr / nav / 1000.0
    buone = np.isfinite(q_patr) & (nav > 0) & np.isfinite(q_file) & (np.abs(q_patr - q_file) <= ARROTONDAMENTO)
    return int((~buone & np.isfinite(q_file)).sum())


def storico(simbolo: str, cartella=None) -> tuple[pd.DataFrame, int]:
    """La tabella di un fondo fino al 31 dicembre 2024 (`leggi`), dalla cache fuori dal repository o da ProShares (`proshares.scarica`);
    nella cache entra solo il file letto senza errori, già senza il periodo chiuso."""
    f = archivio.cartella_dati(cartella) / "proshares_storico" / f"{simbolo}.csv.gz"
    if f.exists():
        try:
            c = pd.read_csv(f, index_col=0)
            c.index = pd.Index(pd.to_datetime(c.index).date, dtype=object)
            c = c[[g <= FINO for g in c.index]][["quote", "quote_file", "nav", "patrimonio"]].astype(float)
            return c, incoerenti_di(c)
        except Exception:                                   # noqa: BLE001 — una cache che non si legge si richiede
            f.unlink(missing_ok=True)
    tab, incoerenti = leggi(proshares.scarica(simbolo), simbolo)
    f.parent.mkdir(parents=True, exist_ok=True)
    parziale = f.with_name(f.name + ".parziale")
    tab.rename_axis("giorno").to_csv(parziale, compression="gzip")
    parziale.replace(f)
    return tab, incoerenti

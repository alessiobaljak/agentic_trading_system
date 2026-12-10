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

**Il lato del fondo** (revisione del lotto 5b, 8 dicembre 2026): chi legge il file dice se il fondo è quello al rialzo o quello al
ribasso della coppia (`lato`), e il nome nella colonna «ProShares Name» deve cominciare con «ProShares Ultra » (al rialzo) o con
«ProShares UltraShort » (al ribasso) in ogni riga fino al 2024 che ha il nome; se no il programma si ferma (una coppia invertita
cambierebbe il segno del segnale senza che niente lo dica). I 18 fondi aggiunti l'8 dicembre 2026 alla scheda I107 (le nove coppie della
sua precisazione) non sono stati letti interi: della loro prima riga (dal 2007 al 2011) e del nome si sa dalle righe più vecchie; il
controllo dei frazionamenti e del nome lo fa questo caricatore al calcolo.

Tutto quello che viene dal 1° gennaio 2025 si toglie appena letto, prima della cache; la cache sta fuori dal repository
(`archivio.cartella_dati`, cartella `proshares_storico`), con il nome del fondo di ogni riga (una cache senza la colonna del nome si
richiede).
"""
from __future__ import annotations

import io
from collections.abc import Iterable
from datetime import date

import numpy as np
import pandas as pd

from stock.dati import archivio, proshares

FINO = date(2024, 12, 31)
COLONNE = ("Date", "NAV", "Shares Outstanding (000)", "Assets Under Management")
RAPPORTI = (2.0, 3.0, 4.0, 5.0, 10.0, 20.0, 25.0)
ARROTONDAMENTO = 0.0051                  # metà dell'ultima cifra (0,01 migliaia) delle quote del file, più un poco
NOME = "ProShares Name"
RIALZO, RIBASSO = "rialzo", "ribasso"
PREFISSI = {RIALZO: "ProShares Ultra ", RIBASSO: "ProShares UltraShort "}   # come comincia il nome del fondo di ogni lato (a 2 volte)


def controlla_nomi(nomi: Iterable, simbolo: str, lato: str | None) -> None:
    """Il nome del fondo nel file (colonna «ProShares Name», spazi in più tolti) deve cominciare con «ProShares Ultra » per il fondo al
    rialzo e con «ProShares UltraShort » per quello al ribasso, in ogni riga che ha il nome; senza nessun nome, o con un nome diverso, il
    programma si ferma. Con `lato` None niente controllo."""
    if lato is None:
        return
    if lato not in PREFISSI:
        raise ValueError(f"ProShares {simbolo}: lato {lato!r} sconosciuto ({RIALZO} o {RIBASSO})")
    letti = {" ".join(str(x).split()) for x in nomi if isinstance(x, str) and x.strip()}
    prefisso = PREFISSI[lato]
    sbagliati = sorted(n for n in letti if not n.startswith(prefisso))
    if not letti or sbagliati:
        trovato = f"«{sbagliati[0]}»" if sbagliati else "nessun nome"
        raise SystemExit(f"ProShares {simbolo}: il fondo al {lato} deve chiamarsi «{prefisso}…», nel file c'è {trovato}: l'elenco delle "
                         "coppie (o il file) va ricontrollato prima del calcolo")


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


def leggi(testo: str, simbolo: str, lato: str | None = None) -> tuple[pd.DataFrame, int]:
    """La tabella del fondo per giorno (colonne `quote`, in migliaia, `quote_file`, `nav`, `patrimonio`, `nome`), **solo fino al 31
    dicembre 2024** (le righe dopo si tolgono appena lette), e il numero delle righe in cui le quote vengono dalla colonna del file.
    Un'intestazione diversa, una data illeggibile o doppia, o un frazionamento non rettificato fermano la lettura; con `lato` («rialzo» o
    «ribasso») anche un nome del fondo che non è quello del lato (`controlla_nomi`)."""
    d = pd.read_csv(io.StringIO(testo), dtype=str)
    d.columns = [str(c).strip() for c in d.columns]
    if any(c not in d.columns for c in COLONNE) or (lato is not None and NOME not in d.columns):
        raise ValueError(f"ProShares {simbolo}: intestazione inattesa {list(d.columns)}")
    giorni = pd.to_datetime(d["Date"].astype(str).str.strip(), format="%m/%d/%Y", errors="coerce")
    if giorni.isna().any():
        raise ValueError(f"ProShares {simbolo}: {int(giorni.isna().sum())} date illeggibili (atteso mese/giorno/anno)")
    tieni = (giorni <= pd.Timestamp(FINO)).to_numpy()
    d, giorni = d[tieni], giorni[tieni]                     # il periodo chiuso si toglie appena letto
    ordine = np.argsort(giorni.to_numpy(), kind="stable")
    d, giorni = d.iloc[ordine], giorni.iloc[ordine]
    nomi = d[NOME].to_numpy(object) if NOME in d.columns else np.full(len(d), "", dtype=object)
    controlla_nomi(nomi, simbolo, lato)                     # solo le righe fino al 2024, quelle che si usano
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
    out = pd.DataFrame({"quote": quote, "quote_file": q_file, "nav": nav, "patrimonio": patr, "nome": nomi}, index=indice)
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


def storico(simbolo: str, cartella=None, lato: str | None = None) -> tuple[pd.DataFrame, int]:
    """La tabella di un fondo fino al 31 dicembre 2024 (`leggi`), dalla cache fuori dal repository o da ProShares (`proshares.scarica`);
    nella cache entra solo il file letto senza errori, già senza il periodo chiuso. Con `lato` il nome del fondo si controlla anche sulla
    cache (`controlla_nomi`); una cache senza la colonna del nome (di prima dell'8 dicembre 2026) si richiede."""
    f = archivio.cartella_dati(cartella) / "proshares_storico" / f"{simbolo}.csv.gz"
    if f.exists():
        try:
            c = pd.read_csv(f, index_col=0, dtype={"nome": object})
            c.index = pd.Index(pd.to_datetime(c.index).date, dtype=object)
            c = c[[g <= FINO for g in c.index]]
            c = c[["quote", "quote_file", "nav", "patrimonio"]].astype(float).assign(nome=c["nome"].to_numpy(object))
        except Exception:                                   # noqa: BLE001 — una cache che non si legge si richiede
            f.unlink(missing_ok=True)
        else:
            controlla_nomi(c["nome"], simbolo, lato)
            return c, incoerenti_di(c)
    tab, incoerenti = leggi(proshares.scarica(simbolo), simbolo, lato)
    f.parent.mkdir(parents=True, exist_ok=True)
    parziale = f.with_name(f.name + ".parziale")
    tab.rename_axis("giorno").to_csv(parziale, compression="gzip")
    parziale.replace(f)
    return tab, incoerenti

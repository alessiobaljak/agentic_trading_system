"""Il banco di prova, lotto 4: i segnali delle idee della forma B con gli allargamenti di `BANCO.md` (un fondo diverso dallo SPY, la quota
che cambia con il segnale, il passo «notte»), con le schede `banco/SCHEDA_Ixxx.md` committate prima di qualsiasi calcolo. Importato, il
file registra le idee in `banco.SEGNALI`; `python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I104 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I104            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I104)

Registrate: I9 (lo SPY solo di notte, con gli ordini d'asta), I119 (vendere la paura con SVXY e la taglia legata al VIX), I105 (il
sentimento di chi compra i fondi a leva, contro corrente su IWM), I48 (SHY dopo ogni asta dei titoli a due anni), I104 (lo SPY il giorno
dopo un salto del VIX). Nessuna usa la SEC.

I dati in più, con la data in cui sono pubblici nell'indice e **senza niente dopo il 31 dicembre 2024** (tolto appena letto, poi di nuovo
dal banco): il VIX e il VIX a tre mesi della CBOE (`p059.indice_cboe`), l'apertura e la chiusura ufficiali dello SPY di Yahoo
(`stock/dati/yahoo.py`, tenute fuori dal repository), le quote in circolazione dei fondi di ProShares (`stock/dati/proshares.py`) e le
aste del Tesoro (`stock/dati/aste_tesoro.py`), caricatori nuovi con la cache fuori dal repository. Con `--finta` tutto è finto e non
chiede niente alla rete. I punti che le schede lasciano aperti, chiusi con la lettura più prudente prima di qualsiasi calcolo:
`AMBIGUITA`; quello che il calcolo conta per sapere quanto pesano (`CONTATI`) si scrive nei risultati, accanto alle ambiguità.
"""
from __future__ import annotations

import bisect
import math
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from typing import Any

import numpy as np
import pandas as pd

from stock.dati import archivio, aste_tesoro, proshares, yahoo
from stock.prove import banco
from stock.prove.banco import SPY, Quota, Vista, registra
from stock.prove.p035 import sr, tot

NON_REGISTRATE: dict[str, str] = {}

FINO = banco.FINO
LEVA_DIMEZZATA_DAL = date(2018, 2, 28)       # I119: SVXY a −0,5 dal 28 febbraio 2018 (dimezzata alla chiusura del 27)
AL_RIALZO, AL_RIBASSO = ("QLD", "SSO", "DDM"), ("QID", "SDS", "DXD")    # I105: i sei fondi di ProShares dello studio
ORA_DELL_ASTA = time(13, 0)                  # I48: il risultato dell'asta esce verso le 13 di New York (la data era pubblica prima)
DIVIDENDI_MINIMI = 30                        # I9: i dividendi dello SPY di Yahoo nel 2016-2024 (sono circa 36, uno ogni tre mesi)

# Quello che il calcolo conta (idea → chiave → l'insieme dei casi, così rifare il conto non li conta due volte): va nei risultati con le
# ambiguità (`ambiguita_di`).
CONTATI: dict[str, dict[str, set]] = {}
NOMI_CONTATI = {
    "senza_vix": "giorni senza la chiusura del VIX (o del VIX a tre mesi) con la data del giorno: senza il segnale, fuori",
    "senza_chiusure": "giorni senza le 11 chiusure dello SPY degli ultimi 11 giorni di borsa: senza il segnale, fuori",
    "quota_oltre": "giorni con la quota di SVXY voluta oltre il 98% (ridotta al 98% dal banco)",
    "senza_ssi": "mesi senza SSI (un fondo senza la riga dell'ultimo giorno del mese, o del mese prima) fra quelli guardati",
    "pochi_mesi": "decisioni con meno di 12 mesi di SSI nei 60 prima: senza il segnale, fuori",
    "a_tasso_variabile": "aste a tasso variabile tolte (floating_rate «Yes»)",
    "indicizzate": "aste indicizzate all'inflazione tolte",
    "doppie": "aste con la stessa data tenute una volta",
    "riaperture": "riaperture tenute (sono aste di titoli a 2 anni)",
    "asta_non_di_borsa": "aste in un giorno senza borsa (g0: il primo giorno di borsa dopo)",
}


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def righe_contati(codice: str) -> list[str]:
    """La riga dei conteggi di un'idea (vuota se il calcolo non ne ha fatti)."""
    c = CONTATI.get(codice)
    if not c:
        return []
    return ["* **Contati nel calcolo** (quanto pesano le regole scritte prima): "
            + "; ".join(f"{nome}: {len(c[k])}" for k, nome in NOMI_CONTATI.items() if k in c) + "."]


# (le idee a cui vale, il testo); «tutte»: le idee di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("tutte", "* **Le date.** Le decisioni cominciano dove le schede le fanno cominciare: le giornaliere dal 4 gennaio 2016 (il primo giorno "
     "di borsa del 2016), la I105 da fine gennaio 2016; le storie che servono ai segnali (il VIX dal 1990, le quote di ProShares dal 2006, "
     "le aste dal 2015, le chiusure dello SPY dal 2 novembre 2015) si leggono prima. Tutti i dati in più si tagliano al 31 dicembre 2024 "
     "appena letti (le aste si chiedono solo fino a lì) e il banco li taglia e li controlla di nuovo."),
    ("I9", "* **I prezzi** (I9): apertura e chiusura dello SPY di Yahoo (`yahoo.prezzi`, il grafico giornaliero: prezzi non rettificati per "
     "i dividendi, lo SPY non ha frazionamenti), chiesti dal 2 novembre 2015 al 31 dicembre 2024 e tenuti fuori dal repository; il "
     "dividendo di Yahoo nel giorno dello stacco. Solo i giorni del calendario del banco (Alpaca): un giorno che Yahoo non ha è una notte "
     "senza la chiusura (non comprata) o una vendita rimandata, e si conta nella riga delle notti."),
    ("I9", "* **I costi** (I9; precisazione dell'8 dicembre 2026, prima del calcolo, in `BANCO.md` e nella scheda): **vince la regola "
     "comune**. L'esito si decide con i costi di due ordini a mercato del banco per lo SPY (`p011.costi_per`: a **ognuno dei due ordini** "
     "di una notte 5 punti base di metà scarto più 2 di slittamento sul valore, più la commissione di Interactive Brokers «fisso», come la "
     "prova 73 all'asta di chiusura); con i costi doppi tutto doppio. I costi d'asta della scheda (come la prova 69: 2 punti base di "
     "slittamento, niente scarto; il parametro `costi`; doppi 4 punti base) si leggono accanto, con i due esami rifatti con quei costi, "
     "senza cambiare l'esito: **se la I9 passasse solo con i costi della scheda, è una domanda aperta per il revisore e per il "
     "proprietario**, scritta accanto all'esito."),
    ("I9", "* **Il segnale** (I9) è sempre acceso: ogni giorno di borsa dal 4 gennaio 2016 al 30 dicembre 2024 si compra all'asta di "
     "chiusura e si vende all'asta di apertura dopo (la notte dal venerdì al lunedì e quelle sopra le feste sono una notte); il 31 dicembre "
     "2024 si vende e basta. **Gli ordini d'asta non eseguiti** (visti sul demo il 12 novembre 2026) nella prova non ci sono: è un limite, "
     "scritto qui e nella riga delle notti. Il secondo campione (1994-2015) non è in questo programma: si fa solo se l'idea passa."),
    ("I119", "* **eRV** (I119): le chiusure rettificate dello SPY di Alpaca degli ultimi 11 giorni di borsa del calendario che finiscono a D, "
     "tutte (una che manca: senza il segnale, fuori); i 10 rendimenti da una chiusura alla dopo; deviazione standard campionaria (divisa "
     "per n − 1) × √252 × 100."),
    ("I119", "* **Il VIX e il VIX a tre mesi** (I119): le chiusure dei file della CBOE (`p059.indice_cboe`) con **la data di D**; senza una "
     "delle due per D: senza il segnale, fuori (la regola della forma B), e si conta. «Curva normale»: VIX(D) < VIX3M(D), stretto (uguali: "
     "non normale, E = 0); eVRP = 0 va con «≤ 0» (la scheda)."),
    ("I119", "* **La leva L** (I119) è quella del giorno della decisione D, come scritto nella scheda: 1 fino al 27 febbraio 2018 compreso, "
     "0,5 dal 28 febbraio 2018. Quindi la decisione del 27 febbraio 2018 usa ancora 1, e la seduta del 28 febbraio si tiene con metà "
     "dell'esposizione voluta finché la decisione del 28 (ordine all'apertura del 1° marzo) non raddoppia la quota: un giorno solo, "
     "scritto per essere letto. **La quota di SVXY** = E / L, al massimo il 98% del conto (oltre, ridotta e contata). **La soglia** dei 2 "
     "punti è sull'esposizione: nella quota di SVXY vale 0,02 / L (2 punti con L = 1, 4 punti con L = 0,5), «differisce di più» "
     "strettamente; l'esposizione in mano è la quota di SVXY alla chiusura di D (azioni per la chiusura, diviso il valore del conto) × L. "
     "E = 0 con SVXY in mano: si vende tutto. Il raggruppamento delle azioni di SVXY del 2018 è nelle barre di Alpaca (il simulatore lo "
     "applica)."),
    ("I105", "* **Le quote di fine mese** (I105): SO(i, M) è il valore della riga con **l'ultima data del mese M fra quelle dei sei file** "
     "di ProShares (il loro ultimo giorno di borsa del mese; per il mese della decisione, l'ultima che si vede alla decisione); ognuno dei "
     "sei fondi deve avere la riga di quella data, altrimenti SSI(M) non c'è (e nemmeno SSI(M + 1), che vuole M come mese prima): si conta. "
     "M − 1 è il mese di calendario prima; una quota zero nel mese prima: SSI non c'è. Le quote di un giorno portano la data del giorno "
     "(la scheda: ProShares le pubblica la sera, prima dell'apertura dopo)."),
    ("I105", "* **La mediana** (I105): di SSI dei 60 mesi di calendario da M − 60 a M − 1, quelli che ce l'hanno (senza andare più indietro "
     "per i mesi che mancano); almeno 12, altrimenti senza il segnale, fuori; dentro con SSI(M) ≤ la mediana (l'uguale dentro). **Il file** "
     "di ProShares: la colonna «Shares Outstanding (000)», le date mese/giorno/anno (controllato il 7 dicembre sull'intestazione e sul "
     "formato del file di SSO, con le righe dal 2025 tolte appena lette), tutto il resto non si usa; caricatore `stock/dati/proshares.py`."),
    ("I48", "* **Le aste** (I48): nella banca dati del Tesoro i titoli a tasso variabile **non** hanno «FRN» nel tipo: hanno anch'essi "
     "«security_type» «Note» e «security_term» «2-Year», con «floating_rate» «Yes» (controllato il 7 dicembre sulle aste del gennaio 2015 "
     "e sul 2015-2024: 160 righe, 40 a tasso variabile). La regola della scheda («fuori i titoli a tasso variabile») si applica con "
     "«floating_rate» «Yes»; fuori anche gli indicizzati all'inflazione, se ce ne sono; **le riaperture** (9 nel 2015-2024) restano: sono "
     "aste di titoli a 2 anni; due righe con la stessa data contano una volta. Caricatore `stock/dati/aste_tesoro.py`, le aste dal 1° "
     "gennaio 2015 al 31 dicembre 2024, chieste solo fino a lì."),
    ("I48", "* **I giorni** (I48): g0 è il giorno dell'asta se è un giorno di borsa del calendario, altrimenti il primo giorno di borsa dopo "
     "(contato); acceso alle chiusure da g0 a g9 (le 10 sedute dentro sono g1-g10: si compra all'apertura di g1 e si vende all'apertura di "
     "g11); l'ultima asta con la data non dopo D decide (un'asta nuova fa ripartire il conto). Nella vista un'asta entra con la sua data "
     "alle 13 di New York (il risultato; la data era pubblica prima): alla chiusura di g0 si vede."),
    ("I104", "* **La media μ** (I104): μ(t − 1) = 0,7 × Σ 0,3^k × VIX(t − 1 − k) sulle chiusure del file della CBOE prima di t (i giorni del "
     "file, non il calendario del banco), troncata al 2 gennaio 1990 come scrive la scheda; VIX(t) deve avere la data di t (altrimenti "
     "senza il segnale, fuori, e si conta); acceso con VIX(t) − μ(t − 1) ≥ 3,0 (l'uguale acceso). Dentro e fuori con le regole della "
     "forma B: due salti di fila, si resta dentro."),
]

REGISTRATE = ("I9", "I119", "I105", "I48", "I104")


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea di questo lotto; dopo un calcolo, anche i suoi conteggi (`CONTATI`)."""
    return [t for idee, t in AMBIGUITA if (idee == "tutte" and codice in REGISTRATE) or codice in idee.split()] + righe_contati(codice)


def righe_esito(codice: str, c: dict, e: dict) -> list[str]:
    """Accanto all'esito, da leggere e senza cambiarlo (revisione separata dei lotti 3-5, 8 dicembre 2026). I48: i costi del banco per
    SHY non sono misurati (la lettura più cara di `p011.costi_per`, la regola di `BANCO.md`) e la riga «senza costi» in evidenza, perché
    un no con i costi non si legga come un no al segnale."""
    if codice != "I48" or c.get("g") is None:
        return []
    fondo = c.get("fondo", "SHY")
    k = c["base"][fondo]
    misurato = fondo in banco.scarti_misurati(banco.ESITO_SCARTI)
    gc = c["g"]["costi"]
    ordini = len(c["out"]["costi"].esecuzioni)
    anni = max((gc.index.max() - gc.index.min()).days / 365.25, 1 / 365.25)
    costi = (f"**i costi del banco per {fondo} non sono misurati**: {fondo} non ha lo scarto in `dati/ESITO_CONTROLLI_UNIVERSO.md`, "
             f"quindi prende la lettura più cara, {k.mezzo_scarto * 1e4:.0f} punti base di metà scarto più {k.slittamento * 1e4:.0f} di "
             "slittamento per ordine (`p011.costi_per`, la regola di `BANCO.md`), molto più dello scarto vero di un fondo dei titoli del "
             "Tesoro a breve" if not misurato else
             f"i costi del banco per {fondo}: {k.mezzo_scarto * 1e4:.1f} + {k.slittamento * 1e4:.1f} punti base per ordine")
    return [(f"* **Accanto all'esito** ({codice}, da leggere, non lo cambia): {costi}; {ordini} ordini, circa {ordini / anni:.0f} "
             f"l'anno. Un no con i costi può venire dai costi e non dal segnale: **senza costi, Sharpe oltre i contanti "
             f"{sr(e['go']['senza costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY sugli stessi giorni, guadagno totale "
             f"{tot(c['g']['senza costi']):+.1%}** (con i costi {sr(e['go']['costi']):.2f} e {tot(gc):+.1%}).")]


# --- attrezzi -------------------------------------------------------------------------------------------------------------------------
def fino_al_2024(x: pd.Series | pd.DataFrame) -> pd.Series | pd.DataFrame:
    """Le righe con la data (o il giorno di New York) fino al 31 dicembre 2024: il periodo chiuso si toglie appena letto."""
    if isinstance(x.index, pd.DatetimeIndex):
        giorni = x.index.tz_convert(banco.NY).date if x.index.tz is not None else x.index.date
    else:
        giorni = [g.date() if isinstance(g, datetime) else g for g in x.index]
    return x[np.array([g <= FINO for g in giorni], dtype=bool)]


def mese_prima(m: tuple[int, int], n: int = 1) -> tuple[int, int]:
    k = m[0] * 12 + (m[1] - 1) - n
    return k // 12, k % 12 + 1


# --- I9: lo SPY solo di notte (forma B, passo «notte») --------------------------------------------------------------------------------
def sempre_acceso(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool:
    """Scheda I9: il segnale è sempre acceso. Non c'è una variabile, c'è solo l'orario: il passo «notte» del banco compra all'asta di
    chiusura e vende all'asta di apertura dopo."""
    return True


def problemi_ufficiali(y: pd.DataFrame, dividendi_minimi: int = DIVIDENDI_MINIMI) -> list[str]:
    """Quello che non va nei prezzi ufficiali di Yahoo (revisione dell'8 dicembre 2026): devono coprire dal 2 novembre 2015 al 31
    dicembre 2024, con l'apertura e la chiusura, e avere almeno `dividendi_minimi` dividendi fra il 2016 e il 2024 (senza, la notte
    perderebbe circa l'1,5% l'anno senza che niente lo dica). Vuota se va tutto bene."""
    if y.empty:
        return ["nessuna riga"]
    out = [f"manca la colonna «{x}»" for x in ("open", "close") if x not in y]
    pr = banco.prezzi_per_giorno(y)
    giorni = list(pr.index)
    if min(giorni) > banco.CALENDARIO_DAL:
        out.append(f"comincia il {min(giorni)}, non il {banco.CALENDARIO_DAL}")
    if max(giorni) < FINO:
        out.append(f"finisce il {max(giorni)}, non il {FINO}")
    n = int(sum(1 for g, d in zip(giorni, pr["dividendo"].to_numpy(float)) if date(2016, 1, 1) <= g <= FINO and d > 0))
    if n < dividendi_minimi:
        out.append(f"{n} dividendi fra il 2016 e il 2024, meno di {dividendi_minimi}")
    return out


def _ufficiali_veri(simbolo: str) -> pd.DataFrame:
    """Apertura e chiusura ufficiali di Yahoo dal 2 novembre 2015 al 31 dicembre 2024 (chieste solo fino a lì), dalla cache fuori dal
    repository o da Yahoo. Nella cache entra solo una risposta che copre tutto il periodo con i dividendi (`problemi_ufficiali`); una
    cache che non li passa (o che non si legge) si cancella e si richiede a Yahoo."""
    f = archivio.cartella_dati() / "yahoo" / "banco" / f"{simbolo}.csv.gz"
    if f.exists():
        try:
            y = pd.read_csv(f, index_col=0)
            y.index = pd.to_datetime(y.index, utc=True).tz_convert(banco.NY)
            y = fino_al_2024(y)
            if not problemi_ufficiali(y):
                return y
        except Exception:                               # noqa: BLE001 — una cache che non si legge si richiede
            pass
        f.unlink()
    try:
        y = fino_al_2024(yahoo.prezzi(simbolo, banco.CALENDARIO_DAL.isoformat(), FINO.isoformat()))
    except Exception as e:                              # noqa: BLE001 — senza i prezzi ufficiali la prova non si fa
        raise SystemExit(f"banco fermato: i prezzi di {simbolo} di Yahoo non sono disponibili ({type(e).__name__}: {str(e)[:150]}). "
                         "Rilanciare il lavoro quando Yahoo risponde.") from e
    p = problemi_ufficiali(y)
    if p:
        raise SystemExit(f"banco fermato: i prezzi di {simbolo} di Yahoo non bastano ({'; '.join(p)}): nella cache non si salva niente. "
                         "Rilanciare il lavoro quando Yahoo risponde per intero.")
    f.parent.mkdir(parents=True, exist_ok=True)
    y.to_csv(f)
    return y


def _ufficiali_finti(seme: int = 9) -> pd.DataFrame:
    """Lo SPY finto con apertura, chiusura e dividendi ogni tre mesi, sui giorni del calendario finto del banco (con i mesi del 2025,
    che si devono togliere), con l'indice di Yahoo (la mezzanotte di New York)."""
    cal = banco.calendario_finto()
    rng = np.random.default_rng(seme)
    notte, seduta = rng.normal(0.0004, 0.004, len(cal)), rng.normal(0.0, 0.007, len(cal))
    close = 200 * np.exp(np.cumsum(notte + seduta))
    apertura = np.concatenate([[200.0], close[:-1]]) * np.exp(notte)
    div = [round(float(c) * 0.004, 4) if (d.month % 3 == 0 and 15 <= d.day <= 21 and d.weekday() == 4) else 0.0 for d, c in zip(cal, close)]
    t = pd.DatetimeIndex([pd.Timestamp(d) for d in cal]).tz_localize(banco.NY)
    return pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close), "low": np.minimum(apertura, close), "close": close,
                         "dividendo": div, "frazionamento": 1.0}, index=t)


def carica_ufficiali(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I9: l'apertura e la chiusura ufficiali dello SPY (`ufficiali_SPY`, il parametro `prezzi` del passo «notte»)."""
    return {"ufficiali_SPY": fino_al_2024(_ufficiali_finti()) if finta else _ufficiali_veri(SPY)}


# --- il VIX della CBOE (I119, I104) ----------------------------------------------------------------------------------------------------
def _indice_vero(simbolo: str) -> pd.Series:
    from stock.prove.p059 import indice_cboe
    try:
        x = fino_al_2024(indice_cboe(simbolo))          # il periodo chiuso si toglie appena letto
        if x.empty or x.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il file non arriva alla fine del 2024 ({x.index.max() if len(x) else '—'})")
    except Exception as e:                              # noqa: BLE001
        raise SystemExit(f"banco fermato: il file {simbolo} della CBOE non è disponibile ({type(e).__name__}: {str(e)[:150]}). "
                         "Rilanciare il lavoro quando la CBOE risponde.") from e
    return x


def _vix_finti(seme: int = 104) -> tuple[pd.Series, pd.Series]:
    """Un VIX finto dal 1990 al marzo 2025 (giorni feriali), con salti ogni tanto, e un VIX a tre mesi di solito sopra."""
    giorni = [d.date() for d in pd.bdate_range("1990-01-02", "2025-03-31")]
    rng = np.random.default_rng(seme)
    rumore, salto, quanto = rng.normal(0, 0.8, len(giorni)), rng.random(len(giorni)) < 0.03, rng.uniform(3, 9, len(giorni))
    x = np.empty(len(giorni))
    x[0] = 18.0
    for i in range(1, len(giorni)):
        x[i] = max(9.0, x[i - 1] + 0.06 * (17.0 - x[i - 1]) + rumore[i] + salto[i] * quanto[i])
    x = np.round(x, 2)
    tre = np.round(x + 1.2 + rng.normal(0, 1.0, len(giorni)), 2)
    idx = pd.Index(giorni, dtype=object)
    return pd.Series(x, index=idx, name="VIX"), pd.Series(tre, index=idx, name="VIX3M")


def carica_vix(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I104: il VIX della CBOE (la data del giorno nell'indice: chiude alle 16:15, prima dell'apertura dopo)."""
    return {"vix": fino_al_2024(_vix_finti()[0]) if finta else _indice_vero("VIX")}


def carica_vix_e_vix3m(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I119: il VIX e il VIX a tre mesi della CBOE (la data del giorno nell'indice)."""
    if finta:
        v, t = _vix_finti()
        return {"vix": fino_al_2024(v), "vix3m": fino_al_2024(t)}
    return {"vix": _indice_vero("VIX"), "vix3m": _indice_vero("VIX3M")}


# --- I119: vendere la paura con SVXY e la taglia legata al VIX (forma B, quota variabile) -------------------------------------------
def leva_svxy(giorno: date) -> float:
    """La leva di SVXY (verso l'indice inverso dei future sul VIX) nel giorno: 1 fino al 27 febbraio 2018 compreso, 0,5 dopo."""
    return 1.0 if giorno < LEVA_DIMEZZATA_DAL else 0.5


def volatilita_attesa(vista: Vista, giorno: date, n: int = 10) -> float | None:
    """eRV: la deviazione standard campionaria degli ultimi `n` rendimenti dello SPY (chiusure rettificate) che finiscono a `giorno`,
    × √252 × 100; servono le chiusure degli ultimi n + 1 giorni di borsa del calendario, tutte."""
    giorni = vista.giorni[-(n + 1):]
    if len(giorni) < n + 1 or giorni[-1] != giorno:
        return None
    ch = vista.chiusura(SPY).reindex(pd.Index(giorni, dtype=object)).to_numpy(float)
    if not (np.isfinite(ch).all() and (ch > 0).all()):
        return None
    r = ch[1:] / ch[:-1] - 1
    return float(np.std(r, ddof=1) * math.sqrt(252) * 100)


def esposizione_voluta(vix: float, vix3m: float, erv: float) -> float:
    """E della scheda I119 (strategia 4 dello studio senza il lato lungo della volatilità): curva normale (VIX < VIX3M) ed eVRP > 0, il
    VIX in per cento; curva normale ed eVRP ≤ 0, metà; altrimenti zero."""
    if not vix < vix3m:
        return 0.0
    return vix / 100 if vix - erv > 0 else 0.5 * vix / 100


def vendere_la_paura(vista: Vista, giorno: date, p: Mapping[str, Any]) -> Quota | None:
    """Scheda I119: la quota di SVXY = E / L, con la soglia di 2 punti di esposizione (0,02 / L nella quota); None senza il VIX o il
    VIX a tre mesi del giorno, o senza le chiusure dello SPY."""
    vix, tre = vista.extra("vix"), vista.extra("vix3m")
    if giorno not in vix.index or giorno not in tre.index:
        _segna("I119", "senza_vix", {giorno})
        return None
    erv = volatilita_attesa(vista, giorno, p["giorni_rv"])
    if erv is None:
        _segna("I119", "senza_chiusure", {giorno})
        return None
    e = esposizione_voluta(float(vix[giorno]), float(tre[giorno]), erv)
    leva = leva_svxy(giorno)
    if e / leva > banco.QUOTA_INVESTITA:
        _segna("I119", "quota_oltre", {giorno})
    return Quota(e / leva, p["soglia_esposizione"] / leva)


# --- I105: il sentimento della speculazione, contro corrente su IWM (forma B, mese) --------------------------------------------------
def ssi_dei_mesi(tab: pd.DataFrame, rialzo: Sequence[str], ribasso: Sequence[str]) -> tuple[dict[tuple[int, int], float], set]:
    """SSI di ogni mese della tabella delle quote (giorni × fondi): le quote all'ultima data del mese fra quelle della tabella, la
    variazione dal mese di calendario prima, i tre al rialzo meno i tre al ribasso; e i mesi della tabella senza SSI."""
    if tab.empty:
        return {}, set()
    fondi = [*rialzo, *ribasso]
    fine: dict[tuple[int, int], date] = {}
    for g in sorted(tab.index):
        fine[(g.year, g.month)] = g
    so = {m: tab.loc[g, fondi].to_numpy(float) for m, g in fine.items()}
    out, senza = {}, set()
    k = len(rialzo)
    for m in sorted(fine):
        a, b = so.get(mese_prima(m)), so[m]
        if a is None or not (np.isfinite(a).all() and np.isfinite(b).all() and (a > 0).all()):
            senza.add(m)
            continue
        d = b / a - 1
        out[m] = float(d[:k].sum() - d[k:].sum())
    return out, senza


def sentimento_della_speculazione(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I105: dentro (IWM) con SSI(M) ≤ la mediana di SSI dei 60 mesi prima (almeno 12); None senza SSI(M) o con meno di 12."""
    ssi, senza = ssi_dei_mesi(vista.extra("quote_proshares"), p["al_rialzo"], p["al_ribasso"])
    m = (giorno.year, giorno.month)
    finestra = [mese_prima(m, k) for k in range(1, p["mesi"] + 1)]
    _segna("I105", "senza_ssi", {x for x in [m, *finestra] if x in senza})
    if m not in ssi:
        return None
    storia = [ssi[x] for x in finestra if x in ssi]
    if len(storia) < p["mesi_minimi"]:
        _segna("I105", "pochi_mesi", {giorno})
        return None
    return bool(ssi[m] <= float(np.median(storia)))


def _quote_vere(fondi: Sequence[str]) -> pd.DataFrame:
    out = {}
    for s in fondi:
        try:
            out[s] = proshares.quote_in_circolazione(s)
        except Exception as e:                          # noqa: BLE001
            raise SystemExit(f"banco fermato: il file di ProShares di {s} non è disponibile ({type(e).__name__}: {str(e)[:150]}). "
                             "Rilanciare il lavoro quando ProShares risponde.") from e
    return pd.DataFrame(out)


def _quote_finte(fondi: Sequence[str], seme: int = 105) -> pd.DataFrame:
    """Quote finte dei sei fondi dal giugno 2006 al marzo 2025 (giorni feriali); a QID manca la riga del 30 aprile 2014 (un fine mese)."""
    giorni = [d.date() for d in pd.bdate_range("2006-06-19", "2025-03-31")]
    rng = np.random.default_rng(seme)
    tab = pd.DataFrame({s: 1000 * np.exp(np.cumsum(rng.normal(0, 0.01, len(giorni)))) for s in fondi},
                       index=pd.Index(giorni, dtype=object))
    if "QID" in tab:
        tab.loc[date(2014, 4, 30), "QID"] = np.nan
    return tab


def carica_proshares(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I105: le quote in circolazione (in migliaia) dei sei fondi di ProShares per giorno (giorni × fondi; vuoto dove un fondo non ha la
    riga), con la data del giorno."""
    fondi = (*AL_RIALZO, *AL_RIBASSO)
    tab = _quote_finte(fondi) if finta else _quote_vere(fondi)
    tab.index = pd.Index(list(tab.index), dtype=object)
    return {"quote_proshares": fino_al_2024(tab.sort_index())}


# --- I48: SHY dopo ogni asta dei titoli a due anni (forma B, giorno) --------------------------------------------------------------------
def aste_della_scheda(d: pd.DataFrame) -> pd.DataFrame:
    """Le aste della scheda I48 dalla tabella della banca dati: fuori quelle a tasso variabile e quelle indicizzate (contate), una per
    data; nell'indice la data dell'asta alle 13 di New York (quando esce il risultato), nella colonna «asta» la data."""
    d = d[[g <= FINO for g in d["auction_date"]]]
    variabile = d["floating_rate"].astype(str).str.strip().str.lower() == "yes"
    indicizzata = d["inflation_index_security"].astype(str).str.strip().str.lower() == "yes"
    _segna("I48", "a_tasso_variabile", set(zip(d.loc[variabile, "auction_date"], d.loc[variabile, "cusip"])))
    _segna("I48", "indicizzate", set(zip(d.loc[indicizzata, "auction_date"], d.loc[indicizzata, "cusip"])))
    tenute = d[~variabile & ~indicizzata]
    riaperture = tenute["reopening"].astype(str).str.strip().str.lower() == "yes"
    _segna("I48", "riaperture", set(zip(tenute.loc[riaperture, "auction_date"], tenute.loc[riaperture, "cusip"])))
    date_ = sorted(tenute["auction_date"])
    _segna("I48", "doppie", {g for g in date_ if date_.count(g) > 1})
    uniche = sorted(set(date_))
    return pd.DataFrame({"asta": uniche}, index=pd.DatetimeIndex([datetime.combine(g, ORA_DELL_ASTA) for g in uniche]))


def _aste_finte() -> pd.DataFrame:
    """Aste finte: un titolo a 2 anni il quart'ultimo giorno feriale di ogni mese dal 2015 al marzo 2025, uno a tasso variabile due giorni
    dopo ogni tre mesi, una riga doppia e una riapertura."""
    righe = []
    for inizio in pd.date_range("2015-01-01", "2025-03-01", freq="MS"):
        feriali = pd.bdate_range(inizio, inizio + pd.offsets.MonthEnd(0))
        g = feriali[-4].date()
        righe.append({"auction_date": g, "floating_rate": "No", "inflation_index_security": "No",
                      "reopening": "Yes" if g.year == 2020 and g.month == 6 else "No", "cusip": f"N{g:%Y%m}"})
        if inizio.month % 3 == 1:
            righe.append({"auction_date": feriali[-2].date(), "floating_rate": "Yes", "inflation_index_security": "No", "reopening": "No",
                          "cusip": f"F{g:%Y%m}"})
    righe.append({**righe[30], "cusip": "DOPPIA"})
    return pd.DataFrame(righe)


def carica_aste(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I48: le aste dei titoli del Tesoro a 2 anni della scheda, con l'ora del risultato nell'indice."""
    if finta:
        return {"aste": aste_della_scheda(_aste_finte())}
    try:
        d = aste_tesoro.aste("Note", "2-Year", date(2015, 1, 1), FINO)
    except Exception as e:                              # noqa: BLE001
        raise SystemExit(f"banco fermato: le aste del Tesoro (Fiscal Data) non sono disponibili ({type(e).__name__}: {str(e)[:150]}). "
                         "Rilanciare il lavoro quando la banca dati risponde.") from e
    if d.empty:
        raise SystemExit("banco fermato: nessuna asta dei titoli a 2 anni dal Tesoro")
    return {"aste": aste_della_scheda(d)}


def dopo_l_asta(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool:
    """Scheda I48: acceso alle chiusure da g0 (il giorno dell'asta, o il primo giorno di borsa dopo) a g9; l'ultima asta che si vede
    decide (una nuova fa ripartire il conto)."""
    aste = vista.extra("aste")
    if len(aste) == 0:
        return False
    data = aste["asta"].iloc[-1]
    giorni = vista.giorni
    i0 = bisect.bisect_left(giorni, data)
    if i0 >= len(giorni):
        return False
    if giorni[i0] != data:
        _segna("I48", "asta_non_di_borsa", {data})
    return len(giorni) - 1 - i0 < p["sedute"]


# --- I104: lo SPY il giorno dopo un salto del VIX (forma B, giorno) ---------------------------------------------------------------------
def media_della_paura(passati: np.ndarray, fattore: float = 0.3) -> float:
    """μ(t − 1) = (1 − fattore) × Σ fattore^k × VIX(t − 1 − k), con `passati` le chiusure prima di t in ordine di data."""
    x = np.asarray(passati, dtype=float)[::-1]
    pesi = (1 - fattore) * fattore ** np.arange(len(x), dtype=float)
    return float(pesi @ x)


def salto_della_paura(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I104: acceso se VIX(t) − μ(t − 1) ≥ 3; None senza il VIX del giorno (o senza un VIX prima)."""
    vix = vista.extra("vix")
    if len(vix) < 2 or vix.index[-1] != giorno:
        _segna("I104", "senza_vix", {giorno})
        return None
    v = vix.to_numpy(float)
    return bool(v[-1] - media_della_paura(v[:-1], p["fattore"]) >= p["soglia_vix"])


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I9", "B", sempre_acceso, {"passo": banco.NOTTE, "costi": {"mezzo_scarto": 0.0, "slittamento": 2e-4}, "prezzi": "ufficiali_SPY",
                                    "famiglia": "la notte", "scheda": _scheda("I9")}, carica=carica_ufficiali)
registra("I119", "B", vendere_la_paura, {"passo": "giorno", "fondo": "SVXY", "quota": banco.VARIABILE, "giorni_rv": 10,
                                         "soglia_esposizione": 0.02, "famiglia": "volatilità", "scheda": _scheda("I119")},
         carica=carica_vix_e_vix3m)
registra("I105", "B", sentimento_della_speculazione, {"passo": "mese", "fondo": "IWM", "al_rialzo": AL_RIALZO, "al_ribasso": AL_RIBASSO,
                                                      "mesi": 60, "mesi_minimi": 12, "famiglia": "SPY dentro o fuori",
                                                      "scheda": _scheda("I105")}, carica=carica_proshares)
registra("I48", "B", dopo_l_asta, {"passo": "giorno", "fondo": "SHY", "sedute": 10, "famiglia": "obbligazioni del Tesoro a fine mese",
                                   "scheda": _scheda("I48")}, carica=carica_aste)
registra("I104", "B", salto_della_paura, {"passo": "giorno", "fattore": 0.3, "soglia_vix": 3.0, "famiglia": "volatilità",
                                          "scheda": _scheda("I104")}, carica=carica_vix)

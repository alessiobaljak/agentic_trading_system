"""Il banco di prova, lotto 4b: i segnali delle idee della forma B sullo SPY (lo SPY al 98% del conto o i contanti) con la loro scheda
(`BANCO.md`, `banco/SCHEDA_Ixxx.md`, committate prima di qualsiasi calcolo). Importato, il file registra le idee in `banco.SEGNALI`;
`python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I123 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I123            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I123)

Registrate: I120 (i mesi «con notizie» e i mesi «ripetitivi»), I123 (fuori per 15 sedute dopo una sorpresa restrittiva della Fed), I152
(l'indagine della Fed sui prestiti alle imprese), I94 (il credito libero nei conti a margine), I95 (la correlazione attesa, COR3M), I99
(le obbligazioni e la borsa insieme), I109 (il premio per la paura diviso il rischio). Tutte con la forma B come è nel banco (lo SPY,
dentro o fuori), senza gli allargamenti. Nessuna usa la SEC.

Ogni segnale legge solo la `vista` del banco: le chiusure dello SPY di Alpaca e i dati in più con la data (o l'ora) in cui sono pubblici
nell'indice, fino alla chiusura del giorno della decisione. I dati in più vengono dai caricatori in `stock/dati/` (le sorprese della Fed
di USMPD in `sorprese_fed.py`, l'indagine sui prestiti e le sue date in `sloos.py`, i conti a margine di FINRA e il PIL della Fed di
Filadelfia in `margine.py`, il mercato di French in `french.py`, il DTB3 come la I118, COR3M e VIX della CBOE con `p059.indice_cboe`, SPY
e IEF di Yahoo con `yahoo.prezzi`), con i file fuori dal repository e tutto quello che viene dal 1° gennaio 2025 tolto appena letto; con
`--finta` sono finti e non chiedono niente alla rete. I punti che le schede lasciano aperti, chiusi con la lettura più prudente prima di
qualsiasi calcolo: `AMBIGUITA`; quello che i caricatori leggono e il calcolo conta (`INFO`, `CONTATI`) si scrive nei risultati, accanto.
"""
from __future__ import annotations

import bisect
import math
import zlib
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from typing import Any

import numpy as np
import pandas as pd

from stock.dati import fomc, french, margine, sloos, sorprese_fed
from stock.prove import banco
from stock.prove import banco_lotto1 as l1
from stock.prove.banco import SPY, Vista, registra
from stock.prove.p054 import contanti
from stock.prove.p069 import varianza_vera

NON_REGISTRATE: dict[str, str] = {}      # tutte e sette registrate

MESI_MEDIANA, MINIMO_MESI = 60, 12                 # I94, I95, I109: le ultime 60 fine mese prima con il valore, almeno 12 (la prova 69)
TRIMESTRI_MEDIANA, MINIMO_TRIMESTRI = 20, 4        # I152: gli ultimi 20 trimestri prima con il valore, almeno 4
SEDUTE_FUORI = 15                                  # I123: fuori alle chiusure g0 … g14 (le sedute g1 … g15)
VECCHIO_MAX = 5                                    # I95, I109: giorni di calendario al massimo fra D e l'ultima chiusura della CBOE
SEDUTE_VARIANZA = 21                               # I109: la varianza vera delle ultime 21 sedute (la prova 69)
FRENCH_DAL, FRENCH_AL = date(1926, 7, 1), date(2014, 12, 1)
FRENCH_MESI = 1062                                 # da luglio 1926 a dicembre 2014
FRENCH_PUBBLICO = datetime(2015, 12, 31)           # nella vista: i mesi fino a dicembre 2014 erano nei file pubblicati nel 2015
COMUNICATI_DAL = date(2015, 12, 1)                 # I123: dal comunicato del 16 dicembre 2015 (le sue 15 sedute arrivano al 2016)
FINESTRA_SORPRESA = timedelta(minutes=20)          # I123: la sorpresa è nota 20 minuti dopo il comunicato
GIORNO_MARGINE = 25                                # I94: C(m) entra nella vista il 25 del mese m + 1
YAHOO_DAL = "2009-01-01"                           # I99, I109: Yahoo dal 2009 (la mediana del 2016 chiede il 2011)
COR3M_DAL = date(2006, 1, 3)                       # il primo giorno del file della CBOE
COR3M_PUBBLICATO = date(2021, 7, 1)                # I95: la CBOE pubblica COR3M da qui; i valori prima sono ricostruiti dopo
CHIUSURA = time(16, 0)

INFO: dict[str, list[str]] = {}                    # le righe dei caricatori (idea → righe), scritte nei risultati
CONTATI: dict[str, dict[str, set]] = {}            # quello che il calcolo conta (idea → chiave → l'insieme dei giorni)
SALTI: dict[str, date] = {}                        # I94: il mese del salto più grande del credito di FINRA (dal caricatore, solo per contare)
NOMI_CONTATI = {
    "vecchio": "decisioni con la chiusura della CBOE di un giorno prima (al massimo 5 giorni)",
    "ricostruito": "decisioni prima del 1° luglio 2021, con COR3M ricostruito dopo dalla CBOE (la decisione resta sul periodo intero)",
    "mediana_ricostruita": "decisioni dal 1° luglio 2021 con nella mediana fine mese prima del luglio 2021 (valori ricostruiti)",
    "a_cavallo": ("decisioni con il credito dal mese del salto più grande di FINRA in poi e nella mediana mesi di prima (la serie com'è "
                  "pubblicata, senza correzioni)"),
}

# (le idee a cui vale, il testo); «tutte»: le idee di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("tutte", "* **I dati in più** (lotto 4b): scaricati gratis e senza chiave (`stock/dati/file_pubblici.py`, `sorprese_fed.py`, "
     "`sloos.py`, `margine.py`, `french.py`, `yahoo.py`, `p059.indice_cboe`, il DTB3 di FRED) e tenuti fuori dal repository; quello che "
     "viene dal 1° gennaio 2025 si toglie appena letto. Se un file non risponde, o non ha la forma attesa, il calcolo vero si ferma "
     "(nessun risultato con dati mancanti); con `--finta` i dati sono finti e la rete non si chiede. **I valori di allora**: i file sono "
     "quelli di oggi; dove la scheda non dà una serie per annate (tutte, tranne il PIL della I94), un valore ritoccato dopo dalla fonte "
     "entra com'è oggi: si scrive, non si corregge."),
    ("I120 I99", "* **I contanti dei rendimenti del segnale** (I120, I99): il DTB3 composto come il banco (`p054.contanti`: per ogni "
     "giorno il DTB3 dell'ultima osservazione prima del giorno, /360, per i giorni di calendario dalla chiusura prima). **Nella vista il "
     "DTB3 entra con la data della pubblicazione** (il giorno lavorativo dopo l'osservazione, alle 16:15 di New York, come la I118): alla "
     "chiusura della decisione il tasso del giorno prima non è ancora pubblico, e per l'ultimo giorno vale quello prima (la lettura "
     "prudente: un giorno di interessi)."),
    ("I120", "* **Il rendimento di un mese** (I120): R(m) con le chiusure rettificate dello SPY di Alpaca (la vista del banco) "
     "dell'ultimo giorno di borsa del mese m e del mese m − 1 nel calendario del banco, tutte e due (senza una delle due, niente segnale: "
     "fuori), meno i contanti degli stessi giorni composti giorno per giorno."),
    ("I120", "* **Il mese solito M** (I120): «Mkt-RF» di French (punti percentuali divisi per 100), media semplice dei 1.062 mesi da "
     "luglio 1926 a dicembre 2014, tutti (se ne manca uno, niente segnale); nella vista con la data del 31 dicembre 2015 (i mesi fino a "
     "dicembre 2014 erano nei file pubblicati nel 2015, prima della prima decisione). Il file di oggi è fatto con una base dati CRSP più "
     "nuova (la prima riga del file, scritta sotto): i mesi vecchi possono differire di poco da quelli pubblicati nel 2015."),
    ("I120", "* **I tre mesi del trimestre** (I120): il mese t è quello dopo la decisione. Gennaio, aprile, luglio e ottobre «con "
     "notizie»: si guarda il mese t − 2; febbraio, maggio, agosto e novembre «ripetitivi»: si guarda t − 1 (il mese della decisione, "
     "fino alla sua chiusura); marzo, giugno, settembre e dicembre: dentro senza guardare niente (anche senza dati). Alla pari (R "
     "uguale a M) dentro: z ≥ 0."),
    ("I123", "* **Gli eventi** (I123): i comunicati delle riunioni programmate di `stock/dati/fomc.py` dal 16 dicembre 2015: i 71 del "
     "2016-2024 della scheda e quello del 16 dicembre 2015, le cui 15 sedute arrivano ai primi giorni di gennaio 2016 (la regola vale per "
     "ogni comunicato pubblico alla decisione; quelli prima finiscono le loro 15 sedute nel 2015). Per ognuno la riga del foglio "
     "«Statements» di USMPD con lo stesso giorno: **restrittiva se MP1 > 0** (strettamente; MP1 zero o sotto zero, no). Senza la riga, "
     "con la riga segnata straordinaria («Unscheduled» diverso da 0) o con MP1 vuoto: non restrittiva (dentro), e si conta."),
    ("I123", "* **Quando è pubblica** (I123): nella vista la riga entra all'ora del comunicato scritta in USMPD (`date_time`, New York) "
     "più 20 minuti, la fine della finestra della sorpresa (le 14:20 per i comunicati delle 14), prima della chiusura del giorno; senza "
     "l'ora, alle 16 del giorno. Una riga che diventasse pubblica dopo le 16 conterebbe dal giorno di borsa dopo (la vista non la mostra "
     "prima)."),
    ("I123", "* **Le 15 sedute** (I123): contate sul calendario del banco, con g0 il primo giorno di borsa alla cui chiusura la riga è "
     "pubblica (l'ora «pubblica» dell'indice: il giorno del comunicato per una riga pubblica entro le 16 di un giorno di borsa; se il "
     "giorno non fosse di borsa, o la riga fosse pubblica dopo le 16, il primo giorno di borsa dopo; revisione dell'8 dicembre 2026). "
     "Alla chiusura di D il segnale è spento se dall'ultima sorpresa restrittiva pubblica a D ci "
     "sono da 0 a 14 sedute (D è g0, …, g14), acceso dalla quindicesima (g15: si ricompra all'apertura di g16). Una sorpresa restrittiva "
     "nuova fa ripartire il conto da lei."),
    ("I152", "* **Le righe di FRED e le indagini** (I152): la riga di DRTSCILM con la data AAAA-MM-01 (MM 1, 4, 7 o 10) è l'indagine di "
     "quel mese (gennaio, aprile, luglio, ottobre). **Il controllo della scheda, prima del calcolo** (`sloos.controlla`): le righe del 1° "
     "gennaio 2016, del 1° aprile 2020 e del 1° luglio 2024 contro la percentuale netta delle tabelle della Fed (tabella 1, domanda 1A, "
     "tutte le banche americane che rispondono, dal numero di banche: strette meno allargate sul totale, 6 su 73 = 8,22; 27 su 65 = "
     "41,54; 5 su 63 = 7,94), con 0,06 punti di tolleranza (FRED arrotonda a un decimale); se una non torna il programma si ferma. "
     "L'abbinamento letto si scrive sotto."),
    ("I152", "* **La data di pubblicazione** (I152): quella di `stock/dati/sloos.py` (la riga «Last update» della pagina dell'indagine "
     "nell'archivio della Fed, alle 14 di New York; per l'aprile 2018, la cui pagina è stata aggiornata nel giugno 2019, la data del PDF "
     "del rapporto completo, l'8 maggio 2018). Tutte cadono nel primo o nel secondo mese del trimestre: il segnale guarda solo in quale "
     "trimestre esce un'indagine, e qualche giorno di errore non lo cambia. Le righe di FRED prima del gennaio 2010 non servono (la "
     "mediana del 2016 chiede le indagini dall'ottobre 2010); quelle pubblicate dal 2025 si tolgono."),
    ("I152", "* **Il valore di un trimestre** (I152): x(q) = il valore dell'ultima indagine, per data di pubblicazione, pubblicata entro "
     "la chiusura dell'ultimo giorno di borsa del trimestre q − 1 (per i trimestri prima del calendario del banco, prima del novembre "
     "2015, l'ultimo giorno di calendario del trimestre: nessuna indagine esce negli ultimi 30 giorni di un trimestre, le due letture "
     "danno lo stesso valore). Alla decisione di fine mese, q è il trimestre del mese dopo: il segnale cambia solo alle decisioni di "
     "fine marzo, giugno, settembre e dicembre."),
    ("I152", "* **La mediana** (I152): degli x dei trimestri prima di q (q − 1, q − 2, …) con il valore, gli ultimi 20 (come la regola "
     "della prova 69: gli ultimi con il valore), almeno 4; dentro se x(q) ≤ la mediana (alla pari dentro); senza x(q), o con meno di 4, "
     "fuori."),
    ("I94", "* **Il credito C(m)** (I94): la colonna «Free Credit Balances in Customers' Securities Margin Accounts» del file di FINRA "
     "(milioni di dollari), senza la colonna dei conti in contanti. **La colonna è vuota fino al gennaio 2010** (il file ha le righe dal "
     "1997, i valori dal febbraio 2010; visto il 7 dicembre 2026): nel 2016-2024 la mediana ha sempre le sue 60 fine mese (dal marzo "
     "2010), ma **il secondo campione 2002-2015 della scheda (sezione 7) con questa colonna non si può fare**: se l'idea passa, va detto "
     "prima del revisore."),
    ("I94", "* **Quando è pubblico** (I94): FINRA non scrive il giorno («generally [...] on the third week of the month following»): "
     "nella vista C(m) entra il 25 del mese m + 1 (l'ultimo giorno di borsa di un mese non cade mai prima del 26) e il segnale di fine "
     "mese M chiede proprio C(M − 1), il ritardo della scheda: senza, niente segnale (fuori). Il cambio di FINRA del 13 aprile 2021: la "
     "serie com'è pubblicata, senza correzioni; come chiede la scheda (sezione 7), sotto si scrivono la variazione mese su mese più "
     "grande del credito letto (il mese e la percentuale: la revisione l'ha vista fra giugno e luglio 2021, −18,2%) e quante decisioni "
     "dal mese del salto in poi hanno nella mediana mesi di prima."),
    ("I94", "* **Il PIL** (I94): per una decisione nel trimestre Q (il trimestre del giorno della decisione) l'annata NOUTPUT del "
     "trimestre Q − 1 della Fed di Filadelfia e il suo ultimo valore (miliardi di dollari all'anno: l'unità non cambia il confronto con la "
     "mediana); nella vista l'annata entra il primo giorno del trimestre dopo il suo. Senza quell'annata (non una più vecchia), niente "
     "segnale."),
    ("I94", "* **La mediana** (I94): x(M) = C(M − 1) / PIL; la mediana degli x delle fine mese prima (M − 1, M − 2, …, ognuno con la "
     "stessa regola) con il valore, gli ultimi 60 (la regola della prova 69), almeno 12; dentro se x(M) ≤ la mediana (alla pari dentro)."),
    ("I95", "* **Il valore** (I95): la chiusura di COR3M della CBOE (`p059.indice_cboe`, colonna CLOSE) del giorno della decisione D, o "
     "l'ultima prima se il file non ha D (al massimo 5 giorni di calendario prima, come la prova 69; se no, niente segnale), contata; "
     "nella vista con la data del giorno (la scheda: esce dopo le 16, prima dell'apertura dove si esegue)."),
    ("I95", "* **La mediana** (I95): delle chiusure di COR3M all'ultimo giorno del file in ognuno dei mesi prima di quello di D, le ultime "
     "60 con il valore, almeno 12; dentro se COR3M(D) ≥ la mediana (alla pari dentro)."),
    ("I95", "* **COR3M prima del 1° luglio 2021 è ricostruito dopo** (I95; precisazione prima del calcolo dell'8 dicembre 2026, nella "
     "scheda): la CBOE lo pubblica dal 1° luglio 2021 (comunicato «Cboe Announces Launch of New Cboe 3-Month Implied Correlation "
     "Index»); i valori dal 2006 sono calcolati dopo, con il metodo e le 50 azioni scelti nel 2021 (nel file apertura, massimo, minimo e "
     "chiusura sono uguali fino al 16 aprile 2021). Le decisioni prima del luglio 2021 leggono un valore che allora non era pubblico, e "
     "le mediane fino al 2024 hanno fine mese di prima. **La decisione resta sul periodo intero**, come dice la scheda; si contano le "
     "decisioni prima del luglio 2021 (e quelle dopo con fine mese ricostruite nella mediana) e accanto, da leggere e senza cambiare "
     "l'esito, c'è l'esame da sola rifatto sul solo periodo pubblicato, fino al 31 dicembre 2024. **Comincia dal giorno di borsa dopo la "
     "prima decisione dal 1° luglio 2021** (la decisione del 30 luglio 2021, gli ordini del 2 agosto), non dal 1° luglio come scrive la "
     "scheda: la posizione di tutto luglio 2021 viene dalla decisione del 30 giugno, presa su un valore ricostruito (revisione del banco "
     "dell'8 dicembre 2026; è una lettura accanto e non cambia l'esito)."),
    ("I99", "* **I prezzi del segnale** (I99): le chiusure rettificate di Yahoo (`yahoo.prezzi`, colonna «rettificata») dello SPY e "
     "dell'IEF, chieste dal 1° gennaio 2009 al 31 dicembre 2024, nella vista con la data del giorno. Il rapporto fra due chiusure "
     "rettificate non dipende dai dividendi dopo (la rettifica di Yahoo è moltiplicativa). Gli ordini restano quelli del banco (Alpaca)."),
    ("I99", "* **I 12 mesi** (I99): dall'ultimo giorno dello SPY di Yahoo nello stesso mese dell'anno prima (B) al giorno della decisione "
     "D; servono le chiusure dello SPY e dell'IEF in B e in D (senza, niente segnale). Rf: i contanti composti sui giorni dello SPY di "
     "Yahoo da B a D. Dentro solo con Re > Rf e Rb > Rf (strettamente: uguale ai contanti è «non sopra»); il peso 0 e −1, fuori."),
    ("I109", "* **Le definizioni** (I109): quelle della prova 69 (`p069.varianza_vera`): V = 252 × la media dei quadrati dei 21 "
     "rendimenti in logaritmi dello SPY rettificato di Yahoo fino al giorno compreso (22 chiusure di Yahoo); A = (VIX/100)² con la "
     "chiusura del VIX della CBOE del giorno, o l'ultima prima (al massimo 5 giorni di calendario; se no, niente valore); Q = (A − V) / V "
     "(con V zero, niente valore). Yahoo dal 1° gennaio 2009 al 31 dicembre 2024 (la mediana del 2016 chiede Q dal 2011)."),
    ("I109", "* **Le fine mese** (I109): l'ultimo giorno dello SPY di Yahoo di ogni mese; per la decisione, D stesso, che deve essere "
     "fra i giorni di Yahoo (se no, niente segnale). La mediana: dei Q delle fine mese prima del mese di D, le ultime 60 con il valore, "
     "almeno 12; dentro se Q(D) ≥ la mediana (alla pari dentro), come la prova 69."),
]

REGISTRATE = ("I120", "I123", "I152", "I94", "I95", "I99", "I109")


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def _info(codice: str, righe: Sequence[str]) -> None:
    INFO[codice] = list(righe)


def righe_contati(codice: str) -> list[str]:
    """Le righe dei caricatori e dei conteggi di un'idea (vuote se il calcolo non ne ha fatti)."""
    out = [f"* **Letto dai caricatori** ({codice}): " + "; ".join(INFO[codice]) + "."] if INFO.get(codice) else []
    c = CONTATI.get(codice)
    if c:
        out.append("* **Contati nel calcolo**: " + "; ".join(f"{NOMI_CONTATI[k]}: {len(c[k])}" for k in NOMI_CONTATI if k in c) + ".")
    return out


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea di questo lotto; dopo un calcolo, anche quello che i caricatori hanno letto
    e quello che il calcolo ha contato."""
    if codice not in REGISTRATE:
        return []
    return [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()] + righe_contati(codice)


# --- attrezzi comuni -----------------------------------------------------------------------------------------------------------------
def aggiungi_mesi(anno: int, mese: int, n: int) -> tuple[int, int]:
    k = anno * 12 + (mese - 1) + n
    return k // 12, k % 12 + 1


def trimestre_di(d: date) -> tuple[int, int]:
    return d.year, (d.month - 1) // 3 + 1


def trimestre_prima(anno: int, trimestre: int) -> tuple[int, int]:
    return (anno - 1, 4) if trimestre == 1 else (anno, trimestre - 1)


def fine_trimestre(anno: int, trimestre: int) -> date:
    a, m = aggiungi_mesi(anno, 3 * trimestre, 1)
    return date(a, m, 1) - timedelta(days=1)


def ultimo_del_mese(giorni: Sequence[date], anno: int, mese: int) -> date | None:
    """L'ultimo dei `giorni` (in ordine) nel mese; None se nel mese non ce n'è."""
    a, m = aggiungi_mesi(anno, mese, 1)
    lo, hi = bisect.bisect_left(giorni, date(anno, mese, 1)), bisect.bisect_left(giorni, date(a, m, 1))
    return giorni[hi - 1] if hi > lo else None


def mediana_degli_ultimi(valori: Iterable[float | None], quanti: int, minimo: int) -> float | None:
    """La mediana degli ultimi `quanti` valori finiti (in ordine di tempo); None con meno di `minimo`."""
    v = [float(x) for x in valori if x is not None and math.isfinite(float(x))][-quanti:]
    return float(np.median(v)) if len(v) >= minimo else None


def dtb3_visibile(vista: Vista) -> pd.Series:
    """Il DTB3 pubblicato alla chiusura della vista: il giorno dell'osservazione → il tasso (punti percentuali)."""
    t = vista.extra("dtb3")
    x = pd.Series(t["dtb3"].to_numpy(float), index=pd.Index(list(t["osservato"]), dtype=object))
    return x[~x.index.duplicated(keep="last")].dropna().sort_index()


def contanti_composti(tassi: pd.Series, giorni: Sequence[date]) -> float | None:
    """I contanti composti dalla chiusura del primo dei `giorni` alla chiusura dell'ultimo, come il banco (`p054.contanti`); None se
    manca il DTB3 prima di un giorno."""
    giorni = list(giorni)
    if len(giorni) < 2:
        return 0.0
    dentro = [(d >= giorni[0] - timedelta(days=31)) and (d < giorni[-1]) for d in tassi.index]
    try:
        r = contanti(giorni, tassi[dentro])
    except ValueError:
        return None
    return float(np.prod(1.0 + r.to_numpy(float)) - 1.0)


def chiusura_entro(s: pd.Series, giorno: date, massimo: int = VECCHIO_MAX, date_s: Sequence[date] | None = None
                   ) -> tuple[float, date] | None:
    """L'ultima chiusura di `s` (indice di date in ordine) non dopo `giorno`, al massimo `massimo` giorni di calendario prima (`date_s`:
    le date dell'indice, se già pronte)."""
    k = bisect.bisect_right(list(s.index) if date_s is None else date_s, giorno)
    if k == 0:
        return None
    d = s.index[k - 1]
    if (giorno - d).days > massimo:
        return None
    x = float(s.iloc[k - 1])
    return (x, d) if math.isfinite(x) else None


# --- I120: i mesi «con notizie» e i mesi «ripetitivi» -----------------------------------------------------------------------------------
def media_solita(vista: Vista) -> float | None:
    """M: la media di «Mkt-RF» di French (in frazione) da luglio 1926 a dicembre 2014; None se manca un mese."""
    t = vista.extra("mercato_french")
    if len(t) == 0:
        return None
    mesi = [m for m in t["mese"] if FRENCH_DAL <= m <= FRENCH_AL]
    if len(set(mesi)) != FRENCH_MESI or len(mesi) != FRENCH_MESI:
        return None
    v = t["valore"].to_numpy(float)[[FRENCH_DAL <= m <= FRENCH_AL for m in t["mese"]]]
    return float(v.mean()) if np.isfinite(v).all() else None


def rendimento_oltre(vista: Vista, anno: int, mese: int, tassi: pd.Series) -> float | None:
    """R(m): lo SPY dall'ultimo giorno di borsa del mese prima all'ultimo del mese (chiusure rettificate della vista), meno i contanti
    degli stessi giorni; None senza una delle due chiusure o senza il DTB3."""
    giorni = vista.giorni
    fine = ultimo_del_mese(giorni, anno, mese)
    inizio = ultimo_del_mese(giorni, *aggiungi_mesi(anno, mese, -1))
    if fine is None or inizio is None:
        return None
    ch = vista.chiusura(SPY)
    p0, p1 = ch.get(inizio), ch.get(fine)
    if p0 is None or p1 is None or not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0:
        return None
    rf = contanti_composti(tassi, giorni[bisect.bisect_left(giorni, inizio): bisect.bisect_right(giorni, fine)])
    return None if rf is None else float(p1 / p0 - 1.0 - rf)


def mesi_con_notizie(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I120: per il mese t dopo `giorno`, dentro se lo studio prevede un mese almeno come il solito (z ≥ 0)."""
    a, m = aggiungi_mesi(giorno.year, giorno.month, 1)
    posto = (m - 1) % 3                       # 0: «con notizie», 1: «ripetitivo», 2: il terzo mese
    if posto == 2:
        return True
    media = media_solita(vista)
    if media is None:
        return None
    r = rendimento_oltre(vista, *aggiungi_mesi(a, m, -2 if posto == 0 else -1), dtb3_visibile(vista))
    if r is None:
        return None
    return r <= media if posto == 0 else r >= media


# --- I123: fuori per 15 sedute dopo una sorpresa restrittiva -------------------------------------------------------------------------
def comunicati_della_scheda() -> list[date]:
    """I comunicati delle riunioni programmate di `fomc.py` dal 16 dicembre 2015 al 2024."""
    return sorted(d for d in [*fomc.COMUNICATI_1994_2015, *fomc.COMUNICATI] if COMUNICATI_DAL <= d <= banco.FINO)


def tabella_sorprese(righe: pd.DataFrame, comunicati: Sequence[date]) -> tuple[pd.DataFrame, dict[str, int]]:
    """Per ogni comunicato la sorpresa MP1 della riga di USMPD con lo stesso giorno (NaN senza la riga, con la riga straordinaria o con
    MP1 vuoto, contati), con l'ora in cui è pubblica nell'indice (l'ora del comunicato più 20 minuti; senza l'ora, le 16)."""
    per_giorno = {g: r for g, r in zip(righe["giorno"], righe.itertuples(index=False))}
    out, conti = [], {"senza la riga": 0, "segnata straordinaria": 0, "MP1 vuoto": 0}
    for c in sorted(comunicati):
        r = per_giorno.get(c)
        mp1, quando = float("nan"), datetime.combine(c, CHIUSURA)
        if r is None:
            conti["senza la riga"] += 1
        else:
            if r.ora is not None and not pd.isna(r.ora):
                quando = pd.Timestamp(r.ora).to_pydatetime().replace(tzinfo=None) + FINESTRA_SORPRESA
            if r.straordinaria:
                conti["segnata straordinaria"] += 1
            elif r.mp1 is None or not math.isfinite(float(r.mp1)):
                conti["MP1 vuoto"] += 1
            else:
                mp1 = float(r.mp1)
        out.append((quando, c, mp1))
    t = pd.DataFrame(out, columns=["pubblica", "comunicato", "mp1"]).set_index("pubblica").sort_index()
    t.index = pd.DatetimeIndex(t.index)
    return t, conti


def dopo_la_sorpresa(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool:
    """Scheda I123: spento alle chiusure g0 … g14 dell'ultima sorpresa restrittiva (MP1 > 0) pubblica a `giorno`, acceso altrimenti."""
    t = vista.extra("sorprese")
    chiusura = datetime.combine(giorno, CHIUSURA)
    quando = [q.to_pydatetime() for q, x in zip(t.index, t["mp1"].to_numpy(float))
              if math.isfinite(x) and x > 0 and q.to_pydatetime() <= chiusura]
    if not quando:
        return True
    q = max(quando)                           # l'ultima sorpresa restrittiva pubblica, per l'ora in cui lo è
    giorni = vista.giorni
    if not giorni or q.date() < giorni[0]:
        return True                           # prima del calendario: le sue sedute sono finite prima della prima decisione
    # g0: il primo giorno di borsa alla cui chiusura la riga è pubblica (lo stesso giorno entro le 16, altrimenti il giorno di borsa dopo)
    i0 = bisect.bisect_left(giorni, q.date()) if q.time() <= CHIUSURA else bisect.bisect_right(giorni, q.date())
    sedute = bisect.bisect_right(giorni, giorno) - 1 - i0
    return sedute >= p["sedute"]


# --- I152: l'indagine della Fed sui prestiti alle imprese ----------------------------------------------------------------------------
def limite_del_trimestre(giorni: Sequence[date], anno: int, trimestre: int) -> date:
    """L'ultimo giorno di borsa del trimestre nel calendario della vista; per un trimestre prima del calendario, l'ultimo giorno di
    calendario del trimestre."""
    fine = fine_trimestre(anno, trimestre)
    k = bisect.bisect_right(giorni, fine)
    if k > 0 and trimestre_di(giorni[k - 1]) == (anno, trimestre):
        return giorni[k - 1]
    return fine


def valore_del_trimestre(tab: pd.DataFrame, limite: date) -> float | None:
    """Il valore dell'ultima indagine pubblicata entro la chiusura di `limite` (l'indice di `tab` è l'ora della pubblicazione)."""
    x = tab[tab.index <= pd.Timestamp(datetime.combine(limite, CHIUSURA))]
    if not len(x):
        return None
    v = float(x["valore"].iloc[-1])
    return v if math.isfinite(v) else None


def prestiti_alle_imprese(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I152: dentro se x del trimestre del mese dopo `giorno` è al più la mediana degli x dei trimestri prima."""
    tab = vista.extra("sloos")
    if not len(tab):
        return None
    giorni = vista.giorni
    primo = tab.index.min().date()

    def x_di(q: tuple[int, int]) -> float | None:
        return valore_del_trimestre(tab, limite_del_trimestre(giorni, *trimestre_prima(*q)))
    q = trimestre_di(date(*aggiungi_mesi(giorno.year, giorno.month, 1), 1))
    xq = x_di(q)
    if xq is None:
        return None
    prima, qq = [], q
    while True:
        qq = trimestre_prima(*qq)
        if fine_trimestre(*trimestre_prima(*qq)) < primo:
            break
        prima.append(x_di(qq))
    med = mediana_degli_ultimi(reversed(prima), p["trimestri"], p["minimo"])
    return None if med is None else xq <= med


# --- I94: il credito libero nei conti a margine --------------------------------------------------------------------------------------
def x_del_mese(credito: Mapping[date, float], annate: Mapping[tuple[int, int], float], anno: int, mese: int) -> float | None:
    """x(M) = C(M − 1) / il PIL dell'annata del trimestre prima di quello di M; None se manca uno dei due."""
    c = credito.get(date(*aggiungi_mesi(anno, mese, -1), 1))
    pil = annate.get(trimestre_prima(anno, (mese - 1) // 3 + 1))
    if c is None or pil is None or not (math.isfinite(c) and math.isfinite(pil)) or pil <= 0:
        return None
    return float(c / pil)


def riserva_dei_margini(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I94: dentro se x del mese di `giorno` è al più la mediana degli x delle fine mese prima."""
    t, pil = vista.extra("credito_margine"), vista.extra("pil")
    if not len(t) or not len(pil):
        return None
    credito = dict(zip(t["mese"], t["credito"].to_numpy(float)))
    annate = {(int(a), int(q)): float(v) for a, q, v in zip(pil["anno"], pil["trimestre"], pil["valore"])}
    x = x_del_mese(credito, annate, giorno.year, giorno.month)
    if x is None:
        return None
    primo = min(credito)
    prima, mesi_c, (a, m) = [], [], (giorno.year, giorno.month)
    while True:
        a, m = aggiungi_mesi(a, m, -1)
        if date(*aggiungi_mesi(a, m, -1), 1) < primo:
            break
        prima.append(x_del_mese(credito, annate, a, m))
        mesi_c.append(date(*aggiungi_mesi(a, m, -1), 1))                    # il mese del credito di quella fine mese
    med = mediana_degli_ultimi(reversed(prima), p["mesi"], p["minimo"])
    if med is None:
        return None
    salto = SALTI.get("I94")                  # solo per contare (la scheda: si scrive, non si corregge)
    if salto is not None and date(*aggiungi_mesi(giorno.year, giorno.month, -1), 1) >= salto:
        nella = [mc for mc, v in zip(reversed(mesi_c), reversed(prima)) if v is not None and math.isfinite(v)][-p["mesi"]:]
        if nella and min(nella) < salto:
            _segna("I94", "a_cavallo", {giorno})
    return x <= med


# --- I95: la correlazione attesa (COR3M) ---------------------------------------------------------------------------------------------
def fine_mese_con_le_date(s: pd.Series, giorno: date) -> list[tuple[date, float]]:
    """Le fine mese di `s` (indice di date in ordine) prima del mese di `giorno`, con il loro giorno, in ordine di tempo."""
    x = s[[d < date(giorno.year, giorno.month, 1) for d in s.index]]
    return [(d, float(x.loc[d])) for d in l1.ultimi_dei_mesi(list(x.index))]


def fine_mese_prima(s: pd.Series, giorno: date) -> list[float]:
    """I valori di `s` (indice di date in ordine) all'ultimo giorno di ogni mese prima di quello di `giorno`, in ordine di tempo."""
    return [v for _, v in fine_mese_con_le_date(s, giorno)]


def correlazione_attesa(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I95: dentro se COR3M del giorno è almeno la mediana delle fine mese prima. Si contano (non decidono) le decisioni prima
    del 1° luglio 2021, con COR3M ricostruito dopo, e quelle dopo con fine mese ricostruite nella mediana."""
    s = vista.extra("cor3m")
    oggi = chiusura_entro(s, giorno, p["vecchio"])
    if oggi is None:
        return None
    if oggi[1] != giorno:
        _segna("I95", "vecchio", {giorno})
    fini = fine_mese_con_le_date(s, giorno)
    med = mediana_degli_ultimi([v for _, v in fini], p["mesi"], p["minimo"])
    if med is None:
        return None
    if giorno < COR3M_PUBBLICATO:
        _segna("I95", "ricostruito", {giorno})
    else:
        nella = [d for d, v in fini if math.isfinite(v)][-p["mesi"]:]
        if nella and min(nella) < COR3M_PUBBLICATO:
            _segna("I95", "mediana_ricostruita", {giorno})
    return oggi[0] >= med


def inizio_pubblicato(decisioni) -> date | None:
    """I95: il primo giorno della posizione decisa su un valore di COR3M pubblicato, cioè il giorno di borsa dopo la prima decisione dal
    1° luglio 2021 in poi (con i giorni veri: la decisione del 30 luglio 2021, gli ordini del 2 agosto). La posizione di luglio 2021 viene
    dalla decisione del 30 giugno, su un valore ricostruito (revisione del banco, 8 dicembre 2026). None senza una decisione così."""
    return next((dopo for giorno, dopo in decisioni if giorno >= COR3M_PUBBLICATO), None)


def esame_pubblicato(c: dict, e: dict) -> dict | None:
    """I95, da leggere e senza cambiare l'esito: l'esame da sola rifatto sul solo periodo in cui la posizione viene da un valore di COR3M
    pubblicato (`inizio_pubblicato`: dal 2 agosto 2021 con i giorni veri), una volta per calcolo."""
    if "esame_pubblicato" not in c:
        dal = inizio_pubblicato(c["decisioni"])
        c["esame_pubblicato"] = banco.esame_dal(c, e["tutte_o"], dal) if "tutte_o" in e and dal is not None else None
    return c["esame_pubblicato"]


def righe_accanto(codice: str, c: dict, e: dict) -> list[str]:
    """Le letture accanto di un'idea di questo lotto (da leggere, non decidono). I95: le decisioni prima del luglio 2021 e l'esame da sola
    sul solo periodo pubblicato di COR3M (scheda I95, precisazione dell'8 dicembre 2026)."""
    if codice != "I95" or c.get("g") is None:
        return []
    prima = sum(d < COR3M_PUBBLICATO for d, _ in c["decisioni"])
    testa = (f"* **COR3M ricostruito prima del 1° luglio 2021** (da leggere, non decide: la decisione resta sul periodo intero): "
             f"decisioni prima del luglio 2021 {prima} su {len(c['decisioni'])}")
    ep = esame_pubblicato(c, e)
    if ep is None:
        return [testa + "; sul solo periodo pubblicato meno di 60 giorni: niente esame."]
    gp = ep["go"]["costi"]
    return [testa + f". **L'esame da sola sul solo periodo pubblicato** (dal {gp.index.min()} al {gp.index.max()}, {len(gp)} giorni; "
            "dal giorno di borsa dopo la prima decisione su un valore pubblicato, perché la posizione di luglio 2021 viene dalla decisione "
            "del 30 giugno su un valore ricostruito; le mediane di 60 fine mese hanno fine mese ricostruite fino alla fine del periodo, "
            "contate sopra in «mediana ricostruita»): "
            + banco.riga_esame(ep) + "."]


def righe_esito(codice: str, c: dict, e: dict) -> list[str]:
    """Accanto all'esito (da leggere, non lo cambia). I95: l'esito sul solo periodo in cui COR3M era pubblicato."""
    if codice != "I95" or c.get("g") is None:
        return []
    ep = esame_pubblicato(c, e)
    if ep is None:
        return []
    return [f"* Sul solo periodo in cui COR3M era pubblicato (dal {ep['go']['costi'].index.min()}, il giorno di borsa dopo la prima "
            f"decisione su un valore pubblicato; da leggere, non decide): da sola {banco.esito(ep['passa'])}"
            + ("; **un sì che regge solo sugli anni ricostruiti va detto al revisore e al proprietario**" if e["passa"] and not ep["passa"]
               else "") + "."]


# --- I99: le obbligazioni e la borsa -----------------------------------------------------------------------------------------------------
def obbligazioni_e_borsa(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I99: dentro se lo SPY e l'IEF dei 12 mesi fino a `giorno` hanno reso tutti e due più dei contanti."""
    spy, ief = vista.extra("spy_yahoo"), vista.extra("ief_yahoo")
    if giorno not in spy.index or giorno not in ief.index:
        return None
    giorni = list(spy.index)
    b = ultimo_del_mese(giorni, giorno.year - 1, giorno.month)
    if b is None or b not in ief.index:
        return None
    re_, rb = float(spy.loc[giorno] / spy.loc[b] - 1.0), float(ief.loc[giorno] / ief.loc[b] - 1.0)
    rf = contanti_composti(dtb3_visibile(vista), giorni[bisect.bisect_left(giorni, b): bisect.bisect_right(giorni, giorno)])
    if rf is None or not (math.isfinite(re_) and math.isfinite(rb)):
        return None
    return re_ > rf and rb > rf


# --- I109: il premio per la paura diviso il rischio ----------------------------------------------------------------------------------
def rapporti(spy: pd.Series, vix: pd.Series, giorni: Sequence[date], sedute: int = SEDUTE_VARIANZA,
             vecchio: int = VECCHIO_MAX) -> list[float | None]:
    """Q = (A − V) / V in ognuno dei `giorni` (A dal VIX del giorno o dell'ultimo prima, al massimo `vecchio` giorni; V della prova 69
    sullo SPY di Yahoo); None dove manca un pezzo."""
    v = varianza_vera(spy, sedute)
    date_vix = list(vix.index)
    out = []
    for g in giorni:
        a = chiusura_entro(vix, g, vecchio, date_vix)
        w = v.get(g)
        if a is None or w is None or not math.isfinite(float(w)) or w <= 0:
            out.append(None)
            continue
        att = (a[0] / 100.0) ** 2
        out.append(float((att - w) / w))
    return out


def premio_per_rischio(vista: Vista, giorno: date, p: Mapping[str, Any]) -> bool | None:
    """Scheda I109: dentro se Q del giorno è almeno la mediana dei Q delle fine mese prima."""
    spy, vix = vista.extra("spy_yahoo"), vista.extra("vix")
    if giorno not in spy.index:
        return None
    fini = l1.ultimi_dei_mesi(list(spy.index))            # l'ultimo è il giorno della decisione
    q = rapporti(spy, vix, fini, p["sedute"], p["vecchio"])
    a = chiusura_entro(vix, giorno, p["vecchio"])
    if a is not None and a[1] != giorno:
        _segna("I109", "vecchio", {giorno})
    if q[-1] is None:
        return None
    med = mediana_degli_ultimi(q[:-1], p["mesi"], p["minimo"])
    return None if med is None else q[-1] >= med


# --- i caricatori (con `finta`: dati finti, senza rete) ---------------------------------------------------------------------------------
def _rng(nome: str) -> np.random.Generator:
    return np.random.default_rng(zlib.crc32(nome.encode()))


def _giornaliera_finta(nome: str, dal: str, al: str = "2025-03-31", livello: float = 100.0, sigma: float = 0.01,
                       positiva: bool = True) -> pd.Series:
    """Una serie giornaliera finta (giorni feriali, i mesi del 2025 ci sono apposta: si devono togliere)."""
    giorni = [d.date() for d in pd.bdate_range(dal, al)]
    r = _rng(nome).normal(0.0003, sigma, len(giorni))
    x = livello * np.exp(np.cumsum(r)) if positiva else livello + np.cumsum(r)
    return pd.Series(x, index=pd.Index(giorni, dtype=object))


def _yahoo(simbolo: str, finta: bool) -> pd.Series:
    """Le chiusure rettificate di Yahoo dal 2009 al 2024 (data → chiusura), senza niente dal 2025."""
    if finta:
        return _giornaliera_finta(f"yahoo {simbolo}", "2009-01-02")
    from stock.dati import yahoo
    try:
        df = yahoo.prezzi(simbolo, YAHOO_DAL, banco.FINO.isoformat(), frazionamenti=True)
        x = pd.Series(df["rettificata"].to_numpy(float), index=pd.Index([t.date() for t in df.index], dtype=object))
        x = x[[d <= banco.FINO for d in x.index]].dropna().sort_index()
        if x.empty or x.index[0] > date(2009, 1, 10) or x.index[-1] < banco.FINO - timedelta(days=10):
            raise ValueError(f"non copre il 2009-2024 (dal {x.index[0] if len(x) else '—'} al {x.index[-1] if len(x) else '—'})")
        if x.index.duplicated().any() or (x <= 0).any():
            raise ValueError("giorni doppi o chiusure non positive")
    except Exception as e:                                         # noqa: BLE001 — senza Yahoo il calcolo non va avanti
        raise SystemExit(f"banco, lotto 4b: {simbolo} di Yahoo non è disponibile ({type(e).__name__}: {str(e)[:150]}). Rilanciare il "
                         "lavoro.") from e
    return x


def _cboe(simbolo: str, finta: bool, dal: date) -> pd.Series:
    """Le chiusure di un indice della CBOE dal suo primo giorno al 2024 (data → chiusura), senza niente dal 2025."""
    if finta:
        return _giornaliera_finta(f"cboe {simbolo}", dal.isoformat(), livello=20.0, sigma=0.05)
    from stock.prove.p059 import indice_cboe
    try:
        x = indice_cboe(simbolo)
        x = x[[d <= banco.FINO for d in x.index]].sort_index()
        if x.empty or x.index[0] > dal + timedelta(days=10) or x.index[-1] < banco.FINO - timedelta(days=10):
            raise ValueError(f"non copre il periodo (dal {x.index[0] if len(x) else '—'} al {x.index[-1] if len(x) else '—'})")
    except Exception as e:                                         # noqa: BLE001
        raise SystemExit(f"banco, lotto 4b: il file {simbolo} della CBOE non è disponibile ({type(e).__name__}: {str(e)[:150]}). "
                         "Rilanciare il lavoro.") from e
    return x


def carica_i120(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    if finta:
        mesi = [date(*aggiungi_mesi(1926, 7, k), 1) for k in range(FRENCH_MESI)]
        valori, riga = _rng("french").normal(0.65, 5.3, len(mesi)), "file finto"
    else:
        s, riga = french.mercato(FRENCH_AL)
        mesi, valori = list(s.index), s.to_numpy(float)
    _info("I120", [f"French: {len(mesi)} mesi da {min(mesi):%Y-%m} a {max(mesi):%Y-%m}, prima riga del file «{riga}»"])
    t = pd.DataFrame({"mese": mesi, "valore": np.asarray(valori, dtype=float) / 100.0},
                     index=pd.DatetimeIndex([FRENCH_PUBBLICO] * len(mesi)))
    return {"mercato_french": t, **l1.carica_dtb3(finta)}


def _comunicati_finti(comunicati: Sequence[date]) -> pd.DataFrame:
    g = _rng("sorprese")
    righe = [(c, pd.Timestamp(datetime.combine(c, time(14))), False, float(np.round(g.normal(0.0, 0.03), 4))) for c in comunicati]
    righe[3] = (righe[3][0], righe[3][1], False, float("nan"))                     # un MP1 vuoto, da contare
    return pd.DataFrame(righe, columns=["giorno", "ora", "straordinaria", "mp1"])


def carica_i123(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    com = comunicati_della_scheda()
    if finta:
        righe, tolte = _comunicati_finti(com), 0
    else:
        righe, tolte = sorprese_fed.comunicati()
    t, conti = tabella_sorprese(righe, com)
    nel = t[[c >= banco.DECISIONI_DAL for c in t["comunicato"]]]
    _info("I123", [f"USMPD: {len(righe)} righe del foglio «Statements» fino al 2024 (tolte {tolte} dal 2025); comunicati della "
                   f"scheda {len(t)} (dal {min(com)}), di cui nel 2016-2024 {len(nel)}; con MP1 > 0 {int((t['mp1'] > 0).sum())} (nel "
                   f"2016-2024 {int((nel['mp1'] > 0).sum())}); " + ", ".join(f"{k} {v}" for k, v in conti.items())])
    return {"sorprese": t}


def _fred_finta() -> pd.Series:
    g = _rng("sloos")
    giorni = [date(2005, 1, 1), *sorted(date(a, m, 1) for a, m in sloos.PUBBLICAZIONI), date(2025, 1, 1)]
    x = pd.Series(np.round(g.normal(5.0, 15.0, len(giorni)), 1), index=pd.Index(giorni, dtype=object))
    for giorno, strette, allargate, tutte, _ in sloos.CONTROLLI:                  # il controllo della scheda deve tornare
        x.loc[giorno] = round(100.0 * (strette - allargate) / tutte, 1)
    return x


def carica_i152(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    serie = _fred_finta() if finta else sloos.serie_fred()
    abbinamento = sloos.controlla(serie)
    t, conti = sloos.tabella(serie)
    _info("I152", [*abbinamento, f"indagini con la data di pubblicazione {len(t)} (dal {t['indagine'].min()} al "
                                 f"{t['indagine'].max()}); righe di FRED prima del 2010 {conti['prima']}, pubblicate dal 2025 "
                                 f"{conti['chiuso']}, dopo l'ultima data scritta {conti['senza_data']}"])
    return {"sloos": t}


def _margine_finto() -> tuple[pd.Series, pd.DataFrame]:
    g = _rng("margine")
    mesi = [date(*aggiungi_mesi(2010, 2, k), 1) for k in range(178)]              # da febbraio 2010 a novembre 2024
    credito = pd.Series(150_000 * np.exp(np.cumsum(g.normal(0.004, 0.03, len(mesi)))), index=pd.Index(mesi, dtype=object))
    righe = []
    for k in range(4 * 15 + 3):                                                   # le annate dal 09Q1 al 24Q3
        a, q = 2009 + k // 4, k % 4 + 1
        ua, uq = trimestre_prima(a, q)
        righe.append((pd.Timestamp(margine.disponibile_dal(a, q)), f"{a % 100:02d}Q{q}", a, q, f"{ua}:Q{uq}", 14_000.0 * 1.01 ** k))
    pil = pd.DataFrame(righe, columns=["disponibile_dal", "annata", "anno", "trimestre", "ultimo", "valore"]).set_index("disponibile_dal")
    pil.index = pd.DatetimeIndex(pil.index)
    return credito, pil


def carica_i94(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    if finta:
        (credito, pil), tolte_c, tolte_p = _margine_finto(), 0, 0
    else:
        credito, tolte_c = margine.credito()
        pil, tolte_p = margine.pil()
    CONTATI.pop("I94", None)                  # i conteggi di questo calcolo
    salto = salto_piu_grande(credito)
    if salto is None:
        SALTI.pop("I94", None)
        riga_salto = "variazione mese su mese più grande del credito: nessuna (meno di due mesi di fila)"
    else:
        SALTI["I94"] = salto[0]
        riga_salto = (f"variazione mese su mese più grande del credito: {salto[0]:%Y-%m} {salto[1]:+.1%} (da "
                      f"{date(*aggiungi_mesi(salto[0].year, salto[0].month, -1), 1):%Y-%m}); la serie com'è pubblicata, senza correzioni "
                      "(quante decisioni hanno nella mediana mesi prima del salto: nella riga dei contati)")
    _info("I94", [f"FINRA: {len(credito)} mesi con il credito, da {min(credito.index):%Y-%m} a {max(credito.index):%Y-%m} (tolti "
                  f"{tolte_c} mesi dopo novembre 2024)", riga_salto,
                  f"Fed di Filadelfia: {len(pil)} annate fino a «{pil['annata'].iloc[-1]}» (tolte {tolte_p} annate che varrebbero dal "
                  "2025)"])
    return {"credito_margine": tabella_credito(credito), "pil": pil}


def salto_piu_grande(credito: pd.Series) -> tuple[date, float] | None:
    """I94: la variazione mese su mese più grande (in valore assoluto) del credito, C(m) / C(m − 1) − 1 su due mesi di calendario di
    fila: il mese m e la variazione; None senza due mesi di fila."""
    c = {m: float(v) for m, v in zip(credito.index, credito.to_numpy(float))}
    meglio = None
    for m, v in sorted(c.items()):
        x0 = c.get(date(*aggiungi_mesi(m.year, m.month, -1), 1))
        if x0 is None or not (math.isfinite(x0) and math.isfinite(v)) or x0 <= 0:
            continue
        x = v / x0 - 1.0
        if meglio is None or abs(x) > abs(meglio[1]):
            meglio = (m, x)
    return meglio


def tabella_credito(credito: pd.Series) -> pd.DataFrame:
    """Il credito di ogni mese m (`mese`, `credito`) con il 25 del mese m + 1 nell'indice: il giorno da cui la vista lo mostra."""
    quando = pd.DatetimeIndex([datetime(*aggiungi_mesi(m.year, m.month, 1), GIORNO_MARGINE) for m in credito.index])
    return pd.DataFrame({"mese": list(credito.index), "credito": credito.to_numpy(float)}, index=quando)


def carica_i95(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    x = _cboe("COR3M", finta, COR3M_DAL)
    CONTATI.pop("I95", None)                  # i conteggi di questo calcolo
    dentro = [d for d in x.index if d <= banco.FINO]
    ricostruite = sum(d < COR3M_PUBBLICATO for d in dentro)
    _info("I95", [f"COR3M della CBOE: {len(dentro)} chiusure fino al 2024, dal {x.index[0]}; **prima del 1° luglio 2021 i valori sono "
                  f"ricostruiti dopo dalla CBOE** (pubblicato dal 1° luglio 2021): {ricostruite} chiusure ricostruite, "
                  f"{len(dentro) - ricostruite} pubblicate dal 1° luglio 2021 al 2024"])
    return {"cor3m": x}


def carica_i99(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    spy, ief = _yahoo("SPY", finta), _yahoo("IEF", finta)
    _info("I99", [f"Yahoo: SPY {len(spy)} giorni dal {spy.index[0]}, IEF {len(ief)} giorni dal {ief.index[0]}"])
    return {"spy_yahoo": spy, "ief_yahoo": ief, **l1.carica_dtb3(finta)}


def carica_i109(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    spy, vix = _yahoo("SPY", finta), _cboe("VIX", finta, date(2009, 1, 2))
    _info("I109", [f"Yahoo: SPY {len(spy)} giorni dal {spy.index[0]}; VIX della CBOE {len(vix)} chiusure dal {vix.index[0]}"])
    return {"spy_yahoo": spy, "vix": vix}


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


SPY_DENTRO_FUORI = "SPY dentro o fuori"
PAURA = "il prezzo della paura"

registra("I120", "B", mesi_con_notizie, {"passo": "mese", "famiglia": SPY_DENTRO_FUORI, "scheda": _scheda("I120")}, carica=carica_i120)
registra("I123", "B", dopo_la_sorpresa, {"passo": "giorno", "sedute": SEDUTE_FUORI, "famiglia": "banca centrale",
                                         "scheda": _scheda("I123")}, carica=carica_i123)
registra("I152", "B", prestiti_alle_imprese, {"passo": "mese", "trimestri": TRIMESTRI_MEDIANA, "minimo": MINIMO_TRIMESTRI,
                                              "famiglia": SPY_DENTRO_FUORI, "scheda": _scheda("I152")}, carica=carica_i152)
registra("I94", "B", riserva_dei_margini, {"passo": "mese", "mesi": MESI_MEDIANA, "minimo": MINIMO_MESI, "famiglia": SPY_DENTRO_FUORI,
                                           "scheda": _scheda("I94")}, carica=carica_i94)
registra("I95", "B", correlazione_attesa, {"passo": "mese", "mesi": MESI_MEDIANA, "minimo": MINIMO_MESI, "vecchio": VECCHIO_MAX,
                                           "famiglia": PAURA, "scheda": _scheda("I95")}, carica=carica_i95)
registra("I99", "B", obbligazioni_e_borsa, {"passo": "mese", "famiglia": "tendenza", "scheda": _scheda("I99")}, carica=carica_i99)
registra("I109", "B", premio_per_rischio, {"passo": "mese", "mesi": MESI_MEDIANA, "minimo": MINIMO_MESI, "sedute": SEDUTE_VARIANZA,
                                           "vecchio": VECCHIO_MAX, "famiglia": PAURA, "scheda": _scheda("I109")}, carica=carica_i109)

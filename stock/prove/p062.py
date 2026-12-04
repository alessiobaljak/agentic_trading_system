"""Prova 62 — la fine del silenzio degli analisti dopo la quotazione: comprate le azioni appena quotate tre giorni di borsa prima della
fine dei 25 giorni, coperte con l'IWM, fino al giorno di borsa dopo (idea I86; Bradley, Jordan e Ritter 2003).

    python -m stock.prove.p062            # DTB3 di FRED, calendario del Nasdaq, prezzi di Alpaca: gira su GitHub (azioni-ricerca, prova=p062)
    python -m stock.prove.p062 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Regole: `P062_fine_del_silenzio_degli_analisti.md` (scritte e committate prima del calcolo). Le quotazioni: il calendario del Nasdaq
(`stock/dati/quotazioni.py`, fuori dal repository); i prezzi di Alpaca con il simbolo di allora, compresi i titoli spariti. La forma è
quella delle prove 58-61: il simulatore a più titoli (decisione alla chiusura, ordini a mercato all'apertura del giorno di borsa dopo), le
tre varianti di costo, i contanti del conto al tasso dei buoni del Tesoro (`riesame_contanti.con_la_cassa`, `p058.con_i_contanti`), ogni
Sharpe, il t, i trimestri e l'asticella oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`), le tre letture accanto
(`simulatore/confronti.py`). Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import bisect
import re
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli, quotazioni
from stock.prove.p001 import (
    CAPITALE,
    IB_FISSO,
    PB,
    QUI,
    carica_serie,
    comprare_e_tenere,
    salva_serie,
)
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p027 import COSTI as COSTI_QUOTATE
from stock.prove.p027 import DOLLARI_MINIMI, PREZZO_MINIMO, scarica
from stock.prove.p031 import LIQUIDA_DOPO
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p058 import con_i_contanti, prezzi_rettificati, relativo
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, oltre, per_anno
from stock.prove.riesame_contanti import con_la_cassa
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import StatoConto, Storia, simula_conto

DAL_MESE, AL_MESE = "2015-12", "2024-12"                 # i mesi del calendario
SCADENZA_DAL, SCADENZA_AL = date(2016, 1, 4), date(2024, 12, 31)
FINO = date(2024, 12, 31)
TRIMESTRI_DAL, CHIUSO_DAL = date(2016, 1, 1), date(2025, 1, 1)
SILENZIO = timedelta(days=25)                            # i 25 giorni di calendario dello studio
ENTRO = 5                                                # il primo giorno: al massimo 5 giorni di borsa dopo il giorno del prezzo
PRIMA_DEL_PREZZO = 5                                     # fuori: barre di Alpaca nei 5 giorni di borsa prima del giorno del prezzo
CALENDARIO_DAL, CALENDARIO_ENTRO = date(2015, 11, 1), date(2015, 11, 30)   # il calendario di Alpaca: dal 1° novembre, ci si ferma
                                                         # se comincia dopo il 30
PREZZO_VUOTE = 10.0                                      # fuori: il prezzo d'offerta di esattamente 10,00 dollari
PRIMA, DOPO, LETTURA_PRIMA = 3, 1, 5                     # l'ingresso a −3, l'uscita a +1; da leggere: dal −5
QUOTA, MASSIMO = 0.10, 10                                # il 10% del conto per quotazione, al massimo 10 insieme
FONDO = "IWM"
PRESTITO = 0.005                                         # il prestito dell'IWM venduto allo scoperto, l'anno
MEZZO_SCARTO_FONDO = 1 * PB                              # l'IWM non è misurato in ESITO_CONTROLLI_UNIVERSO.md: 1 punto base per lato
SLITTAMENTO_FONDO = 0.5 * PB                             # come lo SPY della prova 58
LEVA = 3.0                                               # il controllo della leva del simulatore: non deve fermare la regola
MASSIMO_MESI_VUOTI = 3                                   # più mesi senza quotazioni: il server rifiuta, non sono mesi veri
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P062_risultati.md"
NOME, NOME_MISCELA = "P062_silenzio_analisti", "P062_miscela"
MOTIVI_FUORI = ("società vuota", "unità o diritti", "fondo", "prezzo d'offerta di 10 dollari", "quotazione diretta")
STATI = ("senza prezzi", "fuori dal calendario", "barre nei 5 giorni prima del prezzo", "nessuna barra entro 5 giorni di borsa",
         "doppione", "scadenza fuori dal periodo", "senza la barra all'ingresso", "sotto 5 dollari", "sotto 2 milioni", "passa i filtri")
# le quotazioni dirette note (scritte a mano, da notizie pubbliche; solo per le letture: non cambiano niente): simbolo → anno
DIRETTE_NOTE = {"SPOT": 2018, "WORK": 2019, "PLTR": 2020, "ASAN": 2020, "THRY": 2020, "RBLX": 2021, "COIN": 2021, "SQSP": 2021,
                "ZIP": 2021, "AMPL": 2021, "WRBY": 2021}
CONTATORI = ("coperture tolte", "senza prezzo", "zero azioni")


def _parole(parole: Sequence[str]) -> re.Pattern:
    """Le parole intere, maiuscole o minuscole, anche al plurale con la «s»."""
    return re.compile(r"\b(?:" + "|".join(re.escape(p) for p in parole) + r")s?\b", re.IGNORECASE)


VUOTE = _parole(("Acquisition", "Merger", "SPAC"))
UNITA_NEL_NOME = _parole(("Unit",))
FONDI = _parole(("Fund", "ETF"))
SIMBOLO_UNITA = re.compile(r"[A-Z]{4,}[UWR]")
SIMBOLO_UNITA_SEPARATO = re.compile(r"[A-Z]+[.\-/ =+^][UWR][A-Z]*")

AMBIGUITA = [
    ("* **Le decisioni.** Le ambiguità sono chiuse nelle regole («Ambiguità chiuse il 4 dicembre 2026, prima del calcolo», sezione finale "
     "di `P062_fine_del_silenzio_degli_analisti.md`, committata prima del calcolo); qui come il programma le applica, con le scelte "
     "tecniche che le regole non dicono."),
    ("* **L'esecuzione**: la decisione alla chiusura del −3 (con la chiusura e lo scambiato di quel giorno), l'ordine a mercato "
     "all'apertura del −2; l'uscita decisa alla chiusura del +1, eseguita all'apertura del +2 (il simulatore non ha ordini alla chiusura: "
     "nessun prezzo è usato prima di conoscerlo). Accanto, da leggere, il titolo meno l'IWM dalla chiusura del −3 alla chiusura del +1."),
    ("* **Il calendario dei giorni di borsa** è quello di Alpaca (`alpaca.calendario`) dal 1° novembre 2015 al 31 dicembre 2024 (nessuna "
     "data del periodo chiuso); il programma si ferma se comincia dopo il 30 novembre 2015 o finisce prima del 31 dicembre 2024. Su "
     "questo calendario: il giorno 0, i 5 giorni di borsa dopo e i 5 prima del giorno del prezzo, il −5, il −3 e il +1. Una quotazione "
     "i cui 5 giorni prima del prezzo, o la cui finestra dal −5 al +1, escono dal calendario è fuori, e si conta («fuori dal "
     "calendario»): nessun indice all'indietro. Così una scadenza il 31 dicembre 2024 (il +1 nel 2025) è fuori; con la scadenza il 30 "
     "dicembre l'uscita si eseguirebbe nel 2025 (vedi la fine del periodo)."),
    ("* **Le quotazioni**: tutte le righe «prezzate» (`priced`) del calendario del Nasdaq dei mesi dal 2015-12 al 2024-12, con il "
     "simbolo e la data `pricedDate` (mese/giorno/anno). Il calendario non permette di separare chi era già scambiato altrove: conta ogni "
     "riga prezzata non esclusa. Righe senza simbolo o senza data fuori (contate); lo stesso simbolo con la stessa data una volta sola; "
     "lo stesso simbolo con lo stesso giorno 0 una volta sola (la prima)."),
    ("* **Le esclusioni per nome** (società vuote: «Acquisition», «Merger», «SPAC»; unità: «Unit»; fondi: «Fund», «ETF») si cercano come "
     "**parole intere**, maiuscole o minuscole, anche al plurale con la «s»: «Space», «Unity», «United», «Fundamental» non escludono. "
     "Una riga con più motivi si conta sotto il primo, nell'ordine: società vuota, unità o diritti, fondo, prezzo d'offerta di 10 "
     "dollari, quotazione diretta."),
    ("* **Le unità e i diritti per simbolo**: un simbolo di sole lettere, almeno cinque, che finisce in U, W o R; e la forma della Borsa di "
     "New York, lettere, un segno («.», «-», «/», «=», «+», «^» o lo spazio) e una parte che comincia con U, W o R («XXX.U», «XXX.WS», "
     "«XXX.RT»). Le classi («XXX.A», «XXX.B») restano dentro."),
    ("* **Le società vuote senza unità**: fuori anche le quotazioni con il prezzo d'offerta di **esattamente 10,00 dollari** (quasi tutte "
     "le società vuote si quotano a 10 dollari, e il nome del calendario è quello di oggi, a volte dell'azienda nata dopo la fusione); "
     "si perdono poche aziende vere, contate a parte («prezzo d'offerta di 10 dollari»)."),
    ("* **Le quotazioni dirette** (senza banche e senza silenzio): fuori se il calendario dà **zero azioni offerte** o **nessun prezzo "
     "d'offerta** (vuoto, o un testo che non si legge come numero), e si contano («quotazione diretta»); altrimenti restano dentro. Quelle "
     "note (un elenco scritto a mano da notizie pubbliche: Spotify 2018, Slack 2019, Palantir, Asana e Thryv 2020, Roblox, Coinbase, "
     "Squarespace, ZipRecruiter, Amplitude e Warby Parker 2021) rimaste dentro si contano nelle letture."),
    ("* **Le barre prima del giorno del prezzo**: un simbolo con barre di Alpaca nei 5 giorni di borsa prima del giorno del prezzo "
     "(escluso) è fuori, e si conta («barre nei 5 giorni prima del prezzo»: data del calendario sbagliata, o simbolo usato prima da "
     "un'altra azienda). Accanto si contano quelle con barre ancora prima (dal novembre 2015) rimaste dentro."),
    ("* **Il primo giorno**: la prima barra di Alpaca del simbolo (il simbolo del calendario com'è, con i prezzi di ciò che si scambiava "
     "con quel simbolo allora) con data uguale o dopo il giorno del prezzo, fino al quinto giorno di borsa dopo il giorno del prezzo "
     "(escluso il giorno del prezzo). Altrimenti fuori, e si conta; un simbolo senza nessuna barra di Alpaca si conta a parte («senza "
     "prezzi»)."),
    ("* **Il periodo** si applica alla scadenza (dal 4 gennaio 2016 al 31 dicembre 2024): una scadenza dopo il 31 dicembre 2024 (anche "
     "quando il 25° giorno cade il 1° gennaio 2025) è fuori. **Alla fine**: una posizione con l'uscita che si eseguirebbe nel 2025 si "
     "valuta alla chiusura del 31 dicembre 2024, senza i costi d'uscita: il periodo chiuso non si usa."),
    ("* **I filtri** all'ingresso: la chiusura come scambiata (non rettificata) del −3 almeno 5 dollari; lo scambiato medio è la **media** "
     "di chiusura × volume, come scambiati, delle barre dal giorno 0 al −3, tutti e due compresi (i giorni senza barra non contano), "
     "almeno 2 milioni di dollari. Un titolo senza la barra del −3 non entra, e si conta."),
    ("* **Il tetto di 10 e la precedenza**: si conta sulle posizioni che restano dopo gli ordini della chiusura (chi esce a quella "
     "chiusura lascia il posto). Se le quotazioni del giorno sono più dei posti liberi, prima lo scambiato medio più alto (lo stesso del "
     "filtro), a parità l'ordine alfabetico; le altre non aspettano e si contano «saltate per il tetto». Un titolo sparito tiene il posto "
     "fino all'uscita prevista; un titolo ancora in mano non rientra."),
    ("* **Il 10% del conto**: il valore del conto alla chiusura del −3 diviso la chiusura del titolo, azioni intere per difetto; l'IWM "
     "venduto allo scoperto per lo stesso valore (le azioni comprate per la chiusura del titolo, divise la chiusura dell'IWM), azioni "
     "intere per difetto. L'IWM di chi entra e di chi esce lo stesso giorno va in un solo ordine (la somma). Ogni copertura resta quella "
     "venduta all'ingresso, senza ribilanciare, e si ricompra all'uscita del suo titolo. Se l'acquisto non parte (nessuna barra il giorno "
     "dopo, ordine rifiutato) o il titolo viene chiuso perché sparito, l'IWM si ricompra alla chiusura dopo, e si conta. Un titolo che "
     "costa più del 10% del conto (zero azioni) tiene il posto ma non si compra, e si conta. **La leva**: 10 × 10% comprati e 10 × 10% "
     "di IWM venduto fanno il 200% del conto; il controllo della leva del simulatore è a 3 volte il conto perché non fermi la regola (gli "
     "ordini rifiutati si contano)."),
    ("* **Il titolo sparisce**: il simulatore delle prove 31-61 chiude all'ultima chiusura, senza costi, un titolo che resta 5 giorni di "
     "borsa senza barra; un'uscita senza la barra del giorno si riprova alla prima barra."),
    ("* **I costi**: le azioni appena quotate come la prova 27 (metà scarto 15 punti base, slittamento 5 per lato, Interactive Brokers "
     "«fisso»). L'IWM (non misurato in `dati/ESITO_CONTROLLI_UNIVERSO.md`): metà scarto di 1 punto base per lato, slittamento di mezzo "
     "punto base e le commissioni di Interactive Brokers «fisso», come lo SPY della prova 58, e il prestito dello 0,5% l'anno su ogni "
     "notte di borsa. I costi doppi raddoppiano tutto, prestito compreso (`Costi.raddoppiati`)."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-61): ogni giorno la parte del conto in contanti alla chiusura prima "
     "(dal simulatore, compresi i soldi della vendita allo scoperto dell'IWM) per il DTB3 del giorno prima /360 per i giorni di "
     "calendario. Senza FRED il programma si ferma, prima del calendario e di Alpaca; senza il calendario del Nasdaq si ferma prima di "
     "Alpaca; senza il calendario dei giorni di borsa prima di scaricare i prezzi."),
    ("* **Oltre i contanti** (come le prove 59-61, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui "
     "rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con i "
     "costi e con i contanti al tasso. **L'asticella** usa le serie salvate prima del lancio (senza le `P062_` di un lancio di prima) più "
     "le 2 della prova; **tenere lo SPY** sono le chiusure rettificate di Alpaca sui giorni della serie."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` dal 2016 che cominciano dal primo giorno della serie in poi (`p054.trimestri`, "
     "come le prove 59-61). **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto "
     "il valore con tutti i gruppi."),
    ("* **Le letture «il titolo meno l'IWM»** (senza costi, prezzi rettificati per dividendi e frazionamenti): «dall'ingresso all'uscita» "
     "(dall'apertura del −2 all'apertura del +2) sulle **sole operazioni eseguite davvero** nel simulatore con i costi (l'acquisto "
     "partito); le altre si contano. Dalla chiusura del −3 alla chiusura del +1, e le due finestre che finiscono alla chiusura del −3 "
     "(dalla chiusura del −5 e dalla chiusura del giorno 0), per tutte le quotazioni che passano i filtri (anche le saltate per il "
     "tetto). Tutte con le stesse divisioni: per anno della scadenza, e prima (fino al 2019) e dopo (dal 2020). Una quotazione senza uno "
     "dei prezzi, o con il +1 oltre la fine, resta fuori dalla lettura e si conta. Nei risultati anche le quotazioni del calendario per "
     "anno del prezzo (tutte le righe con la data), da confrontare con i totali noti."),
    ("* **Il calendario del Nasdaq**: una richiesta per mese, con un User-Agent da browser comune e i ritentativi (2, 4, 8, 16, 32 "
     "secondi); i mesi già scaricati restano fuori dal repository (`<cartella dati>/nasdaq_quotazioni/`). Un mese senza righe prezzate "
     "non si salva; con più di 3 mesi così la prova si ferma (il server avrebbe rifiutato le richieste)."),
]


# --- le quotazioni, il primo giorno, la scadenza e i filtri (senza rete) ----------------------------------------------------------------
def motivo_fuori(simbolo: str, nome: str) -> str | None:
    """Il motivo per cui una riga del calendario è fuori (società vuota, unità o diritti, fondo), nell'ordine delle regole, o None."""
    s, n = str(simbolo).strip().upper(), str(nome or "")
    if VUOTE.search(n):
        return MOTIVI_FUORI[0]
    if SIMBOLO_UNITA.fullmatch(s) or SIMBOLO_UNITA_SEPARATO.fullmatch(s) or UNITA_NEL_NOME.search(n):
        return MOTIVI_FUORI[1]
    if FONDI.search(n):
        return MOTIVI_FUORI[2]
    return None


def motivo_offerta(prezzo, azioni) -> str | None:
    """Dopo i motivi del nome e del simbolo: il prezzo d'offerta di esattamente 10,00 dollari (le società vuote senza unità), poi la
    quotazione diretta (zero azioni offerte, o nessun prezzo d'offerta: vuoto o che non si legge); None se nessuno dei due."""
    p, a = quotazioni.numero(prezzo), quotazioni.numero(azioni)
    if p is not None and abs(p - PREZZO_VUOTE) < 1e-9:
        return MOTIVI_FUORI[3]
    if p is None or p <= 0 or a == 0:
        return MOTIVI_FUORI[4]
    return None


@dataclass(frozen=True)
class Quotazione:
    simbolo: str
    nome: str
    prezzo_il: date             # il giorno del prezzo d'offerta (`pricedDate`)


def quotazioni_da(df: pd.DataFrame) -> tuple[list[Quotazione], Counter]:
    """Dalle righe del calendario alle quotazioni dentro, e i conteggi: righe, senza simbolo o data, doppioni, fuori per ogni motivo."""
    conta: Counter = Counter({"righe del calendario": len(df)})
    visti, out = set(), []
    for s, n, d, p, a in zip(df["simbolo"], df["nome"], df["data"], df["prezzo_offerta"], df["azioni_offerte"]):
        s, g = str(s).strip().upper(), quotazioni.data_di(d)
        if not s or g is None:
            conta["senza simbolo o senza data"] += 1
            continue
        if (s, g) in visti:
            conta["righe doppie"] += 1
            continue
        visti.add((s, g))
        m = motivo_fuori(s, n) or motivo_offerta(p, a)
        if m:
            conta[m] += 1
            continue
        out.append(Quotazione(s, str(n).strip(), g))
    conta["dentro"] = len(out)
    return sorted(out, key=lambda q: (q.prezzo_il, q.simbolo)), conta


def dopo_il(calendario: Sequence[date], d: date) -> date | None:
    """Il primo giorno di borsa dopo `d`, o None."""
    k = bisect.bisect_right(calendario, d)
    return calendario[k] if k < len(calendario) else None


def prima_nel_calendario(prezzo_il: date, calendario: Sequence[date]) -> bool:
    """Vero se i 5 giorni di borsa prima del giorno del prezzo sono tutti nel calendario (nessun indice all'indietro)."""
    return bisect.bisect_left(calendario, prezzo_il) - PRIMA_DEL_PREZZO >= 0


def barre_prima(barre: Sequence[date], prezzo_il: date, calendario: Sequence[date]) -> bool:
    """Vero se il titolo (`barre`, in ordine) ha barre nei 5 giorni di borsa prima del giorno del prezzo (escluso). Solo con
    `prima_nel_calendario` vero."""
    k = bisect.bisect_left(calendario, prezzo_il) - PRIMA_DEL_PREZZO
    if k < 0:
        raise ValueError(f"i 5 giorni prima del {prezzo_il} escono dal calendario")
    j = bisect.bisect_left(barre, calendario[k])
    return j < len(barre) and barre[j] < prezzo_il


def primo_giorno(barre: Sequence[date], prezzo_il: date, calendario: Sequence[date]) -> date | None:
    """Il giorno 0: la prima barra del titolo (`barre`, in ordine) con data uguale o dopo `prezzo_il`, se non è oltre il quinto giorno di
    borsa dopo `prezzo_il`; altrimenti None. Se il quinto giorno è oltre la fine del calendario, ogni barra fino alla fine è entro."""
    k = bisect.bisect_left(barre, prezzo_il)
    if k == len(barre):
        return None
    j = bisect.bisect_right(calendario, prezzo_il) + ENTRO - 1
    limite = calendario[j] if j < len(calendario) else date.max
    return barre[k] if barre[k] <= limite else None


def scadenza(giorno0: date, calendario: Sequence[date]) -> date | None:
    """Il 25° giorno di calendario dopo il giorno 0; se non è di borsa, il giorno di borsa dopo; None oltre il calendario."""
    k = bisect.bisect_left(calendario, giorno0 + SILENZIO)
    return calendario[k] if k < len(calendario) else None


def intorno(scad: date, calendario: Sequence[date]) -> tuple[date, date, date | None] | None:
    """Il giorno −5, il giorno −3 (l'ingresso) e il +1 (l'uscita) intorno alla scadenza, sui giorni di borsa; None se la finestra dal −5
    al +1 esce dal calendario (nessun indice all'indietro, niente oltre la fine). L'uscita è None se l'ordine del +1 si eseguirebbe dopo
    il calendario, che finisce il 31 dicembre 2024 (la posizione resta aperta alla fine)."""
    k = bisect.bisect_left(calendario, scad)
    if k >= len(calendario) or k - LETTURA_PRIMA < 0 or k + DOPO >= len(calendario):
        return None
    uscita = calendario[k + DOPO] if k + DOPO + 1 < len(calendario) else None
    return calendario[k - LETTURA_PRIMA], calendario[k - PRIMA], uscita


def scambiato_medio(dollari: pd.Series, dal: date, al: date) -> float:
    """La media di chiusura × volume delle barre da `dal` ad `al`, compresi (nan se non ce n'è nessuna)."""
    idx = dollari.index
    v = dollari[(idx >= dal) & (idx <= al)]
    return float(v.mean()) if len(v) else float("nan")


@dataclass(frozen=True)
class Evento:
    simbolo: str
    nome: str
    prezzo_il: date
    giorno0: date
    scadenza: date
    meno5: date
    ingresso: date              # la chiusura della decisione d'ingresso (il −3; l'ordine all'apertura dopo)
    uscita: date | None         # la chiusura della decisione d'uscita (il +1); None: aperta alla fine
    chiusura: float             # la chiusura come scambiata del −3
    dollari: float              # lo scambiato medio dal giorno 0 al −3


def eventi(quot: Sequence[Quotazione], calendario: Sequence[date], giorni_di: Mapping[str, Sequence[date]],
           chiusure: Mapping[str, Mapping[date, float] | pd.Series], dollari: Mapping[str, pd.Series], dal: date = SCADENZA_DAL,
           al: date = SCADENZA_AL) -> tuple[list[Evento], list[tuple[Quotazione, str]]]:
    """Le quotazioni che passano i filtri all'ingresso e lo stato di ogni quotazione (uno di `STATI`, nell'ordine dei controlli). Ogni
    giorno si cerca nel `calendario` senza indici all'indietro: i 5 giorni prima del prezzo o la finestra dal −5 al +1 fuori dal
    calendario mettono fuori la quotazione («fuori dal calendario»)."""
    ev, stati, visti = [], [], set()
    for q in quot:
        gt = giorni_di.get(q.simbolo)
        if not gt:
            stati.append((q, STATI[0]))
            continue
        if not prima_nel_calendario(q.prezzo_il, calendario):
            stati.append((q, STATI[1]))
            continue
        if barre_prima(gt, q.prezzo_il, calendario):
            stati.append((q, STATI[2]))
            continue
        g0 = primo_giorno(gt, q.prezzo_il, calendario)
        if g0 is None:
            stati.append((q, STATI[3]))
            continue
        if (q.simbolo, g0) in visti:
            stati.append((q, STATI[4]))
            continue
        visti.add((q.simbolo, g0))
        sc = scadenza(g0, calendario)
        if sc is None:                                  # oltre la fine del calendario: fuori dal periodo, o fuori dal calendario
            stati.append((q, STATI[5] if g0 + SILENZIO > al else STATI[1]))
            continue
        if not dal <= sc <= al:
            stati.append((q, STATI[5]))
            continue
        finestra = intorno(sc, calendario)
        if finestra is None:
            stati.append((q, STATI[1]))
            continue
        m5, ing, usc = finestra
        ch = chiusure.get(q.simbolo, {}).get(ing)
        if ch is None or not np.isfinite(ch):
            stati.append((q, STATI[6]))
            continue
        if not ch >= PREZZO_MINIMO:
            stati.append((q, STATI[7]))
            continue
        dm = scambiato_medio(dollari[q.simbolo], g0, ing)
        if not dm >= DOLLARI_MINIMI:
            stati.append((q, STATI[8]))
            continue
        ev.append(Evento(q.simbolo, q.nome, q.prezzo_il, g0, sc, m5, ing, usc, float(ch), dm))
        stati.append((q, STATI[9]))
    return ev, stati


def controlla_calendario(calendario: Sequence[date]) -> None:
    """Il calendario dei giorni di borsa deve cominciare entro il 30 novembre 2015 e arrivare al 31 dicembre 2024: altrimenti ci si
    ferma (un calendario che parte tardi metterebbe fuori, contandole, le quotazioni del dicembre 2015)."""
    if not calendario or calendario[0] > CALENDARIO_ENTRO or calendario[-1] < FINO:
        raise SystemExit(f"prova 62 fermata: il calendario dei giorni di borsa va dal {calendario[0] if calendario else '—'} al "
                         f"{calendario[-1] if calendario else '—'}; deve cominciare entro il {CALENDARIO_ENTRO} e arrivare al {FINO}.")


def programma(ev: Iterable[Evento], massimo: int = MASSIMO) -> tuple[list[Evento], list[Evento], list[Evento], list[tuple]]:
    """Le operazioni fatte, le saltate per il tetto, le saltate perché il titolo è ancora in mano, e per ogni giorno d'ingresso
    (giorno, candidate, posti liberi, ingressi, aperte dopo)."""
    per_giorno: dict[date, list[Evento]] = {}
    for e in ev:
        per_giorno.setdefault(e.ingresso, []).append(e)
    attive: list[Evento] = []
    ops, saltati, in_mano_gia, conteggi = [], [], [], []
    for g in sorted(per_giorno):
        attive = [e for e in attive if e.uscita is None or e.uscita >= g]
        restano = sum(1 for e in attive if e.uscita is None or e.uscita > g)
        in_mano = {e.simbolo for e in attive}
        posti = max(massimo - restano, 0)
        scelti = []
        for e in sorted(per_giorno[g], key=lambda x: (-x.dollari, x.simbolo)):
            if e.simbolo in in_mano:
                in_mano_gia.append(e)
            elif len(scelti) < posti:
                scelti.append(e)
                in_mano.add(e.simbolo)
            else:
                saltati.append(e)
        ops += scelti
        attive += scelti
        conteggi.append((g, len(per_giorno[g]), posti, len(scelti), restano + len(scelti)))
    return ops, saltati, in_mano_gia, conteggi


# --- l'esecuzione nel simulatore -------------------------------------------------------------------------------------------------------
def strategia(ops: Iterable[Evento], registro: dict | None = None, quota: float = QUOTA, fondo: str = FONDO):
    """Alla chiusura dell'ingresso: comprato il titolo per `quota` del conto e venduto allo scoperto `fondo` per lo stesso valore; alla
    chiusura dell'uscita: venduto il titolo e ricomprato il suo `fondo`. Ordini a mercato per l'apertura dopo (il simulatore). Un titolo
    che il giorno dopo l'ingresso non è in mano (l'acquisto non è partito, o il simulatore lo ha chiuso perché sparito) perde la copertura
    alla chiusura dopo. `registro` conta: coperture tolte, ingressi senza prezzo, ingressi a zero azioni."""
    per_in: dict[date, list[Evento]] = {}
    per_out: dict[date, list[Evento]] = {}
    for op in ops:
        per_in.setdefault(op.ingresso, []).append(op)
        if op.uscita is not None:
            per_out.setdefault(op.uscita, []).append(op)
    reg = registro if registro is not None else {}
    for k in CONTATORI:
        reg.setdefault(k, 0)
    coperture: dict[str, tuple[int, date]] = {}          # titolo comprato → (azioni del fondo vendute con lui, giorno della decisione)

    def chiusura_di(storia: Storia, s: str, giorno: date) -> float | None:
        h = storia(s)
        if h is None or h.empty or h.index[-1] != giorno:
            return None
        p = float(h["close"].iloc[-1])
        return p if np.isfinite(p) and p > 0 else None

    def decidi(giorno: date, storia: Storia, stato: StatoConto) -> list:
        f, ordini = 0, []
        v = stato.valore()
        for s, (m, g0) in sorted(coperture.items()):
            if g0 < giorno and stato.azioni.get(s, 0.0) <= 0:
                f += m
                del coperture[s]
                reg["coperture tolte"] += 1
        for op in per_out.get(giorno, []):
            q = stato.azioni.get(op.simbolo, 0.0)
            if q > 0:
                ordini.append((op.simbolo, Ordine(-q, "mercato", etichetta="uscita")))
            if op.simbolo in coperture:
                f += coperture.pop(op.simbolo)[0]
        entrano = per_in.get(giorno, [])
        if entrano:
            p_f = chiusura_di(storia, fondo, giorno)
            for op in entrano:
                p = chiusura_di(storia, op.simbolo, giorno)
                if p is None or p_f is None:
                    reg["senza prezzo"] += 1
                    continue
                n = int(quota * v / p)
                m = int(n * p / p_f)
                if n <= 0 or m <= 0:
                    reg["zero azioni"] += 1
                    continue
                ordini.append((op.simbolo, Ordine(n, "mercato", etichetta="ingresso")))
                f -= m
                coperture[op.simbolo] = (m, giorno)
        if f:
            ordini.append((fondo, Ordine(f, "mercato", solo_riduce=f > 0, etichetta="copertura")))
        return ordini
    return decidi


def costi_di(simboli: Iterable[str], scarti: Mapping[str, float]) -> dict[str, Costi]:
    """I costi delle regole: le azioni appena quotate come la prova 27; l'IWM con metà dello scarto misurato se c'è (altrimenti 1 punto
    base), lo slittamento dello SPY della prova 58, il prestito e Interactive Brokers «fisso»."""
    out = {s: COSTI_QUOTATE for s in simboli if s != FONDO}
    out[FONDO] = Costi(mezzo_scarto=scarti[FONDO] / 2 if FONDO in scarti else MEZZO_SCARTO_FONDO, slittamento=SLITTAMENTO_FONDO,
                       prestito_annuo=PRESTITO, **IB_FISSO)
    return out


# --- le letture accanto (senza costi) ---------------------------------------------------------------------------------------------------
def entrate(esecuzioni: pd.DataFrame) -> dict[str, list[date]]:
    """I giorni in cui il simulatore ha eseguito davvero un acquisto d'ingresso, per titolo (in ordine)."""
    out: dict[str, list[date]] = {}
    if esecuzioni is None or esecuzioni.empty:
        return out
    x = esecuzioni[(esecuzioni["etichetta"] == "ingresso") & (esecuzioni["quantita"] > 0)]
    for s, g in zip(x["simbolo"], x["giorno"]):
        out.setdefault(s, []).append(g)
    return {s: sorted(v) for s, v in out.items()}


def eseguita(op: Evento, entrate_di: Mapping[str, Sequence[date]]) -> date | None:
    """Il giorno in cui l'acquisto dell'operazione è partito davvero (dopo la chiusura dell'ingresso, entro quella dell'uscita), o None."""
    g = entrate_di.get(op.simbolo, [])
    k = bisect.bisect_right(g, op.ingresso)
    return g[k] if k < len(g) and g[k] <= (op.uscita or FINO) else None


def letture(ops: Iterable[Evento], ev: Iterable[Evento], calendario: Sequence[date], prezzi: Mapping[str, tuple[dict, dict]],
            entrate_di: Mapping[str, Sequence[date]]) -> dict:
    """Il titolo meno l'IWM: con gli ordini veri (dall'apertura in cui l'acquisto è partito all'apertura dopo l'uscita) per le sole
    operazioni eseguite davvero nel simulatore (`entrate_di`: i giorni degli acquisti per titolo); dalla chiusura del −3 alla chiusura
    del +1, dalla chiusura del −5 e da quella del giorno 0 alla chiusura del −3 per tutte le quotazioni che passano i filtri. Ogni
    valore con la sua scadenza."""
    fa, fc = prezzi[FONDO]
    out = {"ordini": [], "finestra": [], "meno5": [], "da0": []}
    fuori: Counter = Counter()
    for op in ops:
        dentro = eseguita(op, entrate_di)
        if dentro is None:
            fuori["ordini: non eseguite"] += 1
            continue
        if op.uscita is None:
            fuori["ordini: aperte alla fine"] += 1
            continue
        x = relativo(prezzi.get(op.simbolo, ({}, {}))[0], fa, dentro, dopo_il(calendario, op.uscita))
        if x is None:
            fuori["ordini: senza prezzi"] += 1
        else:
            out["ordini"].append((op.scadenza, x))
    for e in ev:
        pc = prezzi.get(e.simbolo, ({}, {}))[1]
        for nome, a, b in (("finestra", e.ingresso, dopo_il(calendario, e.scadenza)), ("meno5", e.meno5, e.ingresso),
                           ("da0", e.giorno0, e.ingresso)):
            x = relativo(pc, fc, a, b)
            if x is None:
                fuori[f"{nome}: senza prezzi o oltre la fine"] += 1
            else:
                out[nome].append((e.scadenza, x))
    out["fuori"] = fuori
    return out


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    calendario: Callable[[], tuple[pd.DataFrame, dict]]                   # le righe del calendario (`quotazioni.COLONNE`) e i conteggi
    prezzi: Callable[[list[str]], tuple[dict, dict, dict, list[str]]]     # barre, chiusure rettificate, scambiato in dollari, senza
    giorni: Callable[[], list[date]]                                      # i giorni di borsa (il calendario di Alpaca)
    spy: Callable[[date, date], pd.Series]                                # tenere lo SPY


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 62 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2015-2024, ci si ferma: l'esame non si fa con i
    contanti a zero. Nella prova locale (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 10, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2015-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def calendario_vero() -> tuple[pd.DataFrame, dict]:
    try:
        return quotazioni.calendario(DAL_MESE, AL_MESE)
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata("il calendario delle quotazioni del Nasdaq", e) from e


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, dict, list[str]]:
    """Le barre al giorno di Alpaca con il simbolo di allora (fuori dal repository), le chiusure rettificate e lo scambiato in dollari
    (chiusura × volume, come scambiati) fino al 31 dicembre 2024; un titolo con un errore passeggero ferma la prova."""
    try:
        scarica(["SPY", "QQQ"])
        rimandati = scarica(simboli, TIPI["raw"], TIPI["az"], TIPI["asof"])
    except Exception as e:                              # qualsiasi errore della rete: ci si ferma
        raise fermata("Alpaca (le barre al giorno)", e) from e
    if rimandati:
        raise SystemExit(f"prova 62 fermata: errori passeggeri di Alpaca per {len(rimandati)} titoli ({', '.join(rimandati[:10])}); i file "
                         "già scaricati restano: rilanciare il lavoro.")
    barre, rett, dollari, senza = {}, {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
            if barre[s].empty:
                raise ValueError("nessuna barra")
            raw = archivio.carica(s, TIPI["raw"])
            x = pd.Series((raw["close"] * raw["volume"]).to_numpy(float), index=pd.Index(controlli.date_ny(raw.index)))
            dollari[s] = x[x.index <= FINO]
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            for d in (barre, rett, dollari):
                d.pop(s, None)
            senza.append(f"{s} ({type(e).__name__})")
    return barre, rett, dollari, senza


def giorni_di_borsa() -> list[date]:
    """I giorni di borsa del calendario di Alpaca (`alpaca.calendario`) dal 1° novembre 2015 al 31 dicembre 2024 (non le barre dello
    SPY, che in archivio partono dal 2016); senza il calendario ci si ferma. Il controllo dell'inizio e della fine: `controlla_calendario`."""
    try:
        cal = alpaca.calendario(CALENDARIO_DAL, FINO)
        giorni = sorted({d for d in cal.index if d <= FINO})
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata("il calendario dei giorni di borsa di Alpaca", e) from e
    return giorni


def fonti_vere() -> Fonti:
    return Fonti(calendario_vero, prezzi_veri, giorni_di_borsa, lambda a, b: comprare_e_tenere("SPY", a, b))


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
# le righe speciali della prova locale: (simbolo, nome, anno, mese, giorno del mese di borsa)
SPECIALI = [
    ("VUOT", "Finta Acquisition Corp", 2017, 3, 5), ("FUSI", "Finta Merger Corp II", 2018, 5, 3),
    ("SPAQ", "Finta SPAC Holdings", 2020, 9, 4), ("FINTU", "Finta Holdings Inc.", 2017, 6, 2), ("FINTW", "Finta Holdings", 2017, 6, 2),
    ("FINTR", "Finta Holdings", 2017, 6, 2), ("FIN.U", "Finta Capital Ltd", 2019, 4, 6), ("UNIT", "Finta Units Trust", 2019, 7, 8),
    ("FOND", "Finto Income Fund", 2016, 9, 6), ("ETFF", "Finto Etf Trust", 2021, 2, 9),
    ("SPAZ", "Finta Space Inc.", 2018, 10, 4), ("UNTY", "Unity Finta Inc.", 2020, 9, 15),
    ("MANC", "Senza prezzi Inc.", 2019, 2, 5), ("TARD", "In ritardo Inc.", 2019, 3, 5), ("BASS", "Prezzo basso Inc.", 2019, 5, 6),
    ("POCO", "Poco scambiata Inc.", 2019, 8, 6), ("SPAR", "Sparisce al -3 Inc.", 2022, 6, 6), ("LIQD", "Sparisce al -1 Inc.", 2022, 9, 6),
    ("BUCO", "Senza barra al -3 Inc.", 2023, 3, 6),
    ("TARD", "In ritardo Inc.", 2019, 3, 5),                                                    # una riga doppia
    *[(f"TT{i:02d}", f"Stesso giorno {i} Inc.", 2021, 3, 10) for i in range(1, 13)],           # 12 quotazioni lo stesso giorno
    ("DIEC", "Dieci dollari Inc.", 2018, 2, 5), ("DIRE", "Diretta Inc.", 2019, 6, 4), ("NOPR", "Senza prezzo Inc.", 2020, 10, 3),
    ("PRIM", "Barre prima Inc.", 2017, 9, 8), ("SPOT", "Diretta nota finta Inc.", 2018, 4, 1),
    ("FINE", "Fine del calendario Inc.", 2024, 12, 4),                                          # 6 dicembre 2024: la scadenza il 31
]
# il prezzo d'offerta e le azioni offerte delle righe speciali che li usano (le altre: un prezzo e delle azioni qualsiasi, mai 10 dollari)
OFFERTE_SPECIALI = {"DIEC": ("10.00", "5,000,000"), "DIRE": ("$25.00", "0"), "NOPR": ("", "3,000,000")}


def fonti_finte(seme: int = 62, effetto: float = 0.004) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste dal 2 novembre 2015; un calendario finto (da 2 a 9
    quotazioni al mese, di più nel 2020-2021, più le righe `SPECIALI`, con il prezzo d'offerta e le azioni offerte); prezzi a caso per ogni quotazione dal primo giorno per 40-400 giorni di borsa (poi
    il titolo sparisce), con `effetto` in più al giorno dal −2 al +1; lo scambiato a caso; l'IWM e lo SPY a caso. Nessun prezzo vero."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("2015-11-02", FINO.isoformat()) if (d.month, d.day) not in FESTE_FINTE]
    pos = {d: i for i, d in enumerate(cal)}
    per_mese: dict[tuple[int, int], list[date]] = {}
    for d in cal:
        per_mese.setdefault((d.year, d.month), []).append(d)
    righe, k = [], 0
    for m in quotazioni.mesi(DAL_MESE, AL_MESE):
        a, b = (int(x) for x in m.split("-"))
        giorni = per_mese[(a, b)]
        for _ in range(int(rng.integers(5, 12) if a in (2020, 2021) else rng.integers(2, 10))):
            s = "Q" + "".join(chr(65 + (k // 26 ** j) % 26) for j in range(3))
            righe.append((s, f"Azienda finta {k} Inc.", giorni[int(rng.integers(len(giorni)))]))
            k += 1
    for s, n, a, b, j in SPECIALI:
        righe.append((s, n, per_mese[(a, b)][j]))
    righe.append(("", "Senza simbolo Inc.", per_mese[(2018, 1)][3]))
    offerte = [OFFERTE_SPECIALI.get(s, (f"{11 + i % 15}.00", f"{(i % 9 + 1) * 1_000_000:,}")) for i, (s, _, _) in enumerate(righe)]
    df = pd.DataFrame([{"simbolo": s, "nome": n, "borsa": "NASDAQ", "prezzo_offerta": po, "azioni_offerte": ao,
                        "data": f"{d.month}/{d.day:02d}/{d.year}", "mese": f"{d:%Y-%m}", "id": str(i)}
                       for i, ((s, n, d), (po, ao)) in enumerate(zip(righe, offerte))])
    t_tutti = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal]).tz_localize("UTC")

    def serie(i0: int, i1: int, inizio: float, mu: float, sig: float, scad_i: int | None = None, salta: int | None = None):
        n = i1 - i0
        x = rng.normal(mu, sig, n)
        if scad_i is not None:
            x[max(scad_i - 2 - i0, 0):max(scad_i + 2 - i0, 0)] += effetto
        close = inizio * np.exp(np.cumsum(x))
        ap = np.r_[inizio, close[:-1]] * (1 + rng.normal(0, 0.003, n))
        idx = list(range(i0, i1))
        if salta is not None and i0 <= salta < i1:
            j = salta - i0
            close, ap, idx = np.delete(close, j), np.delete(ap, j), idx[:j] + idx[j + 1:]
        return close, ap, idx

    barre, rett, dollari = {}, {}, {}

    def aggiungi(s: str, close, ap, idx, scambiato: float, rumore: float = 0.3):
        t = t_tutti[idx]
        barre[s] = pd.DataFrame({"open": ap, "high": np.maximum(ap, close) * 1.01, "low": np.minimum(ap, close) * 0.99, "close": close,
                                 "dividendo": 0.0, "frazionamento": 1.0}, index=t)
        giorni = pd.Index([cal[i] for i in idx])
        rett[s] = pd.Series(close, index=giorni)
        dollari[s] = pd.Series(scambiato * np.exp(rng.normal(0, rumore, len(idx))), index=giorni)
    for i, (s, n, d) in enumerate(righe):
        if not s or s in barre or s == "MANC" or motivo_fuori(s, n) or s in OFFERTE_SPECIALI:
            continue
        i0 = pos[d] + (8 if s == "TARD" else -3 if s == "PRIM" else int(rng.integers(0, 2)) if s.startswith("Q") else 0)
        if i0 >= len(cal):
            continue
        sc = scadenza(cal[i0], cal)
        scad_i = pos[sc] if sc is not None else None
        vita = int(rng.integers(40, 400))
        if s in ("SPAR", "LIQD") and scad_i is not None:
            vita = scad_i - i0 + (1 - PRIMA if s == "SPAR" else 0)                  # l'ultima barra: il −3 (SPAR), il −1 (LIQD)
        i1 = min(i0 + vita, len(cal))
        inizio = 3.0 if s == "BASS" else float(rng.uniform(8, 40))
        close, ap, idx = serie(i0, i1, inizio, 0.0, 0.035, scad_i, salta=(scad_i - PRIMA) if s == "BUCO" and scad_i else None)
        scambiato = 3e5 if s == "POCO" else (2e7 + 1e6 * int(s[2:]) if s.startswith("TT") else float(np.exp(rng.normal(np.log(1.2e7), 0.8))))
        aggiungi(s, close, ap, idx, scambiato, 0.0 if s.startswith("TT") else 0.3)         # TT: la precedenza si vede
    for s, inizio, mu in ((FONDO, 120.0, 0.0003), ("SPY", 200.0, 0.0004)):
        close, ap, idx = serie(0, len(cal), inizio, mu, 0.011)
        aggiungi(s, close, ap, idx, 1e9)
    spy_ch = rett.pop("SPY")
    barre.pop("SPY")
    dollari.pop("SPY")

    def prezzi(simboli: list[str]) -> tuple[dict, dict, dict, list[str]]:
        dentro = [s for s in simboli if s in barre]
        return ({s: barre[s] for s in dentro}, {s: rett[s] for s in dentro}, {s: dollari[s] for s in dentro},
                [f"{s} (FileNotFoundError)" for s in simboli if s not in barre])

    def spy(a: date, b: date) -> pd.Series:
        return spy_ch[(spy_ch.index >= a) & (spy_ch.index <= b)].pct_change().dropna()
    info = {"mesi": len(quotazioni.mesi(DAL_MESE, AL_MESE)), "in archivio": 0, "scaricati": 0, "vuoti": [], "cartella": "(in memoria)"}
    return Fonti(lambda: (df, info), prezzi, lambda: list(cal), spy)


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima del calendario e di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    df, info_cal = f.calendario()                        # prima del calendario, poi Alpaca: senza il calendario ci si ferma prima
    if len(info_cal.get("vuoti", [])) > MASSIMO_MESI_VUOTI:
        raise SystemExit(f"prova 62 fermata: {len(info_cal['vuoti'])} mesi senza quotazioni nel calendario del Nasdaq "
                         f"({', '.join(info_cal['vuoti'][:10])}): il server rifiuta le richieste? I mesi già scaricati restano: rilanciare.")
    quot, conta = quotazioni_da(df)
    per_anno_cal = Counter(g.year for g in map(quotazioni.data_di, df["data"]) if g is not None)
    cal = sorted(d for d in f.giorni() if d <= FINO)     # il calendario di Alpaca: prima di scaricare i prezzi
    controlla_calendario(cal)
    simboli = sorted({q.simbolo for q in quot})
    barre, rett, dollari, senza = f.prezzi(simboli + [FONDO])
    if FONDO not in barre:
        raise SystemExit("prova 62 fermata: mancano i prezzi dell'IWM (la copertura)")
    giorni_di = {s: list(x.index) for s, x in rett.items()}
    chiusure = {s: pd.Series(b["close"].to_numpy(float), index=pd.Index(controlli.date_ny(b.index))) for s, b in barre.items()}
    ev, stati = eventi(quot, cal, giorni_di, chiusure, dollari)
    ops, saltati, gia, conteggi = programma(ev)
    dopo_i_5 = [q for q, st in stati if st not in STATI[:3]]
    prima_del_prezzo = {"con i prezzi": sum(1 for q in dopo_i_5 if giorni_di[q.simbolo][0] < q.prezzo_il),
                        "passano i filtri": sum(1 for e in ev if giorni_di[e.simbolo][0] < e.prezzo_il)}
    dirette = {k: sorted({x.simbolo for x in xs if DIRETTE_NOTE.get(x.simbolo) == x.prezzo_il.year})       # da leggere
               for k, xs in (("dentro", quot), ("passano i filtri", ev), ("prese", ops))}
    prezzi = {s: prezzi_rettificati(barre[s], rett[s]) for s in {e.simbolo for e in ev} | {FONDO}}
    base_dati = {"info_cal": info_cal, "conta": conta, "quotazioni": quot, "stati": stati, "eventi": ev, "ops": ops, "saltati": saltati,
                 "gia": gia, "conteggi": conteggi, "senza": [x for x in senza if not x.startswith(FONDO + " ")], "cal": cal,
                 "prima_del_prezzo": prima_del_prezzo, "per_anno_cal": per_anno_cal, "dirette": dirette}
    if not ops:
        return {**base_dati, "g": None, "letture": letture(ops, ev, cal, prezzi, {})}
    b = {s: barre[s] for s in sorted({e.simbolo for e in ops} | {FONDO})}
    base = costi_di(b, scarti_misurati(ESITO_SCARTI))
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    registri: dict[str, dict] = {nome: {} for nome, _ in varianti}
    simula = con_la_cassa(simula_conto)                 # la parte del conto in contanti di ogni giorno, senza toccare la strategia
    out = {nome: simula(b, strategia(ops, registri[nome]), {s: fn(base[s]) for s in b}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                        leva_massima=LEVA) for nome, fn in varianti}
    primo = out["costi"].esecuzioni["giorno"].min()
    zero = {k: rendimenti(v.valore[v.valore.index >= primo]) for k, v in out.items()}       # i contanti a zero (da leggere)
    g = {k: con_i_contanti(zero[k], out[k].cassa, tassi) for k in zero}                    # i contanti al tasso: l'esame
    return {**base_dati, "g": g, "zero": zero, "out": out, "registro": registri["costi"], "costi_base": base,
            "letture": letture(ops, ev, cal, prezzi, entrate(out["costi"].esecuzioni)),   # le eseguite davvero, con i costi
            "spy": f.spy(g["costi"].index.min(), g["costi"].index.max())}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> tuple[dict, dict]:
    """L'esame da sola e quello della miscela, tutto oltre i contanti (le funzioni della prova 59): l'asticella con tutte le serie del
    conto passate da `oltre_i_contanti`."""
    tutte_o = oltre(tutte, tassi)
    e = esame_da_sola(c["g"], c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    mi = esame_miscela(c["g"]["costi"], c["g"]["costi doppi"], tutte["P025_miscela"], c["spy"], tassi)
    return e, mi


# --- i risultati ------------------------------------------------------------------------------------------------------------------------
def media_t(x: Sequence[tuple[date, float]]) -> str:
    v = np.array([y for _, y in x], dtype=float)
    if len(v) == 0:
        return "nessuna quotazione"
    t = t_di(v)
    return (f"{v.mean():+.2%} per quotazione (t {t:.2f}), mediana {np.median(v):+.2%}, positive {(v > 0).mean():.0%} su {len(v)}"
            if np.isfinite(t) else f"{v.mean():+.2%} per quotazione, su {len(v)}")


def anni_e_2020(x: Sequence[tuple[date, float]]) -> str:
    """Per anno della scadenza (media e quante) e prima e dopo il 2020."""
    if not x:
        return ""
    s = pd.Series([y for _, y in x], index=[d.year for d, _ in x])
    per = s.groupby(level=0).agg(["mean", "size"])
    return (" Per anno della scadenza: " + " ".join(f"{y}: {r['mean']:+.2%} ({int(r['size'])})" for y, r in per.iterrows())
            + f". Fino al 2019: {media_t([(d, y) for d, y in x if d.year < 2020])}; dal 2020: "
            + f"{media_t([(d, y) for d, y in x if d.year >= 2020])}.")


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche senza nessuna operazione."""
    ic, co = c["info_cal"], c["conta"]
    stati = Counter(s for _, s in c["stati"])
    anni = sorted({q.prezzo_il.year for q in c["quotazioni"]} | {e.scadenza.year for e in c["eventi"]})
    q_anno = Counter(q.prezzo_il.year for q in c["quotazioni"])
    e_anno, o_anno, s_anno = (Counter(e.scadenza.year for e in c[k]) for k in ("eventi", "ops", "saltati"))
    cont = pd.DataFrame(c["conteggi"], columns=["giorno", "candidate", "posti", "ingressi", "aperte"])
    pieni = int((cont["candidate"] > cont["posti"]).sum()) if len(cont) else 0
    pp = c["prima_del_prezzo"]
    return [
        (f"* **Il calendario del Nasdaq**: mesi {ic['mesi']} ({DAL_MESE} → {AL_MESE}), già in archivio {ic['in archivio']}, scaricati "
         f"{ic['scaricati']}, senza righe prezzate {len(ic['vuoti'])}" + (f" ({', '.join(ic['vuoti'])})" if ic["vuoti"] else "")
         + f"; righe prezzate {co['righe del calendario']}, senza simbolo o senza data {co['senza simbolo o senza data']}, doppie "
         f"{co['righe doppie']}."),
        ("* **Fuori per le regole**: " + ", ".join(f"{m} {co[m]}" for m in MOTIVI_FUORI) + f"; dentro {co['dentro']} quotazioni. Poi: "
         + ", ".join(f"{s} {stati[s]}" for s in STATI) + f". Senza prezzi: {len(c['senza'])}"
         + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "") + "."),
        ("* **Le quotazioni del calendario per anno** (tutte le righe prezzate con la data, per anno del prezzo, prima di ogni esclusione; "
         "da confrontare con i totali noti): " + "; ".join(f"{y}: {n}" for y, n in sorted(c["per_anno_cal"].items())) + "."),
        (f"* **Con barre di Alpaca ancora prima dei 5 giorni prima del prezzo** (dal novembre 2015: simbolo usato prima da un'altra "
         f"azienda, o titolo già scambiato; rimaste dentro): {pp['con i prezzi']} fra le quotazioni con i prezzi, "
         f"{pp['passano i filtri']} fra quelle che passano i filtri."),
        ("* **Le quotazioni dirette note rimaste dentro** (l'elenco scritto a mano, da leggere): " + "; ".join(
            f"{k} {len(v)}" + (f" ({', '.join(v)})" if v else "") for k, v in c["dirette"].items()) + "."),
        ("* **Per anno** (quotazioni dentro per anno del prezzo; le altre per anno della scadenza): " + "; ".join(
            f"{y}: quotazioni {q_anno.get(y, 0)}, passano i filtri {e_anno.get(y, 0)}, prese {o_anno.get(y, 0)}, saltate per il tetto "
            f"{s_anno.get(y, 0)}" for y in anni) + "."),
        (f"* **Il tetto dei 10**: prese {len(c['ops'])}, saltate per il tetto {len(c['saltati'])}, saltate perché il titolo era ancora in "
         f"mano {len(c['gia'])}; giorni d'ingresso {len(cont)}, con più candidate che posti {pieni}; posizioni aperte dopo la decisione: "
         f"mediana {cont['aperte'].median() if len(cont) else 0:.0f}, massimo {cont['aperte'].max() if len(cont) else 0:.0f}; "
         f"aperte alla fine {sum(1 for e in c['ops'] if e.uscita is None)}."),
    ]


def righe_letture(c: dict) -> list[str]:
    lt = c["letture"]
    return [
        (f"* **Il titolo meno l'IWM dall'ingresso all'uscita, con gli ordini veri** (dall'apertura del −2 all'apertura del +2, senza "
         f"costi, le sole operazioni eseguite davvero nel simulatore): **{media_t(lt['ordini'])}**.{anni_e_2020(lt['ordini'])}"),
        (f"* **Lo stesso dalla chiusura del −3 alla chiusura del +1** (la finestra scritta nelle regole, tutte le quotazioni che passano i "
         f"filtri, anche le saltate per il tetto): **{media_t(lt['finestra'])}**.{anni_e_2020(lt['finestra'])}"),
        (f"* **Se il guadagno arriva prima del nostro ingresso, dalla chiusura del −5 alla chiusura del −3** (tutte le quotazioni che "
         f"passano i filtri): {media_t(lt['meno5'])}.{anni_e_2020(lt['meno5'])}"),
        (f"* **Dalla chiusura del giorno 0 alla chiusura del −3** (tutte le quotazioni che passano i filtri): {media_t(lt['da0'])}."
         f"{anni_e_2020(lt['da0'])} Fuori dalle letture: "
         + (", ".join(f"{k} {v}" for k, v in sorted(lt["fuori"].items())) or "nessuna") + "."),
    ]


def tabella(c: dict, e: dict) -> list[str]:
    g, go, ast, sp = c["g"], e["go"], e["ast"], c["spy"]
    gc = g["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    return ["| | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
            (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
             f"{tot(g['costi doppi']):+.1%} | {tot(sp):+.1%} |"),
            (f"| **1.** Sharpe annuo oltre i contanti, con i costi | **{sr(go['costi']):.2f}** (senza costi {sr(go['senza costi']):.2f}) "
             f"| {sr(e['spy_o']):.2f} |"),
            (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
             f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
             f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza "
             f"{ast['sharpe_corretto_tutti']:.2f}; t dello Sharpe {ast['t_sharpe']:.2f}) | — |"),
            f"| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | {sr(go['costi doppi']):.2f} | — |",
            (f"| **4.** Trimestri in guadagno oltre i contanti (60%) | {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) "
             "| — |"),
            (f"| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i "
             f"contanti a zero | {sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f}; {sr(c['zero']['costi']):.2f} | "
             f"{sr(sp):.2f} |"),
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def riga_miscela(mi: dict) -> str:
    return (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), "
            f"tutto oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con "
            f"la miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
            f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte "
            f"{mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel "
            f"{mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
            f"{'entra (prima il revisore)' if mi['entra'] else 'non entra'}**")


def righe_costi(c: dict) -> list[str]:
    r, gc = c["out"]["costi"], c["g"]["costi"]
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - r.valore.iloc[-1])
    cassa_media = float(pd.Series(r.cassa, dtype=float).reindex(gc.index).mean())
    es = r.esecuzioni
    return [
        (f"* **I costi pagati**: ordini {len(es)} (sull'IWM {int((es['simbolo'] == FONDO).sum())}), senza barra {r.senza_barra}, uscite "
         f"rimandate {r.uscite_rimandate}, chiusi perché spariti {len(r.liquidati)}, rifiutati {r.rifiutati}; commissioni "
         f"{r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}; in tutto, con il prestito dell'IWM, il conto finisce "
         f"{costo_tutto:,.0f} dollari sotto quello senza costi (capitale {CAPITALE:,.0f}; le cifre in dollari sono con i contanti a zero). "
         f"Nel simulatore: " + ", ".join(f"{k} {c['registro'].get(k, 0)}" for k in CONTATORI) + "."),
        (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa_media:.0%} del conto alla chiusura (la vendita "
         f"dell'IWM paga i comprati); guadagno totale con i costi {tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a "
         "zero."),
    ]


def testo_risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    gc = c["g"]["costi"]
    return [
        "# Prova 62 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p062` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P062_fine_del_silenzio_degli_analisti.md` (committate prima). Dal {gc.index.min()} al {gc.index.max()}. Il calendario delle "
         f"quotazioni del Nasdaq, i prezzi di Alpaca con il simbolo di allora (compresi i titoli spariti), {c['fonte_tassi']} (i contanti "
         f"del conto al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella "
         f"sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie "
         "salvate prima del lancio più le 2 della prova)."), "",
        ("**Le ambiguità chiuse così** (nelle regole, «Ambiguità chiuse il 4 dicembre 2026», e nel programma prima della prima "
         "esecuzione):"), "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "", riga_miscela(mi), "",
        "## Da leggere accanto (non cambiano l'esito)", "", *righe_letture(c), *righe_costi(c), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
         "famiglia «analisti» (prova 53) non l'ha mai usato. Nel conto: 2 prove (la strategia e la miscela).")]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 62 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p062` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  "`P062_fine_del_silenzio_degli_analisti.md` (committate prima). **Nessuna operazione: niente da esaminare** (da "
                  "controllare i simboli del calendario contro quelli di Alpaca)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c), *righe_letture(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(["Nessuna operazione: niente da esaminare.", *righe_dei_dati(c)[:2]]))
        return
    tassi, gc = c["tassi"], c["g"]["costi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P062_")}
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {NOME: gc, NOME_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    e, mi = esami(c, tutte, tassi)
    corto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}")]
    if finta:
        r = c["out"]["costi"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, Nasdaq e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, "
              "nessun file scritto.")
        print(f"quotazioni dentro {len(c['quotazioni'])}, passano i filtri {len(c['eventi'])}, prese {len(c['ops'])}, saltate per il "
              f"tetto {len(c['saltati'])}; ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, chiusi perché spariti {len(r.liquidati)}, "
              f"coperture tolte {c['registro']['coperture tolte']}")
        print(f"il titolo meno l'IWM con gli ordini veri: {media_t(c['letture']['ordini'])}")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e, mi, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)

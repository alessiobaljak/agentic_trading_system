"""Prova 66 — le obbligazioni del Tesoro negli ultimi giorni del mese: IEF comprato per il 98% del conto all'asta di chiusura del
quart'ultimo giorno di borsa del mese (T−3) e venduto all'asta di chiusura dell'ultimo (T) (`P066_obbligazioni_a_fine_mese.md`, regole
scritte e committate prima del calcolo; idea I91; Hartley e Schwarz, 2019; Etula, Rinne, Suominen e Vaittinen, 2020).

    python -m stock.prove.p066            # IEF, TLT e SPY di Yahoo, DTB3 di FRED: tutto in memoria (mai un prezzo nel repository)
    python -m stock.prove.p066 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La forma è quella della prova 63: le chiusure rettificate di Yahoo (`p063.fondo_yahoo`), i contanti al tasso dei buoni del Tesoro
(`p054.contanti`), due campioni (il 2016-2024 decide, dall'agosto 2002 al 2015 si legge), ogni Sharpe, il t, i trimestri e l'asticella
oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`, con tutte le serie passate da `oltre`), le tre letture accanto
(`simulatore/confronti.py`), i costi di un fondo con `Costi` e `IB_FISSO` (niente prestito: si compra soltanto). Accanto, le letture
scritte nelle regole: IEF nei 3 giorni e negli altri giorni del mese, i pezzi del periodo, l'anno per anno, TLT con la stessa regola. I
prezzi si chiedono fino al 31 dicembre 2024: il periodo chiuso non si scarica. Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import math
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import numpy as np
import pandas as pd

from stock.prove.p001 import CAPITALE, IB_FISSO, PB, QUI, carica_serie, salva_serie
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import RICERCA, contanti, dtb3, trimestri
from stock.prove.p059 import (
    esame_da_sola,
    esame_miscela,
    esito,
    oltre,
    per_anno,
    sui_giorni,
)
from stock.prove.p063 import (
    correlazione,
    fondo_yahoo,
    mese_prima,
    negli_anni,
    ultimi_del_mese,
)
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi

FONDO, ALTRO, INDICE = "IEF", "TLT", "SPY"
FONDI = (FONDO, ALTRO, INDICE)
QUOTA = 0.98                                 # il 98% del valore del conto (le prove sorelle)
GIORNI = 3                                   # tenuto nei giorni T−2, T−1 e T (lo studio, tabella 3): si compra alla chiusura di T−3
MEZZO_SCARTO_FONDO = 1 * PB                  # vedi AMBIGUITA: «metà scarto di 1 punto base» letto come 1 punto base per lato
SLITTAMENTO_FONDO = 2 * PB                   # 2 punti base per lato (come le prove 54 e 63)
AZIONI_PER_ECCESSO = True                    # vedi AMBIGUITA: le azioni delle commissioni arrotondate per eccesso
BUCO_MASSIMO = timedelta(days=10)            # vedi AMBIGUITA: un buco più lungo nel calendario di IEF o di TLT ferma il programma
COSTI = Costi(mezzo_scarto=MEZZO_SCARTO_FONDO, slittamento=SLITTAMENTO_FONDO, **IB_FISSO)
VARIANTI = (("costi", COSTI), ("costi doppi", COSTI.raddoppiati()), ("senza costi", Costi()))
SCARICA_DAL = date(2002, 7, 1)               # i prezzi dal luglio 2002 (le regole)
INGRESSO_STUDIO_ENTRO = date(2002, 7, 31)    # la chiusura d'ingresso del campione da leggere deve essere nel luglio 2002
FINO = date(2024, 12, 31)
CHIUSO_DAL = date(2025, 1, 1)
STUDIO = (date(2002, 8, 1), date(2015, 12, 31))       # dal primo mese pieno con IEF (agosto 2002): si legge
CAMPIONI = {"ricerca": RICERCA, "studio": STUDIO}
TRIMESTRI = {"ricerca": (date(2016, 1, 1), CHIUSO_DAL), "studio": (date(2002, 8, 1), date(2016, 1, 1))}
TITOLI = {"ricerca": "2016-2024 (decide)", "studio": "agosto 2002-2015 (gli anni dello studio: si legge)"}
ORA_DELL_INDICE = date(2021, 1, 14)          # dal 14 gennaio 2021 l'ora di riferimento degli indici Bloomberg è le 16:00
PEZZI = (("2016-2018 (dentro il campione dello studio)", date(2016, 1, 1), date(2018, 12, 31)),
         ("2019-2024 (dopo lo studio)", date(2019, 1, 1), date(2024, 12, 31)),
         ("2016 – 13 gennaio 2021 (prima dell'ora dell'indice alle 16:00)", date(2016, 1, 1), ORA_DELL_INDICE - timedelta(days=1)),
         ("14 gennaio 2021 – 2024 (dopo)", ORA_DELL_INDICE, date(2024, 12, 31)),
         ("2022 (il crollo delle obbligazioni)", date(2022, 1, 1), date(2022, 12, 31)))
SERIE, SERIE_MISCELA = "P066_obbligazioni_fine_mese", "P066_miscela"
RISULTATI = QUI / "P066_risultati.md"
AMBIGUITA = [
    ("* **I dati**: le chiusure di Yahoo di IEF, TLT e SPY dal 1° luglio 2002 al 31 dicembre 2024 (`p063.fondo_yahoo`, che chiede dal "
     "giugno 2000: i giorni prima del luglio 2002 si tagliano appena letti; niente del periodo chiuso). I rendimenti sono quelli della "
     "chiusura rettificata per dividendi e frazionamenti; la chiusura come scambiata serve solo a contare le azioni delle commissioni. Le "
     "cedole mensili stanno nella rettificata: il conto le riceve solo se tiene il fondo il giorno dello stacco."),
    ("* **Il calendario** sono i giorni con la chiusura di IEF (tutte e due, rettificata e come scambiata); le righe senza prezzo che "
     "arrivano al programma escono e si contano (`yahoo.prezzi` ne toglie già alcune prima: per questo il calendario di IEF si confronta "
     "con quello dello SPY, e un giorno di borsa dello SPY che manca a IEF negli ultimi 4 giorni di borsa di un mese ferma il programma, "
     "perché sposterebbe T o T−3; gli altri si contano nei risultati). Un buco di più di 10 giorni di calendario nei giorni di IEF o di TLT, una chiusura d'ingresso che manca, un fondo che "
     "non copre dal luglio 2002 (entro il 31 luglio) al 31 dicembre 2024 (l'ultimo giorno deve essere quello), un prezzo non positivo o un giorno doppio fermano il programma, come "
     "FRED che non risponde: l'esame non si fa con dati monchi. Lo SPY si prende sugli stessi giorni (`p059.sui_giorni`): un giorno senza "
     "il suo rendimento esce dal confronto."),
    ("* **T e T−3, e nessuno sguardo nel futuro**: T è l'ultimo giorno del mese nel calendario (`p063.ultimi_del_mese`: l'ultimo giorno "
     "dei dati conta solo se nel suo mese non restano giorni feriali); T−3 è il quarto giorno contando all'indietro da T, T compreso, nello "
     "stesso calendario. La decisione di comprare alla chiusura di T−3 usa **solo il calendario, mai un prezzo**: nella realtà l'ultimo "
     "giorno di borsa del mese è noto in anticipo dal calendario della borsa (le feste sono fissate prima). Solo una chiusura imprevista "
     "negli ultimi quattro giorni di un mese sposta T−3 rispetto a quello che allora si sapeva: l'uragano Sandy (29 e 30 ottobre 2012, "
     "dentro l'agosto 2002-2015 che si legge e basta): se i dati non hanno quei due giorni, il programma compra alla chiusura del 24 "
     "ottobre invece che del 26. Nel 2016-2024 l'unica chiusura imprevista (il 5 dicembre 2018, il lutto per Bush) cade a inizio mese. "
     "I giorni a orario ridotto (chiusura alle 13) sono giorni di borsa come gli altri."),
    ("* **Il primo mese pieno** è agosto 2002, come scritto: la chiusura dell'ultimo giorno di borsa di luglio 2002 è l'inizio del conto "
     "del campione da leggere. Se non è nel luglio 2002 il programma si ferma, invece di spostare il campione."),
    ("* **L'inizio dei campioni**: ogni campione ha un conto suo, di 100'000 dollari in contanti alla chiusura dell'ultimo giorno di borsa "
     "prima del primo giorno (deve essere nel mese prima: il 31 luglio 2002; il 31 dicembre 2015); i rendimenti contano dal primo giorno. "
     "Si comprano solo le finestre intere dentro il campione (T−3 e T tutti e due dentro): il primo acquisto è a T−3 di agosto 2002 e di "
     "gennaio 2016, l'ultima vendita è il 31 dicembre 2015 e il 31 dicembre 2024."),
    ("* **Il conto**: alla chiusura di T−3 la parte in IEF diventa il 98% del valore del conto a quella chiusura, prima dei costi; i costi "
     "escono dai contanti, quindi subito dopo la parte è di poco sopra il 98%. Fra T−3 e T la parte segue la rettificata, senza riportarla "
     "al 98% ogni giorno; alla chiusura di T si vende tutto. Il rendimento di un giorno è il valore del conto alla chiusura (dopo i costi) "
     "diviso quello della chiusura prima: il costo d'acquisto sta nel giorno T−3, quello di vendita nel giorno T."),
    ("* **I costi**, all'asta di chiusura, per lato (all'acquisto e alla vendita), sui dollari scambiati: metà dello scarto di 1 punto "
     "base (letto come 1 punto base per lato, come la prova 63: la lettura più prudente) e slittamento di 2 punti base; Interactive Brokers "
     "«fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni = dollari scambiati diviso la chiusura "
     "come scambiata, **arrotondate per eccesso**, con il conto delle prove (100'000 dollari all'inizio di ogni campione, poi quello che "
     "vale). Niente prestito: si compra soltanto. I costi doppi raddoppiano tutto (`Costi.raddoppiati`); senza costi: niente scarto, "
     "slittamento e commissioni."),
    ("* **I contanti al tasso dei buoni del Tesoro**: ogni giorno i contanti alla chiusura prima (tutto il conto fuori dalle finestre, "
     "circa il 2% dentro) per il DTB3 del giorno prima /360 per i giorni di calendario (`p054.contanti`), in tutte e tre le versioni. "
     "Senza FRED il programma si ferma, prima di Yahoo."),
    ("* **Oltre i contanti** (come le prove 59-65, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui "
     "rendimenti meno i contanti dello stesso giorno; le correlazioni (con la miscela e con lo SPY) restano sui rendimenti con i costi. La "
     "serie salvata è quella con i costi e i contanti al tasso, sul 2016-2024."),
    ("* **L'asticella**: le due serie della prova (la strategia e la miscela nuova) si calcolano prima dell'esame; ogni asticella usa lo "
     "stesso conto, cioè le serie salvate prima del lancio (senza le `P066_` di un lancio di prima) più le due della prova, anche per "
     "l'agosto 2002-2015. La soglia è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto il valore con tutti i gruppi."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` dal primo giorno del mese del primo giorno del campione (gennaio 2016; agosto "
     "2002) alla fine del campione, che cominciano dal primo giorno della serie in poi (`p054.trimestri`)."),
    ("* **IEF nei 3 giorni e negli altri giorni del mese** (da leggere): per ogni mese con la finestra intera nel campione, IEF intero (la "
     "rettificata, non il 98% del conto), prima dei costi, dalla chiusura di T−3 a quella di T, meno i contanti degli stessi giorni "
     "(composti); gli altri giorni del mese sono dalla chiusura di T del mese prima (per il primo mese, la chiusura d'inizio del conto, "
     "che è lo stesso giorno) a quella di T−3, nello stesso modo. Per ciascuno: la media dei mesi, il t (media diviso il suo errore, "
     "`p032.t_di`) e la quota dei mesi in guadagno; accanto la media al giorno, perché gli altri giorni sono circa 18 e non 3."),
    ("* **I pezzi**: il 2016-2018 contro il 2019-2024 e prima contro dal 14 gennaio 2021: i mesi di IEF secondo il loro T, i giorni della "
     "strategia e dello SPY secondo la data (nessuna finestra attraversa un taglio). Il 2022 e l'anno per anno come anni di calendario."),
    ("* **TLT con la stessa regola** (da leggere): lo stesso conto, con le stesse finestre (dal calendario di IEF), gli stessi costi e "
     "contanti, con TLT al posto di IEF; un giorno di IEF senza la chiusura di TLT prende quella prima (i giorni si contano nei dati). Si "
     "legge e basta: niente asticella, non conta nel conto delle prove, non decide. Lo stesso per i due campioni."),
    ("* **IEF tenuto sempre** (da leggere): `METODO.md`, sezione 1, chiede di confrontare una strategia anche con chi compra e tiene "
     "gli stessi titoli; l'esame scritto nelle regole non lo prevede, quindi si legge e basta: IEF comprato e tenuto in tutti e due i "
     "campioni, oltre i contanti, senza costi."),
    ("* **Le letture accanto**: le tre di `confronti.righe` contro lo SPY (oltre i contanti), per tutti e due i campioni; la correlazione "
     "con lo SPY sui giorni in comune. L'agosto 2002-2015 si legge con lo stesso esame; l'esame della miscela lì non si può fare (la "
     "miscela della prova 25 parte nel novembre 2016)."),
]


# --- il calendario e il conto (senza rete) -----------------------------------------------------------------------------------------------
def finestre_del_mese(cal: Sequence[date]) -> list[tuple[date, date]]:
    """Per ogni mese chiuso nel calendario la coppia (T−3, T): T l'ultimo giorno del mese (`ultimi_del_mese`), T−3 il quarto giorno
    contando all'indietro da T, T compreso. Usa solo le date del calendario, nessun prezzo. Un mese con meno di 4 giorni nei dati (il
    primo dei dati) non ha finestra."""
    ultimi = ultimi_del_mese(cal)
    out = []
    for k, g in enumerate(cal):
        if g in ultimi and k >= GIORNI:
            e = cal[k - GIORNI]
            if (e.year, e.month) == (g.year, g.month):
                out.append((e, g))
    return out


def giorni_spy_senza_ief(cal: Sequence[date], giorni_spy) -> list[tuple[date, bool]]:
    """I giorni di borsa dello SPY (dal primo all'ultimo giorno di IEF) che mancano nel calendario di IEF, ciascuno con un sì se cade
    negli ultimi 4 giorni di borsa del suo mese nel calendario dello SPY (lì sposterebbe T o T−3). Yahoo toglie le righe vuote prima che
    il programma le veda: il confronto con lo SPY le ritrova."""
    if not cal:
        return []
    spy = sorted(d for d in giorni_spy if cal[0] <= d <= cal[-1])
    fine, ultimi = set(), ultimi_del_mese(spy)
    for k, d in enumerate(spy):
        if d in ultimi:
            fine |= {x for x in spy[max(0, k - GIORNI):k + 1] if (x.year, x.month) == (d.year, d.month)}
    dentro = set(cal)
    return [(d, d in fine) for d in spy if d not in dentro]


def costo(dollari: float, prezzo: float, costi: Costi, reg: dict) -> float:
    """Scarto, slittamento e commissioni di una compravendita all'asta di chiusura di `dollari` (le azioni dalla chiusura come
    scambiata, per eccesso)."""
    if dollari <= 0:
        return 0.0
    n = math.ceil(dollari / prezzo) if AZIONI_PER_ECCESSO else int(dollari / prezzo)
    comm, sc = costi.commissione(n, prezzo), dollari * (costi.mezzo_scarto + costi.slittamento)
    reg["commissioni"] += comm
    reg["scarto"] += sc
    return comm + sc


def conto(cal: Sequence[date], rett: Mapping[date, float], scambiate: Mapping[date, float], cassa: pd.Series, costi: Costi,
          finestre: Sequence[tuple[date, date]]) -> dict:
    """Il conto in dollari dalla chiusura di `cal[0]` (tutto in contanti) a quella dell'ultimo giorno: ogni giorno la parte nel fondo
    segue la chiusura rettificata e i contanti della chiusura prima rendono `cassa`; alla chiusura di ogni T−3 delle `finestre` la parte
    diventa `QUOTA` del valore del conto, alla chiusura di T si vende tutto, con scarto, slittamento e commissioni sui dollari scambiati. I
    rendimenti da `cal[1]`."""
    entrate, uscite = {e for e, _ in finestre}, {u for _, u in finestre}
    c, parte, base = CAPITALE, 0.0, CAPITALE
    reg = {"commissioni": 0.0, "scarto": 0.0, "interessi": 0.0, "acquisti": 0, "vendite": 0, "giorni_dentro": 0}
    rendimenti, posizioni = {}, {}
    for k, g in enumerate(cal):
        if k > 0:
            p = cal[k - 1]
            interesse = c * float(cassa.loc[g])
            if parte > 0:
                parte *= rett[g] / rett[p]
                reg["giorni_dentro"] += 1
            c += interesse
            reg["interessi"] += interesse
        if g in uscite and parte > 0:
            spesa = costo(parte, float(scambiate[g]), costi, reg)
            c += parte - spesa
            parte = 0.0
            reg["vendite"] += 1
        if g in entrate and k > 0:
            v = c + parte
            obiettivo = QUOTA * v
            d = obiettivo - parte
            spesa = costo(abs(d), float(scambiate[g]), costi, reg)
            c -= d + spesa
            parte = obiettivo
            reg["acquisti"] += 1
        valore = c + parte
        if k > 0:
            rendimenti[g] = valore / base - 1
        base = valore
        posizioni[g] = (parte, c, valore)
    return {"rendimenti": pd.Series(rendimenti, dtype=float), "registro": reg,
            "posizioni": pd.DataFrame.from_dict(posizioni, orient="index", columns=["fondo", "contanti", "valore"])}


def lettura_mesi(rett: Mapping[date, float], cal: Sequence[date], cassa: pd.Series,
                 finestre: Sequence[tuple[date, date]]) -> dict:
    """Il fondo intero, prima dei costi, oltre i contanti degli stessi giorni (composti): per ogni finestra (T−3, T) il rendimento nei 3
    giorni e negli altri giorni del mese (dalla chiusura di T del mese prima, o di `cal[0]`, a quella di T−3); poi i rendimenti di ogni
    giorno oltre i contanti, con chi sta nei 3 giorni."""
    r = pd.Series([float(rett[d]) for d in cal], index=list(cal))
    ci = pd.Series(np.cumprod([1.0, *(1 + cassa.reindex(cal[1:]).to_numpy(float))]), index=list(cal))
    pos = {d: k for k, d in enumerate(cal)}
    mesi, prima, dentro = {}, cal[0], set()
    for e, u in finestre:
        mesi[u] = {"dentro": r[u] / r[e] - ci[u] / ci[e], "fuori": r[e] / r[prima] - ci[e] / ci[prima],
                   "giorni_fuori": pos[e] - pos[prima]}
        dentro |= set(cal[pos[e] + 1:pos[u] + 1])
        prima = u
    giorni = (r.pct_change() - cassa.reindex(cal)).iloc[1:]
    nei_tre = pd.Series([d in dentro for d in giorni.index], index=giorni.index)
    return {"mesi": pd.DataFrame.from_dict(mesi, orient="index", columns=["dentro", "fuori", "giorni_fuori"]), "giorni": giorni,
            "nei_tre": nei_tre}


def riassunto(x: pd.Series) -> dict:
    x = x.dropna()
    return {"media": float(x.mean()) if len(x) else float("nan"), "t": t_di(x.to_numpy(float)),
            "quota": float((x > 0).mean()) if len(x) else float("nan"), "n": len(x)}


def campione(p: dict, tassi: pd.Series, dal: date, al: date) -> dict:
    """Un campione: il conto che parte in contanti alla chiusura dell'ultimo giorno di IEF prima di `dal` (deve essere nel mese prima,
    altrimenti ci si ferma), le finestre intere dentro il campione, le tre versioni dei costi per IEF e per TLT, le letture dei 3 giorni e
    lo SPY sugli stessi giorni."""
    tutto = p["cal"]
    dentro = [d for d in tutto if dal <= d <= al]
    prima = [d for d in tutto if d < dal]
    if not dentro or not prima or (prima[-1].year, prima[-1].month) != mese_prima(dentro[0]):
        raise SystemExit(f"prova 66 fermata: manca la chiusura d'inizio del campione dal {dal} (l'ultimo giorno di IEF prima del primo "
                         f"giorno: {prima[-1] if prima else 'nessuno'}). L'esame non si fa senza: controllare i dati di Yahoo e rilanciare.")
    ingresso = prima[-1]
    cal = [ingresso, *dentro]
    if any(not np.isfinite(p["rett"][ALTRO].get(d, np.nan)) for d in cal):
        raise SystemExit(f"prova 66 fermata: TLT non ha una chiusura nel campione dal {dal} nemmeno prendendo quella prima: i dati di "
                         "Yahoo non sono completi. Rilanciare quando la fonte risponde.")
    fin = [(e, u) for e, u in p["finestre"] if dal <= e and u <= al]
    cassa = contanti(cal, tassi)
    fondi = {}
    for s in (FONDO, ALTRO):
        out = {nome: conto(cal, p["rett"][s], p["scambiate"][s], cassa, c, fin) for nome, c in VARIANTI}
        fondi[s] = {"g": {k: o["rendimenti"] for k, o in out.items()}, "registro": {k: o["registro"] for k, o in out.items()},
                    "posizioni": {k: o["posizioni"] for k, o in out.items()},
                    "letture": lettura_mesi(p["rett"][s], cal, cassa, fin)}
    spy = sui_giorni(p["rett_serie"][INDICE], cal)[0]
    ief_sempre = sui_giorni(p["rett_serie"][FONDO], cal)[0]
    return {"ief_sempre": ief_sempre, "g": fondi[FONDO]["g"], "registro": fondi[FONDO]["registro"], "posizioni": fondi[FONDO]["posizioni"],
            "letture": fondi[FONDO]["letture"], "tlt": fondi[ALTRO], "spy": spy, "cal": cal, "ingresso": ingresso,
            "finestre": fin, "cassa": cassa.reindex(dentro), "dal": dal, "al": al,
            "spy_senza": [d for d in dentro if d not in spy.index],
            "tlt_riempiti": [d for d in cal if d in p["tlt_riempiti"]]}


# --- le fonti dei dati e le fermate ---------------------------------------------------------------------------------------------------
def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 66 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte, come `p063.tassi_dei_buoni` ma con le date e il nome di questa prova; senza
    FRED, o se non copre dal luglio 2002 alla fine del 2024, ci si ferma. Nella prova locale (`finta`) un DTB3 finto al 2% fisso."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > SCARICA_DAL or t.index.max() < FINO - BUCO_MASSIMO:
            raise ValueError(f"il DTB3 non copre il 2002-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def carica_fondi(fonte: Callable[[str], pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict[str, int]]:
    """I tre fondi, nell'ordine IEF, TLT, SPY, dal luglio 2002 al dicembre 2024; le righe senza prezzo escono e si contano. Ci si ferma se
    un fondo non risponde, non copre dal luglio 2002 (entro il 31 luglio) al 31 dicembre 2024 (l'ultimo giorno deve essere quello: la
    finestra di dicembre 2024 non sparisce), ha un giorno doppio o un prezzo non positivo."""
    out, tolti = {}, {}
    for s in FONDI:
        try:
            x = fonte(s)
            x = x[[SCARICA_DAL <= d <= FINO for d in x.index]].sort_index()
            if x.index.duplicated().any():
                raise ValueError("giorni doppi nel file")
            ok = np.isfinite(x["rettificata"].to_numpy(float)) & np.isfinite(x["scambiata"].to_numpy(float))
            tolti[s] = int((~ok).sum())
            x = x[ok]
            if x.empty or x.index.min() > INGRESSO_STUDIO_ENTRO or x.index.max() != FINO:
                raise ValueError(f"non copre dal luglio 2002 al dicembre 2024 (dal {x.index.min() if len(x) else '—'} al "
                                 f"{x.index.max() if len(x) else '—'})")
            if (x[["rettificata", "scambiata"]].to_numpy(float) <= 0).any():
                raise ValueError("prezzi non positivi")
        except Exception as e:                          # qualsiasi errore della rete o del file: ci si ferma
            raise fermata(f"{s} di Yahoo", e) from e
        out[s] = x
    return out, tolti


def prepara(dati: Mapping[str, pd.DataFrame], tolti: Mapping[str, int]) -> dict:
    """Il calendario di IEF (ci si ferma se lui o TLT hanno un buco più lungo di `BUCO_MASSIMO`), le finestre (T−3, T), le chiusure di
    IEF e di TLT sui giorni di IEF (TLT con la chiusura prima nei giorni che gli mancano) e i conteggi."""
    cal = sorted(dati[FONDO].index)
    for s in (FONDO, ALTRO):
        giorni = sorted(dati[s].index)
        buchi = [(a, b) for a, b in pairwise(giorni) if b - a > BUCO_MASSIMO]
        if buchi:
            raise SystemExit(f"prova 66 fermata: nei giorni di {s} ci sono {len(buchi)} buchi di più di {BUCO_MASSIMO.days} giorni (il "
                             f"primo dal {buchi[0][0]} al {buchi[0][1]}): i dati di Yahoo non sono completi. L'esame non si fa senza: "
                             "rilanciare quando la fonte risponde.")
    mancanti = giorni_spy_senza_ief(cal, dati[INDICE].index)
    vicini = [d for d, fine in mancanti if fine]
    if vicini:
        raise SystemExit(f"prova 66 fermata: IEF non ha {len(vicini)} giorni di borsa dello SPY negli ultimi 4 giorni di un mese (il primo "
                         f"il {vicini[0]}): T e T−3 si sposterebbero senza dirlo. L'esame non si fa con il calendario sbagliato: "
                         "controllare i dati di Yahoo e rilanciare.")
    rett, scambiate = {}, {}
    for s in (FONDO, ALTRO):
        x = dati[s].reindex(cal).ffill()
        rett[s] = dict(zip(cal, x["rettificata"].to_numpy(float)))
        scambiate[s] = dict(zip(cal, x["scambiata"].to_numpy(float)))
    altro = set(dati[ALTRO].index)
    return {"cal": cal, "finestre": finestre_del_mese(cal), "rett": rett, "scambiate": scambiate,
            "rett_serie": {s: x["rettificata"].astype(float) for s, x in dati.items()},
            "tlt_riempiti": {d for d in cal if d not in altro}, "tolti": dict(tolti), "spy_senza_ief": [d for d, _ in mancanti],
            "storia": {s: (x.index.min(), x.index.max(), len(x)) for s, x in dati.items()}}


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
INIZIO_FONDI_FINTO = date(2002, 7, 30)       # come IEF e TLT su Yahoo: due giorni di luglio 2002, poi il primo mese pieno
SENZA_TLT_FINTO = date(2010, 3, 15)          # un giorno che nei dati finti manca nel file di TLT
SENZA_PREZZO_FINTO = date(2005, 5, 5)        # una rettificata vuota nel file finto di IEF


def fondi_finti(seme: int = 66, effetto: float = 0.0008) -> dict[str, pd.DataFrame]:
    """Solo per la prova locale e i test, senza rete: giorni feriali dal luglio 2002 senza tre feste (IEF e TLT dal 30 luglio), i fondi a
    caso (le obbligazioni contro le azioni), `effetto` al giorno in più su IEF (una volta e mezza su TLT) nei 3 giorni di fine mese; le
    chiusure come scambiate senza la rettifica delle cedole (3% l'anno); un giorno senza TLT e una rettificata vuota di IEF."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range(SCARICA_DAL.isoformat(), FINO.isoformat()) if (d.month, d.day) not in FESTE_FINTE]
    n = len(cal)
    tasso = rng.normal(0.0, 0.004, n)
    spy = rng.normal(0.0003, 0.011, n) - 0.5 * tasso
    nei = np.zeros(n)
    pos = {d: k for k, d in enumerate(cal)}
    for e, u in finestre_del_mese(cal):
        nei[pos[e] + 1:pos[u] + 1] = 1.0
    r = {FONDO: 0.0001 + tasso + effetto * nei, ALTRO: 0.00015 + 1.8 * tasso + rng.normal(0.0, 0.003, n) + 1.5 * effetto * nei,
         INDICE: spy}
    cedole = np.exp(0.03 / 252 * np.arange(n)[::-1])
    out = {}
    for k, (s, x) in enumerate(r.items()):
        x = x.copy()
        x[0] = 0.0
        rett = (80.0 + 20.0 * k) * np.exp(np.cumsum(x))
        df = pd.DataFrame({"scambiata": rett * (cedole if s != INDICE else 1.0), "rettificata": rett}, index=pd.Index(cal))
        if s != INDICE:
            df = df[df.index >= INIZIO_FONDI_FINTO]
        if s == ALTRO:
            df = df.drop(SENZA_TLT_FINTO)
        if s == FONDO:
            df.loc[SENZA_PREZZO_FINTO, "rettificata"] = np.nan
        out[s] = df
    return out


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)            # prima FRED: senza ci si ferma prima di Yahoo
    if finta:
        finti = fondi_finti()
        fonte = finti.__getitem__
    else:
        fonte = fondo_yahoo
    dati, tolti = carica_fondi(fonte)
    return {**calcola_con(dati, tolti, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(dati: Mapping[str, pd.DataFrame], tolti: Mapping[str, int], tassi: pd.Series) -> dict:
    p = prepara(dati, tolti)
    return {"campioni": {nome: campione(p, tassi, dal, al) for nome, (dal, al) in CAMPIONI.items()}, "dati": p}


def serie_nuove(c: dict, miscela: pd.Series) -> dict[str, pd.Series]:
    """Le due serie della prova: la strategia (con i costi e i contanti al tasso, sul 2016-2024) e la miscela nuova (3/4 la miscela della
    prova 25, 1/4 la strategia, sui giorni in comune)."""
    gc = c["campioni"]["ricerca"]["g"]["costi"]
    comuni = miscela.index.intersection(gc.index)
    return {SERIE: gc, SERIE_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> dict:
    """L'esame da sola dei due campioni e quello della miscela del 2016-2024, tutto oltre i contanti, con lo stesso conto delle serie
    (`tutte`, passate da `oltre`); TLT si legge oltre i contanti, senza asticella."""
    tutte_o = oltre(tutte, tassi)
    for nome, camp in c["campioni"].items():
        camp["e"] = esame_da_sola(camp["g"], camp["spy"], tutte_o, tassi, *TRIMESTRI[nome])
        go = oltre(camp["tlt"]["g"], tassi)
        q = trimestri(go["costi"], *TRIMESTRI[nome])
        camp["tlt"]["e"] = {"go": go, "q": q, "quota": sum(x > 0 for x in q) / len(q) if q else float("nan"),
                            "t": asticella.sharpe(go["costi"]) * math.sqrt(len(go["costi"]))}
    for camp in c["campioni"].values():
        camp["ief_sempre_o"] = oltre({"x": camp["ief_sempre"]}, tassi)["x"]
    ric = c["campioni"]["ricerca"]
    c["mi"] = esame_miscela(ric["g"]["costi"], ric["g"]["costi doppi"], tutte["P025_miscela"], ric["spy"], tassi)
    return tutte_o


# --- le letture e i testi --------------------------------------------------------------------------------------------------------------
def nel_periodo(x: pd.Series, dal: date, al: date) -> pd.Series:
    return x[(x.index >= dal) & (x.index <= al)]


def tabella(camp: dict, titolo: str) -> list[str]:
    g, e, sp = camp["g"], camp["e"], camp["spy"]
    go, ast, gc = e["go"], e["ast"], g["costi"]
    reg = camp["registro"]["costi"]
    costo_anno = (g["senza costi"].mean() - gc.mean()) * 252
    return [f"| {titolo} | La strategia | Tenere lo SPY |", "|---|---|---|",
            (f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}; il conto parte in contanti alla chiusura del "
             f"{camp['ingresso']}) | {len(sp)} |"),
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
            (f"| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | "
             f"{sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f} | {sr(sp):.2f} |"),
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            f"| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | {correlazione(gc, sp):.2f} | — |",
            (f"| Finestre (acquisti a T−3, vendite a T); giorni in IEF | {reg['acquisti']}, {reg['vendite']}; {reg['giorni_dentro']} | "
             "— |"),
            (f"| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | {reg['commissioni']:,.0f} $; "
             f"{reg['scarto']:,.0f} $; {costo_anno:.2%} | — |"),
            f"| Interessi dei contanti (con 100'000 dollari all'inizio) | {reg['interessi']:,.0f} $ | — |",
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def riga_mesi(nome: str, letture: dict) -> str:
    """Il fondo nei 3 giorni e negli altri giorni del mese di un campione, oltre i contanti, prima dei costi: media, t e quota dei mesi in
    guadagno, con la media al giorno."""
    m, gi, nt = letture["mesi"], letture["giorni"], letture["nei_tre"]
    a, b = riassunto(m["dentro"]), riassunto(m["fuori"])
    return (f"* **{nome}** ({a['n']} mesi): nei 3 giorni **{a['media']:+.3%} al mese** oltre i contanti (t **{a['t']:.2f}**, mesi in "
            f"guadagno {a['quota']:.0%}; al giorno {gi[nt].mean() / PB:+.2f} punti base); negli altri giorni del mese {b['media']:+.3%} "
            f"al mese (t {b['t']:.2f}, mesi in guadagno {b['quota']:.0%}; al giorno {gi[~nt].mean() / PB:+.2f} punti base).")


def righe_tre_giorni(c: dict) -> list[str]:
    out = []
    for nome, camp in c["campioni"].items():
        out.append(riga_mesi(f"IEF, {TITOLI[nome]}", camp["letture"]))
        out.append(riga_mesi(f"TLT, {TITOLI[nome]}", camp["tlt"]["letture"]))
    return out


def righe_pezzi(camp: dict) -> list[str]:
    """I pezzi del 2016-2024: IEF nei 3 giorni (i mesi per il loro T), la strategia con i costi e lo SPY oltre i contanti."""
    gc, sp, go, so = camp["g"]["costi"], camp["spy"], camp["e"]["go"]["costi"], camp["e"]["spy_o"]
    mesi = camp["letture"]["mesi"]
    out = []
    for nome, dal, al in PEZZI:
        m = mesi.loc[[dal <= u <= al for u in mesi.index]]
        a, b = riassunto(m["dentro"]), riassunto(m["fuori"])
        x = nel_periodo(gc, dal, al)
        out.append(f"* **{nome}**: IEF nei 3 giorni {a['media']:+.3%} al mese (t {a['t']:.2f}, mesi in guadagno {a['quota']:.0%} di "
                   f"{a['n']}; negli altri giorni {b['media']:+.3%}, t {b['t']:.2f}); la strategia {tot(x):+.1%} (Sharpe oltre i "
                   f"contanti {sr(nel_periodo(go, dal, al)):.2f}, perdita massima {dd(x):.1%}), lo SPY {tot(nel_periodo(sp, dal, al)):+.1%} "
                   f"({sr(nel_periodo(so, dal, al)):.2f}).")
    return out


def tabella_anni(camp: dict) -> list[str]:
    """L'anno per anno: la strategia (con i costi, e lo Sharpe oltre i contanti), IEF nei 3 giorni, TLT con la stessa regola, lo SPY."""
    gc, go, sp = camp["g"]["costi"], camp["e"]["go"]["costi"], camp["spy"]
    tc = camp["tlt"]["g"]["costi"]
    anni, anni_spy, anni_tlt = per_anno(gc), per_anno(sp), per_anno(tc)
    mesi = camp["letture"]["mesi"]
    out = [("| Anno | La strategia (con i costi) | Sharpe oltre i contanti | IEF nei 3 giorni oltre i contanti: media dei mesi (in "
            "guadagno) | TLT, stessa regola | Lo SPY |"), "|---|---|---|---|---|---|"]
    for y in anni.index:
        m = mesi.loc[[u.year == y for u in mesi.index], "dentro"]
        out.append(f"| {y} | {anni[y]:+.1%} | {sr(negli_anni(go, {y})):.2f} | {m.mean():+.3%} ({int((m > 0).sum())} su {len(m)}) | "
                   f"{anni_tlt.get(y, float('nan')):+.1%} | {anni_spy.get(y, float('nan')):+.1%} |")
    return out


def righe_tlt(c: dict) -> list[str]:
    out = []
    for nome, camp in c["campioni"].items():
        t, ief = camp["tlt"], camp["g"]["costi"]
        g, e = t["g"], t["e"]
        out.append(f"* **TLT con la stessa regola, {TITOLI[nome]}**: Sharpe oltre i contanti con i costi **{sr(e['go']['costi']):.2f}** "
                   f"(senza costi {sr(e['go']['senza costi']):.2f}, costi doppi {sr(e['go']['costi doppi']):.2f}; t {e['t']:.2f}); "
                   f"trimestri in guadagno {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}); guadagno totale "
                   f"{tot(g['costi']):+.1%}, perdita massima {dd(g['costi']):.1%}; correlazione con la strategia su IEF "
                   f"{correlazione(g['costi'], ief):.2f}.")
    return out


def righe_ief_sempre(c: dict) -> list[str]:
    """IEF comprato e tenuto sempre (`METODO.md`, sezione 1: il confronto con chi tiene gli stessi titoli), oltre i contanti."""
    out = []
    for nome, camp in c["campioni"].items():
        x, o = camp["ief_sempre"], camp["ief_sempre_o"]
        gc, go = camp["g"]["costi"], camp["e"]["go"]["costi"]
        out.append(f"* **IEF tenuto sempre, {TITOLI[nome]}**: Sharpe oltre i contanti **{sr(o):.2f}** contro {sr(go):.2f} della "
                   f"strategia con i costi; guadagno totale {tot(x):+.1%} (la strategia {tot(gc):+.1%}), perdita massima {dd(x):.1%} "
                   f"(la strategia {dd(gc):.1%}); correlazione con la strategia {correlazione(gc, x):.2f}.")
    return out


def riga_miscela(mi: dict) -> str:
    return (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), "
            f"tutto oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con "
            f"la miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
            f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte "
            f"{mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel "
            f"{mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
            f"{'entra (prima il revisore)' if mi['entra'] else 'non entra'}**")


def righe_dei_dati(c: dict) -> list[str]:
    p = c["dati"]
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    giorni = ", ".join(f"{s} {a} → {b} ({n} giorni)" for s, (a, b, n) in p["storia"].items())
    riempiti = sorted(p["tlt_riempiti"])
    return [f"* **I fondi di Yahoo**: {giorni}. Righe senza prezzo tolte: "
            + ", ".join(f"{s} {n}" for s, n in p["tolti"].items()) + f". Giorni di IEF (il calendario): {len(p['cal'])}; giorni di IEF "
            f"senza TLT (presi con la chiusura prima): {len(riempiti)}"
            + (f" ({', '.join(map(str, riempiti[:5]))}{'…' if len(riempiti) > 5 else ''})" if riempiti else "")
            + f"; giorni di borsa dello SPY che mancano a IEF (nessuno negli ultimi 4 giorni di un mese, altrimenti il programma si "
            f"ferma): {len(p['spy_senza_ief'])}"
            + (f" ({', '.join(map(str, p['spy_senza_ief'][:5]))}{'…' if len(p['spy_senza_ief']) > 5 else ''})"
               if p["spy_senza_ief"] else "") + ".",
            (f"* **I campioni**: dal {ric['cal'][1]} al {ric['cal'][-1]} (il conto parte alla chiusura del {ric['ingresso']}, "
             f"{len(ric['finestre'])} finestre, la prima {ric['finestre'][0][0]} → {ric['finestre'][0][1]}, l'ultima "
             f"{ric['finestre'][-1][0]} → {ric['finestre'][-1][1]}) e dal {stu['cal'][1]} al {stu['cal'][-1]} (dalla chiusura del "
             f"{stu['ingresso']}, {len(stu['finestre'])} finestre, la prima {stu['finestre'][0][0]} → {stu['finestre'][0][1]}). Giorni "
             f"senza il rendimento dello SPY (fuori dal confronto): {len(ric['spy_senza'])} e {len(stu['spy_senza'])}."),
            (f"* **I contanti**: circa {ric['cassa'].mean() * 252:.2%} l'anno nel 2016-2024 e {stu['cassa'].mean() * 252:.2%} dall'agosto "
             f"2002 al 2015 ({c['fonte_tassi']}).")]


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    ric, stu, mi = c["campioni"]["ricerca"], c["campioni"]["studio"], c["mi"]
    passa = ric["e"]["passa"] or mi["entra"]
    a22 = [r for r in righe_pezzi(ric) if r.startswith("* **2022")]
    return [
        "# Prova 66 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p066` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P066_obbligazioni_a_fine_mese.md` (committate prima). IEF, TLT e SPY di Yahoo (chiusure rettificate), {c['fonte_tassi']} "
         f"(i contanti al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella "
         f"sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le "
         f"serie salvate prima del lancio più le 2 della prova)."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola", "", *tabella(ric, TITOLI["ricerca"]), "", *confronti.righe(ric["e"]["go"]["costi"], ric["e"]["spy_o"]), "",
        *tabella(stu, TITOLI["studio"]), "", *confronti.righe(stu["e"]["go"]["costi"], stu["e"]["spy_o"]), "",
        ("Gli anni prima del 2016 sono dentro il campione dello studio (1990-2018) e il revisore dell'idea li ha già guardati: si leggono "
         "e basta, non confermano e non valgono come secondo periodo chiuso."), "",
        "## Per entrare nella miscela (2016-2024)", "", riga_miscela(mi), "",
        "Dall'agosto 2002 al 2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.", "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        "**IEF comprato e tenuto sempre** (`METODO.md`, sezione 1; non era nell'esame scritto: si legge):", "", *righe_ief_sempre(c), "",
        "**IEF (e TLT) nei 3 giorni e negli altri giorni del mese**, prima dei costi, oltre i contanti:", "", *righe_tre_giorni(c), "",
        ("**I pezzi del 2016-2024** (il 2016-2018 è dentro il campione dello studio, il 2019-2024 è il vero «dopo»; dal 14 gennaio 2021 "
         "l'ora dell'indice è le 16:00):"), "", *righe_pezzi(ric), "",
        "**Anno per anno (2016-2024)**:", "", *tabella_anni(ric), "",
        "**Il 2022 a parte**:", "", *a22, "",
        "**TLT con la stessa regola** (si legge, non decide):", "", *righe_tlt(c), "",
        "**Anno per anno (agosto 2002-2015, si legge)**:", "", *tabella_anni(stu), "",
        "## Esito", "",
        (f"* **Da sola (2016-2024): {esito(ric['e']['passa'])}.** Dall'agosto 2002 al 2015 con lo stesso esame (da leggere): "
         f"{esito(stu['e']['passa'])}."),
        f"* **Per entrare nella miscela (2016-2024): {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Passa un esame: prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
         "famiglia «obbligazioni del Tesoro a fine mese» è nuova e non l'ha mai usato (regole, sezione «La famiglia e il periodo chiuso»)."
         if passa else "Nessuno dei due esami passa: il periodo chiuso non si apre."), "",
        "Nel conto: 2 prove (la strategia e la miscela)."]


def main(finta: bool = False):
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P066_")}
    nuove = serie_nuove(c, prima["P025_miscela"])
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    esami(c, tutte, tassi)
    ric, stu, mi = c["campioni"]["ricerca"], c["campioni"]["studio"], c["mi"]
    tre = riassunto(ric["letture"]["mesi"]["dentro"])
    corto = [(f"2016-2024: Sharpe oltre i contanti {sr(ric['e']['go']['costi']):.2f} (SPY {sr(ric['e']['spy_o']):.2f}), corretto "
              f"{ric['e']['ast']['sharpe_corretto']:.2f}, costi doppi {sr(ric['e']['go']['costi doppi']):.2f}, trimestri "
              f"{ric['e']['quota']:.0%} → {esito(ric['e']['passa'])}"),
             (f"agosto 2002-2015 (si legge): Sharpe {sr(stu['e']['go']['costi']):.2f} (SPY {sr(stu['e']['spy_o']):.2f}) → "
              f"{esito(stu['e']['passa'])}"),
             (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
              f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}"),
             f"IEF nei 3 giorni 2016-2024: {tre['media']:+.3%} al mese oltre i contanti, t {tre['t']:.2f}, mesi in guadagno {tre['quota']:.0%}"]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Yahoo non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)

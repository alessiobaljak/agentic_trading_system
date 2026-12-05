"""Prova 63 — le piccole con gli utili contro tutte le piccole: metà del conto comprata nell'IJR (l'S&P 600, solo aziende piccole con
utili) e metà venduta allo scoperto nell'IWM (il Russell 2000, tutte), stessi dollari, riportate a metà all'asta di chiusura dell'ultimo
giorno di borsa di ogni mese (`P063_piccole_con_gli_utili.md`, regole scritte e committate prima del calcolo; idea I88; Asness, Frazzini,
Israel, Moskowitz e Pedersen, 2018).

    python -m stock.prove.p063            # IJR, IWM e SPY di Yahoo, DTB3 di FRED: tutto in memoria (mai un prezzo nel repository)
    python -m stock.prove.p063 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La forma è quella delle prove 54 e 59-61: le chiusure rettificate di Yahoo (`p054.spy` con il simbolo), i contanti al tasso dei buoni del
Tesoro (`p054.contanti`), due campioni (il 2016-2024 decide, dal luglio 2000 al 2015 si legge), ogni Sharpe, il t, i trimestri e
l'asticella oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`, con tutte le serie passate da `oltre`), le tre letture accanto
(`simulatore/confronti.py`). I costi di un fondo con `Costi` e `IB_FISSO` e il prestito del fondo venduto, come le prove 58 e 62. I prezzi si
chiedono fino al 31 dicembre 2024: il periodo chiuso non si scarica. Nel conto: 2 prove (la strategia e la miscela).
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
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import RICERCA, contanti, dtb3
from stock.prove.p059 import (
    esame_da_sola,
    esame_miscela,
    esito,
    oltre,
    per_anno,
    sui_giorni,
)
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi

LUNGO, CORTO, INDICE = "IJR", "IWM", "SPY"
FONDI = (LUNGO, CORTO, INDICE)
QUOTA = 0.5                                  # metà del conto comprata nell'IJR, metà venduta nell'IWM, stessi dollari
MEZZO_SCARTO_FONDO = 1 * PB                  # vedi AMBIGUITA: «metà scarto di 1 punto base» letto come 1 punto base per lato
SLITTAMENTO_FONDO = 2 * PB                   # 2 punti base per lato su ciascun fondo (come la prova 54)
PRESTITO = 0.005                             # il prestito dell'IWM venduto allo scoperto, l'anno
GIORNI_PRESTITO = 360                        # vedi AMBIGUITA: il prestito per giorno di calendario, diviso 360 (come i contanti)
AZIONI_PER_ECCESSO = True                    # vedi AMBIGUITA: le azioni delle commissioni arrotondate per eccesso
COSTO_D_INGRESSO = True                      # vedi AMBIGUITA: ogni campione paga l'ingresso, nel rendimento del primo giorno
RIBILANCIA_L_ULTIMO_GIORNO = True            # vedi AMBIGUITA: il ribilanciamento dell'ultimo giorno di un campione si paga
BUCO_MASSIMO = timedelta(days=10)            # vedi AMBIGUITA: un buco più lungo nel calendario dei due fondi ferma il programma
COSTI = Costi(mezzo_scarto=MEZZO_SCARTO_FONDO, slittamento=SLITTAMENTO_FONDO, prestito_annuo=PRESTITO, **IB_FISSO)
VARIANTI = (("costi", COSTI), ("costi doppi", COSTI.raddoppiati()), ("senza costi", Costi()))
SCARICA_DAL = date(2000, 6, 1)               # i prezzi dal giugno 2000 (le regole)
INGRESSO_STUDIO_ENTRO = date(2000, 6, 30)    # la chiusura d'ingresso del campione da leggere deve essere nel giugno 2000
FINO = date(2024, 12, 31)
CHIUSO_DAL = date(2025, 1, 1)
STUDIO = (date(2000, 7, 1), date(2015, 12, 31))       # dal primo mese pieno con tutti e due i fondi (luglio 2000): si legge
CAMPIONI = {"ricerca": RICERCA, "studio": STUDIO}
TRIMESTRI = {"ricerca": (date(2016, 1, 1), CHIUSO_DAL), "studio": (date(2000, 7, 1), date(2016, 1, 1))}
TITOLI = {"ricerca": "2016-2024 (decide)", "studio": "luglio 2000-2015 (in parte gli anni dello studio: si legge)"}
SERIE, SERIE_MISCELA = "P063_piccole_con_utili", "P063_miscela"
RISULTATI = QUI / "P063_risultati.md"
AMBIGUITA = [
    ("* **I dati**: le chiusure di Yahoo dell'IJR, dell'IWM e dello SPY dal 1° giugno 2000 al 31 dicembre 2024 (niente del periodo "
     "chiuso, niente giorni in avanti: le regole non li nominano). I rendimenti sono quelli della chiusura rettificata per dividendi e "
     "frazionamenti (come `p054.spy`); la chiusura come scambiata (Yahoo con i frazionamenti riportati a quelli di allora) serve solo a "
     "contare le azioni delle commissioni. I dividendi stanno nella rettificata: il lato comprato riceve quelli dell'IJR, il lato venduto "
     "paga quelli dell'IWM."),
    ("* **I giorni di borsa** sono quelli in cui l'IJR e l'IWM hanno tutti e due la chiusura; i giorni in un file solo e le righe senza "
     "prezzo escono e si contano. Un buco di più di 10 giorni di calendario nel calendario comune, una chiusura d'ingresso che manca, un "
     "fondo che non copre dal giugno 2000 al dicembre 2024, un prezzo non positivo o un giorno doppio fermano il programma, come FRED che "
     "non risponde: l'esame non si fa con dati monchi. Lo SPY si prende sugli stessi giorni (`p059.sui_giorni`): un giorno senza il suo "
     "rendimento esce dal confronto."),
    ("* **Il primo mese pieno** è luglio 2000, come scritto: i prezzi partono dal giugno 2000 e la chiusura dell'ultimo giorno di borsa "
     "di giugno è l'ingresso. Se la chiusura d'ingresso non è nel giugno 2000 il programma si ferma, invece di spostare il campione."),
    ("* **L'inizio dei campioni** (la lettura più prudente): ogni campione ha un conto suo, di 100'000 dollari in contanti, che entra "
     "alla chiusura dell'ultimo giorno di borsa prima del primo giorno (il 30 giugno 2000; il 31 dicembre 2015) pagando tutti i costi "
     "d'ingresso, tolti dal rendimento del primo giorno del campione. Le prove 54 e 61 tagliavano invece un conto partito prima, senza il "
     "costo d'ingresso."),
    ("* **L'ultimo giorno del mese** è l'ultimo giorno del calendario comune in quel mese; l'ultimo giorno dei dati conta se nel suo mese "
     "non restano giorni feriali (il 31 dicembre 2024). Il ribilanciamento dell'ultimo giorno di ogni campione (il 31 dicembre 2015 e il 31 "
     "dicembre 2024) si fa e si paga nel campione anche se serve al mese dopo (la lettura più prudente)."),
    ("* **Il ribilanciamento**: alla chiusura le due parti tornano al 50% del valore del conto a quella chiusura, prima dei costi; i costi "
     "escono dai contanti, quindi subito dopo ogni parte è di poco sopra la metà. Fra due ribilanciamenti le parti seguono i prezzi, senza "
     "riportarle a metà ogni giorno. Il valore del conto è contanti più IJR meno IWM; il rendimento di un giorno è il valore alla chiusura "
     "(dopo i costi) diviso quello della chiusura prima."),
    ("* **I costi**, all'asta di chiusura, per lato su ciascun fondo, sui dollari scambiati: metà dello scarto di 1 punto base (letto come "
     "1 punto base per lato, come l'IWM della prova 62, non mezzo punto: la lettura più prudente) e slittamento di 2 punti base; "
     "Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni = dollari scambiati "
     "diviso la chiusura come scambiata, **arrotondate per eccesso** (ogni parte scambiata paga almeno il minimo). Il prestito dell'IWM, "
     "0,5% l'anno, sul valore venduto alla chiusura prima, **per giorno di calendario diviso 360** (come i contanti; il simulatore conta "
     "le notti di borsa diviso 252: un po' meno). I costi doppi raddoppiano tutto, prestito compreso (`Costi.raddoppiati`); senza costi: "
     "niente scarto, slittamento, commissioni e prestito."),
    ("* **I contanti al tasso dei buoni del Tesoro**: ogni giorno i contanti alla chiusura prima (compresi i soldi della vendita allo "
     "scoperto: dopo un ribilanciamento sono quasi tutto il conto) per il DTB3 del giorno prima /360 per i giorni di calendario "
     "(`p054.contanti`), in tutte e tre le versioni. Senza FRED il programma si ferma, prima di Yahoo."),
    ("* **Oltre i contanti** (come le prove 59-61, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui "
     "rendimenti meno i contanti dello stesso giorno; le correlazioni (con la miscela e con lo SPY) restano sui rendimenti con i costi. La "
     "serie salvata è quella con i costi e i contanti al tasso, sul 2016-2024."),
    ("* **L'asticella**: le due serie della prova (la strategia e la miscela nuova) si calcolano prima dell'esame; ogni asticella usa lo "
     "stesso conto, cioè le serie salvate prima del lancio (senza le `P063_` di un lancio di prima) più le due della prova, anche per il "
     "2000-2015. La soglia è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto il valore con tutti i gruppi."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` dal primo giorno del mese del primo giorno del campione (gennaio 2016; luglio "
     "2000) alla fine del campione, che cominciano dal primo giorno della serie in poi (`p054.trimestri`)."),
    ("* **Le letture accanto**: le tre di `confronti.righe` contro lo SPY (oltre i contanti); la correlazione con lo SPY sui giorni in "
     "comune; l'anno per anno; il 2020-2021 e il 2022 come anni di calendario. Il 2000-2015 si legge con lo stesso esame; l'esame della "
     "miscela lì non si può fare (la miscela della prova 25 parte nel novembre 2016)."),
]


# --- il conto (senza rete) ---------------------------------------------------------------------------------------------------------------
def ultimi_del_mese(cal: Sequence[date]) -> set[date]:
    """L'ultimo giorno di borsa di ogni mese del calendario; l'ultimo giorno del calendario solo se nel suo mese non restano giorni
    feriali dopo di lui (altrimenti il mese non è finito nei dati)."""
    out = {a for a, b in pairwise(cal) if (a.year, a.month) != (b.year, b.month)}
    if cal:
        u = cal[-1]
        fine = (date(u.year + 1, 1, 1) if u.month == 12 else date(u.year, u.month + 1, 1)) - timedelta(days=1)
        if not len(pd.bdate_range(u + timedelta(days=1), fine)):
            out.add(u)
    return out


def conto(cal: Sequence[date], rett: Mapping[str, Mapping[date, float]], scambiate: Mapping[str, Mapping[date, float]],
          cassa: pd.Series, costi: Costi, ribilancia: set[date]) -> dict:
    """Il conto in dollari dalla chiusura di `cal[0]` (in contanti, poi l'ingresso) a quella dell'ultimo giorno: ogni giorno le parti
    seguono la chiusura rettificata, i contanti della chiusura prima rendono `cassa` (il rendimento dei contanti del giorno), il prestito
    si paga sul valore venduto della chiusura prima; alla chiusura del primo giorno e dei giorni di `ribilancia` le due parti tornano a
    `QUOTA` del valore del conto, con scarto, slittamento e commissioni sui dollari scambiati. I rendimenti da `cal[1]`."""
    c, lungo, corto, base = CAPITALE, 0.0, 0.0, CAPITALE
    reg = {"commissioni": 0.0, "scarto": 0.0, "prestito": 0.0, "interessi": 0.0, "giri": []}
    rendimenti, posizioni = {}, {}
    for k, g in enumerate(cal):
        if k > 0:
            p = cal[k - 1]
            interesse = c * float(cassa.loc[g])
            prestito = corto * costi.prestito_annuo / GIORNI_PRESTITO * (g - p).days
            lungo *= rett[LUNGO][g] / rett[LUNGO][p]
            corto *= rett[CORTO][g] / rett[CORTO][p]
            c += interesse - prestito
            reg["interessi"] += interesse
            reg["prestito"] += prestito
        v = c + lungo - corto
        if k == 0 or g in ribilancia:
            obiettivo, spesa, scambiato = QUOTA * v, 0.0, 0.0
            for nome, ora in ((LUNGO, lungo), (CORTO, corto)):
                d = abs(obiettivo - ora)
                if d <= 0:
                    continue
                prezzo = float(scambiate[nome][g])
                n = math.ceil(d / prezzo) if AZIONI_PER_ECCESSO else int(d / prezzo)
                comm, sc = costi.commissione(n, prezzo), d * (costi.mezzo_scarto + costi.slittamento)
                spesa += comm + sc
                scambiato += d
                reg["commissioni"] += comm
                reg["scarto"] += sc
            lungo = corto = obiettivo
            c = v - spesa                    # comprare l'IJR costa quanto rende vendere l'IWM: restano i costi
            if k > 0:
                reg["giri"].append(scambiato / v)
        valore = c + lungo - corto
        if k > 0:
            rendimenti[g] = valore / base - 1
        base = CAPITALE if (k == 0 and COSTO_D_INGRESSO) else valore
        posizioni[g] = (lungo, corto, c, valore)
    return {"rendimenti": pd.Series(rendimenti, dtype=float), "registro": reg,
            "posizioni": pd.DataFrame.from_dict(posizioni, orient="index", columns=["lungo", "corto", "contanti", "valore"])}


def mese_prima(d: date) -> tuple[int, int]:
    return (d.year - 1, 12) if d.month == 1 else (d.year, d.month - 1)


def campione(p: dict, tassi: pd.Series, dal: date, al: date) -> dict:
    """Un campione: il conto che entra alla chiusura dell'ultimo giorno comune prima di `dal` (deve essere nel mese prima, altrimenti ci
    si ferma), i ribilanciamenti degli ultimi giorni del mese dentro il campione, le tre versioni dei costi e lo SPY sugli stessi giorni."""
    tutto = p["cal"]
    dentro = [d for d in tutto if dal <= d <= al]
    prima = [d for d in tutto if d < dal]
    if not dentro or not prima or (prima[-1].year, prima[-1].month) != mese_prima(dentro[0]):
        raise SystemExit(f"prova 63 fermata: manca la chiusura d'ingresso del campione dal {dal} (l'ultimo giorno comune dell'IJR e "
                         f"dell'IWM prima del primo giorno: {prima[-1] if prima else 'nessuno'}). L'esame non si fa senza: controllare i "
                         "dati di Yahoo e rilanciare.")
    ingresso = prima[-1]
    cal = [ingresso, *dentro]
    ribilancia = {d for d in dentro if d in p["fine_mese"]}
    if not RIBILANCIA_L_ULTIMO_GIORNO:
        ribilancia.discard(dentro[-1])
    cassa = contanti(cal, tassi)
    out = {nome: conto(cal, p["rett"], p["scambiate"], cassa, c, ribilancia) for nome, c in VARIANTI}
    spy = sui_giorni(p["rett_serie"][INDICE], cal)[0]
    return {"g": {k: o["rendimenti"] for k, o in out.items()}, "registro": {k: o["registro"] for k, o in out.items()},
            "posizioni": {k: o["posizioni"] for k, o in out.items()}, "spy": spy, "cal": cal, "ingresso": ingresso,
            "ribilancia": sorted(ribilancia), "cassa": cassa.reindex(dentro), "dal": dal, "al": al,
            "spy_senza": [d for d in dentro if d not in spy.index]}


# --- le fonti dei dati e le fermate ---------------------------------------------------------------------------------------------------
def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 63 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre dal giugno 2000 alla fine del 2024, ci si ferma:
    l'esame non si fa con i contanti a zero. Nella prova locale (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > SCARICA_DAL or t.index.max() < FINO - BUCO_MASSIMO:
            raise ValueError(f"il DTB3 non copre il 2000-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def fondo_yahoo(simbolo: str) -> pd.DataFrame:
    """Le chiusure di Yahoo di un fondo dal 1° giugno 2000 al 31 dicembre 2024 (`p054.spy` con il simbolo): la rettificata per dividendi
    e frazionamenti (i rendimenti) e quella come scambiata (le azioni delle commissioni). In memoria, mai nel repository."""
    from stock.dati import yahoo
    df = yahoo.prezzi(simbolo, SCARICA_DAL.isoformat(), FINO.isoformat(), frazionamenti=True)
    return pd.DataFrame({"scambiata": pd.to_numeric(df["close"], errors="coerce").to_numpy(float),
                         "rettificata": pd.to_numeric(df["rettificata"], errors="coerce").to_numpy(float)},
                        index=pd.Index([x.date() for x in df.index])).sort_index()


def carica_fondi(fonte: Callable[[str], pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict[str, int]]:
    """I tre fondi, nell'ordine IJR, IWM, SPY; le righe senza prezzo escono e si contano. Ci si ferma se un fondo non risponde, non copre
    dal giugno 2000 (entro il 30 giugno) al dicembre 2024, ha un giorno doppio o un prezzo non positivo."""
    out, tolti = {}, {}
    for s in FONDI:
        try:
            x = fonte(s)
            x = x[[d <= FINO for d in x.index]].sort_index()
            if x.index.duplicated().any():
                raise ValueError("giorni doppi nel file")
            ok = np.isfinite(x["rettificata"].to_numpy(float)) & np.isfinite(x["scambiata"].to_numpy(float))
            tolti[s] = int((~ok).sum())
            x = x[ok]
            if x.empty or x.index.min() > INGRESSO_STUDIO_ENTRO or x.index.max() < FINO - BUCO_MASSIMO:
                raise ValueError(f"non copre dal giugno 2000 al dicembre 2024 (dal {x.index.min() if len(x) else '—'} al "
                                 f"{x.index.max() if len(x) else '—'})")
            if (x[["rettificata", "scambiata"]].to_numpy(float) <= 0).any():
                raise ValueError("prezzi non positivi")
        except Exception as e:                          # qualsiasi errore della rete o del file: ci si ferma
            raise fermata(f"{s} di Yahoo", e) from e
        out[s] = x
    return out, tolti


def prepara(dati: Mapping[str, pd.DataFrame], tolti: Mapping[str, int]) -> dict:
    """Il calendario comune dell'IJR e dell'IWM (ci si ferma se ha un buco più lungo di `BUCO_MASSIMO`), gli ultimi giorni del mese, le
    chiusure e i conteggi dei giorni lasciati fuori."""
    gl, gc = set(dati[LUNGO].index), set(dati[CORTO].index)
    cal = sorted(gl & gc)
    buchi = [(a, b) for a, b in pairwise(cal) if b - a > BUCO_MASSIMO]
    if buchi:
        raise SystemExit(f"prova 63 fermata: nel calendario comune dell'IJR e dell'IWM ci sono {len(buchi)} buchi di più di "
                         f"{BUCO_MASSIMO.days} giorni (il primo dal {buchi[0][0]} al {buchi[0][1]}): i dati di Yahoo non sono completi. "
                         "L'esame non si fa senza: rilanciare quando la fonte risponde.")
    return {"cal": cal, "fine_mese": ultimi_del_mese(cal),
            "rett": {s: dict(zip(x.index, x["rettificata"].to_numpy(float))) for s, x in dati.items()},
            "scambiate": {s: dict(zip(x.index, x["scambiata"].to_numpy(float))) for s, x in dati.items()},
            "rett_serie": {s: x["rettificata"].astype(float) for s, x in dati.items()},
            "solo": {LUNGO: sorted(gl - gc), CORTO: sorted(gc - gl)}, "tolti": dict(tolti),
            "storia": {s: (x.index.min(), x.index.max(), len(x)) for s, x in dati.items()}}


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
SOLO_IJR_FINTO = date(2010, 3, 15)           # un giorno che nei dati finti manca nel file dell'IWM
SENZA_PREZZO_FINTO = date(2005, 5, 5)        # una rettificata vuota nel file finto dell'IJR
FRAZIONAMENTO_FINTO = date(2016, 12, 7)      # un frazionamento 2:1 finto dell'IJR (la chiusura come scambiata, prima, è il doppio)


def fondi_finti(seme: int = 63) -> dict[str, pd.DataFrame]:
    """Solo per la prova locale e i test, senza rete: giorni feriali dal giugno 2000 senza tre feste, i tre fondi a caso legati a un
    mercato comune; le chiusure come scambiate senza la rettifica dei dividendi (1,5% l'anno) e, per l'IJR, con un frazionamento 2:1; un
    giorno senza l'IWM e una rettificata vuota dell'IJR."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range(SCARICA_DAL.isoformat(), FINO.isoformat()) if (d.month, d.day) not in FESTE_FINTE]
    n = len(cal)
    m = rng.normal(0.0003, 0.011, n)
    r = {INDICE: m, CORTO: 1.15 * m + rng.normal(0.0, 0.007, n), LUNGO: 1.1 * m + rng.normal(0.0001, 0.006, n)}
    dividendi = np.exp(0.015 / 252 * np.arange(n)[::-1])
    prima_del_frazionamento = np.array([d < FRAZIONAMENTO_FINTO for d in cal])
    out = {}
    for k, (s, x) in enumerate(r.items()):
        x = x.copy()
        x[0] = 0.0
        rett = (40.0 + 20.0 * k) * np.exp(np.cumsum(x))
        scamb = rett * dividendi * (np.where(prima_del_frazionamento, 2.0, 1.0) if s == LUNGO else 1.0)
        df = pd.DataFrame({"scambiata": scamb, "rettificata": rett}, index=pd.Index(cal))
        if s == CORTO:
            df = df.drop(SOLO_IJR_FINTO)
        if s == LUNGO:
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
    (`tutte`, passate da `oltre`)."""
    tutte_o = oltre(tutte, tassi)
    for nome, camp in c["campioni"].items():
        camp["e"] = esame_da_sola(camp["g"], camp["spy"], tutte_o, tassi, *TRIMESTRI[nome])
    ric = c["campioni"]["ricerca"]
    c["mi"] = esame_miscela(ric["g"]["costi"], ric["g"]["costi doppi"], tutte["P025_miscela"], ric["spy"], tassi)
    return tutte_o


# --- le letture e i testi --------------------------------------------------------------------------------------------------------------
def correlazione(a: pd.Series, b: pd.Series) -> float:
    comuni = a.index.intersection(b.index)
    return float(np.corrcoef(a.loc[comuni], b.loc[comuni])[0, 1]) if len(comuni) > 2 else float("nan")


def negli_anni(x: pd.Series, anni: set[int]) -> pd.Series:
    return x[[d.year in anni for d in x.index]]


def tabella(camp: dict, titolo: str) -> list[str]:
    g, e, sp = camp["g"], camp["e"], camp["spy"]
    go, ast, gc = e["go"], e["ast"], g["costi"]
    reg = camp["registro"]["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    costo_anno = (g["senza costi"].mean() - gc.mean()) * 252
    giro = float(np.mean(reg["giri"])) if reg["giri"] else float("nan")
    return [f"| {titolo} | La strategia | Tenere lo SPY |", "|---|---|---|",
            (f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}; l'ingresso alla chiusura del {camp['ingresso']}) | "
             f"{len(sp)} |"),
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
            (f"| Ribilanciamenti; scambiato in media a ognuno (le due parti, sul valore del conto) | {len(reg['giri'])}; {giro:.2%} | "
             "— |"),
            (f"| I costi pagati (commissioni; scarto e slittamento; prestito dell'IWM; in rendimento l'anno) | "
             f"{reg['commissioni']:,.0f} $; {reg['scarto']:,.0f} $; {reg['prestito']:,.0f} $; {costo_anno:.2%} | — |"),
            f"| Interessi dei contanti (con 100'000 dollari all'inizio) | {reg['interessi']:,.0f} $ | — |",
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def righe_periodi(camp: dict) -> list[str]:
    """Il 2020-2021 (la corsa delle aziende senza utili) e il 2022 a parte: il guadagno e lo Sharpe oltre i contanti, con lo SPY."""
    gc, sp, go, so = camp["g"]["costi"], camp["spy"], camp["e"]["go"]["costi"], camp["e"]["spy_o"]
    out = []
    for nome, anni in (("2020-2021", {2020, 2021}), ("2022", {2022})):
        x, s = negli_anni(gc, anni), negli_anni(sp, anni)
        out.append(f"* **{nome}**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(negli_anni(go, anni)):.2f}, perdita massima "
                   f"{dd(x):.1%}), lo SPY {tot(s):+.1%} ({sr(negli_anni(so, anni)):.2f}).")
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
    solo = "; ".join(f"solo nel file {s}: {len(x)}" + (f" ({', '.join(map(str, x[:5]))}{'…' if len(x) > 5 else ''})" if x else "")
                     for s, x in p["solo"].items())
    return [f"* **I fondi di Yahoo**: {giorni}. Righe senza prezzo tolte: "
            + ", ".join(f"{s} {n}" for s, n in p["tolti"].items()) + f". Giorni comuni dell'IJR e dell'IWM: {len(p['cal'])}; {solo}.",
            (f"* **I campioni**: dal {ric['cal'][1]} al {ric['cal'][-1]} (ingresso alla chiusura del {ric['ingresso']}, "
             f"{len(ric['ribilancia'])} ribilanciamenti) e dal {stu['cal'][1]} al {stu['cal'][-1]} (ingresso alla chiusura del "
             f"{stu['ingresso']}, {len(stu['ribilancia'])} ribilanciamenti). Giorni senza il rendimento dello SPY (fuori dal confronto): "
             f"{len(ric['spy_senza'])} e {len(stu['spy_senza'])}."),
            (f"* **I contanti**: circa {ric['cassa'].mean() * 252:.2%} l'anno nel 2016-2024 e {stu['cassa'].mean() * 252:.2%} dal luglio "
             f"2000 al 2015 ({c['fonte_tassi']}).")]


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    ric, stu, mi = c["campioni"]["ricerca"], c["campioni"]["studio"], c["mi"]
    passa = ric["e"]["passa"] or mi["entra"]
    return [
        "# Prova 63 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p063` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P063_piccole_con_gli_utili.md` (committate prima). L'IJR, l'IWM e lo SPY di Yahoo (chiusure rettificate), {c['fonte_tassi']} "
         f"(i contanti al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella "
         f"sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le "
         f"serie salvate prima del lancio più le 2 della prova)."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola", "", *tabella(ric, TITOLI["ricerca"]), "", *confronti.righe(ric["e"]["go"]["costi"], ric["e"]["spy_o"]), "",
        *tabella(stu, TITOLI["studio"]), "", *confronti.righe(stu["e"]["go"]["costi"], stu["e"]["spy_o"]), "",
        "Gli anni prima del 2016 sono in parte quelli dello studio (fino al 2012): si leggono e basta, non confermano.", "",
        "## Per entrare nella miscela (2016-2024)", "", riga_miscela(mi), "",
        "Dal luglio 2000 al 2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.", "",
        "## Da leggere accanto (non cambiano l'esito)", "", *righe_periodi(ric), "",
        "## Esito", "",
        (f"* **Da sola (2016-2024): {esito(ric['e']['passa'])}.** Dal luglio 2000 al 2015 con lo stesso esame (da leggere): "
         f"{esito(stu['e']['passa'])}."),
        f"* **Per entrare nella miscela (2016-2024): {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Passa un esame: prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta, solo se la "
         "famiglia «piccole» non l'ha già usato: va controllato nel registro prima (la prova 29 è stata bocciata nel periodo chiuso)."
         if passa else "Nessuno dei due esami passa: il periodo chiuso non si apre."), "",
        "Nel conto: 2 prove (la strategia e la miscela)."]


def main(finta: bool = False):
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P063_")}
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
    corto = [(f"2016-2024: Sharpe oltre i contanti {sr(ric['e']['go']['costi']):.2f} (SPY {sr(ric['e']['spy_o']):.2f}), corretto "
              f"{ric['e']['ast']['sharpe_corretto']:.2f}, costi doppi {sr(ric['e']['go']['costi doppi']):.2f}, trimestri "
              f"{ric['e']['quota']:.0%} → {esito(ric['e']['passa'])}"),
             (f"luglio 2000-2015 (si legge): Sharpe {sr(stu['e']['go']['costi']):.2f} (SPY {sr(stu['e']['spy_o']):.2f}) → "
              f"{esito(stu['e']['passa'])}"),
             (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
              f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}")]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Yahoo non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)

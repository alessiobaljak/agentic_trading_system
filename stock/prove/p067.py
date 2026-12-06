"""Prova 67 — lo sconto dei fondi chiusi rispetto alla loro storia: comprati i 20 fondi chiusi più a sconto rispetto al loro solito (lo z
a 252 sedute: lo sconto aggiustato per la sua oscillazione), venduto allo scoperto PCEF per l'altra metà del conto, all'asta di chiusura
dell'ultimo giorno di borsa di ogni mese (`P067_sconto_dei_fondi_chiusi.md`, regole scritte e committate prima del calcolo; idea I101;
Patro, Piccotti e Wu, 2017).

    python -m stock.prove.p067            # Nasdaq (elenco e valori netti), Yahoo (prezzi), FRED (DTB3), Alpaca (calendario e quotazioni
                                          # per lo scarto): gira su GitHub (azioni-ricerca, prova=p067); i dati fuori dal repository
    python -m stock.prove.p067 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La forma è quella delle prove 63 e 65: i contanti al tasso dei buoni del Tesoro (`p054.contanti`), ogni Sharpe, il t, i trimestri e
l'asticella oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`, con tutte le serie passate da `oltre`), le tre letture accanto
(`simulatore/confronti.py`); lo scarto misurato sulle quotazioni di Alpaca come la prova 65 (`p065.misura_un_minuto`, `dati/scarto.py`); i
costi con `Costi` e `IB_FISSO` (`p066.costo`, le azioni per eccesso); gli ultimi giorni del mese con `p063.ultimi_del_mese`. Un **conto
semplice in dollari** (i fondi seguono la chiusura rettificata di Yahoo, lo sconto e le azioni dalla chiusura come scambiata, il valore netto
dal Nasdaq). Tutti i dati scaricati restano fuori dal repository (`<cartella dati>/p067/`): il lavoro si riprende da dove si è fermato. I
prezzi si chiedono fino al 31 dicembre 2024: il periodo chiuso non si scarica. Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import math
import random
import re
import sys
import time as tempo
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.dati import alpaca, archivio
from stock.prove.p001 import CAPITALE, IB_FISSO, PB, QUI, carica_serie, salva_serie
from stock.prove.p027 import aspetta_fuori_dagli_ordini, passeggero
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3
from stock.prove.p059 import (
    esame_da_sola,
    esame_miscela,
    esito,
    oltre,
    per_anno,
    sui_giorni,
)
from stock.prove.p063 import correlazione, negli_anni, riga_miscela, ultimi_del_mese
from stock.prove.p065 import giorni_di_borsa, misura_un_minuto
from stock.prove.p066 import costo
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi

INDICE, CORTO = "SPY", "PCEF"
PAROLE = ("fund", "trust", "income", "opportunit", "portfolio", "securities")      # nel nome, senza maiuscole
# i fondi comunali: «Municip», «Muni» come parola (anche attaccata a una parola con la maiuscola: MuniYield; vedi AMBIGUITA), Tax-Free,
# Tax Free, Tax-Exempt, Tax Exempt
COMUNALI = re.compile(r"(?i:municip|tax[- ]free|tax[- ]exempt)|(?<![A-Za-z])[Mm][Uu][Nn][Ii](?![a-z])")
MUNI_PAROLA = re.compile(r"(?<![A-Za-z])muni(?![A-Za-z])", re.IGNORECASE)              # la lettura stretta, solo per contarla
TRE_LETTERE = re.compile(r"[A-Z]{3}")
SCREENER = "https://api.nasdaq.com/api/screener/stocks"
STORICO = "https://api.nasdaq.com/api/quote/{s}/historical"
INTESTAZIONI = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 "
                               "Safari/537.36"),
                "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9"}
RIGHE_STORICO = 10_000                       # più di tutte le righe del 2015-2024 (circa 2'600 con le feste)
PAUSA_NASDAQ = 0.5                           # secondi fra due richieste al Nasdaq
TENTATIVI_NASDAQ = 6                         # poi ci si ferma (attese di 2, 4, 8, 16, 32 secondi fra un tentativo e l'altro)
PAUSA_YAHOO = 0.3
DATI_DAL, FINO = date(2015, 1, 1), date(2024, 12, 31)
CHIUSO_DAL = date(2025, 1, 1)
BUCO_MASSIMO = timedelta(days=10)            # vedi AMBIGUITA: un buco più lungo nei giorni dello SPY o di PCEF ferma il programma
INIZIO_ENTRO = date(2015, 1, 2) + BUCO_MASSIMO
PRIMA_DECISIONE = date(2016, 1, 29)          # la prima fine mese con lo z dal 2015 (le regole)
RENDIMENTI_DAL = date(2016, 2, 1)
STORIA, MINIMO_STORIA = 252, 200             # lo z: 252 sedute fino a t, almeno 200 con lo sconto
SEDUTE_LIQUIDITA, LIQUIDITA_MINIMA = 63, 1_000_000.0
PREZZO_MINIMO = 5.0
QUOTA_CAMBIO = 0.80                          # il valore netto che cambia in almeno l'80% delle 252 sedute
CONTROLLO = (0.5, 2.0)                       # il valore netto fra la metà e il doppio del prezzo il primo giorno in comune
NUMERO, TENUTA = 20, 0.40
QUOTA = 0.5                                  # metà del conto comprata nei fondi, metà venduta in PCEF
SLITTAMENTO = 2 * PB
PRESTITO, PRESTITO_LETTURA = 0.01, 0.03      # il prestito di PCEF l'anno; la lettura accanto al 3%
GIORNI_PRESTITO = 360                        # vedi AMBIGUITA: per giorno di calendario, diviso 360 (come i contanti)
MEZZO_SCARTO_NON_MISURATO = 10 * PB          # sotto 20 misure (prudente)
GIORNI_SCARTO, SEME_SCARTO, MINIMO_MISURE = 60, 67, 20
SCARTO_DAL = date(2016, 1, 1)
ORA_SCARTO = time(15, 59)
GRUPPI = 5                                   # la scala: cinque gruppi per z
TRIMESTRI_DAL = date(2016, 1, 1)             # vedi AMBIGUITA: le finestre di METODO.md come le prove 63-66 (trimestri dal 2017 al 2024)
TEMPO_MASSIMO = timedelta(minutes=280)       # lo scarico si ferma prima dei 340 minuti del lavoro di GitHub (i file restano)
SERIE, SERIE_MISCELA = "P067_sconto_fondi_chiusi", "P067_miscela"
RISULTATI = QUI / "P067_risultati.md"
FILTRI = ("prezzo sotto 5 dollari", "scambi sotto 1 milione al giorno", "valore netto fermo", "z non calcolabile")
_INIZIO: list[datetime] = []                 # l'ora d'inizio del lancio vero (per il tempo massimo dello scarico)
AMBIGUITA = [
    ("* **L'elenco dei fondi** è quello del Nasdaq del giorno del primo lancio (`api.nasdaq.com/api/screener/stocks`, tutte le borse, "
     "con il nome di un browser): si salva fuori dal repository e i lanci dopo (la ripresa) usano lo stesso. «Tre lettere» vuol dire "
     "esattamente tre lettere dalla A alla Z (i simboli con «^», «.» o «/» sono azioni privilegiate o quote: fuori). Le parole del nome "
     "si cercano dentro il nome, senza maiuscole («Opportunit» prende anche «Opportunities»). Lo SPY e PCEF non sono fondi del lato "
     "comprato anche se il nome li prenderebbe."),
    ("* **I fondi comunali**, senza maiuscole: «Municip» dentro il nome; «Tax-Free», «Tax Free», «Tax-Exempt», «Tax Exempt»; «Muni» come "
     "parola, **anche attaccata a una parola che comincia con la maiuscola** (MuniYield, MuniHoldings, MuniAssets dei fondi BlackRock: "
     "nei nomi a parole attaccate «Muni» è una parola; «Community» e «Munich» no). È la lettura che segue lo scopo scritto (PCEF tiene "
     "solo fondi tassabili); la lettura stretta (solo «Muni» staccato) li terrebbe dentro: i fondi che cambiano fra le due letture si "
     "elencano nei dati. Un nome con «Taxable Municipal» esce lo stesso (le regole dicono «Municip»)."),
    ("* **Il valore netto** del Nasdaq: il simbolo «X» + simbolo + «X», `assetclass=mutualfunds`, dal 1° gennaio 2015 al 31 dicembre "
     "2024, fino a 10'000 righe, la colonna «close» (senza «$» e virgole). Un fondo per cui il Nasdaq risponde «il simbolo non esiste» o "
     "senza righe è «senza valore netto» (fuori, si conta). «Con lo storico dal 2015» si legge come il periodo chiesto: un fondo con il "
     "valore netto da più tardi (nato dopo) resta, ed entra quando lo z è calcolabile. Contano solo i giorni del calendario dello SPY (il "
     "Nasdaq dà il valore netto anche nei giorni di festa: si lasciano). Fra due richieste mezzo secondo; una richiesta che fallisce (rete, "
     "risposta che non è 200, 400 o 404, risposta che non è JSON) si ripete fino a 6 volte con attese che raddoppiano; poi la prova si "
     "ferma con il messaggio «il Nasdaq non risponde» (i dati già scaricati restano)."),
    ("* **I prezzi di Yahoo** (`yahoo.prezzi` con i frazionamenti riportati a quelli di allora): la chiusura come scambiata, la "
     "rettificata e il volume. **I dollari scambiati** di un giorno sono la chiusura come scambiata per il volume di quel giorno, cioè la "
     "chiusura di Yahoo per il volume di Yahoo (tutti e due riportati ai frazionamenti dopo: il prodotto non cambia). Un simbolo che Yahoo "
     "non ha (risposta 400 o 404, o senza dati) è «senza prezzi» (fuori, si conta); un errore di rete "
     "(`yahoo.prezzi` ripete solo le risposte non 200 del server) ferma subito la prova: un lancio dopo riparte dai file già scaricati. Le righe fuori dal calendario dello SPY si lasciano, quelle con un prezzo mancante o non positivo escono e si "
     "contano; un fondo con un giorno doppio esce e si conta. Lo SPY e PCEF senza dati, con un giorno doppio, un prezzo non positivo, che "
     "non vanno dal 2 gennaio 2015 (entro il 12) al 31 dicembre 2024 o con un buco di più di 10 giorni fermano il programma."),
    ("* **Il controllo del valore netto** si fa il primo giorno del calendario con la chiusura come scambiata e il valore netto, estremi "
     "compresi (dalla metà al doppio). **Un frazionamento**: se il valore netto del Nasdaq fosse già riportato ai frazionamenti (non lo "
     "dicono), lo sconto salterebbe nel giorno del frazionamento; i fondi con un frazionamento nel periodo si elencano con il salto di p in "
     "quel giorno (da leggere, niente si corregge)."),
    ("* **Lo z**: la media e la deviazione standard campionaria (divisa per n − 1) di p nelle 252 sedute del calendario che finiscono a t, "
     "t compreso, con almeno 200 valori; serve anche p del giorno t; con la deviazione zero lo z non c'è."),
    ("* **I filtri a T, con i dati fino a T−1**: la chiusura come scambiata di T−1 (un fondo senza la chiusura di T−1 non è fra i fondi "
     "guardati quel giorno e si conta come «senza prezzo»); la mediana dei dollari scambiati nelle 63 sedute che finiscono a T−1, con **una "
     "seduta senza la riga di Yahoo contata zero dollari** (la lettura prudente); il valore netto che «cambia» in una seduta se è diverso da "
     "quello della seduta prima (tutti e due presenti: un valore netto che manca conta come fermo), contato nelle 252 sedute che finiscono a "
     "T−1 e diviso 252. I fondi fuori si contano per ciascun filtro (un fondo può mancarne più di uno)."),
    ("* **Il 40% più basso**: i fondi ammessi in ordine di z (a parità, alfabetico); il 40% più basso sono i primi 40% × il numero degli "
     "ammessi, per difetto. Con almeno 20 ammessi si tengono 20 fondi: prima quelli in mano nel 40% più basso, poi gli ammessi **non "
     "ancora scelti** (anche quelli già in mano fuori dal 40%) con lo z più basso: un fondo in mano non si vende per comprarne uno con lo z "
     "più alto (regole, ambiguità chiuse il 6 dicembre 2026). Con 20-49 ammessi i fondi aggiunti possono stare sopra il 40% (si dice "
     "quante volte succede); con meno di 20 ammessi, solo il 40% più basso."),
    ("* **I pesi**: alla chiusura di T ogni fondo scelto vale metà del valore del conto a quella chiusura (prima dei costi) diviso il numero "
     "dei fondi scelti (2,5% con 20 fondi); PCEF venduto per metà; i costi escono dai contanti. Senza nessun fondo scelto niente PCEF: "
     "tutto in contanti (nei dati veri non succede)."),
    ("* **I giorni senza prezzo**: un fondo in mano segue l'ultima chiusura che c'è (rendimento zero nei giorni senza riga). Un fondo scelto "
     "che non è in mano e non ha la chiusura di T non si compra: il posto resta vuoto, in contanti, fino alla decisione dopo (si conta). Un "
     "fondo in mano senza la chiusura di T si riporta al peso, o si vende, all'ultima chiusura che c'è (si conta). **Un fondo che sparisce** "
     "(i dati di Yahoo finiscono prima del 31 dicembre 2024) si vende all'ultima chiusura che c'è, con i costi su quella chiusura, alla "
     "prima seduta dopo, e non è più in mano alla decisione dopo (si conta e si elenca)."),
    ("* **L'inizio e la fine**: il conto è di 100'000 dollari in contanti alla chiusura del 29 gennaio 2016, dove entra pagando i costi; il "
     "costo d'ingresso sta nel rendimento del 1° febbraio 2016 (il primo). Le decisioni sono gli ultimi giorni di borsa di ogni mese nel "
     "calendario dello SPY (`p063.ultimi_del_mese`) dal 29 gennaio 2016 al 29 novembre 2024; alla chiusura del 31 dicembre 2024 si vende "
     "tutto e si ricompra PCEF, **pagando i costi d'uscita** (la lettura prudente di «l'ultima posizione si chiude a quella chiusura»)."),
    ("* **I costi**, all'asta di chiusura, per lato e per fondo, sui dollari scambiati: metà dello scarto misurato del fondo (o 10 punti "
     "base) e 2 punti base di slittamento; Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del "
     "valore) sulle azioni = dollari diviso la chiusura come scambiata di quel giorno, **arrotondate per eccesso** (anche un ritocco piccolo "
     "paga il minimo: si torna ai pesi esatti); il prestito di PCEF, 1% l'anno, sul valore venduto alla chiusura prima, **per giorno di "
     "calendario diviso 360**. I costi doppi raddoppiano tutto, prestito compreso (`Costi.raddoppiati`: 2%); senza costi niente; la "
     "lettura con il prestito al 3% cambia solo il prestito."),
    ("* **Lo scarto misurato** (`stock/dati/scarto.py`, come la prova 65): **60 giorni a seduta intera** (dalle 9:30 alle 16:00 nel "
     "calendario di Alpaca) estratti a caso con il seme 67 (`random.Random(67).sample`) fra i giorni dello SPY dal 4 gennaio 2016 al 31 "
     "dicembre 2024, gli stessi per tutti; il minuto delle 15:59: l'ultima quotazione valida degli ultimi 15 secondi, se non c'è di tutto "
     "il minuto (`p065.misura_un_minuto`, feed `sip`); la **mediana** dello scarto relativo al punto medio, la metà per lato. **Si misura "
     "PCEF e ogni fondo ammesso almeno una volta** a una decisione (gli altri non si comprano mai: niente cambia); sotto 20 misure, 10 "
     "punti base. Un errore di Alpaca che non passa (simbolo sconosciuto) è una misura che manca; uno passeggero ferma la prova (le misure "
     "fatte restano, il lavoro dopo riprende)."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-66): ogni giorno i contanti alla chiusura prima (compresi i soldi "
     "della vendita di PCEF) per il DTB3 del giorno prima /360 per i giorni di calendario (`p054.contanti`), in tutte le versioni. Senza "
     "FRED il programma si ferma prima del Nasdaq."),
    ("* **Oltre i contanti** (come le prove 59-66, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti "
     "meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti con i costi. La serie salvata è quella con i costi e i "
     "contanti al tasso. **L'asticella** usa le serie salvate prima del lancio (senza le `P067_` di un lancio di prima) più le 2 della "
     "prova; soglia 0,80. **Tenere lo SPY**: la chiusura rettificata di Yahoo sugli stessi giorni. **I trimestri**: le finestre di "
     "`METODO.md` dal 1° gennaio 2016, come le prove 63-66 (le prove dal 2017 al 2024, trimestri di calendario)."),
    ("* **Le letture accanto**: «la scala» a ogni decisione dal 29 gennaio 2016 al 29 novembre 2024 divide i fondi ammessi con la chiusura "
     "di T, in ordine di z (a parità alfabetico), in cinque gruppi quasi uguali (`numpy.array_split`; il gruppo 1 è il più a sconto); il "
     "rendimento di ogni fondo è la rettificata dalla chiusura di T a quella della decisione dopo (il 31 dicembre 2024 per l'ultima; un "
     "fondo sparito vale la sua ultima chiusura), la media del gruppo a pesi uguali meno PCEF, prima dei costi; il t sui mesi. «La regola "
     "semplice» usa gli stessi fondi ammessi (anche lo z calcolabile) ordinati per p di T−1, con la stessa tenuta, gli stessi pesi e "
     "costi. «Il lato comprato da solo»: il rendimento di ogni giorno dei fondi in mano (prima dei costi, il conto senza costi) contro PCEF "
     "e lo SPY. «Il ricambio»: a ogni decisione i dollari comprati più venduti nei fondi, diviso due, diviso la metà del conto; l'anno è la "
     "somma dei mesi. «I fondi ammessi ogni anno»: la media delle decisioni dell'anno. Nessuna lettura entra nel conto delle prove."),
]


# --- l'elenco (senza rete) ---------------------------------------------------------------------------------------------------------------
def motivo_fuori(simbolo: str, nome: str) -> str | None:
    """Perché un titolo dell'elenco non è un fondo della prova (None: è un candidato)."""
    if not TRE_LETTERE.fullmatch(simbolo or ""):
        return "non di tre lettere"
    if simbolo in (INDICE, CORTO):
        return "lo SPY o PCEF"
    if not any(p in (nome or "").lower() for p in PAROLE):
        return "senza le parole del nome"
    if COMUNALI.search(nome or ""):
        return "comunali"
    return None


def scegli_dall_elenco(righe: Iterable[Mapping]) -> tuple[list[str], Counter, dict[str, str], list[str]]:
    """I candidati (simboli in ordine), i conteggi per motivo (un simbolo che torna due volte conta la prima), i nomi, e i comunali che la
    lettura stretta di «Muni» terrebbe dentro."""
    conta, nomi, solo_attaccati, visti = Counter(), {}, [], set()
    for r in righe:
        s, n = str(r.get("symbol") or "").strip(), " ".join(str(r.get("name") or "").split())
        if s in visti:
            continue
        visti.add(s)
        m = motivo_fuori(s, n)
        conta[m or "candidati"] += 1
        if m == "comunali" and not re.search(r"municip|tax[- ]free|tax[- ]exempt", n, re.IGNORECASE) and not MUNI_PAROLA.search(n):
            solo_attaccati.append(s)
        if m is None:
            nomi[s] = n
    return sorted(nomi), conta, nomi, sorted(solo_attaccati)


def numero(x) -> float:
    """Un numero del Nasdaq («$1,234.50», «N/A»)."""
    t = str(x if x is not None else "").replace("$", "").replace(",", "").strip()
    try:
        return float(t)
    except ValueError:
        return float("nan")


def leggi_storico(j: Mapping | None) -> pd.Series:
    """Il valore netto di ogni giorno (la colonna «close») dalla risposta del Nasdaq; vuota se il Nasdaq non ha il simbolo o non ha righe.
    Una risposta con meno righe di quelle che dichiara ferma la prova (sarebbe un valore netto a metà)."""
    j = j or {}
    dati = j.get("data")
    if not dati or ((j.get("status") or {}).get("rCode") not in (None, 200)):
        return pd.Series(dtype=float)
    tabella_ = dati.get("tradesTable") or {}
    righe = tabella_.get("rows") or []
    totale = dati.get("totalRecords")
    if isinstance(totale, int | float) and totale > len(righe):
        raise SystemExit(f"prova 67 fermata: il Nasdaq ha dato {len(righe)} righe del valore netto di {dati.get('symbol')} su {totale}: "
                         "il valore netto sarebbe a metà. Rilanciare il lavoro.")
    v = {}
    for r in righe:
        try:
            g = datetime.strptime(str(r.get("date")), "%m/%d/%Y").date()
        except ValueError:
            continue
        x = numero(r.get("close"))
        if np.isfinite(x) and x > 0:
            v[g] = x
    return pd.Series(v, dtype=float).sort_index()


# --- lo sconto, lo z e i filtri (senza rete) -------------------------------------------------------------------------------------------
def z_di(p: pd.DataFrame, storia: int = STORIA, minimo: int = MINIMO_STORIA) -> pd.DataFrame:
    """Lo z di ogni fondo e giorno: (p di t − la media di p nelle `storia` sedute fino a t) / la deviazione standard nelle stesse sedute,
    con almeno `minimo` valori e p di t."""
    finestra = p.rolling(storia, min_periods=minimo)
    m, sd = finestra.mean(), finestra.std(ddof=1)
    return ((p - m) / sd).where(p.notna() & (sd > 1e-12))


def quota_che_cambia(n: pd.DataFrame, storia: int = STORIA) -> pd.DataFrame:
    """La quota delle `storia` sedute fino al giorno in cui il valore netto è diverso da quello della seduta prima."""
    prima = n.shift(1)
    cambia = (n.notna() & prima.notna() & (n != prima)).astype(float)
    return cambia.rolling(storia, min_periods=storia).sum() / storia


def liquidita(d: pd.DataFrame, sedute: int = SEDUTE_LIQUIDITA) -> pd.DataFrame:
    """La mediana dei dollari scambiati nelle `sedute` fino al giorno; una seduta senza riga conta zero."""
    return d.fillna(0.0).rolling(sedute, min_periods=sedute).median()


def segnali(dati: Mapping) -> dict:
    """Le matrici (giorni × fondi) dello sconto p, dello z, della quota del valore netto che cambia e della liquidità."""
    S, N, D = dati["S"], dati["N"], dati["D"]
    p = np.log(S / N).where(S.notna() & N.notna())
    m = {"S": S, "p": p, "z": z_di(p), "cambia": quota_che_cambia(N), "liq": liquidita(D)}
    return {"fondi": list(S.columns), **m, "np": {k: v.to_numpy(float) for k, v in m.items()}}


def ammessi_al(sig: Mapping, k: int) -> dict:
    """I fondi ammessi con i dati della riga `k` del calendario (T−1): lo z e p di ciascuno, quanti con il prezzo e quanti fuori per filtro."""
    a = sig["np"]
    s_, z_, p_, c_, l_ = (a[x][k] for x in ("S", "z", "p", "cambia", "liq"))
    con = np.isfinite(s_)
    fuori = {FILTRI[0]: con & ~(s_ >= PREZZO_MINIMO), FILTRI[1]: con & ~(l_ >= LIQUIDITA_MINIMA),
             FILTRI[2]: con & ~(c_ >= QUOTA_CAMBIO), FILTRI[3]: con & ~np.isfinite(z_)}
    ok = con.copy()
    for x in fuori.values():
        ok &= ~x
    fondi = sig["fondi"]
    return {"z": {fondi[j]: float(z_[j]) for j in np.flatnonzero(ok)}, "p": {fondi[j]: float(p_[j]) for j in np.flatnonzero(ok)},
            "con_prezzo": int(con.sum()), "fuori": {k_: int(v.sum()) for k_, v in fuori.items()}}


def scegli(valori: Mapping[str, float], in_mano: set[str], numero_: int = NUMERO, tenuta: float = TENUTA) -> list[str]:
    """I fondi da tenere: quelli in mano nel 40% più basso (al massimo 20, i più bassi), poi gli ammessi non ancora scelti (anche quelli in
    mano fuori dal 40%) con lo z più basso fino a 20; a parità l'ordine alfabetico. Con meno di 20 ammessi, tutto il 40% più basso
    (regole, ambiguità chiuse il 6 dicembre 2026)."""
    ordine = sorted(valori, key=lambda s: (valori[s], s))
    bassi = ordine[:math.floor(tenuta * len(ordine) + 1e-9)]
    if len(ordine) < numero_:
        return bassi
    tenuti = [s for s in bassi if s in in_mano][:numero_]
    scelti = set(tenuti)
    nuovi = [s for s in ordine if s not in scelti][:numero_ - len(tenuti)]      # gli ammessi non ancora scelti (anche in mano)
    return sorted(tenuti + nuovi, key=lambda s: (valori[s], s))


class Prezzi:
    """Le chiusure di ogni fondo e di PCEF sui giorni del calendario: rettificate e come scambiate, con l'ultima chiusura che c'è nei
    giorni senza riga; chi ha la riga vera; l'ultimo giorno con i dati."""

    def __init__(self, cal: Sequence[date], R: pd.DataFrame, S: pd.DataFrame):
        self.riga = {g: k for k, g in enumerate(cal)}
        self.col = {s: j for j, s in enumerate(R.columns)}
        self.R, self.S = R.ffill().to_numpy(float), S[R.columns].ffill().to_numpy(float)
        self.vero = (R.notna() & S[R.columns].notna()).to_numpy()
        self.ultimo = {s: cal[int(np.flatnonzero(self.vero[:, j])[-1])] for s, j in self.col.items() if self.vero[:, j].any()}

    def r(self, s: str, g: date) -> float:
        return float(self.R[self.riga[g], self.col[s]])

    def s(self, s: str, g: date) -> float:
        return float(self.S[self.riga[g], self.col[s]])

    def c_e(self, s: str, g: date) -> bool:
        return bool(self.vero[self.riga[g], self.col[s]])


def decidi(cal: Sequence[date], giorni: Sequence[date], sig: Mapping, px: Prezzi, chiave: str = "z") -> dict[date, dict]:
    """A ogni decisione T: i fondi ammessi con i dati di T−1, i fondi in mano (tolti quelli spariti), la scelta per `chiave` («z», o «p»
    per la regola semplice), i posti vuoti (scelti, non in mano e senza la chiusura di T)."""
    riga = {g: k for k, g in enumerate(cal)}
    in_mano: set[str] = set()
    out = {}
    for T in giorni:
        a = ammessi_al(sig, riga[T] - 1)
        spariti = sorted(s for s in in_mano if px.ultimo.get(s, date.min) < T)
        in_mano -= set(spariti)
        scelti = scegli(a[chiave], in_mano)
        dopo = {s for s in scelti if s in in_mano or px.c_e(s, T)}
        out[T] = {"scelti": scelti, "ammessi": a, "spariti": spariti, "posti_vuoti": [s for s in scelti if s not in dopo],
                  "entrati": sorted(dopo - in_mano), "usciti": sorted(in_mano - dopo),
                  "riempiti": NUMERO <= len(a[chiave]) and len(scelti) > math.floor(TENUTA * len(a[chiave]) + 1e-9)}
        in_mano = dopo
    return out


# --- il conto (senza rete) -----------------------------------------------------------------------------------------------------------------
def conto(giorni: Sequence[date], px: Prezzi, scelte: Mapping[date, Sequence[str]], costi_fondi: Mapping[str, Costi], costi_pcef: Costi,
          cassa: pd.Series) -> dict:
    """Il conto in dollari dalla chiusura di `giorni[0]` (in contanti, poi l'ingresso) a quella dell'ultimo giorno (dove si chiude tutto):
    ogni giorno i fondi seguono la rettificata, PCEF venduto la sua, i contanti della chiusura prima rendono `cassa`, il prestito si paga
    sul venduto della chiusura prima; un fondo sparito si vende all'ultima chiusura; alla chiusura dei giorni di `scelte` i fondi scelti
    tornano a metà del conto a pesi uguali e PCEF a metà, con scarto, slittamento e commissioni (`p066.costo`). I rendimenti da `giorni[1]`."""
    c, lunghi, corto, base = CAPITALE, {}, 0.0, CAPITALE
    reg = {"commissioni": 0.0, "scarto": 0.0, "prestito": 0.0, "interessi": 0.0, "ribilanciamenti": [], "spariti": [],
           "prezzi_vecchi": [], "posti_vuoti": [], "lungo": {}, "scambiato_fondi": 0.0, "mezzo_pesato": 0.0, "scambiato_pcef": 0.0}
    rendimenti, valori = {}, {}
    fine = giorni[-1]
    for k, g in enumerate(giorni):
        if k > 0:
            p = giorni[k - 1]
            interesse = c * float(cassa.loc[g])
            prestito = corto * costi_pcef.prestito_annuo / GIORNI_PRESTITO * (g - p).days
            prima = sum(lunghi.values())
            for s in lunghi:
                lunghi[s] *= px.r(s, g) / px.r(s, p)
            if prima > 0:
                reg["lungo"][g] = sum(lunghi.values()) / prima - 1
            corto *= px.r(CORTO, g) / px.r(CORTO, p)
            c += interesse - prestito
            reg["interessi"] += interesse
            reg["prestito"] += prestito
        for s in sorted(lunghi):
            if px.ultimo[s] < g:                                   # sparito dai dati: si vende all'ultima chiusura che c'è
                v = lunghi.pop(s)
                c += v - costo(v, px.s(s, px.ultimo[s]), costi_fondi[s], reg)
                reg["spariti"].append((g, s))
        if g in scelte or g == fine:
            v = c + sum(lunghi.values()) - corto
            sc = list(scelte.get(g, [])) if g != fine else []
            obiettivi = {}
            for s in sc:
                if s in lunghi or px.c_e(s, g):
                    obiettivi[s] = QUOTA * v / len(sc)
                else:
                    reg["posti_vuoti"].append((g, s))
            comprato = venduto = 0.0
            for s in sorted(set(lunghi) | set(obiettivi)):
                d = obiettivi.get(s, 0.0) - lunghi.get(s, 0.0)
                if d == 0:
                    continue
                if not px.c_e(s, g):
                    reg["prezzi_vecchi"].append((g, s))
                spesa = costo(abs(d), px.s(s, g), costi_fondi[s], reg)
                c -= d + spesa
                reg["scambiato_fondi"] += abs(d)
                reg["mezzo_pesato"] += abs(d) * costi_fondi[s].mezzo_scarto
                comprato, venduto = comprato + max(d, 0.0), venduto + max(-d, 0.0)
                if s in obiettivi:
                    lunghi[s] = obiettivi[s]
                else:
                    del lunghi[s]
            obiettivo_corto = QUOTA * v if sc else 0.0
            d = obiettivo_corto - corto
            if d != 0:
                c += d - costo(abs(d), px.s(CORTO, g), costi_pcef, reg)
                reg["scambiato_pcef"] += abs(d)
            corto = obiettivo_corto
            reg["ribilanciamenti"].append({"giorno": g, "valore": v, "comprato": comprato, "venduto": venduto, "pcef": abs(d),
                                           "fondi": len(obiettivi)})
        valore = c + sum(lunghi.values()) - corto
        if k > 0:
            rendimenti[g] = valore / base - 1
        base = CAPITALE if k == 0 else valore                  # il costo d'ingresso sta nel rendimento del primo giorno
        valori[g] = valore
    return {"rendimenti": pd.Series(rendimenti, dtype=float), "registro": reg, "valori": pd.Series(valori, dtype=float)}


def scala(dec: Mapping[date, dict], px: Prezzi, fine: date, gruppi: int = GRUPPI) -> tuple[pd.DataFrame, int]:
    """La scala: a ogni decisione i fondi ammessi con la chiusura di T in `gruppi` gruppi per z (il primo il più a sconto), il rendimento
    fino alla decisione dopo (o `fine`) di ciascun gruppo a pesi uguali meno PCEF, prima dei costi. Il secondo valore: i fondi lasciati
    fuori perché senza la chiusura di T."""
    giorni = sorted(dec)
    righe, senza = {}, 0
    for T, U in zip(giorni, [*giorni[1:], fine]):
        z = dec[T]["ammessi"]["z"]
        ok = [s for s in z if px.c_e(s, T)]
        senza += len(z) - len(ok)
        if len(ok) < gruppi:
            continue
        ordine = sorted(ok, key=lambda s: (z[s], s))
        pc = px.r(CORTO, U) / px.r(CORTO, T) - 1
        righe[T] = [float(np.mean([px.r(s, U) / px.r(s, T) - 1 for s in g])) - pc
                    for g in np.array_split(np.array(ordine, dtype=object), gruppi)]
    return pd.DataFrame.from_dict(righe, orient="index", columns=list(range(1, gruppi + 1))), senza


# --- lo scarto (senza rete) ---------------------------------------------------------------------------------------------------------------
def giorni_del_campione(cal: Iterable[date], intere: set[date], n: int = GIORNI_SCARTO, seme: int = SEME_SCARTO) -> list[date]:
    """I giorni della misura dello scarto: `n` giorni del calendario a seduta intera dal 2016 al 2024, estratti a caso con il seme."""
    dentro = sorted(g for g in cal if SCARTO_DAL <= g <= FINO and g in intere)
    return sorted(random.Random(seme).sample(dentro, min(n, len(dentro))))


def mezzi_scarti(misure: Mapping[str, Sequence], simboli: Iterable[str]) -> tuple[dict[str, float], dict[str, tuple[int, float]]]:
    """Per simbolo: metà della mediana degli scarti misurati, oppure 10 punti base con meno di 20 misure; e (misure, mediana)."""
    out, info = {}, {}
    for s in simboli:
        v = np.array([x for x in misure.get(s, []) if x is not None and np.isfinite(x)], dtype=float)
        med = float(np.median(v)) if len(v) else float("nan")
        out[s] = med / 2 if len(v) >= MINIMO_MISURE else MEZZO_SCARTO_NON_MISURATO
        info[s] = (len(v), med)
    return out, info


# --- le fonti dei dati e le fermate -----------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    elenco: Callable[[], tuple[list[dict], str]]                          # le righe dell'elenco (symbol, name) e da dove
    valore_netto: Callable[[str], pd.Series | None]                       # giorno → valore netto
    yahoo: Callable[[str], pd.DataFrame | None]                           # giorno → scambiata, rettificata, dollari, frazionamento
    intere: Callable[[], set[date]]                                       # i giorni a seduta intera (calendario di Alpaca)
    scarti: Callable[[list[str], list[date]], dict[str, list[float]]]     # simbolo → scarti misurati alle 15:59


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 67 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def controlla_tempo() -> None:
    """Lo scarico si ferma prima del tempo massimo del lavoro di GitHub: i file già scaricati restano, il lavoro dopo riprende."""
    if _INIZIO and datetime.now(UTC) - _INIZIO[0] > TEMPO_MASSIMO:
        raise SystemExit(f"prova 67 fermata: lo scarico dura da più di {TEMPO_MASSIMO.seconds // 60} minuti. I dati già scaricati restano: "
                         "rilanciare il lavoro, riprende da dove si è fermato.")


def pausa(secondi: float) -> None:
    tempo.sleep(secondi)


def cartella(*parti: str) -> Path:
    p = archivio.cartella_dati().joinpath("p067", *parti)
    p.mkdir(parents=True, exist_ok=True)
    return p


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2015-2024, ci si ferma. Nella prova locale
    (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > DATI_DAL or t.index.max() < FINO - BUCO_MASSIMO:
            raise ValueError(f"il DTB3 non copre il 2015-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def chiedi_nasdaq(url: str, parametri: Mapping, cosa: str) -> dict:
    """Una richiesta al Nasdaq con il nome di un browser, una pausa prima e i tentativi ripetuti; le risposte 200, 400 e 404 con un JSON
    tornano (il Nasdaq dice «il simbolo non esiste» dentro il JSON). Dopo tutti i tentativi la prova si ferma."""
    ultimo: Exception | None = None
    for n in range(TENTATIVI_NASDAQ):
        pausa(PAUSA_NASDAQ if n == 0 else 2.0 ** n)
        try:
            r = requests.get(url, params=dict(parametri), headers=INTESTAZIONI, timeout=30)
        except requests.RequestException as e:
            ultimo = e
            continue
        if r.status_code in (200, 400, 404):
            try:
                j = r.json()
            except ValueError as e:
                ultimo = e
                continue
            if isinstance(j, dict):
                return j
            ultimo = ValueError("risposta che non è un oggetto JSON")
            continue
        ultimo = requests.HTTPError(f"{r.status_code} {r.reason}")
    raise SystemExit(f"prova 67 fermata: il Nasdaq non risponde ({cosa}; dopo {TENTATIVI_NASDAQ} tentativi l'ultimo errore è "
                     f"{type(ultimo).__name__}: {str(ultimo)[:150]}). L'esame non si fa senza: rilanciare il lavoro quando risponde (i dati "
                     "già scaricati restano).")


def elenco_vero() -> tuple[list[dict], str]:
    """L'elenco dei titoli quotati del Nasdaq (tutte le borse americane), salvato fuori dal repository al primo lancio."""
    f = cartella() / "elenco.csv"
    if f.exists():
        x = pd.read_csv(f, dtype=str, keep_default_na=False)
        return ([{"symbol": s, "name": n} for s, n in zip(x["simbolo"], x["nome"])],
                f"l'elenco del Nasdaq scaricato il {x['scaricato'].iloc[0] if len(x) else '—'}")
    j = chiedi_nasdaq(SCREENER, {"tableonly": "true", "limit": "10000", "download": "true"}, "l'elenco dei titoli quotati")
    righe = ((j.get("data") or {}).get("rows")) if isinstance(j.get("data"), dict) else None
    if not righe:
        raise SystemExit("prova 67 fermata: l'elenco del Nasdaq è arrivato senza righe (la forma della risposta è cambiata?). L'esame non si "
                         "fa senza: controllare la risposta e rilanciare.")
    oggi = datetime.now(UTC).date().isoformat()
    pd.DataFrame({"simbolo": [str(r.get("symbol") or "") for r in righe], "nome": [str(r.get("name") or "") for r in righe],
                  "scaricato": oggi}).to_csv(f, index=False)
    return [{"symbol": r.get("symbol"), "name": r.get("name")} for r in righe], f"l'elenco del Nasdaq scaricato il {oggi}"


def valore_netto_vero(simbolo: str) -> pd.Series | None:
    """Il valore netto del Nasdaq («X» + simbolo + «X»), salvato fuori dal repository (un file vuoto: il Nasdaq non lo ha)."""
    f = cartella("valore_netto") / f"{simbolo}.csv"
    if not f.exists():
        controlla_tempo()
        x = "X" + simbolo + "X"
        j = chiedi_nasdaq(STORICO.format(s=x), {"assetclass": "mutualfunds", "fromdate": DATI_DAL.isoformat(), "todate": FINO.isoformat(),
                                                "limit": str(RIGHE_STORICO)}, f"il valore netto di {simbolo} ({x})")
        leggi_storico(j).rename("valore_netto").rename_axis("giorno").to_csv(f)
    v = pd.read_csv(f, index_col=0)["valore_netto"]
    if not len(v):
        return None
    v.index = pd.Index(pd.to_datetime(v.index).date)
    return v.astype(float)


def da_yahoo(df: pd.DataFrame) -> pd.DataFrame:
    """Dalle barre di `yahoo.prezzi` (con i frazionamenti riportati): la chiusura come scambiata, la rettificata, i dollari scambiati (la
    chiusura di Yahoo per il volume di Yahoo, tutti e due riportati ai frazionamenti dopo) e il frazionamento del giorno."""
    fr = pd.to_numeric(df["frazionamento"], errors="coerce").fillna(1.0).to_numpy(float) if "frazionamento" in df else np.ones(len(df))
    dopo = np.concatenate([np.cumprod(fr[::-1])[::-1][1:], [1.0]]) if len(fr) else fr      # i frazionamenti dopo ogni giorno
    chiusura = pd.to_numeric(df["close"], errors="coerce").to_numpy(float)
    volume = pd.to_numeric(df["volume"], errors="coerce").to_numpy(float)
    return pd.DataFrame({"scambiata": chiusura, "rettificata": pd.to_numeric(df["rettificata"], errors="coerce").to_numpy(float),
                         "dollari": chiusura / dopo * volume, "frazionamento": fr},
                        index=pd.Index([x.date() for x in df.index])).sort_index()


def yahoo_vero(simbolo: str) -> pd.DataFrame | None:
    """I prezzi di Yahoo dal 1° gennaio 2015 al 31 dicembre 2024, salvati fuori dal repository (un file vuoto: Yahoo non li ha)."""
    from stock.dati import yahoo
    f = cartella("yahoo") / f"{simbolo}.csv.gz"
    colonne = ["scambiata", "rettificata", "dollari", "frazionamento"]
    if not f.exists():
        controlla_tempo()
        pausa(PAUSA_YAHOO)
        try:
            x = da_yahoo(yahoo.prezzi(simbolo, DATI_DAL.isoformat(), FINO.isoformat(), frazionamenti=True))
        except requests.HTTPError as e:
            if e.response is None or e.response.status_code not in (400, 404):
                raise fermata(f"Yahoo ({simbolo})", e) from e
            x = pd.DataFrame(columns=colonne)
        except (KeyError, IndexError, TypeError):               # una risposta senza dati
            x = pd.DataFrame(columns=colonne)
        except Exception as e:                                  # rete o altro: ci si ferma (i file già scaricati restano)
            raise fermata(f"Yahoo ({simbolo})", e) from e
        if not len(x) and simbolo in (INDICE, CORTO):            # lo SPY e PCEF vuoti non si salvano: un lancio dopo riprova
            return None
        x.rename_axis("giorno").to_csv(f, compression="gzip")
    x = pd.read_csv(f, index_col=0)
    if not len(x):
        return None
    x.index = pd.Index(pd.to_datetime(x.index).date)
    return x.astype(float)


def intere_vere() -> set[date]:
    aspetta_fuori_dagli_ordini()
    try:
        cal_df = alpaca.calendario(DATI_DAL, FINO)
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata("il calendario dei giorni di borsa di Alpaca", e) from e
    return giorni_di_borsa(cal_df)[1]


def scarti_veri(simboli: list[str], giorni: list[date]) -> dict[str, list[float]]:
    """Le misure dello scarto alle 15:59, con l'archivio fuori dal repository (una riga per simbolo e giorno, anche senza misura): si
    misura solo quello che manca. Un errore passeggero di Alpaca ferma la prova (le misure fatte restano)."""
    f = cartella() / "scarti.csv"
    colonne = ["simbolo", "giorno", "scarto"]
    fatte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    visti = set(zip(fatte["simbolo"], fatte["giorno"].astype(str)))
    nuove: list[dict] = []

    def salva():
        if nuove:
            x = pd.DataFrame(nuove, columns=colonne)
            (pd.concat([fatte, x]) if len(fatte) else x).to_csv(f, index=False)
    try:
        for s in simboli:
            for g in giorni:
                if (s, g.isoformat()) in visti:
                    continue
                controlla_tempo()
                try:
                    x = misura_un_minuto(s, g, ORA_SCARTO)
                except alpaca.ErroreAlpaca as e:
                    if passeggero(e):
                        raise
                    x = None
                nuove.append({"simbolo": s, "giorno": g.isoformat(), "scarto": x})
            salva()
    except alpaca.ErroreAlpaca as e:
        salva()
        raise fermata("Alpaca (le quotazioni per lo scarto)", e) from e
    except BaseException:
        salva()
        raise
    tutte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    voluti, chi = {g.isoformat() for g in giorni}, set(simboli)
    out: dict[str, list[float]] = {}
    for s, g, x in zip(tutte["simbolo"], tutte["giorno"].astype(str), tutte["scarto"]):
        if s in chi and g in voluti and pd.notna(x):
            out.setdefault(s, []).append(float(x))
    return out


def fonti_vere() -> Fonti:
    return Fonti(elenco_vero, valore_netto_vero, yahoo_vero, intere_vere, scarti_veri)


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
COMINCIA_FINTO = date(2018, 3, 1)            # un fondo finto nato dopo
SPARISCE_FINTO = date(2020, 6, 15)           # un fondo finto che sparisce (molto a sconto da marzo 2020: in mano quando sparisce)
FRAZIONAMENTO_FINTO = date(2019, 5, 6)       # un raggruppamento 1:2 finto (prezzo e valore netto come scambiati, prima, alla metà)


def fonti_finte(seme: int = 67, n: int = 60) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste; `n` fondi generici e alcuni speciali (valore netto
    fermo, prezzo sotto 5 dollari, pochi scambi, nato nel 2018, sparito nel 2020, un raggruppamento, valore netto di un altro fondo, senza
    valore netto, senza Yahoo), comunali e titoli che non sono fondi nell'elenco; lo sconto che torna verso la sua media."""
    rng = np.random.default_rng(seme)
    feriali = [d.date() for d in pd.bdate_range(DATI_DAL, FINO)]
    cal = [d for d in feriali if (d.month, d.day) not in FESTE_FINTE]
    dentro = np.array([d in set(cal) for d in feriali])
    k = len(feriali)
    t = np.arange(k)
    m = rng.normal(0.0003, 0.01, k)
    lettere = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    generici = [f"G{a}{b}" for a in lettere for b in lettere][:n] + ["FCM"]
    speciali = ["FST", "FLP", "FIL", "FLT", "FGN", "FSP", "FBD", "FNN", "FNY"]
    righe = [{"symbol": s, "name": f"Fake {s} Income Fund"} for s in generici[:-1]]
    righe += [{"symbol": "FCM", "name": "Fake Community Income Fund"}]
    righe += [{"symbol": s, "name": f"Fake {s} Opportunities Trust"} for s in speciali]
    righe += [{"symbol": "FMU", "name": "Fake Municipal Income Fund"}, {"symbol": "FMV", "name": "Fake Muni Value Trust"},
              {"symbol": "MYQ", "name": "Fake MuniYield Quality Fund"}, {"symbol": "FTF", "name": "Fake Tax-Free Income Fund"},
              {"symbol": "FTE", "name": "Fake Tax Exempt Portfolio"}, {"symbol": "FAKE", "name": "Fake Big Income Fund"},
              {"symbol": "FX", "name": "Fake Two Fund"}, {"symbol": "FCP", "name": "Fake Corp Common Stock"},
              {"symbol": "FA^B", "name": "Fake Income Fund Preferred"}, {"symbol": "SPY", "name": "SPDR S&P 500 ETF Trust"}]
    yahoo_d: dict[str, pd.DataFrame | None] = {}
    nav_d: dict[str, pd.Series | None] = {}
    fi = 1 - 0.086 / 21                                         # lo sconto torna verso la media: metà in circa 8 mesi
    totali = []
    for s in generici + speciali:
        e = rng.normal(0, 0.006, k)
        x = np.empty(k)
        x[0] = 0.0
        for i in range(1, k):
            x[i] = fi * x[i - 1] + e[i]
        p = rng.normal(-0.06, 0.04) + x
        if s == "FGN":
            p = p - 0.25 * np.array([d >= date(2020, 3, 2) for d in feriali])
        cedola = 0.06 / 252
        r_nav = rng.uniform(0.5, 1.1) * m + rng.normal(0, 0.006, k) - cedola
        r_nav[0] = 0.0
        nav = rng.uniform(10, 30) * np.exp(np.cumsum(r_nav))
        if s == "FLP":
            nav = nav * 3.0 / nav[0]
        prezzo = nav * np.exp(p)
        rett = prezzo * np.exp(cedola * t)
        dollari = np.exp(rng.normal(np.log(3e6), 0.5, k)) * (0.05 if s == "FIL" else 1.0)
        fr = np.ones(k)
        if s == "FSP":
            prima = np.array([d < FRAZIONAMENTO_FINTO for d in feriali])
            prezzo, nav = np.where(prima, prezzo * 0.5, prezzo), np.where(prima, nav * 0.5, nav)
            fr[int(np.flatnonzero(~prima)[0])] = 0.5
        if s in generici:
            totali.append(np.diff(np.log(rett), prepend=np.log(rett[0])))
        df = pd.DataFrame({"scambiata": prezzo, "rettificata": rett, "dollari": dollari, "frazionamento": fr},
                          index=pd.Index(feriali))[dentro]
        v = pd.Series(nav, index=pd.Index(feriali))
        if s == "FST":                                          # il valore netto della settimana: fermo quattro giorni su cinque
            v = v.groupby([d.isocalendar()[0] * 100 + d.isocalendar()[1] for d in feriali]).transform("first")
        if s == "FBD":
            v = v * 3.0
        if s == "FLT":
            df, v = df[df.index >= COMINCIA_FINTO], v[v.index >= COMINCIA_FINTO]
        if s == "FGN":
            df = df[df.index <= SPARISCE_FINTO]
        yahoo_d[s] = None if s == "FNY" else df
        nav_d[s] = None if s == "FNN" else v
    rp = np.exp(np.cumsum(np.mean(totali, axis=0) + rng.normal(0, 0.002, k)))
    rp[0] = 1.0
    rp = 20.0 * rp
    spy = 200.0 * np.exp(np.cumsum(np.concatenate([[0.0], m[1:]])))
    yahoo_d[CORTO] = pd.DataFrame({"scambiata": rp * np.exp(-0.07 / 252 * t) * 2, "rettificata": rp, "dollari": 5e6,
                                   "frazionamento": 1.0}, index=pd.Index(feriali))[dentro]
    yahoo_d[INDICE] = pd.DataFrame({"scambiata": spy * np.exp(-0.015 / 252 * t) * 1.2, "rettificata": spy, "dollari": 2e10,
                                    "frazionamento": 1.0}, index=pd.Index(feriali))[dentro]
    intere = {d for d in cal if (d.month, d.day) not in {(12, 24), (7, 3)}}

    def scarti(simboli: list[str], giorni: list[date]) -> dict[str, list[float]]:
        r2 = np.random.default_rng(seme + 1)
        out = {}
        for s in simboli:
            quante = 10 if s == "GAB" else len(giorni)
            centro = 6 * PB if s == CORTO else r2.uniform(15, 60) * PB
            out[s] = list(centro * np.exp(r2.normal(0, 0.3, quante)))
        return out
    return Fonti(lambda: (righe, "elenco finto"), nav_d.get, yahoo_d.get, lambda: intere, scarti)


# --- i dati (senza rete) ---------------------------------------------------------------------------------------------------------------
def controlla_indice(x: pd.DataFrame | None, nome: str) -> pd.DataFrame:
    """Lo SPY o PCEF di Yahoo: ci si ferma se manca, ha un giorno doppio, un prezzo mancante o non positivo, non va dal 2 gennaio 2015
    (entro il 12) al 31 dicembre 2024 o ha un buco di più di 10 giorni."""
    try:
        if x is None or not len(x):
            raise ValueError("nessun dato")
        x = x[[DATI_DAL <= d <= FINO for d in x.index]].sort_index()
        if x.index.duplicated().any():
            raise ValueError("giorni doppi nel file")
        v = x[["scambiata", "rettificata"]].to_numpy(float)
        if not np.isfinite(v).all() or (v <= 0).any():
            raise ValueError("prezzi mancanti o non positivi")
        if x.empty or x.index.min() > INIZIO_ENTRO or x.index.max() != FINO:
            raise ValueError(f"non copre dal 2 gennaio 2015 al 31 dicembre 2024 (dal {x.index.min() if len(x) else '—'} al "
                             f"{x.index.max() if len(x) else '—'})")
        buchi = [(a, b) for a, b in pairwise(x.index) if b - a > BUCO_MASSIMO]
        if buchi:
            raise ValueError(f"{len(buchi)} buchi di più di {BUCO_MASSIMO.days} giorni (il primo dal {buchi[0][0]} al {buchi[0][1]})")
    except Exception as e:                              # qualsiasi problema dei dati: ci si ferma
        raise fermata(f"{nome} di Yahoo", e) from e
    return x


def prepara(spy: pd.DataFrame | None, pcef: pd.DataFrame | None, fondi: Mapping[str, pd.DataFrame],
            nav: Mapping[str, pd.Series]) -> dict:
    """Il calendario (i giorni dello SPY), i controlli dei fondi, le matrici giorni × fondi della chiusura come scambiata, della
    rettificata, dei dollari scambiati e del valore netto, i prezzi del conto (con PCEF) e i conteggi."""
    spy = controlla_indice(spy, INDICE)
    pcef = controlla_indice(pcef, CORTO)
    cal = list(spy.index)
    in_cal = set(cal)
    esclusi: dict[str, list] = {"giorni doppi": [], "senza prezzi nel calendario": [], "senza un giorno in comune con il valore netto": [],
                                "controllo del valore netto": []}
    tolte, fuori_cal, tenuti, frazionamenti = Counter(), Counter(), {}, []
    for s in sorted(fondi):
        x = fondi[s]
        if x.index.duplicated().any():
            esclusi["giorni doppi"].append(s)
            continue
        x = x[[DATI_DAL <= d <= FINO for d in x.index]].sort_index()
        dentro = np.array([d in in_cal for d in x.index], dtype=bool)
        fuori_cal[s] = int((~dentro).sum())
        x = x[dentro]
        v = x[["scambiata", "rettificata"]].to_numpy(float)
        ok = np.isfinite(v).all(axis=1) & (v > 0).all(axis=1)
        tolte[s] = int((~ok).sum())
        x = x[ok]
        if x.empty:
            esclusi["senza prezzi nel calendario"].append(s)
            continue
        n = nav[s]
        n = n[~n.index.duplicated(keep="last")]
        n = n[[d in in_cal for d in n.index]]
        n = n[np.isfinite(n.to_numpy(float)) & (n.to_numpy(float) > 0)]
        comuni = sorted(set(x.index) & set(n.index))
        if not comuni:
            esclusi["senza un giorno in comune con il valore netto"].append(s)
            continue
        rapporto = float(n[comuni[0]] / x.at[comuni[0], "scambiata"])
        if not CONTROLLO[0] <= rapporto <= CONTROLLO[1]:
            esclusi["controllo del valore netto"].append((s, comuni[0], rapporto))
            continue
        tenuti[s] = (x, n)
        if "frazionamento" in x:
            for g, f in zip(x.index, x["frazionamento"].to_numpy(float)):
                if np.isfinite(f) and f != 1.0:
                    frazionamenti.append((s, g, f))
    nomi = sorted(tenuti)
    if not nomi:
        raise SystemExit("prova 67 fermata: nessun fondo con i prezzi di Yahoo e il valore netto del Nasdaq che passa il controllo.")
    S = pd.DataFrame({s: tenuti[s][0]["scambiata"] for s in nomi}).reindex(cal)
    R = pd.DataFrame({s: tenuti[s][0]["rettificata"] for s in nomi}).reindex(cal)
    D = pd.DataFrame({s: tenuti[s][0]["dollari"] for s in nomi}).reindex(cal)
    N = pd.DataFrame({s: tenuti[s][1] for s in nomi}).reindex(cal)
    p = np.log(S / N)
    riga = {g: k for k, g in enumerate(cal)}

    def salto(s: str, g: date) -> float:
        """Lo sconto del giorno del frazionamento meno l'ultimo sconto prima."""
        prima = p[s].iloc[:riga[g]].dropna()
        return float(p.at[g, s] - prima.iloc[-1]) if pd.notna(p.at[g, s]) and len(prima) else float("nan")
    salti = [(s, g, f, salto(s, g)) for s, g, f in frazionamenti]
    px = Prezzi(cal, pd.concat([R, pcef["rettificata"].reindex(cal).rename(CORTO)], axis=1),
                pd.concat([S, pcef["scambiata"].reindex(cal).rename(CORTO)], axis=1))
    primo = {s: tenuti[s][0].index.min() for s in nomi}
    mancano = {s: int(sum(1 for g in cal if primo[s] <= g <= px.ultimo[s]) - len(tenuti[s][0])) for s in nomi}
    nav_mancano = {s: int(N[s].loc[primo[s]:px.ultimo[s]].isna().sum()) for s in nomi}
    return {"cal": cal, "fondi": nomi, "S": S, "R": R, "D": D, "N": N, "px": px, "spy": spy["rettificata"].astype(float),
            "pcef": pcef, "esclusi": esclusi, "tolte": tolte, "fuori_cal": fuori_cal, "frazionamenti": salti, "primo": primo,
            "mancano": mancano, "nav_mancano": nav_mancano}


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima FRED: senza ci si ferma prima del Nasdaq
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    spy, pcef = f.yahoo(INDICE), f.yahoo(CORTO)
    controlla_indice(spy, INDICE)                         # lo SPY e PCEF prima delle centinaia di richieste dei fondi
    controlla_indice(pcef, CORTO)
    righe, fonte_elenco = f.elenco()
    candidati, conta, nomi, attaccati = scegli_dall_elenco(righe)
    nav, senza_nav = {}, []
    for s in candidati:
        x = f.valore_netto(s)
        if x is None or not len(x):
            senza_nav.append(s)
        else:
            nav[s] = x
    fondi, senza_yahoo = {}, []
    for s in sorted(nav):
        y = f.yahoo(s)
        if y is None or not len(y):
            senza_yahoo.append(s)
        else:
            fondi[s] = y
    d = prepara(spy, pcef, fondi, nav)
    cal, px = d["cal"], d["px"]
    sig = segnali(d)
    giorni_dec = sorted(g for g in ultimi_del_mese(cal) if PRIMA_DECISIONE <= g < FINO)
    if not giorni_dec or giorni_dec[0] != PRIMA_DECISIONE:
        raise SystemExit(f"prova 67 fermata: il 29 gennaio 2016 non è l'ultimo giorno di borsa di gennaio nei giorni dello SPY (le "
                         f"decisioni cominciano il {giorni_dec[0] if giorni_dec else '—'}): i dati di Yahoo non sono completi.")
    dec = decidi(cal, giorni_dec, sig, px, "z")
    dec_p = decidi(cal, giorni_dec, sig, px, "p")
    mai = sorted({s for x in dec.values() for s in x["ammessi"]["z"]})
    if not mai:
        raise SystemExit("prova 67 fermata: nessun fondo ammesso a nessuna decisione.")
    campione = giorni_del_campione(cal, f.intere())
    misurati = [CORTO, *mai]
    mezzi, info = mezzi_scarti(f.scarti(misurati, campione), misurati)
    cf = {s: Costi(mezzo_scarto=mezzi[s], slittamento=SLITTAMENTO, **IB_FISSO) for s in mai}
    cc = Costi(mezzo_scarto=mezzi[CORTO], slittamento=SLITTAMENTO, prestito_annuo=PRESTITO, **IB_FISSO)
    varianti = {"costi": (cf, cc), "costi doppi": ({s: x.raddoppiati() for s, x in cf.items()}, cc.raddoppiati()),
                "senza costi": ({s: Costi() for s in cf}, Costi()), "prestito al 3%": (cf, replace(cc, prestito_annuo=PRESTITO_LETTURA))}
    giorni = [g for g in cal if PRIMA_DECISIONE <= g <= FINO]
    cassa = contanti(giorni, tassi)
    scelte = {T: x["scelti"] for T, x in dec.items()}
    out = {k: conto(giorni, px, scelte, a, b, cassa) for k, (a, b) in varianti.items()}
    scelte_p = {T: x["scelti"] for T, x in dec_p.items()}
    out_p = {k: conto(giorni, px, scelte_p, *varianti[k], cassa) for k in ("costi", "senza costi")}
    g = {k: out[k]["rendimenti"] for k in ("costi", "costi doppi", "senza costi")}
    spy_r = sui_giorni(d["spy"], giorni)[0]
    sc, senza_sc = scala(dec, px, FINO)
    return {"elenco": {"fonte": fonte_elenco, "conta": conta, "candidati": candidati, "nomi": nomi, "attaccati": attaccati,
                       "righe": len(righe)},
            "senza_nav": senza_nav, "senza_yahoo": senza_yahoo, "dati": d, "sig": sig, "dec": dec, "dec_p": dec_p, "mai": mai,
            "campione": campione, "mezzi": mezzi, "info_scarti": info, "out": out, "out_p": out_p, "g": g, "spy": spy_r,
            "giorni": giorni, "cassa": cassa, "scala": sc, "scala_senza": senza_sc}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> tuple[dict, dict]:
    """L'esame da sola e quello della miscela, tutto oltre i contanti (le funzioni della prova 59)."""
    tutte_o = oltre(tutte, tassi)
    e = esame_da_sola(c["g"], c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    mi = esame_miscela(c["g"]["costi"], c["g"]["costi doppi"], tutte["P025_miscela"], c["spy"], tassi)
    return e, mi


# --- i risultati -------------------------------------------------------------------------------------------------------------------------
def elenca(x: Sequence, quanti: int = 40) -> str:
    x = [str(v) for v in x]
    return (", ".join(x[:quanti]) + (f" … (altri {len(x) - quanti})" if len(x) > quanti else "")) if x else "nessuno"


def pb(x: float) -> str:
    return f"{x / PB:.1f}" if np.isfinite(x) else "—"


def riassunto_mesi(x: pd.Series) -> str:
    x = x.dropna()
    if not len(x):
        return "nessun mese"
    t = t_di(x.to_numpy(float))
    return f"{x.mean():+.2%} al mese (t {t:.2f}, mesi in guadagno {(x > 0).mean():.0%}, {len(x)} mesi)"


def solo_fermo(c: dict) -> dict[str, int]:
    """I fondi fuori **solo** per il valore netto «fermo» (prezzo, scambi e z a posto), con quanti mesi (revisione del programma del 6
    dicembre 2026: il valore netto al centesimo fa sembrare fermi i fondi che si muovono poco)."""
    sig, cal = c["sig"], c["dati"]["cal"]
    a, fondi, riga = sig["np"], sig["fondi"], {g: k for k, g in enumerate(cal)}
    out: dict[str, int] = {}
    for T in c["dec"]:
        k = riga[T] - 1
        s_, z_, c_, l_ = (a[x][k] for x in ("S", "z", "cambia", "liq"))
        solo = np.isfinite(s_) & (s_ >= PREZZO_MINIMO) & (l_ >= LIQUIDITA_MINIMA) & np.isfinite(z_) & ~(c_ >= QUOTA_CAMBIO)
        for j in np.flatnonzero(solo):
            out[fondi[j]] = out.get(fondi[j], 0) + 1
    return dict(sorted(out.items()))


def sconti_sospetti(c: dict) -> list[str]:
    """I fondi con uno sconto oltre il 40% in valore assoluto o un salto dello sconto oltre 0,15 in un giorno (fuori dai giorni dei
    frazionamenti): un simbolo del valore netto che non è di quel fondo li farebbe vedere (revisione del programma, da leggere)."""
    p = c["sig"]["p"]
    fr = {(s, g) for s, g, _, _ in c["dati"]["frazionamenti"]}
    salti = p.diff().abs()
    out = []
    for s in p.columns:
        alto = float(p[s].abs().max()) if p[s].notna().any() else float("nan")
        grandi = [g for g, v in salti[s].items() if v > 0.15 and (s, g) not in fr]
        if (np.isfinite(alto) and alto > 0.40) or grandi:
            out.append(f"{s} (sconto massimo {alto:+.2f} in valore assoluto; salti oltre 0,15: {len(grandi)}"
                       + (f", il primo il {grandi[0]}" if grandi else "") + ")")
    return out


def righe_dei_dati(c: dict) -> list[str]:
    el, d = c["elenco"], c["dati"]
    conta = el["conta"]
    esc = d["esclusi"]
    cal = d["cal"]
    tardi = sorted(s for s, g in d["primo"].items() if g > cal[0] + BUCO_MASSIMO)
    spariti = sorted(f"{s} ({d['px'].ultimo[s]})" for s in d["fondi"] if d["px"].ultimo[s] < FINO)
    controllo = ", ".join(f"{s} ({r:.2f} il {g})" for s, g, r in esc["controllo del valore netto"]) or "nessuno"
    salti = ", ".join(f"{s} il {g} (rapporto {f:g}, salto di p {v:+.3f})" for s, g, f, v in d["frazionamenti"]) or "nessuno"
    return [
        (f"* **L'elenco** ({el['fonte']}): {el['righe']} titoli; non di tre lettere {conta['non di tre lettere']}, lo SPY o PCEF "
         f"{conta['lo SPY o PCEF']}, senza le parole del nome {conta['senza le parole del nome']}, **comunali {conta['comunali']}** (di "
         f"cui fuori solo per «Muni» attaccato a una parola, la lettura delle ambiguità: {elenca(el['attaccati'])}); **candidati "
         f"{conta['candidati']}**."),
        (f"* **Il valore netto del Nasdaq**: senza valore netto {len(c['senza_nav'])} ({elenca(c['senza_nav'])}); con il valore netto ma "
         f"senza i prezzi di Yahoo {len(c['senza_yahoo'])} ({elenca(c['senza_yahoo'])}); fuori per un giorno doppio "
         f"{elenca(esc['giorni doppi'])}; senza prezzi nel calendario {elenca(esc['senza prezzi nel calendario'])}; senza un giorno in "
         f"comune {elenca(esc['senza un giorno in comune con il valore netto'])}; **fuori per il controllo** (valore netto diviso prezzo "
         f"il primo giorno in comune) {len(esc['controllo del valore netto'])}: {controllo}."),
        (f"* **I fondi della prova**: {len(d['fondi'])}; nati dopo l'inizio del 2015 (i primi prezzi dopo il {cal[0] + BUCO_MASSIMO}) "
         f"{len(tardi)}; **spariti prima del 31 dicembre 2024** {len(spariti)} ({elenca(spariti)}); fondi con un frazionamento nel "
         f"periodo (il salto dello sconto nel giorno, da leggere): {salti}."),
        (f"* **I giorni**: il calendario dello SPY di Yahoo ha {len(cal)} giorni dal {cal[0]} al {cal[-1]}; giorni senza la riga di "
         f"Yahoo fra il primo e l'ultimo di ogni fondo, in tutto {sum(d['mancano'].values())} (fondi con almeno uno "
         f"{sum(1 for v in d['mancano'].values() if v > 0)}); righe di Yahoo fuori dal calendario lasciate {sum(d['fuori_cal'].values())}; "
         f"righe con un prezzo mancante o non positivo tolte {sum(d['tolte'].values())}; sedute senza il valore netto fra il primo e "
         f"l'ultimo prezzo {sum(d['nav_mancano'].values())}."),
        (f"* **I contanti**: circa {c['cassa'].mean() * 252:.2%} l'anno dal {c['giorni'][1]} al {c['giorni'][-1]} ({c['fonte_tassi']})."),
        ("* **Fuori solo per il valore netto «fermo»** (il valore netto al centesimo: un fondo che si muove poco sembra fermo; fondo e mesi "
         "di decisione): " + (", ".join(f"{s} {n}" for s, n in solo_fermo(c).items()) or "nessuno") + "."),
        ("* **Sconti sospetti** (oltre il 40% o un salto oltre 0,15 in un giorno, fuori dai frazionamenti: da leggere, niente si toglie): "
         + ("; ".join(sconti_sospetti(c)) or "nessuno") + ".")]


def righe_ammessi(c: dict) -> list[str]:
    dec = c["dec"]
    per_anno_: dict[int, list] = {}
    for T, x in dec.items():
        per_anno_.setdefault(T.year, []).append(x)
    out = []
    for y, xs in sorted(per_anno_.items()):
        a = [x["ammessi"] for x in xs]
        distinti = len({s for x in a for s in x["z"]})
        fuori = ", ".join(f"{f} {np.mean([x['fuori'][f] for x in a]):.0f}" for f in FILTRI)
        out.append(f"{y}: ammessi {np.mean([len(x['z']) for x in a]):.0f} su {np.mean([x['con_prezzo'] for x in a]):.0f} con il "
                   f"prezzo ({distinti} fondi diversi nell'anno); fuori: {fuori}")
    riempiti = sum(1 for x in dec.values() if x["riempiti"])
    pochi = sum(1 for x in dec.values() if len(x["ammessi"]["z"]) < NUMERO)
    return [("* **I fondi ammessi ogni anno** (la media delle decisioni dell'anno; fuori per ciascun filtro fra quelli con il prezzo a "
             "T−1): " + "; ".join(out) + "."),
            (f"* **Le decisioni** {len(dec)}: con meno di 20 ammessi {pochi}; con 20 fondi presi anche sopra il 40% più basso (20-49 "
             f"ammessi) {riempiti}; posti vuoti (scelti senza la chiusura di T) "
             f"{len(c['out']['costi']['registro']['posti_vuoti'])}; fondi spariti in mano "
             f"{elenca(f'{s} ({g})' for g, s in c['out']['costi']['registro']['spariti'])}; compravendite all'ultima chiusura che c'era "
             f"{len(c['out']['costi']['registro']['prezzi_vecchi'])}.")]


def righe_ricambio(c: dict) -> list[str]:
    o = c["out"]
    reg = o["costi"]["registro"]
    rib = [r for r in reg["ribilanciamenti"][1:-1]]                    # senza l'ingresso e la chiusura finale
    giri = pd.Series([(r["comprato"] + r["venduto"]) / 2 / (QUOTA * r["valore"]) for r in rib], index=[r["giorno"] for r in rib])
    anno = giri.groupby([d.year for d in giri.index]).sum() if len(giri) else pd.Series(dtype=float)
    entrati = np.mean([len(x["entrati"]) for T, x in list(c["dec"].items())[1:]]) if len(c["dec"]) > 1 else float("nan")
    gc, gs = c["g"]["costi"], c["g"]["senza costi"]
    costo_anno = (gs.mean() - gc.mean()) * 252
    pagato = reg["mezzo_pesato"] / reg["scambiato_fondi"] if reg["scambiato_fondi"] else float("nan")
    return [
        (f"* **Il ricambio**: a ogni decisione entrano in media {entrati:.1f} fondi su 20; scambiato in media il {giri.mean():.1%} della "
         f"metà del conto (un lato); per anno " + " ".join(f"{y}: {v:.1f} volte" for y, v in anno.items()) + "."),
        (f"* **I costi pagati** (capitale {CAPITALE:,.0f} dollari): commissioni {reg['commissioni']:,.0f} dollari, scarto e slittamento "
         f"{reg['scarto']:,.0f}, prestito di PCEF {reg['prestito']:,.0f}; interessi dei contanti {reg['interessi']:,.0f}; in rendimento "
         f"{costo_anno:.2%} l'anno; la metà scarto media pagata sui fondi (pesata con i dollari) {pb(pagato)} punti base; scambiato nei "
         f"fondi {reg['scambiato_fondi']:,.0f} dollari, in PCEF {reg['scambiato_pcef']:,.0f}.")]


def righe_scarto(c: dict) -> list[str]:
    info, mezzi = c["info_scarti"], c["mezzi"]
    fondi = [s for s in c["mai"]]
    misurati = [mezzi[s] for s in fondi if info[s][0] >= MINIMO_MISURE]
    non = [s for s in fondi if info[s][0] < MINIMO_MISURE]
    q = np.quantile(misurati, [0.1, 0.25, 0.5, 0.75, 0.9]) if misurati else [float("nan")] * 5
    return [(f"* **Lo scarto misurato** ({len(c['campione'])} giorni a caso a seduta intera dal 2016 al 2024, seme {SEME_SCARTO}, alle "
             f"15:59): {len(fondi)} fondi ammessi almeno una volta; con almeno 20 misure {len(misurati)}: la metà scarto in punti base, "
             f"10° percentile {pb(q[0])}, 25° {pb(q[1])}, **mediana {pb(q[2])}**, 75° {pb(q[3])}, 90° {pb(q[4])}; con 10 punti base (meno "
             f"di 20 misure) {len(non)} ({elenca(non)}). PCEF: {pb(mezzi[CORTO])} punti base ({info[CORTO][0]} misure).")]


def righe_lato_comprato(c: dict, tassi: pd.Series) -> list[str]:
    lg = pd.Series(c["out"]["senza costi"]["registro"]["lungo"], dtype=float).sort_index()
    px = c["dati"]["px"]
    giorni = c["giorni"]
    pc = pd.Series({g: px.r(CORTO, g) / px.r(CORTO, p) - 1 for p, g in pairwise(giorni)}).reindex(lg.index)
    sp = c["spy"].reindex(lg.index)
    out = []
    for nome, x in (("il lato comprato", lg), ("PCEF", pc), ("lo SPY", sp)):
        x = x.dropna()
        out.append(f"{nome} {x.mean() * 252:+.1%} l'anno, Sharpe oltre i contanti {sr(oltre_i_contanti(x, tassi)):.2f}")
    diff = []
    for nome, x in (("PCEF", pc), ("lo SPY", sp)):
        dx = (lg - x).dropna()
        diff.append(f"contro {nome} {dx.mean() * 252:+.1%} l'anno (t {t_di(dx.to_numpy(float)):.2f}, correlazione "
                    f"{correlazione(lg, x.dropna()):.2f})")
    return [f"* **Il lato comprato da solo** (prima dei costi, i giorni dal {lg.index.min()} al {lg.index.max()}): " + "; ".join(out)
            + ". Il lato comprato " + "; ".join(diff) + "."]


def righe_scala(c: dict) -> list[str]:
    sc = c["scala"]
    if sc.empty:
        return ["* **La scala**: nessun mese con almeno cinque fondi ammessi."]
    parti = [f"gruppo {k}: {riassunto_mesi(sc[k])}" for k in sc.columns]
    return [(f"* **La scala** (ogni mese i fondi ammessi in cinque gruppi per z, il gruppo 1 il più a sconto; il mese dopo meno PCEF, "
             f"prima dei costi; {len(sc)} mesi; fuori perché senza la chiusura di T {c['scala_senza']}): " + "; ".join(parti)
             + f". **Il gruppo 1 meno il gruppo 5: {riassunto_mesi(sc[1] - sc[sc.columns[-1]])}** (deve scendere dal gruppo 1 al 5).")]


def righe_altre(c: dict, tassi: pd.Series) -> list[str]:
    gc = c["g"]["costi"]
    so = oltre_i_contanti(c["spy"], tassi)
    out = []
    for nome, anni in (("2020", {2020}), ("2022", {2022})):
        x, s = negli_anni(gc, anni), negli_anni(c["spy"], anni)
        out.append(f"* **{nome}**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(oltre_i_contanti(x, tassi)):.2f}, perdita "
                   f"massima {dd(x):.1%}), lo SPY {tot(s):+.1%} ({sr(negli_anni(so, anni)):.2f}).")
    p3 = c["out"]["prestito al 3%"]["rendimenti"]
    out.append(f"* **Il prestito di PCEF al 3%** (gli altri costi come prima): guadagno totale {tot(p3):+.1%}, Sharpe oltre i contanti "
               f"{sr(oltre_i_contanti(p3, tassi)):.2f} (con l'1%: {tot(gc):+.1%}, {sr(oltre_i_contanti(gc, tassi)):.2f}).")
    rp, rps = c["out_p"]["costi"]["rendimenti"], c["out_p"]["senza costi"]["rendimenti"]
    giri_p = [(r["comprato"] + r["venduto"]) / 2 / (QUOTA * r["valore"]) for r in c["out_p"]["costi"]["registro"]["ribilanciamenti"][1:-1]]
    out.append(f"* **La regola semplice dello studio** (i 20 con lo sconto p più basso, non lo z; stessa tenuta, pesi e costi): guadagno "
               f"totale con i costi {tot(rp):+.1%}, Sharpe oltre i contanti con i costi {sr(oltre_i_contanti(rp, tassi)):.2f}, senza costi "
               f"{sr(oltre_i_contanti(rps, tassi)):.2f}; perdita massima {dd(rp):.1%}; scambiato in media il "
               f"{np.mean(giri_p) if giri_p else float('nan'):.1%} della metà del conto a ogni decisione; correlazione con la strategia "
               f"{correlazione(rp, gc):.2f}. Anno per anno: " + " ".join(f"{y}: {v:+.1%}" for y, v in per_anno(rp).items()) + ".")
    return out


def tabella(c: dict, e: dict) -> list[str]:
    g, go, ast, sp = c["g"], e["go"], e["ast"], c["spy"]
    gc = g["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    return ["| | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}; l'ingresso alla chiusura del {c['giorni'][0]}) | {len(sp)} |",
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
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def testo_risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    gc = c["g"]["costi"]
    tassi = c["tassi"]
    passa = e["passa"] or mi["entra"]
    return [
        "# Prova 67 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p067` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P067_sconto_dei_fondi_chiusi.md` (committate prima). Dal {gc.index.min()} al {gc.index.max()}. L'elenco e il valore netto del "
         f"Nasdaq, i prezzi di Yahoo (la chiusura come scambiata per lo sconto e le azioni, la rettificata per i rendimenti), lo scarto dalle "
         f"quotazioni di Alpaca, {c['fonte_tassi']} (i contanti del conto al tasso, il valore del giorno prima /360 per giorno di "
         "calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto "
         f"dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate prima del lancio più le 2 della prova)."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola (2016-2024)", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "", riga_miscela(mi), "",
        "## Da leggere accanto (non cambiano l'esito)", "", *righe_ammessi(c), *righe_ricambio(c), *righe_scarto(c),
        *righe_lato_comprato(c, tassi), *righe_scala(c), *righe_altre(c, tassi), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Passa un esame: prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la famiglia "
         "«prezzo contro valore netto dei fondi chiusi» non l'ha mai usato." if passa
         else "Nessuno dei due esami passa: il periodo chiuso non si apre."), "",
        "Nel conto: 2 prove (la strategia e la miscela)."]


def main(finta: bool = False):
    if not finta:
        _INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    tassi, gc = c["tassi"], c["g"]["costi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P067_")}
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {SERIE: gc, SERIE_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    e, mi = esami(c, tutte, tassi)
    sc = c["scala"]
    corto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}"),
        (f"fondi: candidati {len(c['elenco']['candidati'])}, nella prova {len(c['dati']['fondi'])}, ammessi almeno una volta "
         f"{len(c['mai'])}; decisioni {len(c['dec'])}"),
        ("la scala (gruppo meno PCEF al mese, prima dei costi): " + ", ".join(f"{k}: {sc[k].mean():+.2%}" for k in sc.columns)
         if not sc.empty else "la scala: nessun mese")]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (Nasdaq, Yahoo, FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il "
              "risultato, nessun file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e, mi, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)

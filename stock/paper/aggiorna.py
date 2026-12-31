"""Paper a tavolino delle prove 60 e 61 (decisione del proprietario del 15 dicembre 2026: «60 e 61 paper») e della prova 35 (17 dicembre 2026:
«la 35 mi raccomando in paper»). Solo calcoli e file: nessun ordine.

    python3 -m stock.paper.aggiorna      # rilanciabile ogni giorno (idempotente): aggiunge i giorni nuovi e riscrive STATO_PAPER.md

Linee (ognuna parte da 100): 60-V1, 60-V5 (prova 60), 61-V1, 61-V2 (prova 61), SPY (base chiusura, confronto delle 61) e SPY-apertura (base
apertura-apertura, confronto delle 60); 35-IBS-QQQ (prova 35, «A IBS | QQQ | soglia=0.1 | uscita=t+2») e QQQ (tenuto, suo
confronto), dal 18/12/2026. Segnali, bande, costi e tempi sono quelli di REGOLE.md e VERIFICA.md delle due prove: le funzioni del
segnale si importano da prova.py senza modificarle (P60.sigma, P60.decisioni, P60.quote; P61.fine_mese, P61.bersagli, P61.ordini, P61.limita);
qui c'e' solo la contabilita' giornaliera, scritta come in P60.conto e P61.simula ma che comincia dal giorno di partenza.

PERIODO CHIUSO (stock/VAULT.md): i prezzi dal 2025 si leggono SOLO per i segnali (finestre di 21-252 giorni) e le quote dalla decisione del
15/12/2026 in avanti. E' VIETATO calcolare, stampare o salvare un rendimento di strategia per una data prima del 16/12/2026: lo impediscono
`_guardia` (il motore rifiuta una partenza prima del 16/12/2026 se i dati passano il 31/12/2024) e `controlla_righe` (prima di scrivere).
Per la 35 la data e' il 18/12/2026 (`_guardia_35`, `controlla_righe`): l'IBS usa solo la barra del giorno, quindi il motore riceve i prezzi
solo dalla chiusura della decisione (17/12/2026) in avanti; P35.simula_ibs si importa da prova.py senza modificarlo.

Prove 20 e 50 (promosse al paper con la regola del 17 dicembre, stock/ELENCO_PROVE.md): 20-vigilia («CAL | calendario=vigilia di festa |
entrata=-5 | uscita=5 | SPY | lungo») e 50-VIX9D (B3, fuori dallo SPY se il VIX9D supera il VIX), dal 18/12/2026: decisione alla chiusura del
17/12/2026, primo ordine alla chiusura del 18/12/2026 (le due prove entrano ed escono alla chiusura). Si importano senza modifiche
P20.calendari, P20.eventi_fondi, P20.simula_gambe (con fabbrica.simula della 18) e P50.su_calendario, P50.segnale, P50.simula_b. Nessuna riga
prima del 18/12/2026 (`_guardia_nuove`, `controlla_righe`).

Prova 56 (promossa al paper con la stessa regola, 17 dicembre): 56-incertezza, versione V4 «DZ4 sopra 1 fuori» (fuori dallo SPY se la
variazione a 4 settimane della z a 156 settimane dell'indice giornaliero dell'incertezza dai giornali, FRED USEPUINDXD, e' sopra +1). Decisione
ogni venerdi' (ultimo giorno di borsa della settimana) con il dato fino al giorno prima, ordine alla chiusura; prima decisione venerdi'
18/12/2026. Si importano senza modifiche P56.serie_e5, v5_vix, giorni_decisione, giorno_dati, segnali, eventi, rendimenti (INIZIO e FINE del
modulo si impostano solo durante la chiamata e si rimettono). Nessuna riga prima del 18/12/2026 (`_guardia_56`, `controlla_righe`).

Prova 13 (17 dicembre): 13-notte, variante 1 «C_posizioni» (la notte fra azioni, 50 lunghe e 50 corte in pari fra le 500 dell'universo, segnale
della prova 6 variante 3 con W = 252), entrata all'asta di chiusura, uscita all'asta d'apertura del giorno dopo (prezzi = Open e Close della barra
giornaliera di Alpaca); tre serie: costi della prova, +1 e +2 punti base per lato (13-notte+1pb, 13-notte+2pb). Prima decisione alla chiusura
del 18/12/2026. Si importano senza modifiche P6.prepara, P13.serie_notte, tassi_da_costi, posizioni_di. Nessuna riga prima del
18/12/2026 (`_guardia_13`, `controlla_righe`). L'universo di ogni mese si salva una volta sola in universo_13.csv (solo simboli).
Dal 22 dicembre (richiesta del proprietario) anche 13-notte-L2: la 13-notte a leva 2 come la gestione A della prova 118 (netto x 2, costi compresi).

Prove 88 e 96 (17 dicembre, stessa regola): 88-IEF-fine-mese (variante 3: IEF comprato alla chiusura di T-3 e venduto alla chiusura di T0,
l'ultimo giorno di borsa del mese, dal calendario pubblicato; contanti DTB3 il resto) e 96-volatilità (variante 4: l'ultimo giorno di borsa del
mese, dopo la chiusura, SPY se la volatilita' a 21 giorni e' sotto l'80 percentile dei 1.000 giorni prima, contanti se sopra, regola dei due
giorni; ordine all'apertura dopo). Prima decisione alla chiusura del 18/12/2026, riga di partenza 100; righe sul conto (contanti dentro, come
nelle prove). Si importano senza modifiche P88.finestre, posizione, simula e P96.segnale_soglia, PESO, posizioni, aggiorna, serie_conto.
Nessuna riga prima del 18/12/2026 (`_guardia_88_96`, `controlla_righe`).

Prova 116 (promossa il 20 dicembre 2026): 116-DIX-GEX, versione V5 «quota dosata» (SPY al 125% se non G20 e D50, al 50% se G20, al 100%
altrimenti; soglie dai 504 valori del DIX e della GEX di SqueezeMetrics prima di ogni giorno; prestito 3% l'anno sulla parte oltre il 100%,
contanti DTB3 sulla parte non investita). Il dato del giorno t decide la quota dall'apertura di t+2. Partenza lunedi' 21/12/2026 (valore 100):
prima quota dal DIX del 17/12/2026. Si importano senza modifiche P116.segnali, bersagli, sul_calendario, simula. Nessuna riga prima del
21/12/2026 (`_guardia_116`, `controlla_righe`). Prezzi: barre giornaliere aggiustate dello SPY di Alpaca, come la prova (REGOLE.md non ammette
altre fonti).

FONTI (19/12/2026: FRED risponde 403 «Access Denied» a questa macchina e il giro si fermava tutto). Ogni fonte si scarica da sola; una che
non risponde ferma SOLO le linee che la usano (tabella FONTI, come quella di stock/demo2/esegui.py): quel giorno non scrivono righe e lo
stato lo dice; le altre scrivono come sempre. Riserve, usate solo se FRED non risponde e solo se danno gli stessi numeri di FRED:
* DFF: il tasso effettivo dei fondi federali della New York Fed (FRED riempie i giorni senza tasso, fine settimana e feste della Fed, con il
  giorno lavorativo prima: `dff_da_effr`). A ogni uso si confronta con le copie FRED salvate in casa (COPIE_FRED, `coincide`): se una data o
  un valore non coincide, la riserva non si usa e le 60 e 61 restano ferme. Confronto del 19/12/2026: uguale su tutti i 3.939 giorni dal
  1/3/2016 al 12/12/2026 (8 copie, differenza massima 0).
* USEPUINDXD (la 56): NESSUNA riserva. Il file di policyuncertainty.com (da cui FRED prende l'indice) il 19/12/2026 dava gli stessi numeri
  delle copie FRED fino al 17/11/2026 ma non negli ultimi 30 giorni (l'indice si rivede per circa un mese e le due fonti non sono allineate:
  per il 17/12 FRED 792,07, il file 644,28): sono proprio i giorni del segnale. La 56 resta ferma finche' FRED non torna.
* DTB3 (60, 88, 96): NESSUNA riserva (i tassi dei buoni del Tesoro non sono la stessa serie): restano ferme finche' FRED non torna.
* La 116 usa il DTB3 solo nei giorni con la quota sotto 1 (meta' in contanti): non e' nella tabella FONTI. Con la quota da 1 in su i contanti
  sono zero e il tasso non entra nel conto (uguale al bit). Senza il DTB3 la 116 scrive fino al giorno prima del primo giorno al 50% e poi
  aspetta che FRED torni (`linea_116`).
"""
from __future__ import annotations

import csv
import io
import math
import re
import subprocess
import sys
import time
import warnings
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault
from stock.paper import ordine
from stock.ricerca.prova_060 import prova as P60
from stock.ricerca.prova_061 import prova as P61
from stock.ricerca.prova_035 import prova as P35
from stock.ricerca.prova_018 import fabbrica as FB
from stock.ricerca.prova_020 import griglia as G20, prova as P20
from stock.ricerca.prova_050 import prova as P50
from stock.ricerca.prova_056 import prova as P56
from stock.ricerca.prova_006 import prova as P6
from stock.ricerca.prova_013 import prova as P13
from stock.ricerca.prova_088 import prova as P88
from stock.ricerca.prova_153 import chiuso_2025_2026 as P153   # solo conto_pratico (la versione consigliata dal revisore)
from stock.ricerca import contanti as CT
with warnings.catch_warnings():                      # prova_096 e prova_116 spengono gli avvisi all'import: qui solo per la durata dell'import
    from stock.ricerca.prova_096 import prova as P96
    from stock.ricerca.prova_116 import prova as P116

QUI = Path(__file__).parent
NOME_CSV, NOME_STATO = "paper_60_61.csv", "STATO_PAPER.md"
INIZIO = pd.Timestamp("2026-12-16")                 # primo giorno di borsa del paper (ordini all'apertura)
DECISIONE_INIZIALE = pd.Timestamp("2026-12-15")     # chiusura che decide le quote di partenza
DA_SCARICARE = "2025-06-01"                         # solo per riempire le finestre dei segnali (252 + 63 giorni)
NY = ZoneInfo("America/New_York")
CHIUSURA_PRONTA = (16, 15)                          # un giorno e' chiuso dalle 16:15 di New York
AGENTE = {"User-Agent": "Mozilla/5.0"}
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd={d}"
V60 = {"60-V1": 1, "60-V5": 5}
V61 = {"61-V1": 1, "61-V2": 2}
V35 = {"35-IBS-QQQ": {"fondo": "QQQ", "soglia": 0.1, "U": 2}}   # la versione fissata in stock/ricerca/CHIUSO_TUTTE.md
INIZIO_35 = pd.Timestamp("2026-12-18")              # primo giorno di borsa della 35 (ordine all'apertura)
DECISIONE_35 = pd.Timestamp("2026-12-17")           # chiusura che decide la posizione di partenza della 35
LINEE_60_61 = list(V60) + list(V61) + ["SPY", "SPY-apertura"]
LINEE_35 = list(V35) + ["QQQ"]
V20 = {"20-vigilia": "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"}   # stock/ricerca/CHIUSO_TUTTE.md
V50 = {"50-VIX9D": "B3_VIX9D_sopra_VIX_fuori"}                                                       # stock/ricerca/CHIUSO_TUTTE.md
INIZIO_NUOVE = pd.Timestamp("2026-12-18")           # primo giorno di borsa di 20 e 50 (primo ordine alla chiusura)
DECISIONE_NUOVE = pd.Timestamp("2026-12-17")        # chiusura che decide la partenza di 20 e 50
CALENDARIO_20 = date(2026, 11, 2)                   # le finestre della 20 si contano da qui (solo date, calendario pubblicato): revisione
                                                    # del 18/12/2026, Alto 1 (la finestra di Natale, gia' cominciata, fa saltare Capodanno)
LINEE_20_50 = list(V20) + list(V50)
V56 = {"56-incertezza": 4}                           # variante 4 = V4_DZ4_sopra_1_fuori (stock/ricerca/CHIUSO_TUTTE.md)
INIZIO_56 = pd.Timestamp("2026-12-18")              # prima decisione (venerdi'), ordine alla chiusura; prima riga, valore 100
LINEE_56 = list(V56)
DA_SCARICARE_56 = "2023-01-01"                      # solo per le finestre del segnale (156 settimane + 4 + 5 giorni)
URL_FRED_EPU = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD&cosd=" + DA_SCARICARE_56
V13 = {"13-notte": 0.0, "13-notte+1pb": 0.0001, "13-notte+2pb": 0.0002}   # prova 13 variante 1; costo in piu' per lato (ogni asta)
INIZIO_13 = pd.Timestamp("2026-12-18")              # prima decisione e primo ordine (asta di chiusura); riga di partenza, valore 100
LINEE_13 = list(V13)
LEVA_13 = {"13-notte-L2": 2.0}                      # la 13-notte a leva fissa (prova 118, gestione A): lunghe 100% e corte 100% del conto, il massimo di
LINEE_13_LEVA = list(LEVA_13)                       # Alpaca di notte; nessun interesse sul debito (le lunghe non superano il conto)
DA_SCARICARE_13 = "2025-06-01"                      # solo per le finestre del segnale (252 giorni) e degli scambi (60)
NOME_UNIVERSO_13 = "universo_13.csv"
V88 = {"88-IEF-fine-mese": "V3"}                     # prova 88 variante 3 (IEF da T-3 a T0), stock/ricerca/prova_088/chiuso_2025_2026.py
V96 = {"96-volatilità": "V4"}                        # prova 96 variante 4 (soglia di volatilita', senza modello), prova_096/chiuso_2025_2026.py
DECISIONE_88_96 = pd.Timestamp("2026-12-18")        # prima decisione (chiusura); riga di partenza, valore 100
LINEE_88, LINEE_96 = list(V88), list(V96)
LINEE_88_96 = LINEE_88 + LINEE_96
DA_SCARICARE_96 = "2022-01-01"                      # solo per la soglia della 96 (1.000 volatilita' a 21 giorni prima della decisione)
V116 = {"116-DIX-GEX": "V5"}                         # prova 116 variante 5 «quota dosata», stock/ricerca/prova_116/chiuso_2025_2026.py
INIZIO_116 = pd.Timestamp("2026-12-21")             # partenza (valore 100) e primo ordine, all'apertura, con la quota del DIX del 17/12
DECISIONE_116 = pd.Timestamp("2026-12-17")          # la riga del DIX che decide la quota del primo giorno (ordine all'apertura di t+2)
LINEE_116 = list(V116)
LINEE_153 = ["153-SPY-IEF"]                          # prova 153: SPY sempre 100% piu' IEF 95% a debito negli ultimi 3 giorni di borsa del mese
INIZIO_153 = pd.Timestamp("2026-12-23")             # partenza (valore 100) alla chiusura; prima finestra dalla chiusura del 28/12/2026
URL_DIX = "https://squeezemetrics.com/monitor/static/DIX.csv"
DA_SCARICARE_116 = "2026-12-01"                     # SPY di Alpaca: servono solo i giorni dalla partenza (il segnale usa solo il DIX)
RITARDO_ALPACA = timedelta(minutes=16)              # Alpaca gratuito non da' gli ultimi 15 minuti: la barra del giorno e' intera dalle 16:31
LINEE = LINEE_60_61 + LINEE_35 + LINEE_20_50 + LINEE_56 + LINEE_13 + LINEE_13_LEVA + LINEE_88_96 + LINEE_116 + LINEE_153
URL_CBOE = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv"
SIMBOLI = ["SPY"] + list(P61.CLASSI)
BASE_DOLLARI = 10_000.0                             # da quanto parte ogni linea, uguale per tutte (il proprietario, 30/12/2026); nel file resta l'indice da 100
COLONNE = ["data", "linea", "tipo", "quota", "lordo", "costi", "rendimento_netto", "valore"]
# Le fonti di ogni linea (le chiavi dei dati scaricati): una fonte non arrivata ferma solo queste linee (linee_ferme)
FONTI = {**{n: ("SPY", "DFF", "DTB3") for n in V60}, **{n: tuple(SIMBOLI) + ("DFF",) for n in V61}, "SPY": ("SPY",), "SPY-apertura": ("SPY",),
         **{n: ("QQQ",) for n in LINEE_35}, **{n: ("SPY",) for n in V20}, **{n: ("SPY", "VIX9D", "VIX") for n in V50},
         **{n: ("SPY", "EPU", "VIX_Y") for n in V56}, **{n: ("P13",) for n in LINEE_13 + LINEE_13_LEVA}, **{n: ("IEF", "DTB3") for n in V88},
         **{n: ("SPY_96", "DTB3") for n in V96}, **{n: ("SPY_116", "DIX") for n in V116}, **{n: ("SPY", "IEF") for n in LINEE_153}}   # la 116 e il DTB3: in testa al file e linea_116
assert set(FONTI) == set(LINEE)
NOMI_FONTI = {**{s: f"Yahoo {s}" for s in SIMBOLI + ["QQQ", "IEF"]}, "SPY_96": "Yahoo SPY dal 2022", "VIX_Y": "Yahoo ^VIX",
              "DFF": "FRED DFF", "DTB3": "FRED DTB3", "EPU": "FRED USEPUINDXD", "VIX9D": "Cboe VIX9D", "VIX": "Cboe VIX", "P13": "Alpaca",
              "SPY_116": "Alpaca SPY", "DIX": "SqueezeMetrics DIX"}
assert {f for x in FONTI.values() for f in x} == set(NOMI_FONTI)
SENZA_RISERVA = {"DTB3": "nessuna riserva con gli stessi numeri: i tassi del Tesoro non sono la stessa serie; ferme finche' FRED non torna",
                 "EPU": "la riserva di policyuncertainty.com non da' gli stessi numeri di FRED negli ultimi 30 giorni: non usata; ferma finche' "
                        "FRED non torna"}
URL_NYFED = "https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json"
INIZIO_NYFED = "2016-03-01"                         # primo giorno del tasso effettivo pubblicato dalla New York Fed
_DATI_RICERCA = QUI.parent / "ricerca" / "dati"
COPIE_FRED = {"DFF": [_DATI_RICERCA / "p6c_fred_DFF.csv", _DATI_RICERCA / "p68_fred_DFF.csv", _DATI_RICERCA / "p61_fred_DFF.csv",
                      _DATI_RICERCA / "p62_fred_DFF.csv", _DATI_RICERCA / "p65_fred_DFF.csv", _DATI_RICERCA / "p74" / "fred_DFF.csv",
                      _DATI_RICERCA / "p75" / "fred_DFF.csv", QUI.parent / "ricerca" / "prova_073" / "dati" / "fred_DFF.csv"]}
TOLLERANZA = 0.005                                  # tassi con due decimali: «stessi valori entro gli arrotondamenti»
MINIMO_COMUNI = 250                                 # giorni in comune con le copie FRED, almeno
# Giorni di chiusura della borsa di New York (solo per sapere se l'ultimo giorno dei dati chiude la settimana o il mese)
FESTIVI = {date(*d) for d in [(2026, 1, 1), (2026, 1, 19), (2026, 2, 16), (2026, 4, 3), (2026, 5, 25), (2026, 6, 19), (2026, 7, 3), (2026, 9, 7),
                              (2026, 11, 26), (2026, 12, 25), (2027, 1, 1), (2027, 1, 18), (2027, 2, 15), (2027, 3, 26), (2027, 5, 31), (2027, 6, 18),
                              (2027, 7, 5), (2027, 9, 6), (2027, 11, 25), (2027, 12, 24)]}
FINE_FESTIVI = date(2027, 12, 31)


# ------------------------------------------------------------------ periodo chiuso
def _guardia(inizio: pd.Timestamp, ultima: pd.Timestamp) -> None:
    """Un rendimento prima del 16/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if inizio < INIZIO and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"partenza {inizio.date()} prima del {INIZIO.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  "nel periodo chiuso nessun rendimento prima del 16/12/2026 (stock/VAULT.md)")


def _guardia_35(decisione: pd.Timestamp, ultima: pd.Timestamp) -> None:
    """Una decisione della 35 prima del 17/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if decisione < DECISIONE_35 and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"35: decisione {decisione.date()} prima del {DECISIONE_35.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {INIZIO_35.date()} (stock/VAULT.md)")


def _guardia_nuove(decisione: pd.Timestamp, ultima: pd.Timestamp, prova: str) -> None:
    """Una partenza di 20 o 50 prima del 17/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if decisione < DECISIONE_NUOVE and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"{prova}: partenza {decisione.date()} prima del {DECISIONE_NUOVE.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {INIZIO_NUOVE.date()} (stock/VAULT.md)")


def _guardia_56(inizio: pd.Timestamp, ultima: pd.Timestamp) -> None:
    """Una partenza della 56 prima del 18/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if inizio < INIZIO_56 and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"56: partenza {inizio.date()} prima del {INIZIO_56.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {INIZIO_56.date()} (stock/VAULT.md)")


def controlla_righe(righe: list) -> None:
    ordine.controlla(r["linea"] for r in righe)          # la regola di pietra: una linea nuova solo dopo il 2025-2026 passato (stock/VAULT.md)
    for r in righe:
        prima = (INIZIO_35 if r["linea"] in LINEE_35 else INIZIO_NUOVE if r["linea"] in LINEE_20_50 else INIZIO_56 if r["linea"] in LINEE_56
                 else INIZIO_13 if r["linea"] in LINEE_13 + LINEE_13_LEVA else DECISIONE_88_96 if r["linea"] in LINEE_88_96
                 else INIZIO_116 if r["linea"] in LINEE_116 else INIZIO_153 if r["linea"] in LINEE_153 else INIZIO)
        if pd.Timestamp(r["data"]) < prima:
            raise vault.PeriodoChiuso(f"riga {r['linea']} del {r['data']}: nessuna riga prima del {prima.date()} (stock/VAULT.md)")


# ------------------------------------------------------------------ calendario
def prossimo_giorno(d) -> date:
    d = pd.Timestamp(d).date() + timedelta(days=1)
    while d.weekday() >= 5 or d in FESTIVI:
        d += timedelta(days=1)
    return d


def chiude_settimana(d) -> bool:
    d0 = pd.Timestamp(d).date()
    return prossimo_giorno(d0).isocalendar()[:2] != d0.isocalendar()[:2]


def chiude_mese(d) -> bool:
    d0, n = pd.Timestamp(d).date(), prossimo_giorno(d)
    return (n.year, n.month) != (d0.year, d0.month)


def futuri(dopo) -> list:
    """Giorni di borsa dopo `dopo` fino al 31/12/2027, dal calendario pubblicato della borsa di New York (FESTIVI)."""
    out, d = [], prossimo_giorno(dopo)
    while d <= FINE_FESTIVI:
        out.append(pd.Timestamp(d))
        d = prossimo_giorno(d)
    return out


def pubblicati(da, a) -> list:
    """Giorni di borsa in [da, a) dal calendario pubblicato (FESTIVI): solo date, nessun prezzo."""
    out, d = [], pd.Timestamp(da).date()
    while d.weekday() >= 5 or d in FESTIVI:
        d += timedelta(days=1)
    while d < pd.Timestamp(a).date():
        out.append(pd.Timestamp(d))
        d = prossimo_giorno(d)
    return out


def giorni_chiusi(idx: pd.DatetimeIndex, adesso: datetime) -> np.ndarray:
    oggi = adesso.date()
    pronto = (adesso.hour, adesso.minute) >= CHIUSURA_PRONTA
    g = np.array([x.date() for x in idx])
    return (g < oggi) | ((g == oggi) & pronto)


# ------------------------------------------------------------------ dati
def _yahoo(s: str, da: str = DA_SCARICARE) -> pd.DataFrame:
    p1 = int(pd.Timestamp(da, tz="UTC").timestamp())
    p2 = int(pd.Timestamp.now(tz="UTC").timestamp()) + 86400
    r = requests.get(URL_YAHOO.format(s=s), params={"period1": p1, "period2": p2, "interval": "1d", "events": "div,splits"}, headers=AGENTE, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
    ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj}, index=ora)
    d.index.name = "Date"
    return d[~d.index.duplicated(keep="last")].sort_index()


# ------------------------------------------------------------------ i buchi di Yahoo (23/12/2026: la chiusura del 22/12 mancava anche il giorno dopo)
ULTIMI_BUCHI = 15                                        # si guardano gli ultimi 15 giorni di borsa chiusi
SCARTO_FONTI = 0.002                                     # le due fonti devono coincidere entro lo 0,2% sui giorni vicini, altrimenti non si riempie
SCARTO_CONFERMA = 0.005                                  # e nel giorno mancante la chiusura di tutte le borse e quella della sola IEX entro lo 0,5%
SALTO_MASSIMO = 5.0                                      # se la conferma manca: niente salti oltre 5 volte la volatilità dei 60 giorni prima


def buchi(d: pd.DataFrame, adesso: datetime) -> list:
    """I giorni di borsa chiusi (calendario pubblicato, ultimi ULTIMI_BUCHI) senza chiusura in `d`: riga assente o vuota."""
    oggi = pd.Timestamp(adesso.date())
    attesi = pd.DatetimeIndex(pubblicati((oggi - pd.Timedelta(days=40)).date(), (oggi + pd.Timedelta(days=1)).date()))
    attesi = attesi[giorni_chiusi(attesi, adesso)][-ULTIMI_BUCHI:]
    ci_sono = d["Close"].astype(float).dropna().index
    return [g for g in attesi if g not in ci_sono]


def riempi_buchi(d: pd.DataFrame, barre, adesso: datetime) -> tuple[pd.DataFrame, list]:
    """`d` di Yahoo con i buchi riempiti dalla seconda fonte. `barre(da, a, feed, correzione)` ritorna le barre giornaliere di Alpaca (Open, High, Low,
    Close; indice = giorno) nelle date date, estremi compresi: feed «sip» (tutte le borse) o «iex», correzione «raw» o «all». Regole: sui giorni vicini
    le due fonti coincidono entro SCARTO_FONTI; nel giorno mancante la chiusura è confermata dalla IEX entro SCARTO_CONFERMA o, se la IEX manca, non
    salta oltre SALTO_MASSIMO; la chiusura corretta usa il fattore dei giorni accanto (1 se dopo il buco non c'è ancora un giorno: Yahoo corregge
    all'indietro). Se un dividendo è staccato proprio lì (fattori diversi, o Alpaca lo conosce e Yahoo non ancora) il giorno non si riempie.
    Ritorna (serie, note)."""
    vuoti = buchi(d, adesso)
    if not vuoti:
        return d, []
    da, a = (vuoti[0] - pd.Timedelta(days=8)).date(), vuoti[-1].date()
    b, corrette, iex = barre(da, a, "sip", "raw"), barre(da, a, "sip", "all"), barre(da, a, "iex", "raw")
    pieni = d.dropna(subset=["Close", "AdjClose"])
    vicini = [g for g in b.index if g in pieni.index][-3:]
    if not vicini:
        return d, [f"buco di Yahoo del {', '.join(str(g.date()) for g in vuoti)}: nessun giorno vicino per confrontare la seconda fonte"]
    peggio = max(abs(float(b["Close"][g]) / float(pieni["Close"][g]) - 1) for g in vicini)
    if peggio > SCARTO_FONTI:
        return d, [f"buco di Yahoo non riempito: la seconda fonte differisce dello {peggio:.2%} sui giorni vicini"]
    fattore = pieni["AdjClose"].astype(float) / pieni["Close"].astype(float)
    d, note = d.copy(), []
    for g in vuoti:
        if g not in b.index or not float(b["Close"][g]) > 0:
            note.append(f"buco di Yahoo del {g.date()}: non c'è nemmeno nella seconda fonte")
            continue
        prima, dopo = fattore[fattore.index < g], fattore[fattore.index > g]
        if len(dopo) and len(prima) and abs(float(prima.iloc[-1]) / float(dopo.iloc[0]) - 1) > 1e-6:
            note.append(f"buco di Yahoo del {g.date()}: non riempito, un dividendo è staccato lì accanto")
            continue
        f = float(dopo.iloc[0]) if len(dopo) else 1.0
        prec = [x for x in b.index if x < g and x in pieni.index and x in corrette.index]
        if g not in corrette.index or not prec:
            note.append(f"buco di Yahoo del {g.date()}: non riempito, manca il controllo dei dividendi")
            continue
        alpaca = (float(corrette["Close"][prec[-1]]) / float(b["Close"][prec[-1]])) / (float(corrette["Close"][g]) / float(b["Close"][g]))
        if alpaca < float(fattore[prec[-1]]) / f - 1e-4:
            note.append(f"buco di Yahoo del {g.date()}: non riempito, un dividendo staccato quel giorno che Yahoo non ha ancora contato")
            continue
        if g in iex.index and float(iex["Close"][g]) > 0:
            scarto = abs(float(b["Close"][g]) / float(iex["Close"][g]) - 1)
            if scarto > SCARTO_CONFERMA:
                note.append(f"buco di Yahoo del {g.date()}: non riempito, le due chiusure di Alpaca differiscono dello {scarto:.2%}")
                continue
        else:
            c = pieni["Close"].astype(float)[pieni.index < g]
            if abs(float(b["Close"][g]) / float(c.iloc[-1]) - 1) > SALTO_MASSIMO * float(c.pct_change().tail(60).std()):
                note.append(f"buco di Yahoo del {g.date()}: non riempito, salto troppo grande e nessuna conferma")
                continue
        for c in ("Open", "High", "Low", "Close"):
            d.loc[g, c] = float(b[c][g])
        d.loc[g, "AdjClose"] = float(b["Close"][g]) * f
        note.append(f"buco di Yahoo del {g.date()} riempito con la chiusura di Alpaca {float(b['Close'][g]):.2f}")
    return d.sort_index(), note


def barre_da_json(j: dict) -> pd.DataFrame:
    """Le barre giornaliere di Alpaca («bars» di /v2/stocks/SIMBOLO/bars) con il giorno di New York come indice."""
    r = j.get("bars") or []
    g = pd.DatetimeIndex([pd.Timestamp(x["t"]).tz_convert(NY).tz_localize(None).normalize() for x in r], name="Date")
    return pd.DataFrame({n: [float(x[k]) for x in r] for n, k in (("Open", "o"), ("High", "h"), ("Low", "l"), ("Close", "c"))}, index=g)


def _alpaca_giorni(s: str, da, a, feed: str, correzione: str) -> pd.DataFrame:
    r = requests.get(f"https://data.alpaca.markets/v2/stocks/{s}/bars",
                     params={"timeframe": "1Day", "start": str(da), "end": str(a), "feed": feed, "adjustment": correzione}, timeout=30)
    r.raise_for_status()
    return barre_da_json(r.json())


def yahoo_intero(s: str, da: str = DA_SCARICARE, adesso: datetime | None = None, note: list | None = None) -> pd.DataFrame:
    """`_yahoo` senza buchi, per il paper. Un buco seguito da un giorno buono che non si riesce a riempire è un errore: la fonte risulta mancante e
    le sue linee aspettano, invece di unire due giorni in un rendimento solo. L'ultimo giorno mancante non è un errore: si aspetta il giro dopo."""
    adesso = adesso or datetime.now(NY)
    d, n = _yahoo(s, da), []
    if s == "^VIX":
        vuoti = buchi(d, adesso)
        if vuoti:                                         # l'indice non ha barre di Alpaca: la sua chiusura ufficiale è quella del Cboe
            v = _cboe("VIX").astype(float)
            for g in vuoti:
                if g in v.index and v[g] > 0:
                    d.loc[g, ["Open", "High", "Low", "Close", "AdjClose"]] = float(v[g])
                    n.append(f"buco di Yahoo del {g.date()} riempito con la chiusura del Cboe {float(v[g]):.2f}")
            d = d.sort_index()
    else:
        d, n = riempi_buchi(d, lambda x, y, feed, corr: _alpaca_giorni(s, x, y, feed, corr), adesso)
    if note is not None:
        note += [f"{s}: {x}" for x in n]
    ultimo = d["Close"].astype(float).dropna().index[-1]
    dentro = [g for g in buchi(d, adesso) if g < ultimo]
    if dentro:
        raise ValueError(f"{s}: manca la chiusura del {', '.join(str(g.date()) for g in dentro)} e non si può riempire ({'; '.join(n)})")
    return d


def _fred(s: str) -> pd.Series:
    # senza l'agente «Mozilla/5.0»: con quello il proxy dell'ambiente chiude la connessione verso FRED (provato il 15/12/2026)
    for prova in range(3):
        try:
            r = requests.get(URL_FRED.format(s=s, d=DA_SCARICARE), timeout=120)
            r.raise_for_status()
            break
        except requests.RequestException:
            if prova == 2:
                raise
            time.sleep(5)
    d = pd.read_csv(io.StringIO(r.text))
    d.columns = ["Date", s]
    d["Date"] = pd.to_datetime(d["Date"])
    return pd.to_numeric(d.set_index("Date")[s], errors="coerce").sort_index()     # le righe con «.» (festivi) restano, vuote


def _cboe(s: str) -> pd.Series:
    r = requests.get(URL_CBOE.format(s=s), timeout=60, allow_redirects=True)
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    c = pd.to_numeric(d.set_index("DATE").sort_index()["CLOSE"], errors="coerce")
    return c[c.index >= DA_SCARICARE]


def _fred_epu() -> pd.Series:
    """Indice FRED USEPUINDXD con curl, SENZA l'agente «Mozilla/5.0» (con quello il proxy chiude la connessione), come
    stock/ricerca/chiuso_gruppo_b.py. Valori per giorno di calendario; i vuoti finali (non ancora pubblicati) si tolgono in `prepara`."""
    out = subprocess.run(["curl", "-sS", "-f", "-L", "--http1.1", "--retry", "4", "--retry-delay", "3", URL_FRED_EPU], capture_output=True,
                         text=True, timeout=180)
    if out.returncode != 0 or "USEPUINDXD" not in out.stdout:
        raise RuntimeError("FRED USEPUINDXD non scaricato: " + out.stderr[:200])
    d = pd.read_csv(io.StringIO(out.stdout))
    d.columns = ["Date", "EPU"]
    d["Date"] = pd.to_datetime(d["Date"])
    return pd.to_numeric(d.set_index("Date")["EPU"], errors="coerce").sort_index()


def _dix() -> pd.DataFrame:
    """Il file DIX di SqueezeMetrics (date, price, dix, gex), tutto dal 2011 (le soglie usano i 504 valori prima di ogni giorno), letto come
    la prova (`pd.read_csv(..., index_col=0, parse_dates=True)`). La riga del giorno t esce verso le 17:59 di New York dello stesso giorno. In
    memoria, non su disco. Errore (la 116 si ferma) se mancano le colonne, se ci sono valori vuoti o date doppie o fuori ordine: le soglie e
    il conto delle righe (ordine a t+2) li prenderebbero per buoni."""
    r = requests.get(URL_DIX, timeout=60)
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True)
    if not {"dix", "gex"} <= set(d.columns) or not len(d):
        raise RuntimeError(f"DIX: colonne {list(d.columns)[:5]}, righe {len(d)}")
    if d[["dix", "gex"]].isna().any().any() or not d.index.is_monotonic_increasing or d.index.duplicated().any():
        raise RuntimeError("DIX: valori vuoti o date doppie o fuori ordine")
    return d


def _alpaca_spy_116(adesso: datetime | None = None) -> pd.DataFrame:
    """Barre giornaliere aggiustate (adjustment=all, feed sip) dello SPY di Alpaca, come la prova (dc._barre_molti, come la 13), dal
    DA_SCARICARE_116; indice = giorno di New York. In memoria, non su disco."""
    adesso = adesso or datetime.now(NY)
    b = pd.DataFrame(dc._barre_molti(["SPY"], "1Day", DA_SCARICARE_116, _ora_alpaca(adesso)))
    if not len(b):
        raise RuntimeError("Alpaca: nessuna barra dello SPY")
    giorno = pd.to_datetime(b["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = pd.DataFrame({"Open": b["Open"].to_numpy(float), "Close": b["Close"].to_numpy(float)}, index=pd.DatetimeIndex(giorno, name="Date"))
    return d[~d.index.duplicated(keep="last")].sort_index()


def _effr_nyfed(da: str = INIZIO_NYFED) -> pd.Series:
    """Tasso effettivo dei fondi federali (EFFR) della New York Fed, in percento, solo i giorni lavorativi della Fed."""
    a = (pd.Timestamp.now(tz=NY) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    r = requests.get(URL_NYFED, params={"startDate": da, "endDate": a}, timeout=120)
    r.raise_for_status()
    x = {pd.Timestamp(v["effectiveDate"]): float(v["percentRate"]) for v in r.json()["refRates"] if v.get("type") == "EFFR"}
    if not x:
        raise RuntimeError("New York Fed: nessun tasso effettivo nella risposta")
    return pd.Series(x).sort_index()


def dff_da_effr(effr: pd.Series) -> pd.Series:
    """DFF come lo scrive FRED, dal tasso della New York Fed: ogni giorno di calendario; i giorni senza tasso (fine settimana, feste della Fed)
    hanno il tasso del giorno lavorativo prima. Dopo l'ultimo giorno pubblicato solo il sabato e la domenica che seguono (il loro valore e'
    gia' quello), mai un giorno feriale: un giorno feriale senza tasso (una festa della Fed) aspetta il tasso del giorno dopo."""
    e = effr.dropna().sort_index()
    fine = e.index[-1]
    while (fine + pd.Timedelta(days=1)).weekday() >= 5:
        fine += pd.Timedelta(days=1)
    return e.reindex(pd.date_range(e.index[0], fine)).ffill()


def _leggi_copia(f: Path) -> pd.Series:
    """Una copia FRED salvata (due colonne: data, valore; «.» = vuoto)."""
    d = pd.read_csv(f)
    return pd.to_numeric(pd.Series(d.iloc[:, 1].to_numpy(), index=pd.to_datetime(d.iloc[:, 0])), errors="coerce").sort_index()


def coincide(riserva: pd.Series, copie: list) -> tuple[bool, str]:
    """La riserva da' gli stessi numeri di FRED? Per ogni copia FRED salvata che c'e', nel tratto in comune: le stesse date (giorni di
    calendario) e gli stessi valori entro TOLLERANZA. No se una copia non coincide, se non c'e' nessuna copia o se i giorni in comune sono
    meno di MINIMO_COMUNI."""
    r = riserva.dropna()
    n = viste = 0
    for f in copie:
        if not Path(f).exists():
            continue
        c = _leggi_copia(Path(f))
        a, b = max(c.index[0], r.index[0]), min(c.index[-1], r.index[-1])
        if a > b:
            continue
        cc, rr = c[(c.index >= a) & (c.index <= b)], r[(r.index >= a) & (r.index <= b)]
        viste += 1
        if not cc.index.equals(rr.index) or cc.isna().any():
            return False, f"date diverse dalla copia FRED {Path(f).name} fra il {a.date()} e il {b.date()}"
        d = (cc - rr).abs()
        fuori = d[d > TOLLERANZA + 1e-9]
        if len(fuori):
            return False, f"{len(fuori)} valori diversi dalla copia FRED {Path(f).name} (il primo il {fuori.index[0].date()})"
        n = max(n, len(cc))
    if not viste:
        return False, "nessuna copia FRED in casa per il confronto"
    if n < MINIMO_COMUNI:
        return False, f"solo {n} giorni in comune con le copie FRED"
    return True, f"stessi numeri di FRED su {n} giorni ({viste} copie salvate)"


def riserva_dff(copie: list | None = None, effr: pd.Series | None = None) -> tuple[pd.Series, str]:
    """DFF dalla New York Fed (dal 2016, per il confronto), solo se coincide con le copie FRED salvate; altrimenti RuntimeError. Ritorna la
    serie da DA_SCARICARE (come _fred) e la nota del confronto."""
    dff = dff_da_effr(_effr_nyfed() if effr is None else effr)
    ok, testo = coincide(dff, COPIE_FRED["DFF"] if copie is None else copie)
    if not ok:
        raise RuntimeError("riserva della New York Fed non usata: " + testo)
    return dff[dff.index >= DA_SCARICARE], testo


def dff_con_riserva(copie: list | None = None) -> tuple[pd.Series, str | None]:
    """FRED DFF; se FRED non risponde, la riserva della New York Fed, solo se da' gli stessi numeri (riserva_dff). Ritorna (serie, nota
    sulla riserva, None se e' FRED); RuntimeError se non arriva ne' l'una ne' l'altra."""
    try:
        return _fred("DFF"), None
    except Exception as e:                               # noqa: BLE001
        errore = repr(e)[:120]
    try:
        dff, testo = riserva_dff(copie)
    except Exception as e2:                              # noqa: BLE001
        raise RuntimeError(f"FRED: {errore}; {e2}"[:300]) from None
    return dff, f"FRED non arrivata ({_breve(errore)[:60]}): usata la riserva della New York Fed, {testo}"


def scarica_tutto(tolte=()) -> dict:
    """Non salva niente su disco: i prezzi del periodo chiuso restano in memoria, solo per i segnali. Ogni fonte da sola: una che non
    risponde finisce in «errori» e ferma solo le linee che la usano (FONTI); il DFF, se FRED non risponde, dalla riserva (dff_con_riserva).
    Le fonti che servono solo a linee tolte non si scaricano."""
    out, errori, riserve, riempiti = {}, {}, {}, []
    servono = {f for n, fonti in FONTI.items() if n not in tolte for f in fonti}

    def prendi(k, f):
        if k not in servono:
            return
        try:
            out[k] = f()
        except Exception as e:                           # noqa: BLE001
            errori[k] = repr(e)[:200]

    for s in SIMBOLI + ["QQQ", "IEF"]:
        prendi(s, lambda s=s: yahoo_intero(s, note=riempiti))
    prendi("SPY_96", lambda: yahoo_intero("SPY", DA_SCARICARE_96))
    prendi("VIX_Y", lambda: yahoo_intero("^VIX", DA_SCARICARE_56, note=riempiti))
    if riempiti:
        riserve["Yahoo"] = "; ".join(riempiti)
    try:
        if "DFF" in servono:
            out["DFF"], nota = dff_con_riserva()
            if nota:
                riserve["DFF"] = nota
    except Exception as e:                               # noqa: BLE001
        errori["DFF"] = str(e)[:300]
    prendi("DTB3", lambda: _fred("DTB3"))
    prendi("EPU", _fred_epu)
    prendi("VIX9D", lambda: _cboe("VIX9D"))
    prendi("VIX", lambda: _cboe("VIX"))
    prendi("P13", _scarica_13)
    prendi("DIX", _dix)
    prendi("SPY_116", _alpaca_spy_116)
    out["errori"], out["riserve"] = errori, riserve
    return out


def _barre(d: pd.DataFrame, adesso: datetime, colonne=("Open", "Close", "AdjClose")) -> pd.DataFrame:
    """Solo giorni chiusi e prezzi positivi; apertura corretta AdjOpen = Open x AdjClose / Close."""
    d = d[list(colonne)].astype(float).dropna()
    d = d[(d > 0).all(axis=1)]
    d = d[giorni_chiusi(d.index, adesso)].copy()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def _con_tassi(idx: pd.DatetimeIndex, dff: pd.Series, dtb3: pd.Series | None = None) -> pd.DatetimeIndex:
    """Dal 16/12/2026 solo i giorni con i tassi del giorno prima pubblicati (DFF del giorno di calendario prima; DTB3, se la linea lo usa, del
    giorno di borsa prima): il primo giorno senza e i seguenti aspettano il giro dopo, cosi' una riga scritta non cambia piu' al rilancio.
    I giorni prima del paper non hanno righe di rendimento: non servono tassi."""
    for i, d in enumerate(idx):
        if d >= INIZIO and not (dff.index.max() >= d - pd.Timedelta(days=1) and (dtb3 is None or dtb3.index.max() >= idx[i - 1])):
            return idx[:i]
    return idx


def prepara(dati: dict, adesso: datetime) -> dict:
    """Solo giorni chiusi. Ogni gruppo di linee con le sue fonti (FONTI): la 60 con lo SPY e i due tassi del giorno prima pubblicati (DFF
    del giorno di calendario prima, DTB3 del giorno di borsa prima); la 61 con lo SPY, i quattro fondi (i giorni che hanno tutti) e il DFF;
    SPY e SPY-apertura, la 20 e la 50 con lo SPY solo. Una fonte che manca (non arrivata, o senza giorni chiusi) va in «mancanti» con il suo
    errore e ferma solo le linee che la usano (linee_ferme)."""
    errori = dict(dati.get("errori", {}))
    for k, fonti in (("errore_56", ("EPU", "VIX_Y")), ("errore_88_96", ("IEF", "SPY_96")), ("errore_13", ("P13",))):   # i nomi di prima
        for f in fonti:
            if k in dati:
                errori.setdefault(f, dati[k])
    px = {s: _barre(dati[s], adesso) for s in SIMBOLI if s in dati}
    spy_solo = px.get("SPY")
    if spy_solo is not None and not len(spy_solo):
        spy_solo = None
    dff, dtb3 = dati.get("DFF"), dati.get("DTB3")
    spy60 = spy61 = fondi = None
    if spy_solo is not None and dff is not None and dtb3 is not None:
        spy60 = spy_solo.reindex(_con_tassi(spy_solo.index, dff, dtb3))
    if spy_solo is not None and dff is not None and all(s in px and len(px[s]) for s in SIMBOLI):
        ultimo = min(px[s].index[-1] for s in SIMBOLI)
        idx = _con_tassi(spy_solo.index[spy_solo.index <= ultimo], dff)
        spy61, fondi = spy_solo.reindex(idx), {s: px[s].reindex(idx) for s in P61.CLASSI}
    qqq = None
    if "QQQ" in dati:                                    # la 35 non dipende dai tassi ne' dagli altri fondi: solo giorni chiusi e barre intere
        qqq = _barre(dati["QQQ"], adesso, ("Open", "High", "Low", "Close", "AdjClose"))
    cboe = {}
    for s in ("VIX9D", "VIX"):                           # la 50: solo valori di giorni chiusi
        if s in dati:
            x = dati[s].astype(float).dropna()
            cboe[s] = x[giorni_chiusi(x.index, adesso)]
    extra = {}
    if "EPU" in dati:                                    # la 56: indice per giorno di calendario (vuoti finali tolti)
        e = dati["EPU"].astype(float)
        ok = e.notna().to_numpy()
        extra["EPU"] = e.iloc[:len(ok) - int(np.argmax(ok[::-1]))] if ok.any() else e.iloc[:0]
    if "VIX_Y" in dati:                                  # e il VIX di Yahoo dei giorni chiusi
        v = dati["VIX_Y"]["Close"].astype(float).dropna()
        extra["VIX_Y"] = v[giorni_chiusi(v.index, adesso)]
    for s in ("IEF", "SPY_96"):                          # 88 e 96: solo giorni chiusi, prezzi positivi, apertura corretta
        if s in dati:
            extra[s] = _barre(dati[s], adesso)
    if "P13" in dati:                                    # la 13: giorni dello SPY di Alpaca chiusi, barre di (quasi) tutti i titoli
        extra["P13"] = prepara_13(dati["P13"], adesso)
    if "SPY_116" in dati:                                # la 116: barre di Alpaca dei giorni chiusi da almeno 16 minuti (RITARDO_ALPACA)
        s = dati["SPY_116"][["Open", "Close"]].astype(float).dropna()
        s = s[(s > 0).all(axis=1)]
        extra["SPY_116"] = s[giorni_chiusi(s.index, adesso - RITARDO_ALPACA)]
    if "DIX" in dati:                                    # e le righe del DIX fino a oggi (una riga di un giorno che deve ancora venire non c'e')
        x = dati["DIX"]
        extra["DIX"] = x[np.array([d.date() for d in x.index]) <= adesso.date()]
    presenti = {**{s: px[s] for s in px}, "QQQ": qqq, "DFF": dff, "DTB3": dtb3, **cboe, **extra}
    mancanti = {}
    for f in NOMI_FONTI:
        x = presenti.get(f)
        if x is None:
            mancanti[f] = errori.get(f, "dati mancanti")
        elif f != "P13" and not len(x):
            mancanti[f] = errori.get(f, "nessun giorno chiuso nei dati")
    vuoto = pd.DataFrame(columns=["Open", "Close", "AdjClose", "AdjOpen"], index=pd.DatetimeIndex([]), dtype=float)
    return {"SPY": spy_solo if spy_solo is not None else vuoto, "SPY_solo": spy_solo, "SPY_60": spy60, "SPY_61": spy61, "fondi": fondi,
            "DFF": dff, "DTB3": dtb3, "QQQ": qqq, **cboe, **extra, "mancanti": mancanti, "riserve": dict(dati.get("riserve", {}))}


def _breve(errore) -> str:
    """Un errore in breve per lo stato: senza l'indirizzo e senza gli a capo."""
    return re.sub(r"\s+", " ", re.sub(r" for url: [^'\"\s)]+", "", str(errore).replace("\\n", " "))).strip()


def linee_ferme(m: dict) -> dict:
    """{linea: motivo} delle linee con almeno una fonte non arrivata (FONTI): in questo giro non scrivono righe."""
    manc, out = m.get("mancanti", {}), {}
    for n, fonti in FONTI.items():
        x = [f"{NOMI_FONTI[f]} non arrivata ({_breve(manc[f])[:90]})" for f in fonti if f in manc]
        if x:
            out[n] = "; ".join(x)
    return out


# ------------------------------------------------------------------ prova 60
def quote_60(spy: pd.DataFrame, p: dict, decisione: pd.Timestamp):
    """{data della decisione: quota dopo la banda}, con P60.sigma/decisioni/quote. Prima decisione = `decisione`, poi l'ultimo giorno di
    ogni settimana. La serie del segnale si allunga di 2 posti vuoti solo perche' P60.quote salta le decisioni senza i due giorni dopo."""
    idx = spy.index
    sig = P60.sigma(spy["AdjClose"].pct_change(), p)
    i0 = idx.get_loc(decisione)
    dec = [i0] + [i for i in P60.decisioni(idx) if i > i0]
    if len(idx) - 1 in dec and len(idx) - 1 != i0 and not chiude_settimana(idx[-1]):
        dec.remove(len(idx) - 1)                         # l'ultimo giorno dei dati non chiude la settimana
    lungo = pd.Series(np.concatenate([sig.to_numpy(), [np.nan, np.nan]]))
    q = P60.quote(lungo, p, dec)
    if i0 + 2 not in q:
        raise ValueError(f"prova 60: nessuna quota alla decisione del {decisione.date()} (dati insufficienti)")
    return {idx[k - 2]: e for k, e in q.items()}, sig


def linea_60(spy: pd.DataFrame, dff: pd.Series, dtb3: pd.Series, p: dict, decisione: pd.Timestamp = DECISIONE_INIZIALE):
    """Contabilita' come P60.conto: rendimento apertura-apertura E x (AdjOpen_d/AdjOpen_d-1 - 1); quota decisa alla chiusura di i, ordine
    all'apertura di i+1, rende dall'apertura i+1 all'apertura i+2 (riga i+2). Costo di scambio nella riga in cui la quota nuova comincia a rendere."""
    idx = spy.index
    i0 = idx.get_loc(decisione)
    if i0 + 1 >= len(idx):
        raise ValueError("manca il giorno dell'ordine")
    inizio = idx[i0 + 1]
    _guardia(inizio, idx[-1])
    q, sig = quote_60(spy, p, decisione)
    E = pd.Series(np.nan, index=idx)
    for d, e in q.items():
        k = idx.get_loc(d) + 2
        if k < len(idx):
            E.iloc[k] = e
    E = E.ffill().iloc[i0 + 2:]                          # righe di rendimento: dal giorno dopo l'apertura di partenza
    if E.empty:
        return q, sig, pd.DataFrame(columns=["E", "dE", "lordo", "costi", "netto"])
    rid = idx[i0 + 1:]                                   # prezzi dal giorno dell'ordine di partenza in avanti (niente prima)
    oo = (spy["AdjOpen"].reindex(rid) / spy["AdjOpen"].reindex(rid).shift(1) - 1).iloc[1:]
    d_prec = rid[:-1]
    gc = pd.Series((E.index - d_prec).days, index=E.index)
    f = dff.reindex(dff.index.union(d_prec)).ffill().reindex(d_prec).to_numpy() / 100
    t = dtb3.reindex(dtb3.index.union(d_prec)).ffill().reindex(d_prec).to_numpy() / 100
    dE = E.diff()
    dE.iloc[0] = E.iloc[0]
    prest = (E - 1).clip(lower=0) * (f + P60.SPREAD_PRESTITO) * gc / 365
    inter = (1 - E).clip(lower=0) * t * gc / 365
    scambio = P60.COSTO * dE.abs() + P60.TASSA_SEC * (-dE).clip(lower=0)
    lordo = E * oo
    df = pd.DataFrame({"E": E, "dE": dE, "lordo": lordo, "costi": scambio + prest - inter, "netto": lordo + inter - prest - scambio})
    return q, sig, df


# ------------------------------------------------------------------ prova 61
def ordini_61(spy: pd.DataFrame, fondi: dict, v: dict, decisione: pd.Timestamp):
    """Obiettivi e posizioni dopo la soglia, con P61.bersagli/ordini: prima decisione = `decisione` (si parte da zero), poi ogni fine mese."""
    idx = spy.index
    adj = pd.DataFrame({c: fondi[c]["AdjClose"].reindex(idx) for c in P61.CLASSI})
    date_t = [decisione] + [t for t in P61.fine_mese(idx) if t > decisione]
    if date_t[-1] == idx[-1] and idx[-1] != decisione and not chiude_mese(idx[-1]):
        date_t = date_t[:-1]                              # l'ultimo giorno dei dati non chiude il mese
    bers = P61.bersagli(adj, v, pd.DatetimeIndex(date_t))
    if bers.empty or bers.index[0] != decisione:
        raise ValueError(f"prova 61: nessun obiettivo alla decisione del {decisione.date()} (dati insufficienti)")
    return bers, P61.ordini(bers)


def linea_61(spy: pd.DataFrame, fondi: dict, dff: pd.Series, v: dict, decisione: pd.Timestamp = DECISIONE_INIZIALE):
    """Contabilita' come P61.simula: giorno u = p_old x (AdjOpen_u/AdjClose_u-1 - 1) + p_new x (AdjClose_u/AdjOpen_u - 1); costi 0,05% per lato,
    lungo DFF + 1%, corto 0,3%, sulla posizione p_old per i giorni di calendario. Lo SPY al 100% (comprato all'apertura del giorno di partenza)."""
    idx = spy.index
    i0 = idx.get_loc(decisione)
    if i0 + 1 >= len(idx):
        raise ValueError("manca il giorno dell'ordine")
    inizio = idx[i0 + 1]
    _guardia(inizio, idx[-1])
    bers, od = ordini_61(spy, fondi, v, decisione)
    cl = list(P61.CLASSI)
    giorni = idx[i0 + 1:]
    pos = pd.DataFrame(0.0, index=giorni, columns=cl)        # posizione dopo l'ordine all'apertura del giorno (p_new)
    for t, riga in od.iterrows():
        i = idx.get_loc(t)
        if i + 1 < len(idx):
            pos.loc[idx[i + 1]:] = riga.values
    p_new, p_old = pos, pos.shift(1).fillna(0.0)
    rid = idx[i0:]                                            # la chiusura della decisione serve solo alla notte del giorno di partenza
    ao = pd.DataFrame({c: fondi[c]["AdjOpen"].reindex(rid) for c in cl})
    ac = pd.DataFrame({c: fondi[c]["AdjClose"].reindex(rid) for c in cl})
    notte = (ao / ac.shift(1) - 1).iloc[1:].fillna(0.0)
    giorno = (ac / ao - 1).iloc[1:].fillna(0.0)
    contr = p_old * notte + p_new * giorno
    delta = (p_new - p_old).abs().sum(axis=1)
    gc = pd.Series((giorni - rid[:-1]).days, index=giorni)
    dff_prec = pd.Series(dff.reindex(pd.date_range(dff.index[0], giorni[-1])).ffill().reindex(giorni - pd.Timedelta(days=1)).values / 100,
                         index=giorni).bfill()
    costo = (P61.COSTO_LATO * delta + p_old.clip(lower=0).sum(axis=1) * (dff_prec + P61.SPREAD_LUNGO) * gc / 365
             + (-p_old).clip(lower=0).sum(axis=1) * P61.PRESTITO_CORTO * gc / 365)
    sa, so = spy["AdjClose"].reindex(rid), spy["AdjOpen"].reindex(rid)
    spy_r = (sa / sa.shift(1) - 1).iloc[1:]
    spy_r.iloc[0] = sa.iloc[1] / so.iloc[1] - 1                # il primo giorno lo SPY si compra all'apertura
    df = pd.DataFrame({"gamba_lordo": contr.sum(axis=1), "gamba_costi": costo})
    df["gamba_netto"] = df["gamba_lordo"] - df["gamba_costi"]
    df["spy"] = spy_r
    df["netto"] = df["spy"] + df["gamba_netto"]
    df["lordo"] = df["spy"] + df["gamba_lordo"]
    return bers, od, pos, contr, df


# ------------------------------------------------------------------ prova 35
def linea_35(q: pd.DataFrame, v: dict, decisione: pd.Timestamp = DECISIONE_35):
    """Contabilita' di P35.simula_ibs (importata, non modificata): IBS(t) < soglia -> comprato all'apertura di t+1, venduto alla chiusura di
    t+U, 0,02% per lato; niente nuova entrata mentre si e' in posizione. Il motore riceve i prezzi solo dalla chiusura della decisione in avanti
    (l'IBS usa solo la barra del giorno): righe di rendimento dal giorno dopo la decisione. Un'operazione la cui uscita cade dopo l'ultimo giorno
    dei dati (simula_ibs la chiude all'ultimo giorno) non paga ancora il costo d'uscita: lo paghera' il giorno vero dell'uscita, cosi' una riga
    scritta non cambia piu'. Ritorna (righe, ibs, posizione di domani)."""
    if decisione not in q.index:
        raise ValueError(f"35: manca la chiusura della decisione del {decisione.date()}")
    _guardia_35(decisione, q.index[-1])
    d = q.loc[q.index >= decisione]
    r = P35.simula_ibs(d, v["soglia"], v["U"])
    T = len(d)
    costi = r["costi"].copy()
    pos = pd.Series(0.0, index=d.index)
    aperta = False
    for o in r["operazioni"]:
        pos.iloc[o["entrata"]:o["uscita"] + 1] = 1.0
        if o["uscita"] == T - 1 and o["uscita"] - o["entrata"] + 1 < v["U"]:
            costi.iloc[o["uscita"]] -= P35.LATO_FONDO
            aperta = True
    x = pd.Series(P35.ibs(d["High"].to_numpy(float), d["Low"].to_numpy(float), d["Close"].to_numpy(float)), index=d.index)
    if aperta:
        domani = "in posizione, uscita alla chiusura"
    elif x.iloc[-1] < v["soglia"]:
        domani = f"compra all'apertura, uscita alla chiusura di t+{v['U']}"
    else:
        domani = "fuori (liquidita')"
    df = pd.DataFrame({"pos": pos, "lordo": r["senza_costi"], "costi": costi, "netto": r["senza_costi"] - costi})
    assert df.iloc[0][["lordo", "costi"]].abs().sum() == 0      # il giorno della decisione non ha rendimento
    return df.iloc[1:], x, domani


def righe_35(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    if any(n in ferme for n in LINEE_35):
        return [], {n: {"stato": "dati", "errore": ferme[n]} for n in V35}
    q = m.get("QQQ")
    if q is None or not len(q):
        return [], {}
    if DECISIONE_35 not in q.index:                       # solo l'IBS provvisorio, per lo stato
        if q.index[-1] < DECISIONE_35:
            x = P35.ibs(q["High"].to_numpy(float)[-1:], q["Low"].to_numpy(float)[-1:], q["Close"].to_numpy(float)[-1:])[0]
            return [], {n: {"provvisoria": True, "data": q.index[-1], "ibs": x, "v": v} for n, v in V35.items()}
        return [], {}
    righe, info = [], {}
    for nome, v in V35.items():
        df, x, domani = linea_35(q, v)
        info[nome] = {"provvisoria": False, "data": q.index[-1], "ibs": float(x.iloc[-1]), "v": v, "domani": domani}
        p0 = 1.0 if float(x.loc[DECISIONE_35]) < v["soglia"] else 0.0
        righe.append({"data": INIZIO_35.date(), "linea": nome, "tipo": "partenza", "quota": f"QQQ={p0:.4f}", "valore": 100.0})
        for d, r in df.iterrows():
            righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": f"QQQ={r['pos']:.4f}", "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
    righe.append({"data": INIZIO_35.date(), "linea": "QQQ", "tipo": "partenza", "quota": "QQQ=1.0000", "valore": 100.0})
    rid = q.index[q.index >= DECISIONE_35]
    if len(rid) > 1:
        sa, so = q["AdjClose"].reindex(rid), q["AdjOpen"].reindex(rid)
        rc = (sa / sa.shift(1) - 1).iloc[1:]
        rc.iloc[0] = sa.iloc[1] / so.iloc[1] - 1                # il primo giorno il QQQ si compra all'apertura
        for d, x in rc.items():
            righe.append({"data": d.date(), "linea": "QQQ", "tipo": "giorno", "quota": "QQQ=1.0000", "lordo": x, "costi": 0.0, "netto": x})
    controlla_righe(righe)
    return righe, info


# ------------------------------------------------------------------ prove 20 e 50
def finestre_20(date: pd.DatetimeIndex, v: dict, prima: list = ()):
    """Finestre della regola (P20.calendari e P20.eventi_fondi, importate senza modifiche) contate sul calendario `prima` + `date`: `prima` sono
    giorni di borsa prima di date[0] (solo date, nessun prezzo), cosi' la regola delle finestre che si sovrappongono (REGOLE.md riga 48,
    VERIFICA.md riga 25) vede anche una finestra cominciata prima di date[0]. Ritorna (gambe con gli indici di `date`, spostate). Una finestra
    con l'uscita entro date[0] non c'e' piu'; una cominciata prima di date[0] e uscita dopo entra alla prima chiusura possibile (indice 0) con
    l'uscita della regola: `spostate` = [(entrata della regola, uscita)]. Senza `prima` le gambe sono quelle di eventi_fondi, identiche."""
    prima = pd.DatetimeIndex([d for d in prima if d < date[0]])
    k = len(prima)
    tutte = prima.append(date) if k else date
    c0 = P20.Ctx()
    c0.T = len(tutte)
    G0 = P20.eventi_fondi(c0, P20.calendari(tutte)[v["calendario"]], v["entrata"], v["uscita"], v["strumento"], v["segno"])
    if not k:
        return G0, []
    G, spostate = P20.Gambe(G0.peso_ev, G0.scala), []
    for ev in sorted(set(G0.ev)):
        gambe = [i for i, x in enumerate(G0.ev) if x == ev]
        e, x = G0.e[gambe[0]] - k, G0.x[gambe[0]] - k
        if x <= 0:
            continue
        if e < 0:
            spostate.append((tutte[e + k], date[x]))
        G.evento([(G0.col[i], G0.w[i], max(G0.e[i] - k, 0), G0.x[i] - k, G0.top[i], G0.conta[i]) for i in gambe])
    return G, spostate


def linea_20(adj: pd.Series, v: dict, inizio: pd.Timestamp = INIZIO_NUOVE, fut: list = (), prima: list | None = None):
    """Contabilita' di P20.simula_gambe (finestre di P20.eventi_fondi sul calendario di P20.calendari), importate senza modifiche. Il motore
    riceve solo i giorni da `inizio` (indice 0) in avanti, piu' i giorni di borsa futuri del calendario pubblicato (prezzi vuoti), perche' la
    vigilia di una festa e l'entrata 5 giorni prima si conoscono in anticipo. Le finestre si contano su un calendario che parte prima
    (`prima`, solo date; di default i giorni pubblicati dal CALENDARIO_20 a `inizio`, revisione del 18/12/2026, Alto 1): una finestra
    cominciata prima di `inizio` e con l'uscita dopo entra alla chiusura di `inizio` (la prima possibile) ed esce all'uscita della regola, e
    la finestra dopo che le si sovrappone si salta, come nella regola (finestre_20). Con `inizio` prima del CALENDARIO_20 (parita' sul
    2016-2024) il calendario parte da `inizio` e una finestra con l'entrata prima si salta, come nella prova (VERIFICA.md punto 11). Una
    finestra con l'uscita dopo l'ultimo giorno dei dati resta aperta (nessun costo d'uscita finto: una riga scritta non cambia). Prezzi =
    AdjClose / AdjClose del primo giorno (stessi rapporti: i conti non cambiano se Yahoo riaggiusta i prezzi vecchi).
    Ritorna (righe dal giorno `inizio`, finestre [(entrata, uscita)] con l'entrata eseguita); righe.attrs["spostate"] = [(entrata della regola, uscita)]."""
    reali = adj.index[adj.index >= inizio]
    _guardia_nuove(inizio - pd.Timedelta(days=1), adj.index[-1], "20")
    date = pd.DatetimeIndex(list(reali) + [d for d in fut if d >= inizio and (not len(reali) or d > reali[-1])])
    if not len(date) or date[0] != inizio:
        raise ValueError(f"20: il primo giorno del motore deve essere {inizio.date()}")
    if prima is None:
        prima = pubblicati(CALENDARIO_20, inizio) if inizio.date() > CALENDARIO_20 else []
    T = len(date)
    a = adj.reindex(reali).to_numpy(float)
    C = np.concatenate([a / a[0] if len(a) else a, np.full(T - len(a), np.nan)])[:, None]
    c = P20.Ctx()
    c.T, c.date = T, date
    c.F = FB.Pannello(date=date, simboli=np.array(["SPY"]), O=C.copy(), C=C, V=np.zeros((T, 1)), ammessi=np.zeros((T, 1), bool),
                      top100=np.ones((T, 1), bool), spy=C[:, 0])
    assert v["strumento"] == "SPY"
    G, spostate = finestre_20(date, v, prima)
    r = P20.simula_gambe(c, G, True)
    fin = [(date[e], date[x]) for e, x in zip(G.e, G.x)]
    n = len(reali)
    esp = r["esposizione"].iloc[:n]
    df = pd.DataFrame({"pos": (esp.shift(1).fillna(0.0) > 0).astype(float), "lordo": r["lordo"].iloc[:n], "costi": r["costi"].iloc[:n],
                       "netto": r["netta"].iloc[:n]})
    df.attrs["spostate"] = spostate
    return df, fin


def linea_50(adj: pd.Series, vix9d: pd.Series, vix: pd.Series, v: dict, decisione: pd.Timestamp = DECISIONE_NUOVE):
    """Contabilita' di P50.simula_b con P50.su_calendario e P50.segnale (importati senza modifiche): segnale alla chiusura di t, ordine alla
    chiusura di t+1, peso dal rendimento di t+2. Si parte da zero: peso 0 il giorno dopo la decisione, primo ordine alla sua chiusura (il costo
    di quell'acquisto si conta, come in simula_b, nella riga del giorno dell'ordine). Una riga t si scrive solo quando c'e' anche il segnale
    di t-1 (decide il costo dell'ordine alla chiusura di t); il segnale di un giorno c'e' solo quando il Cboe ha pubblicato i due indici fino
    a quel giorno. Ritorna (righe dal giorno dopo la decisione, segnale)."""
    cal = adj.index
    if decisione not in cal:
        raise ValueError(f"50: manca la chiusura della decisione del {decisione.date()}")
    _guardia_nuove(decisione, cal[-1], "50")
    d = {"VIX9D": P50.su_calendario(vix9d, cal), "VIX": P50.su_calendario(vix, cal)}
    sig = P50.segnale(d, v)
    sig[sig.index > min(vix9d.dropna().index[-1], vix.dropna().index[-1])] = np.nan
    i0 = cal.get_loc(decisione)
    pos = sig.shift(2)
    vuoto = pd.DataFrame(columns=["pos", "lordo", "costi", "netto"], dtype=float)
    if i0 + 1 >= len(cal):
        return vuoto, sig
    pos.iloc[i0 + 1] = 0.0
    domani = sig.shift(1)                                  # peso del giorno dopo, noto alla chiusura di t
    giorni = cal[i0 + 1:]
    ok = (pos.reindex(giorni).notna() & domani.reindex(giorni).notna()).to_numpy()
    giorni = giorni[:int(np.argmin(ok)) if not ok.all() else len(ok)]
    if not len(giorni):
        return vuoto, sig
    extra = giorni[-1] + pd.Timedelta(days=1)            # solo per il costo dell'ordine dell'ultima chiusura; la riga si toglie
    p = pd.concat([pos.reindex(giorni), pd.Series([domani[giorni[-1]]], index=[extra])])
    r = pd.concat([adj.pct_change(fill_method=None).reindex(giorni), pd.Series([0.0], index=[extra])])
    netto = P50.simula_b(p, r).iloc[:-1]
    lordo = (p * r).iloc[:-1]
    return pd.DataFrame({"pos": p.iloc[:-1], "lordo": lordo, "costi": lordo - netto, "netto": netto}), sig


def righe_20_50(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    spy = m.get("SPY_solo")
    righe, info = [], {n: {"stato": "dati", "errore": ferme[n]} for n in LINEE_20_50 if n in ferme}
    if spy is None or not len(spy):
        return righe, info
    adj = spy["AdjClose"]
    if pd.Timestamp(FINE_FESTIVI) - adj.index[-1] < pd.Timedelta(days=45):
        raise ValueError("20: il calendario delle feste (FESTIVI) finisce fra meno di 45 giorni: va allungato")
    pronta = DECISIONE_NUOVE in adj.index
    for nome, col in V20.items():
        if nome in ferme:
            continue
        v = next(x for x in G20.griglia() if x["nome"] == col)
        df, fin = linea_20(adj, v, INIZIO_NUOVE, futuri(adj.index[-1]))
        info[nome] = {"finestre": fin, "ultimo": adj.index[-1], "provvisoria": not pronta, "spostate": df.attrs.get("spostate", [])}
        if not pronta:
            continue
        q0 = 1.0 if any(e <= INIZIO_NUOVE < x for e, x in fin) else 0.0      # quota comprata alla prima chiusura (come la partenza della 50)
        righe.append({"data": INIZIO_NUOVE.date(), "linea": nome, "tipo": "partenza", "quota": f"SPY={q0:.4f}", "valore": 100.0})
        for d, r in df.iterrows():
            righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": f"SPY={r['pos']:.4f}", "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
    if "VIX9D" in m and "VIX" in m:
        for nome, col in V50.items():
            if nome in ferme:
                continue
            v = next(x for x in P50.VARIANTI if x["nome"] == col)
            ult = {s: (m[s].index[-1], float(m[s].iloc[-1])) for s in ("VIX9D", "VIX")}
            if not pronta:
                info[nome] = {"provvisoria": True, "ult": ult}
                continue
            df, sig = linea_50(adj, m["VIX9D"], m["VIX"], v)
            s0 = sig.get(DECISIONE_NUOVE, np.nan)
            if not np.isfinite(s0):
                info[nome] = {"provvisoria": True, "ult": ult}
                continue
            ok = sig.dropna()
            info[nome] = {"provvisoria": False, "ult": ult, "data": ok.index[-1], "sig": float(ok.iloc[-1])}
            righe.append({"data": INIZIO_NUOVE.date(), "linea": nome, "tipo": "partenza", "quota": f"SPY={s0:.4f}", "valore": 100.0})
            for d, r in df.iterrows():
                righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": f"SPY={r['pos']:.4f}", "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
    controlla_righe(righe)
    return righe, info


# ------------------------------------------------------------------ prova 56
class _Periodo:
    """Imposta P56.INIZIO e P56.FINE (letti da giorni_decisione e rendimenti) solo per la durata della chiamata, poi li rimette."""
    def __init__(self, inizio, fine):
        self.nuovi = (pd.Timestamp(inizio), pd.Timestamp(fine))

    def __enter__(self):
        self.vecchi = (P56.INIZIO, P56.FINE)
        P56.INIZIO, P56.FINE = self.nuovi

    def __exit__(self, *a):
        P56.INIZIO, P56.FINE = self.vecchi


def linea_56(adj: pd.Series, epu: pd.Series, vix: pd.Series, v: int = 4, inizio: pd.Timestamp = INIZIO_56, fut: list = (), fisse: dict | None = None):
    """Contabilita' di P56.rendimenti con P56.giorni_decisione, giorno_dati, serie_e5, v5_vix, segnali, eventi (importati senza modifiche).
    Decisioni: ultimo giorno di borsa di ogni settimana da `inizio` (con i giorni futuri del calendario pubblicato, per sapere se un giovedi'
    prima di un venerdi' di festa decide); segnale con il dato fino al giorno prima (indice e VIX), ordine alla chiusura, peso dal giorno dopo.
    Una decisione si prende solo quando FRED ha pubblicato l'indice fino al giorno prima e il VIX c'e' fino all'ultimo giorno di borsa prima:
    se manca, quel giorno e i seguenti aspettano il giro dopo (il costo dell'ordine sta nella riga del giorno della decisione). `fisse`: pesi
    gia' scritti nel file (una revisione dell'indice non cambia una decisione gia' presa). Ritorna (righe, pesi per decisione, segnali)."""
    adj = adj.astype(float).dropna()
    reali = adj.index[adj.index >= inizio]
    vuoto = pd.DataFrame(columns=["lordo", "costo", "netto", "peso"], dtype=float)
    if not len(reali):
        return vuoto, pd.Series(dtype=float), {}
    _guardia_56(inizio, reali[-1])
    tutti = pd.DatetimeIndex(list(reali) + [d for d in fut if d > reali[-1]])
    with _Periodo(inizio, min(reali[-1] + pd.Timedelta(days=7), tutti[-1])):
        dec = [d for d in P56.giorni_decisione(tutti) if d <= reali[-1]]
    e_fin, v_fin = epu.dropna().index.max(), vix.dropna().index.max()
    pronte = []
    for d in dec:
        c = P56.giorno_dati(d)
        prima = reali[reali < d]
        if not (e_fin >= c and (v_fin >= prima[-1] if len(prima) else v_fin >= c - pd.Timedelta(days=6))):
            break
        pronte.append(d)
    fine = reali[-1] if len(pronte) == len(dec) else reali[reali < dec[len(pronte)]][-1] if (reali < dec[len(pronte)]).any() else None
    if not pronte or fine is None:
        return vuoto, pd.Series(dtype=float), {}
    e5 = P56.serie_e5(epu.dropna())
    c_max = P56.giorno_dati(pronte[-1])
    vx = vix.dropna()
    if vx.index[-1] < c_max:                                  # il giorno dei dati e' una festa: la media a 5 giorni usa solo i giorni di borsa
        vx = pd.concat([vx, pd.Series([np.nan], index=[c_max])])
    le5, lv5 = np.log(e5), np.log(P56.v5_vix(vx))
    sig = {d: P56.segnali(P56.giorno_dati(d), le5, lv5, e5) for d in pronte}
    ev = P56.eventi(v, pronte, sig)
    for d, w in (fisse or {}).items():
        if d in ev.index:
            ev.loc[d] = w
    i0 = adj.index.get_loc(reali[0])
    spy = adj.iloc[max(i0 - 1, 0):].pct_change().dropna()   # nessun rendimento prima del primo ordine (il giorno prima serve solo al primo pct_change)
    spy = spy[spy.index <= fine]
    with _Periodo(inizio, fine):
        df = P56.rendimenti(ev, spy)
    return df, ev, sig


def _fisse_56(righe_file: list, nome: str) -> dict:
    out = {}
    for r in righe_file:
        if r["linea"] == nome and "ordine=" in r["quota"]:
            out[pd.Timestamp(r["data"])] = float(r["quota"].split("ordine=")[1].split("|")[0])
    return out


def righe_56(m: dict, righe_file: list = (), ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    spy, epu, vix = m.get("SPY_solo"), m.get("EPU"), m.get("VIX_Y")
    righe, info = [], {}
    if (any(n in ferme for n in V56) or spy is None or epu is None or vix is None or not len(spy) or not len(epu) or not len(vix)):
        return righe, {n: {"stato": "dati", "errore": ferme.get(n, "dati mancanti")} for n in V56}
    adj = spy["AdjClose"]
    for nome, v in V56.items():
        if adj.index[-1] < INIZIO_56:                       # prima della decisione: solo il segnale provvisorio, non scritto
            c = min(epu.index[-1], vix.index[-1])
            e5 = P56.serie_e5(epu.dropna())
            s = P56.segnali(c, np.log(e5), np.log(P56.v5_vix(vix)), e5)
            info[nome] = {"stato": "provvisoria", "c": c, "s": s, "w": P56.peso(v, s), "epu": epu.index[-1]}
            continue
        df, ev, sig = linea_56(adj, epu, vix, v, INIZIO_56, futuri(adj.index[-1]), _fisse_56(righe_file, nome))
        if not len(ev):
            info[nome] = {"stato": "attesa", "epu": epu.index[-1], "ultimo": adj.index[-1]}
            continue
        d = ev.index[-1]
        info[nome] = {"stato": "ok", "d": d, "s": sig[d], "w": float(ev.iloc[-1]), "epu": epu.index[-1], "fine": df.index[-1],
                      "ultimo": adj.index[-1]}
        righe.append({"data": INIZIO_56.date(), "linea": nome, "tipo": "partenza", "quota": f"SPY={ev.iloc[0]:.4f}", "valore": 100.0})
        for g, r in df.iterrows():
            q = f"SPY={r['peso']:.4f}" + (f"|ordine={ev.loc[g]:.4f}" if g in ev.index else "")
            righe.append({"data": g.date(), "linea": nome, "tipo": "giorno", "quota": q, "lordo": r["lordo"], "costi": r["costo"], "netto": r["netto"]})
    controlla_righe(righe)
    return righe, info


# ------------------------------------------------------------------ prova 13
def _guardia_13(inizio: pd.Timestamp, ultima: pd.Timestamp) -> None:
    """Una partenza della 13 prima del 18/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if inizio < INIZIO_13 and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"13: partenza {inizio.date()} prima del {INIZIO_13.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {INIZIO_13.date()} (stock/VAULT.md)")


def tassi_13(extra: float) -> dict:
    """Costi d'asta per gruppo (chiusura, apertura) della variante 1 della prova (P13.tassi_da_costi, «1 C_posizioni»), piu' `extra` per lato."""
    base = P13.tassi_da_costi()["1 C_posizioni"]
    return {g: (c + extra, a + extra) for g, (c, a) in base.items()}


def _segnale_13(notte: pd.DataFrame) -> np.ndarray:
    return notte.rolling(P13.W, min_periods=math.ceil(0.9 * P13.W)).mean().to_numpy()      # come P13.segnale_e_gruppi


def linea_13(P: dict, u: pd.DataFrame, inizio: pd.Timestamp = INIZIO_13, linee: dict | None = None):
    """Contabilita' di P13.serie_notte (importata, non modificata) con P6.prepara: segnale alla chiusura di t (media a 252 giorni della notte di
    ogni azione), 50 lunghi e 50 corti comprati/venduti all'asta di chiusura di t, chiusi all'asta d'apertura di t+1; riga del giorno t+1.
    Le decisioni prima di `inizio` non si prendono (eleggibili tolti): i giorni prima servono solo alle finestre del segnale e degli scambi.
    Ritorna ({linea: DataFrame lordo, costi, netto}, posizioni dell'ultima decisione (lunghi, corti), eleggibili dell'ultima decisione)."""
    cal = P["Close"].index
    if inizio not in cal:
        raise ValueError(f"13: manca la chiusura della prima decisione del {inizio.date()}")
    _guardia_13(inizio, cal[-1])
    notte, elig, scambi = P6.prepara(P, u)
    elig = elig.copy()
    elig.loc[cal < inizio] = False
    out = {}
    for nome, extra in (linee or V13).items():
        s, _ = P13.serie_notte(tassi_13(extra), notte, elig, scambi)
        out[nome] = pd.DataFrame({"lordo": s["lordo"], "costi": s["lordo"] - s["netto"], "netto": s["netto"]})
    i = len(cal) - 1
    pos = P13.posizioni_di(i, elig.to_numpy(), scambi.to_numpy(), _segnale_13(notte))
    nomi = np.array(notte.columns)
    pos = (list(nomi[sorted(pos[0])]), list(nomi[sorted(pos[1])])) if pos else None
    return out, pos, int(elig.iloc[-1].sum())


def _provvisoria_13(P: dict, u: pd.DataFrame) -> dict:
    """Solo il segnale dell'ultima chiusura (prima della prima decisione): nessun rendimento."""
    notte, elig, scambi = P6.prepara(P, u)
    sg = _segnale_13(notte)
    pos = P13.posizioni_di(len(notte) - 1, elig.to_numpy(), scambi.to_numpy(), sg)
    nomi = np.array(notte.columns)
    if not pos:
        return {"stato": "provvisoria", "d": notte.index[-1], "pos": None, "n": int(elig.iloc[-1].sum())}
    s = pd.Series(sg[-1], index=nomi)
    return {"stato": "provvisoria", "d": notte.index[-1], "n": int(elig.iloc[-1].sum()),
            "pos": (list(s.iloc[sorted(pos[0])].sort_values(ascending=False).index), list(s.iloc[sorted(pos[1])].sort_values().index))}


def righe_13(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    x = m.get("P13")
    if x is None or any(n in ferme for n in LINEE_13):
        return [], {LINEE_13[0]: {"stato": "dati", "errore": ferme.get(LINEE_13[0], "dati mancanti")}}
    P, u = x["P"], x["u"]
    cal = P["Close"].index
    if not len(cal):
        return [], {LINEE_13[0]: {"stato": "dati", "errore": "nessun giorno chiuso"}}
    if cal[-1] < INIZIO_13:
        return [], {LINEE_13[0]: _provvisoria_13(P, u)}
    linee, pos, n = linea_13(P, u)
    q = "lunghi=50|corti=50"
    righe = []
    for nome, df in linee.items():
        righe.append({"data": INIZIO_13.date(), "linea": nome, "tipo": "partenza", "quota": q, "valore": 100.0})
        for d, r in df.iterrows():
            righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": q, "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
    for nome, leva in LEVA_13.items():                    # stesse posizioni della 13-notte, importi, costi e tasse per la leva
        ql = f"{q}|leva={leva:.0f}"
        righe.append({"data": INIZIO_13.date(), "linea": nome, "tipo": "partenza", "quota": ql, "valore": 100.0})
        for d, r in linee[LINEE_13[0]].iterrows():
            righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": ql, **{k: leva * r[k] for k in ("lordo", "costi", "netto")}})
    controlla_righe(righe)
    return righe, {LINEE_13[0]: {"stato": "ok", "d": cal[-1], "pos": pos, "n": n}}


def _ora_alpaca(adesso: datetime) -> str:
    """Fine delle richieste: 16 minuti fa (i dati SIP gratuiti di Alpaca non danno gli ultimi 15 minuti)."""
    return (adesso.astimezone(ZoneInfo("UTC")) - timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")


class _Universo:
    """dc.universo_mensile con le barre mensili del solo mese prima (dc.mensili_tutti e vault.FINE_SVILUPPO cambiati solo durante la chiamata)."""
    def __init__(self, barre: pd.DataFrame, mese: pd.Timestamp):
        self.barre, self.mese = barre, mese

    def __enter__(self):
        self.vecchi = (dc.mensili_tutti, vault.FINE_SVILUPPO)
        dc.mensili_tutti = lambda *a, **k: self.barre.copy()
        vault.FINE_SVILUPPO = self.mese

    def __exit__(self, *a):
        dc.mensili_tutti, vault.FINE_SVILUPPO = self.vecchi


def universo_13(cartella: Path = QUI, adesso: datetime | None = None) -> pd.DataFrame:
    """Universo di ogni mese dal dicembre 2026 (le 500 azioni con piu' scambi in dollari nel mese prima, dc.universo_mensile). Un mese si
    calcola una volta sola e si aggiunge a `universo_13.csv` (solo simboli, nessun prezzo): non cambia piu'."""
    adesso = adesso or datetime.now(NY)
    f = cartella / NOME_UNIVERSO_13
    u = pd.read_csv(f, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False) if f.exists() else pd.DataFrame(columns=["mese", "simbolo"])
    fatti = set(pd.to_datetime(u["mese"]))
    simboli = None
    for M in pd.period_range(INIZIO_13.to_period("M"), pd.Timestamp(adesso.date()).to_period("M")):
        mese = M.to_timestamp()
        if mese in fatti:
            continue
        if simboli is None:
            simboli = [s for s in dc.elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]   # come dc.mensili_tutti
        righe = []
        for i in range(0, len(simboli), 100):
            righe += dc._barre_molti(simboli[i:i + 100], "1Month", (M - 1).to_timestamp().strftime("%Y-%m-%d"), mese.strftime("%Y-%m-%d"))
        b = pd.DataFrame(righe)
        b["ora"] = pd.to_datetime(b["ora"], utc=True).dt.tz_localize(None)
        b = b[b["ora"].dt.to_period("M") == M - 1]
        with _Universo(b, mese):
            nu = dc.universo_mensile(500)
        nu = nu[nu["mese"] == mese]
        if len(nu) < 500:
            raise RuntimeError(f"13: universo di {M} con {len(nu)} titoli (barre mensili di {M - 1} incomplete?)")
        nu.to_csv(f, mode="a", header=not f.exists(), index=False, date_format="%Y-%m-%d")
        u = pd.concat([u, nu], ignore_index=True)
    u["mese"] = pd.to_datetime(u["mese"])
    return u


def _scarica_13(adesso: datetime | None = None) -> dict:
    """Barre giornaliere aggiustate di Alpaca (dc._barre_molti, come dc.giornalieri_universo) dei titoli dell'universo dal dicembre 2026 e dello
    SPY (il calendario), dal giugno 2025 solo per le finestre del segnale (252 giorni) e degli scambi (60). In memoria, non su disco."""
    adesso = adesso or datetime.now(NY)
    u = universo_13(QUI, adesso)
    fine = _ora_alpaca(adesso)
    simboli = sorted(u["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        righe += dc._barre_molti(simboli[i:i + 50], "1Day", DA_SCARICARE_13, fine)
    b = pd.DataFrame(righe)
    b["ora"] = pd.to_datetime(b["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    spy = pd.DataFrame(dc._barre_molti(["SPY"], "1Day", DA_SCARICARE_13, fine))
    giorni = pd.DatetimeIndex(pd.to_datetime(spy["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()).unique().sort_values()
    return {"barre": b[["simbolo", "ora", "Open", "Close", "Volume"]], "spy": giorni, "universo": u}


def prepara_13(d: dict, adesso: datetime) -> dict:
    """Calendario = giorni dello SPY chiusi; prezzi come in P6.carica (colonne in ordine alfabetico). Un giorno si conta solo se ha le barre di
    almeno il 90% dei titoli che le avevano il giorno prima (Alpaca non ha ancora tutto): altrimenti aspetta il giro dopo."""
    giorni = pd.DatetimeIndex(d["spy"])
    cal = giorni[giorni_chiusi(giorni, adesso)]
    b = d["barre"]
    b = b[b["ora"].isin(cal)].drop_duplicates(["simbolo", "ora"], keep="last")
    P = {c: b.pivot(index="ora", columns="simbolo", values=c).reindex(cal).sort_index(axis=1) for c in ("Open", "Close", "Volume")}
    while len(cal) > 1 and P["Close"].iloc[-1].notna().sum() < 0.9 * P["Close"].iloc[-2].notna().sum():
        cal = cal[:-1]
        P = {c: x.reindex(cal) for c, x in P.items()}
    return {"P": P, "u": d["universo"]}


# ------------------------------------------------------------------ prove 88 e 96
def _guardia_88_96(decisione: pd.Timestamp, ultima: pd.Timestamp, prova: str) -> None:
    """Una prima decisione di 88 o 96 prima del 18/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita')."""
    if decisione < DECISIONE_88_96 and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"{prova}: decisione {decisione.date()} prima del {DECISIONE_88_96.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {DECISIONE_88_96.date()} (stock/VAULT.md)")


def contanti_88_96(dtb3: pd.Series, indice) -> pd.Series:
    """Come stock.ricerca.contanti.contanti_giornalieri (la stessa formula, qui con la serie DTB3 scaricata): tasso del giorno prima / 100 / 252."""
    t = dtb3.astype(float).dropna()
    indice = pd.DatetimeIndex(indice)
    tasso = t.reindex(t.index.union(indice)).ffill().shift(1)
    return (tasso.reindex(indice) / 100.0 / CT.GIORNI).fillna(0.0)


def _con_tasso(giorni: pd.DatetimeIndex, dtb3: pd.Series, dopo: pd.Timestamp) -> pd.DatetimeIndex:
    """Toglie il primo giorno dopo `dopo` (e i seguenti) per cui FRED non ha ancora il DTB3 dell'ultimo giorno feriale prima: al giro dopo."""
    fine = dtb3.index.max()
    for i, d in enumerate(giorni):
        f = pd.Timestamp(d) - pd.Timedelta(days=1)
        while f.weekday() >= 5:
            f -= pd.Timedelta(days=1)
        if d > dopo and fine < f:
            return giorni[:i]
    return giorni


def linea_88(adj: pd.Series, dtb3: pd.Series, decisione: pd.Timestamp = DECISIONE_88_96, fut: list = ()) -> tuple[pd.DataFrame, list]:
    """Contabilita' di P88.simula con P88.finestre (variante 3) e P88.posizione, importate senza modifiche. Il calendario parte dalla chiusura
    della decisione (riga 0) e continua con i giorni di borsa futuri del calendario pubblicato (prezzi vuoti): T0 = ultimo giorno di borsa del
    mese e T-3 si sanno in anticipo. IEF comprato alla chiusura di T-3, venduto alla chiusura di T0, contanti DTB3 il resto. Una finestra con
    l'entrata prima della decisione non c'e' (P88.finestre toglie a < 0); senza calendario futuro una finestra che finisce sull'ultimo giorno dei
    dati vale solo se quel giorno chiude il mese (come la lettura del periodo chiuso: un mese non finito non e' un evento). Ritorna (righe dal
    giorno dopo la decisione, finestre [(entrata, uscita)])."""
    adj = adj.astype(float).dropna()
    vuoto = pd.DataFrame(columns=["pos", "lordo", "costi", "netto"], dtype=float)
    if not len(adj) or decisione not in adj.index:
        return vuoto, []
    _guardia_88_96(decisione, adj.index[-1], "88")
    reali = _con_tasso(adj.index[adj.index >= decisione], dtb3, decisione)
    cal = pd.DatetimeIndex(list(reali) + [d for d in fut if d > reali[-1]])
    n, k = len(cal), len(reali)
    fin = [(a, b) for a, b in P88.finestre(V88[LINEE_88[0]], cal) if b < n - 1 or chiude_mese(cal[-1])]
    pos = P88.posizione(fin, n)
    s = P88.simula(pos, adj.reindex(cal).pct_change(fill_method=None), contanti_88_96(dtb3, cal))
    costo = s["costo"].iloc[:k - 1].copy()
    x = s["x"].iloc[:k - 1].copy()
    if k > 1 and pos[1] != pos[0]:                  # entrata alla chiusura della decisione: il costo (riga 0 di simula) va nella prima riga
        c0 = abs(pos[1] - pos[0]) * P88.LATO + max(pos[0] - pos[1], 0.0) * P88.SEC
        costo.iloc[0] += c0
        x.iloc[0] -= c0
    df = pd.DataFrame({"pos": pos[1:k], "lordo": x + costo, "costi": costo, "netto": x}, index=cal[1:k])
    return df, [(cal[a], cal[b]) for a, b in fin]


def _fine_mese_96(cal: pd.DatetimeIndex, i: int) -> bool:
    """Come nella prova: T0 = ultima riga del mese; sull'ultima riga dei dati si guarda il calendario pubblicato (FESTIVI)."""
    return cal[i + 1].to_period("M") != cal[i].to_period("M") if i + 1 < len(cal) else chiude_mese(cal[i])


def linea_96(spy: pd.DataFrame, dtb3: pd.Series, decisione: pd.Timestamp = DECISIONE_88_96) -> tuple[pd.DataFrame, dict, float]:
    """Contabilita' di P96.serie_conto con P96.segnale_soglia, P96.PESO["V4"] e P96.posizioni, importati senza modifiche. Decisioni: la
    chiusura di `decisione` (la prima, da contanti) e poi l'ultimo giorno di borsa di ogni mese, dopo la chiusura (volatilita' a 21 giorni contro
    l'80 percentile dei 1.000 giorni prima, regola dei due giorni); ordine all'apertura del giorno dopo; contanti DTB3 sulla parte non investita.
    `spy`: AdjClose e AdjOpen (= Open x AdjClose / Close) dei giorni chiusi, con almeno 1.021 giorni prima della decisione. Ritorna (righe dal
    giorno dopo la decisione, {data della decisione: (stato T0-1, stato T0)}, peso SPY dall'apertura dopo l'ultimo giorno dei dati)."""
    spy = spy[["AdjClose", "AdjOpen"]].astype(float).dropna()
    vuoto = pd.DataFrame(columns=["pos", "lordo", "costi", "netto"], dtype=float)
    cal = spy.index
    if decisione not in cal:
        return vuoto, {}, float("nan")
    _guardia_88_96(decisione, cal[-1], "96")
    i0 = cal.get_loc(decisione)
    if i0 < 1000 + 21:
        raise ValueError(f"96: servono almeno 1.021 giorni di borsa prima della decisione del {decisione.date()} (ce ne sono {i0})")
    adj = spy["AdjClose"]
    r = adj.pct_change().to_numpy(float)
    dec = [i0] + [i for i in range(i0 + 1, len(cal)) if _fine_mese_96(cal, i)]
    seg = {i: P96.segnale_soglia(r, i) for i in dec}
    tab = P96.PESO[V96[LINEE_96[0]]]
    pos = P96.posizioni(cal, seg, tab)
    dopo = P96.aggiorna(tuple(pos[-1]), *seg[len(cal) - 1], tab) if len(cal) - 1 in seg else tuple(pos[-1])
    sd = {cal[i]: seg[i] for i in dec}
    giorni = _con_tasso(cal[i0 + 1:], dtb3, decisione)
    if not len(giorni):
        return vuoto, sd, float(dopo[0])
    j, k = i0 + 1, i0 + 1 + len(giorni)
    rn = np.column_stack([(spy["AdjOpen"] / adj.shift(1) - 1).to_numpy()[j:k], np.zeros(k - j)])     # la V4 non tiene mai TLT
    ri = np.column_stack([(adj / spy["AdjOpen"] - 1).to_numpy()[j:k], np.zeros(k - j)])
    xv, costo, _ = P96.serie_conto(pos[j:k], rn, ri, contanti_88_96(dtb3, giorni).to_numpy(float), np.zeros(2))
    df = pd.DataFrame({"pos": pos[j:k, 0], "lordo": xv + costo, "costi": costo, "netto": xv}, index=giorni)
    return df, sd, float(dopo[0])


def _soglia_96(r: np.ndarray, i: int) -> tuple[float, float]:
    """Solo per lo stato: volatilita' a 21 giorni del giorno i e soglia (80 percentile dei 1.000 giorni prima), come P96.segnale_soglia."""
    vol = pd.Series(r).rolling(21).std().to_numpy()
    return float(vol[i]), float(np.percentile(vol[i - 1000:i], 80))


def linea_153(spy: pd.Series, ief: pd.Series, inizio: pd.Timestamp = INIZIO_153, fut: list = ()) -> tuple[pd.DataFrame, list]:
    """Prova 153, versione pratica (P153.conto_pratico, importata): SPY al 100% del conto dalla chiusura di `inizio`; alla chiusura di T-3 si aggiunge
    IEF al 95% a debito, alla chiusura di T0 si toglie; interessi 6,75%/360 contati dal regolamento. Finestre di P88 sul calendario pubblicato, come
    linea_88. Ritorna (righe dal giorno dopo l'inizio, finestre [(entrata, uscita)])."""
    comuni = spy.dropna().index.intersection(ief.dropna().index)
    if inizio < INIZIO_153 and len(comuni) and comuni[-1] > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"153: partenza {inizio.date()} prima del {INIZIO_153.date()} con dati fino al {comuni[-1].date()} (stock/VAULT.md)")
    if inizio not in comuni:
        return pd.DataFrame(), []
    reali = comuni[comuni >= inizio]
    cal = pd.DatetimeIndex(list(reali) + [d for d in fut if d > reali[-1]])
    n, k = len(cal), len(reali)
    fin = [(a, b) for a, b in P88.finestre("V3", cal) if b < n - 1 or chiude_mese(cal[-1])]
    r = [s.reindex(comuni).pct_change(fill_method=None).reindex(cal).fillna(0.0).to_numpy(float) for s in (spy, ief)]
    d = P153.conto_pratico(cal, *r, fin).iloc[:k - 1]
    dentro = {i for a, b in fin for i in range(a + 1, b + 1)}               # giorni tenuti con IEF (come la quota della 88)
    d["ief"] = [P153.PESO_PRATICO if i in dentro else 0.0 for i in range(1, k)]
    return d, [(cal[a], cal[b]) for a, b in fin]


def righe_153(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    n = LINEE_153[0]
    spy, ief = m.get("SPY_solo"), m.get("IEF")
    if n in (ferme or {}) or spy is None or ief is None or not len(ief):
        return [], {n: {"stato": "dati"}}
    d, fin = linea_153(spy["AdjClose"].astype(float), ief["AdjClose"].astype(float), INIZIO_153, futuri(INIZIO_153))
    if INIZIO_153 not in spy.index or INIZIO_153 not in ief.index:
        return [], {n: {"stato": "attesa"}}
    righe = [{"data": INIZIO_153.date(), "linea": n, "tipo": "partenza", "quota": "SPY=1.0000|IEF=0.0000", "valore": 100.0}]
    for g, x in d.iterrows():
        righe.append({"data": g.date(), "linea": n, "tipo": "giorno", "quota": f"SPY=1.0000|IEF={x['ief']:.4f}", "lordo": x["x"] + x["costi"] + x["interessi"],
                      "costi": x["costi"] + x["interessi"], "netto": x["x"]})
    ult = d.index[-1] if len(d) else INIZIO_153
    controlla_righe(righe)
    return righe, {n: {"stato": "ok", "ultimo": ult, "finestra": next(((a, b) for a, b in fin if b > ult), None)}}


def righe_88_96(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    righe, info = [], {}
    dtb3 = m.get("DTB3")
    n88, n96 = LINEE_88[0], LINEE_96[0]
    ief = m.get("IEF")
    if n88 in ferme or ief is None or not len(ief) or dtb3 is None:
        info[n88] = {"stato": "dati", "errore": ferme.get(n88, "dati mancanti")}
    else:
        adj = ief["AdjClose"]
        ult = adj.index[-1]
        if ult < DECISIONE_88_96:                           # prima della decisione: solo la prossima finestra, non scritta
            cal = pd.DatetimeIndex([DECISIONE_88_96] + futuri(DECISIONE_88_96))
            fin = [(cal[a], cal[b]) for a, b in P88.finestre(V88[n88], cal)]
            info[n88] = {"stato": "provvisoria", "ultimo": ult, "finestre": fin}
        elif DECISIONE_88_96 not in adj.index:
            info[n88] = {"stato": "dati", "errore": f"manca la chiusura IEF del {DECISIONE_88_96.date()}"}
        else:
            # calendario futuro dalla decisione, non dall'ultimo IEF: se il DTB3 e' in ritardo, i giorni fra l'ultimo tasso e l'ultimo IEF
            # non devono sparire dal calendario (le finestre di fine mese si sposterebbero); con il tasso aggiornato e' identico a prima
            df, fin = linea_88(adj, dtb3, DECISIONE_88_96, futuri(DECISIONE_88_96))
            p0 = 1.0 if any(a == DECISIONE_88_96 for a, _ in fin) else 0.0
            righe.append({"data": DECISIONE_88_96.date(), "linea": n88, "tipo": "partenza", "quota": f"IEF={p0:.4f}", "valore": 100.0})
            for d, r in df.iterrows():
                righe.append({"data": d.date(), "linea": n88, "tipo": "giorno", "quota": f"IEF={r['pos']:.4f}", "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
            info[n88] = {"stato": "ok", "ultimo": ult, "fine": df.index[-1] if len(df) else DECISIONE_88_96, "finestre": fin}
    spy = m.get("SPY_96")
    if n96 in ferme or spy is None or not len(spy) or dtb3 is None:
        info[n96] = {"stato": "dati", "errore": ferme.get(n96, "dati mancanti")}
    else:
        cal = spy.index
        ult = cal[-1]
        r = spy["AdjClose"].astype(float).pct_change().to_numpy(float)
        if ult < DECISIONE_88_96:                           # prima della decisione: solo il segnale provvisorio dell'ultima chiusura, non scritto
            i = len(cal) - 1
            s = P96.segnale_soglia(r, i)
            w = P96.aggiorna((0.0, 0.0), *s, P96.PESO[V96[n96]])
            info[n96] = {"stato": "provvisoria", "d": ult, "s": s, "w": w[0], "vs": _soglia_96(r, i)}
        elif DECISIONE_88_96 not in cal:
            info[n96] = {"stato": "dati", "errore": f"manca la chiusura SPY del {DECISIONE_88_96.date()}"}
        else:
            df, seg, w = linea_96(spy, dtb3, DECISIONE_88_96)
            d = max(seg)
            p0 = P96.aggiorna((0.0, 0.0), *seg[DECISIONE_88_96], P96.PESO[V96[n96]])[0]
            righe.append({"data": DECISIONE_88_96.date(), "linea": n96, "tipo": "partenza", "quota": f"SPY={p0:.4f}", "valore": 100.0})
            for g, x in df.iterrows():
                righe.append({"data": g.date(), "linea": n96, "tipo": "giorno", "quota": f"SPY={x['pos']:.4f}", "lordo": x["lordo"], "costi": x["costi"], "netto": x["netto"]})
            info[n96] = {"stato": "ok", "d": d, "s": seg[d], "vs": _soglia_96(r, cal.get_loc(d)), "w": w, "ultimo": ult,
                         "fine": df.index[-1] if len(df) else DECISIONE_88_96}
    controlla_righe(righe)
    return righe, info


# ------------------------------------------------------------------ prova 116
def _guardia_116(partenza: pd.Timestamp, ultima: pd.Timestamp) -> None:
    """Una partenza della 116 prima del 21/12/2026 si calcola solo su dati di sviluppo (fino al 31/12/2024: test di parita' con prova.py)."""
    if partenza < INIZIO_116 and pd.Timestamp(ultima) > vault.FINE_SVILUPPO:
        raise vault.PeriodoChiuso(f"116: partenza {partenza.date()} prima del {INIZIO_116.date()} con dati fino al {pd.Timestamp(ultima).date()}: "
                                  f"nel periodo chiuso nessun rendimento prima del {INIZIO_116.date()} (stock/VAULT.md)")


def quote_116(dix: pd.DataFrame, cal, s: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Quota di SPY dall'apertura di ogni giorno di `cal`, con P116.segnali, P116.bersagli e P116.sul_calendario importati senza modifiche
    (variante V116): il DIX e la GEX della riga t del file (soglie dai 504 valori prima, t escluso) decidono la quota dall'apertura della riga
    t+2. Solo segnali, nessun rendimento. Dopo l'ultima riga del file i giorni di borsa del calendario pubblicato (FESTIVI) contano come righe
    ancora vuote: un giorno di borsa la cui riga non e' ancora uscita (verso le 17:59 di New York) non sposta il conto delle righe; fino
    all'ultima riga vale il file, come nella prova. `s`: i segnali gia' calcolati (P116.segnali sullo stesso file), per non rifarli.
    Ritorna (DataFrame su `cal`: quota, fonte = giorno della riga che decide, pronta = quella riga c'e' nel file e ha i 504 valori prima;
    segnali di ogni riga del file)."""
    cal = pd.DatetimeIndex(cal)
    if len(cal) and cal.max() > pd.Timestamp(FINE_FESTIVI):
        raise ValueError("116: il calendario delle feste (FESTIVI) finisce prima dei giorni da contare: va allungato")
    if s is None:
        s = P116.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
        s.index = dix.index
    tg = P116.bersagli(s)[V116[LINEE_116[0]]]
    ult = dix.index[-1]
    vuote = pd.DatetimeIndex([d for d in futuri(ult) if d <= cal.max()] if len(cal) and cal.max() > ult else [])
    righe = pd.concat([tg, pd.Series(np.nan, index=vuote, dtype=float)])
    q = P116.sul_calendario(righe, cal)
    k = P116.sul_calendario(pd.Series(np.arange(len(righe), dtype=float), index=righe.index), cal).to_numpy(float)   # quale riga decide
    fonte = [righe.index[int(i)] if not np.isnan(i) else pd.NaT for i in k]
    pronta = [not np.isnan(i) and righe.index[int(i)] <= ult and not np.isnan(righe.iloc[int(i)]) for i in k]
    return pd.DataFrame({"quota": q.to_numpy(float), "fonte": pd.DatetimeIndex(fonte), "pronta": pronta}, index=cal), s


def _dtb3_pronto(d: pd.Timestamp, dtb3: pd.Series | None) -> bool:
    """FRED ha pubblicato il DTB3 fino all'ultimo giorno feriale prima di d (come `_con_tasso`)?"""
    if dtb3 is None or not len(dtb3):
        return False
    f = pd.Timestamp(d) - pd.Timedelta(days=1)
    while f.weekday() >= 5:
        f -= pd.Timedelta(days=1)
    return dtb3.index.max() >= f


def linea_116(spy: pd.DataFrame, dix: pd.DataFrame, dtb3: pd.Series | None, partenza: pd.Timestamp = INIZIO_116,
              s: pd.DataFrame | None = None) -> tuple[pd.DataFrame, str | None]:
    """Contabilita' di P116.simula (importata senza modifiche) dal giorno di partenza, sul conto come nella prova: il conto parte in contanti
    e compra all'apertura della partenza; ogni apertura si riporta alla quota del giorno (quote_116), la notte rende con la quota di prima, il
    giorno con la nuova; scarto 0,02% per lato e tassa SEC sulle vendite; contanti DTB3 sulla parte non investita (quota sotto 1, formula di
    `contanti_88_96`), prestito P116.PRESTITO (3% l'anno) sulla parte oltre il 100%; margine e chiusura forzata della prova. `spy`: Open e
    Close aggiustati di Alpaca dei giorni chiusi. Un giorno si scrive solo se la riga del DIX che lo decide c'e' e, con la quota sotto 1, se
    FRED ha pubblicato il DTB3 fino all'ultimo giorno feriale prima; altrimenti quel giorno e i seguenti aspettano il giro dopo, cosi' una riga
    scritta non cambia piu'. Con la quota da 1 in su i contanti sono zero (in P116.simula liquidi = 0) e il tasso non entra: si passa 0.
    Ritorna (righe dalla partenza: quota, fonte, lordo, costi, netto; perche' le righe si fermano prima dell'ultimo giorno chiuso, o None)."""
    spy = spy[["Open", "Close"]].astype(float).dropna()
    vuoto = pd.DataFrame(columns=["quota", "fonte", "lordo", "costi", "netto"])
    if not len(spy) or spy.index[-1] < partenza:
        return vuoto, None
    _guardia_116(partenza, spy.index[-1])
    if partenza not in spy.index:
        raise ValueError(f"116: manca la barra dello SPY del {partenza.date()}")
    o, cl = spy["Open"].to_numpy(float), spy["Close"].to_numpy(float)
    rn_all = np.r_[0.0, o[1:] / cl[:-1] - 1]            # come la prova: notte = apertura / chiusura prima (il primo giorno il conto e' in contanti)
    ri_all = cl / o - 1
    j = spy.index.get_loc(partenza)
    cal = spy.index[j:]
    qq, _ = quote_116(dix, cal, s)
    k, attesa = len(cal), None
    for i, d in enumerate(cal):
        if not qq.at[d, "pronta"]:
            k, attesa = i, f"manca ancora la riga del DIX del {qq.at[d, 'fonte'].date()}, che decide il {d.date()}"
            break
        if qq.at[d, "quota"] < 1 and not _dtb3_pronto(d, dtb3):
            k, attesa = i, (f"il {d.date()} la quota e' {qq.at[d, 'quota']:.0%} (contanti DTB3 sul resto): manca il tasso DTB3 di FRED fino al "
                            "giorno feriale prima")
            break
    if not k:
        return vuoto, attesa
    g, w = cal[:k], qq["quota"].to_numpy(float)[:k]
    c = contanti_88_96(dtb3, g).to_numpy(float) if dtb3 is not None and len(dtb3) else np.zeros(k)
    c = np.where(w < 1, c, 0.0)
    r = P116.simula(w, rn_all[j:j + k], ri_all[j:j + k], c)
    df = pd.DataFrame({"quota": w, "fonte": qq["fonte"].iloc[:k], "lordo": r["x"] + r["costo"], "costi": r["costo"], "netto": r["x"]}, index=g)
    return df, attesa


def _luci_116(s: pd.DataFrame, d) -> str:
    """Le due luci della riga del DIX del giorno d (per lo stato)."""
    x = s.loc[d]
    return f"DIX sopra la mediana: {'si' if x['D50'] else 'no'}, GEX sotto il 20° percentile: {'si' if x['G20'] else 'no'}"


def righe_116(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    ferme = ferme or {}
    n = LINEE_116[0]
    spy, dix = m.get("SPY_116"), m.get("DIX")
    if n in ferme or spy is None or dix is None or not len(spy) or not len(dix):
        return [], {n: {"stato": "dati", "errore": ferme.get(n, "dati mancanti")}}
    ult = spy.index[-1]
    prossimi = pd.DatetimeIndex(futuri(max(ult, INIZIO_116 - pd.Timedelta(days=1)))[:2])   # i due giorni di borsa dopo l'ultimo chiuso
    qp, s = quote_116(dix, prossimi)
    info = {"stato": "attesa", "ultimo": ult, "dix": dix.index[-1], "prossimi": qp, "segnali": s, "attesa": None}
    if ult < INIZIO_116:                                # prima della prima chiusura: solo le quote gia' decise, non scritte
        return [], {n: info}
    if INIZIO_116 not in spy.index:
        return [], {n: {"stato": "dati", "errore": f"manca la barra dello SPY di Alpaca del {INIZIO_116.date()}"}}
    df, info["attesa"] = linea_116(spy, dix, m.get("DTB3"), INIZIO_116, s)
    righe = []
    if len(df):
        info.update({"stato": "ok", "fine": df.index[-1], "oggi": df.iloc[-1]})
        righe.append({"data": INIZIO_116.date(), "linea": n, "tipo": "partenza", "quota": f"SPY={df['quota'].iloc[0]:.4f}", "valore": 100.0})
        for d, r in df.iterrows():
            righe.append({"data": d.date(), "linea": n, "tipo": "giorno", "quota": f"SPY={r['quota']:.4f}", "lordo": r["lordo"], "costi": r["costi"],
                          "netto": r["netto"]})
    controlla_righe(righe)
    return righe, {n: info}


# ------------------------------------------------------------------ righe del file
def _pos_testo(r: pd.Series) -> str:
    return "SPY=1.0000|" + "|".join(f"{c}={r[c]:+.4f}" for c in r.index)


def _pronta(s: pd.DataFrame | None, linee, ferme: dict) -> bool:
    """Il gruppo di linee ha i suoi dati (nessuna fonte ferma) e la chiusura della decisione del 15/12/2026."""
    return s is not None and not any(n in ferme for n in linee) and DECISIONE_INIZIALE in s.index


def righe_nuove(m: dict, ferme: dict | None = None) -> tuple[list, dict]:
    """Tutte le righe dal 16/12/2026 (partenza e giorni), ricalcolate da capo, con il valore che parte da 100; e le informazioni per lo stato.
    Tre gruppi, ognuno con le sue fonti: le 60 (SPY_60), le 61 (SPY_61 e fondi), SPY e SPY-apertura (lo SPY solo). Un gruppo con una fonte
    ferma (`ferme`, linee_ferme) non scrive righe; gli altri si'."""
    ferme = ferme or {}
    info, righe = {}, []
    s60 = m.get("SPY_60")
    if _pronta(s60, V60, ferme):
        giorni_dopo = s60.index[s60.index > DECISIONE_INIZIALE]
        for nome, v in V60.items():
            q, sig = quote_60(s60, P60.VARIANTI[v], DECISIONE_INIZIALE)
            info[nome] = {"q": q, "sig": sig, "ultimo": s60.index[-1]}
            righe.append({"data": INIZIO.date(), "linea": nome, "tipo": "partenza", "quota": f"{q[DECISIONE_INIZIALE]:.4f}", "valore": 100.0})
            if not len(giorni_dopo):
                continue
            _, _, df = linea_60(s60, m["DFF"], m["DTB3"], P60.VARIANTI[v])
            for d, r in df.iterrows():
                righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": f"{r['E']:.4f}", "lordo": r["lordo"], "costi": r["costi"], "netto": r["netto"]})
    s61, fondi = m.get("SPY_61"), m.get("fondi")
    if fondi is not None and _pronta(s61, V61, ferme):
        giorni_dopo = s61.index[s61.index > DECISIONE_INIZIALE]
        for nome, v in V61.items():
            bers, od = ordini_61(s61, fondi, P61.VARIANTI[v], DECISIONE_INIZIALE)
            info[nome] = {"bers": bers, "od": od, "ultimo": s61.index[-1]}
            righe.append({"data": INIZIO.date(), "linea": nome, "tipo": "partenza", "quota": _pos_testo(od.iloc[0]), "valore": 100.0})
            if not len(giorni_dopo):
                continue
            _, _, pos, _, df = linea_61(s61, fondi, m["DFF"], P61.VARIANTI[v])
            for d, r in df.iterrows():
                righe.append({"data": d.date(), "linea": nome, "tipo": "giorno", "quota": _pos_testo(pos.loc[d]), "lordo": r["lordo"], "costi": r["gamba_costi"], "netto": r["netto"]})
    spy = m.get("SPY_solo")
    if not _pronta(spy, ("SPY", "SPY-apertura"), ferme):
        controlla_righe(righe)
        return righe, info
    giorni_dopo = spy.index[spy.index > DECISIONE_INIZIALE]
    righe.append({"data": INIZIO.date(), "linea": "SPY", "tipo": "partenza", "quota": "SPY=1.0000", "valore": 100.0})
    righe.append({"data": INIZIO.date(), "linea": "SPY-apertura", "tipo": "partenza", "quota": "SPY=1.0000", "valore": 100.0})
    if len(giorni_dopo):
        rid = spy.index[spy.index >= DECISIONE_INIZIALE]
        sa, so = spy["AdjClose"].reindex(rid), spy["AdjOpen"].reindex(rid)
        rc = (sa / sa.shift(1) - 1).iloc[1:]
        rc.iloc[0] = sa.iloc[1] / so.iloc[1] - 1
        for d, x in rc.items():
            righe.append({"data": d.date(), "linea": "SPY", "tipo": "giorno", "quota": "SPY=1.0000", "lordo": x, "costi": 0.0, "netto": x})
        ro = (so / so.shift(1) - 1).iloc[2:]
        for d, x in ro.items():
            righe.append({"data": d.date(), "linea": "SPY-apertura", "tipo": "giorno", "quota": "SPY=1.0000", "lordo": x, "costi": 0.0, "netto": x})
    controlla_righe(righe)
    return righe, info


def leggi(f: Path) -> list:
    if not f.exists():
        return []
    with f.open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def scrivi_nuove(f: Path, righe: list) -> tuple[int, list]:
    """Aggiunge solo le righe con (data, linea, tipo) non ancora nel file; il valore continua dall'ultimo scritto. Le righe gia' scritte non si
    toccano: se il ricalcolo le darebbe diverse lo si dice (avvisi)."""
    vecchie = leggi(f)
    chiavi = {(r["data"], r["linea"], r["tipo"]): r for r in vecchie}
    ultimo = {}
    for r in vecchie:
        ultimo[r["linea"]] = float(r["valore"])
    avvisi, nuove = [], []
    ordine = {n: i for i, n in enumerate(LINEE)}
    for r in sorted(righe, key=lambda r: (r["data"], r["tipo"] != "partenza", ordine[r["linea"]])):
        k = (str(r["data"]), r["linea"], r["tipo"])
        if k in chiavi:
            v = chiavi[k]
            if r["tipo"] == "giorno" and abs(float(v["rendimento_netto"]) - r["netto"]) > 1e-7:
                avvisi.append(f"{k}: scritto {float(v['rendimento_netto']):.8f}, ricalcolato {r['netto']:.8f}")
            continue
        if r["tipo"] == "partenza":
            val = 100.0
        else:
            val = ultimo.get(r["linea"], 100.0) * (1 + r["netto"])
        ultimo[r["linea"]] = val
        nuove.append({"data": str(r["data"]), "linea": r["linea"], "tipo": r["tipo"], "quota": r["quota"],
                      "lordo": "" if r["tipo"] == "partenza" else f"{r['lordo']:.8f}", "costi": "" if r["tipo"] == "partenza" else f"{r['costi']:.8f}",
                      "rendimento_netto": "" if r["tipo"] == "partenza" else f"{r['netto']:.8f}", "valore": f"{val:.6f}"})
    controlla_righe(nuove)
    if nuove or not f.exists():
        nuovo_file = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=COLONNE)
            if nuovo_file:
                w.writeheader()
            w.writerows(nuove)
    return len(nuove), avvisi


# ------------------------------------------------------------------ stato
def _dollari(indice: float) -> str:
    """L'indice del file (partenza 100) in dollari, da 10.000 a linea, scritto all'italiana."""
    return f"{indice / 100 * BASE_DOLLARI:,.0f} $".replace(",", ".")


def _prossima(d, prova: int) -> date:
    x = prossimo_giorno(d)
    while not (chiude_settimana(x) if prova == 60 else chiude_mese(x)):
        x = prossimo_giorno(x)
    return x


def nota_fonti(m: dict, tolte=()) -> str:
    """Una riga per lo stato: le fonti non arrivate con le linee che fermano (e perche' non c'e' una riserva), le riserve usate."""
    parti = []
    for k, err in m.get("mancanti", {}).items():
        chi = [n for n in LINEE if k in FONTI[n] and n not in tolte]
        if chi:
            parti.append(f"{NOMI_FONTI[k]} non arrivata ({_breve(err)[:110]}): {'ferma' if len(chi) == 1 else 'ferme'} {', '.join(chi)}"
                         + (f" ({SENZA_RISERVA[k]})" if k in SENZA_RISERVA else ""))
    parti += [f"{NOMI_FONTI.get(k, k)}: {t}" for k, t in m.get("riserve", {}).items()]
    return "* **Fonti in questo giro**: " + "; ".join(parti) + "." if parti else ""


def scrivi_stato(f: Path, righe_file: list, info: dict, m: dict, adesso: datetime, n_nuove: int, avvisi: list, ferme: dict | None = None,
                 tolte=()) -> str:
    """Una trentina di righe, mai tagliate: le fonti e gli avvisi in alto (non si tagliano), la tabella, l'ultima decisione di ogni linea (a gruppi)."""
    ferme = ferme or {}
    ultimo = m["SPY"].index[-1].date() if len(m["SPY"]) else None
    L = [f"# Paper a tavolino delle prove 60, 61, 35, 20, 50, 56, 13, 88, 96 e 116 (aggiornato {adesso:%Y-%m-%d %H:%M} New York)", "",
         f"Solo calcoli, nessun ordine. 60 e 61: quote decise alla chiusura del 15/12/2026, ordini all'apertura del 16/12/2026; 35: decisione alla "
         f"chiusura del 17/12/2026, primo ordine all'apertura del 18/12/2026; 20 e 50: decisione alla chiusura del 17/12/2026, primo ordine alla "
         f"chiusura del 18/12/2026; 56: prima decisione e primo ordine alla chiusura del 18/12/2026; 13: prima decisione e primo ordine all'asta di "
         f"chiusura del 18/12/2026, uscita all'asta d'apertura del giorno dopo; 88 e 96: prima decisione alla chiusura del 18/12/2026 (88: IEF "
         f"comprato alla chiusura di T-3 e venduto alla chiusura di T0, l'ultimo giorno di borsa del mese; 96: decisione dopo la chiusura, ordine "
         f"all'apertura del giorno dopo); 116: quota di SPY (50%, 100% o 125%) decisa dal DIX e dalla GEX del giorno t, ordine all'apertura di "
         f"t+2, prima quota dal DIX del 17/12/2026, partenza e primo ordine all'apertura del 21/12/2026; ogni linea da 10.000 $ (nel file un indice da 100). "
         f"Le 60 rendono da apertura ad apertura (confronto: SPY-apertura); le 61 da chiusura a chiusura (confronto: SPY); la 35 e' nel QQQ solo "
         "nei giorni del segnale, liquidita' (zero) negli altri (confronto: QQQ tenuto, comprato all'apertura del 18/12); la 20, la 50 e la 56 sono "
         "nello SPY o fuori (zero, contanti tolti), da chiusura a chiusura (confronto: SPY dalla chiusura del 17/12; per la 56 del 18/12); la 13 e' "
         "lunga e corta in pari solo di notte, e la L2 e' la stessa a leva 2 (confronto: SPY dalla chiusura del 18/12, solo per riferimento); la 88 e la 96 sono sul conto con i "
         "contanti DTB3 dentro quando fuori, come nella prova (confronto: SPY dalla chiusura del 18/12); la 116 e' sul conto come nella prova "
         "(contanti DTB3 sulla parte fuori, prestito 3% l'anno sulla parte oltre il 100%; confronto: SPY dalla chiusura del 18/12). "
         f"Ultimo giorno chiuso usato: {ultimo}. Righe nuove in questo giro: {n_nuove}. Periodo chiuso: nessuna riga prima del {INIZIO.date()} "
         f"(60 e 61), del {INIZIO_35.date()} (35, QQQ, 20, 50, 56, 13, 88 e 96) e del {INIZIO_116.date()} (116) (controllo `controlla_righe`, "
         f"righe nel file: {len(righe_file)})."]
    if tolte:                                            # dal 31/12/2026: le regole delle linee tolte restano in README.md, qui solo quelle in corso
        L = [f"# Paper a tavolino (aggiornato {adesso:%Y-%m-%d %H:%M} New York)", "",
             f"Solo calcoli, nessun ordine; ogni linea da 10.000 $ (nel file un indice da 100). Ultimo giorno chiuso usato: {ultimo}. Righe nuove in questo "
             f"giro: {n_nuove}. Qui resta solo lo SPY di confronto; la notte con il modello è in `notte_t5.csv`, il conto insieme in `paper_insieme.csv`.", "",
             f"**Tolte dal proprietario** il 31/12/2026 (non battono lo SPY; la 153 per gli anni in perdita): {', '.join(n for n in LINEE if n in tolte and n != 'QQQ')}. "
             f"Le loro righe fino al {ordine.ULTIMA_RIGA} restano in `{NOME_CSV}`."]
    fonti = nota_fonti(m, tolte)
    if fonti:
        L.append(fonti)
    if avvisi:
        L.append(f"* **Avviso**: {len(avvisi)} righe gia' scritte differiscono dal ricalcolo (restano come sono): {avvisi[0]}")
    prov = len(m["SPY"]) > 0 and DECISIONE_INIZIALE not in m["SPY"].index     # senza lo SPY (fonte ferma) non e' un'attesa
    if prov:
        L.append(f"**In attesa**: la chiusura del 15/12/2026 non c'e' ancora; sotto le quote **provvisorie** calcolate sulla chiusura del {ultimo} (non scritte nel file).")
    L += ["", "| Linea | Valore (da 10.000 $) | Da inizio | Confronto sulla stessa base | Differenza | Quota o posizioni ora |", "|---|---|---|---|---|---|"]
    ult, val = {}, {}
    for r in righe_file:
        ult[r["linea"]] = r
        val.setdefault(r["linea"], {})[r["data"]] = float(r["valore"])     # nello stesso giorno la riga del giorno viene dopo la partenza
    spy_val = {r["data"]: float(r["valore"]) for r in righe_file if r["linea"] == "SPY" and r["tipo"] == "giorno"}

    def alla_data(b, d1):                                # valore della base nell'ultimo giorno fino a d1 (una linea ferma resta indietro)
        x = [d for d in val.get(b, {}) if d <= d1]
        return val[b][max(x)] if x else float("nan")

    for n in LINEE:
        r = ult.get(n)
        if r is None or n in tolte or n in LINEE_13[1:]:               # le due serie di costo in piu' della 13 stanno nella riga della 13-notte
            continue
        base = "SPY-apertura" if n.startswith("60") else ("QQQ" if n in LINEE_35 else "SPY")
        v, vb = float(r["valore"]), alla_data(base, r["data"])
        if n in LINEE_20_50 + LINEE_56 + LINEE_13 + LINEE_13_LEVA + LINEE_88_96 + LINEE_116 + LINEE_153:   # stessa base: lo SPY dalla chiusura del 17/12 (56, 13, 88, 96, 116: del 18/12)
            dal18 = n in LINEE_56 + LINEE_13 + LINEE_13_LEVA + LINEE_88_96 + LINEE_116
            d0, d1 = str((INIZIO_153 if n in LINEE_153 else INIZIO_56 if dal18 else DECISIONE_NUOVE).date()), r["data"]
            # solo testo dello stato: una riga di partenza (o un giorno non ancora nella linea SPY) confronta con l'ultimo SPY disponibile
            # fra d0 e d1; senza nessun giorno dopo la base il confronto e' 100 (stessa partenza)
            d1s = max((x for x in spy_val if d0 <= x <= d1), default=None)
            vb = 100 * spy_val[d1s] / spy_val[d0] if d0 in spy_val and d1s is not None else 100.0
            base = "SPY dal 23/12" if n in LINEE_153 else "SPY dal 18/12" if dal18 else "SPY dal 17/12"
        conf = "" if n in ("SPY", "SPY-apertura", "QQQ") else f"{base} {vb - 100:+.2f}%"
        diff = "" if n in ("SPY", "SPY-apertura", "QQQ") else f"{(v - vb):+.2f} punti"
        q = r["quota"].replace("|", " ")
        if n == LINEE_13[0]:
            q += "; " + ", ".join(f"{k[8:]} {_dollari(float(ult[k]['valore']))}" for k in LINEE_13[1:] if k in ult)
        if n in ferme:
            q += f" (**ferma** in questo giro, righe fino al {r['data']})"
        L.append(f"| {n} | {_dollari(v)} | {v - 100:+.2f}% | {conf} | {diff} | {q} |")
    L += ["", "## Ultima decisione"]

    def ferma(n):                                        # una linea ferma: il motivo al posto della decisione (l'errore e' nelle fonti)
        manca = ", ".join(NOMI_FONTI[k] for k in FONTI[n] if k in m.get("mancanti", {})) or ferme[n][:110]
        L.append(f"* {n}: **ferma** in questo giro (non arrivata: {manca}); nessuna riga, si riprova al giro dopo.")

    a0 = len(L)
    for n, v in V60.items():
        if n in ferme:
            ferma(n)
            continue
        if n not in info:
            continue
        q, sig, u = info[n]["q"], info[n]["sig"], info[n]["ultimo"]
        d = max(x for x in q if x <= u)
        p = P60.VARIANTI[v]
        ob = float(np.clip(p["target"] / sig.loc[d], P60.MINIMO, p["tetto"]))
        L.append(f"* {n}: {d.date()}: volatilita' {sig.loc[d]*100:.1f}% l'anno, obiettivo {ob:.3f}, quota tenuta {q[d]:.3f} (banda 0,10); prossima decisione {_prossima(u, 60) if prov is False else DECISIONE_INIZIALE.date()}, ordine all'apertura dopo.")
    L[a0:] = ["* " + " ".join(x[2:] for x in L[a0:])] if len(L) > a0 else []     # le due 60 su una riga (lo stato resta entro 30 righe)
    a0 = len(L)
    for n, v in V61.items():
        if n in ferme:
            ferma(n)
            continue
        if n not in info:
            continue
        b, od = info[n]["bers"], info[n]["od"]
        d = od.index[-1]
        L.append(f"* {n}: {d.date()}: obiettivi " + ", ".join(f"{c} {b.loc[d, c]:+.3f}" for c in b.columns) + "; posizioni dopo la soglia "
                 + ", ".join(f"{c} {od.loc[d, c]:+.3f}" for c in od.columns) + f"; prossima decisione {_prossima(info[n]['ultimo'], 61) if prov is False else DECISIONE_INIZIALE.date()}.")
    L[a0:] = ["* " + " ".join(x[2:] for x in L[a0:])] if len(L) > a0 else []     # le due 61 su una riga
    a0 = len(L)
    for n in V35:
        if n in ferme:
            ferma(n)
            continue
        if n not in info:
            continue
        i = info[n]
        if i["provvisoria"]:
            L.append(f"* {n}: **in attesa** della chiusura del {DECISIONE_35.date()}; IBS provvisorio del {i['data'].date()}: {i['ibs']:.3f} "
                     f"(soglia {i['v']['soglia']}; solo informazione, non scritto).")
        else:
            L.append(f"* {n}: {i['data'].date()}: IBS {i['ibs']:.3f} (soglia {i['v']['soglia']}); giorno di borsa dopo: {i['domani']}.")
    for n in V20:
        if n in ferme:
            ferma(n)
            continue
        if n not in info:
            continue
        i = info[n]
        ult_d = i["ultimo"]
        aperta = [f for f in i["finestre"] if f[0] <= ult_d < f[1]]
        dopo = [f for f in i["finestre"] if f[0] > ult_d]
        testo = (f"in posizione dalla chiusura del {aperta[0][0].date()}, uscita alla chiusura del {aperta[0][1].date()}" if aperta else "fuori (zero)")
        if dopo:
            testo += f"; prossima finestra: entrata alla chiusura del {dopo[0][0].date()}, uscita alla chiusura del {dopo[0][1].date()}"
        for e0, x0 in i.get("spostate", []):
            testo += f" (finestra della regola {e0.date()} -> {x0.date()}: cominciata prima della partenza, entrata alla prima chiusura possibile)"
        L.append(f"* {n}: {ult_d.date()}{' (provvisorio)' if i['provvisoria'] else ''}: {testo}.")
    for n in V50:
        if n in ferme:
            ferma(n)
            continue
        if n not in info:
            continue
        i = info[n]
        u = i["ult"]
        vx = f"VIX9D {u['VIX9D'][1]:.2f} ({u['VIX9D'][0].date()}), VIX {u['VIX'][1]:.2f} ({u['VIX'][0].date()})"
        if i["provvisoria"]:
            L.append(f"* {n}: **in attesa** della chiusura del {DECISIONE_NUOVE.date()} (SPY e Cboe); ultimi valori {vx} (solo informazione, non scritto).")
        else:
            L.append(f"* {n}: {i['data'].date()}: {vx}: segnale {'SPY' if i['sig'] > 0 else 'fuori'}; ordine alla chiusura del giorno di borsa dopo.")
    L[a0:] = ["* " + " ".join(x[2:] for x in L[a0:])] if len(L) > a0 else []     # 35, 20 e 50 su una riga
    for n in V56:
        if n not in info:
            continue
        i = info[n]
        if i["stato"] == "dati":
            L.append(f"* {n}: **dati non arrivati** in questo giro ({i['errore'][:110]}); nessuna riga, si riprova al giro dopo.")
        elif i["stato"] == "provvisoria":
            L.append(f"* {n}: **in attesa** della decisione del {INIZIO_56.date()}; segnale provvisorio con i dati fino al {i['c'].date()}: z {i['s']['z']:+.2f}, "
                     f"DZ4 {i['s']['DZ4']:+.2f} (soglia +1): {'SPY' if i['w'] > 0 else 'fuori'} (solo informazione, non scritto).")
        elif i["stato"] == "attesa":
            L.append(f"* {n}: **in attesa** dell'indice FRED fino al giorno prima della decisione (ultimo pubblicato: {i['epu'].date()}); niente righe fino ad allora.")
        else:
            att = f"; righe ferme al {i['fine'].date()} in attesa dell'indice (ultimo pubblicato {i['epu'].date()})" if i["fine"] < i["ultimo"] else ""
            L.append(f"* {n}: {i['d'].date()} (dati fino al {P56.giorno_dati(i['d']).date()}): z {i['s']['z']:+.2f}, DZ4 {i['s']['DZ4']:+.2f} (soglia +1): "
                     f"{'SPY' if i['w'] > 0 else 'fuori'}; prossima decisione l'ultimo giorno di borsa della settimana dopo, ordine alla chiusura{att}.")
    n13 = LINEE_13[0]
    if n13 in info:
        i = info[n13]
        if i["stato"] == "dati":
            L.append(f"* {n13}: **dati non arrivati** in questo giro ({i['errore'][:110]}); nessuna riga, si riprova al giro dopo.")
        else:
            pp = (f"lunghi {', '.join(i['pos'][0][:5])} ...; corti {', '.join(i['pos'][1][:5])} ..." if i["pos"] else "meno di 100 titoli: nessuna posizione")
            if i["stato"] == "provvisoria":
                L.append(f"* 13-notte (tre linee: costi della prova, +1 e +2 punti base per lato): **in attesa** della prima decisione del "
                         f"{INIZIO_13.date()}; segnale provvisorio alla chiusura del {i['d'].date()} su {i['n']} titoli: {pp} (solo informazione, non scritto).")
            else:
                L.append(f"* 13-notte (tre linee: costi della prova, +1 e +2 punti base per lato): {i['d'].date()}, {i['n']} titoli: {pp}; entrata "
                         "all'asta di chiusura, uscita all'asta d'apertura del giorno di borsa dopo.")
    n88, n96 = LINEE_88[0], LINEE_96[0]
    a0 = len(L)
    if n88 in info:
        i = info[n88]
        if i["stato"] == "dati":
            L.append(f"* {n88}: **dati non arrivati** in questo giro ({i['errore'][:110]}); nessuna riga, si riprova al giro dopo.")
        else:
            u = i["ultimo"]
            aperta = [f for f in i["finestre"] if f[0] <= u < f[1]]
            dopo = [f for f in i["finestre"] if f[0] > u]
            t = f"nell'IEF dalla chiusura del {aperta[0][0].date()}, uscita alla chiusura del {aperta[0][1].date()}" if aperta else "fuori (contanti)"
            if dopo:
                t += f"; prossima finestra: entrata alla chiusura del {dopo[0][0].date()}, uscita alla chiusura del {dopo[0][1].date()}"
            pre = f"**in attesa** della decisione del {DECISIONE_88_96.date()}; " if i["stato"] == "provvisoria" else ""
            att = f"; righe ferme al {i['fine'].date()} in attesa del tasso DTB3" if i["stato"] == "ok" and i["fine"] < u else ""
            L.append(f"* {n88}: {pre}{u.date()}: {t}{att}{' (solo informazione, non scritto)' if pre else ''}.")
    if n96 in info:
        i = info[n96]
        if i["stato"] == "dati":
            L.append(f"* {n96}: **dati non arrivati** in questo giro ({i['errore'][:110]}); nessuna riga, si riprova al giro dopo.")
        else:
            vol, so = i["vs"]
            sg = f"volatilita' a 21 giorni {vol * 100:.2f}% al giorno, soglia {so * 100:.2f}% (stati T0-1, T0: {i['s'][0]}, {i['s'][1]})"
            if i["stato"] == "provvisoria":
                L.append(f"* {n96}: **in attesa** della decisione del {DECISIONE_88_96.date()}; segnale provvisorio alla chiusura del {i['d'].date()}: {sg}: "
                         f"{'SPY' if i['w'] > 0 else 'contanti'} (solo informazione, non scritto).")
            else:
                att = f"; righe ferme al {i['fine'].date()} in attesa del tasso DTB3" if i["fine"] < i["ultimo"] else ""
                ora = f"; SPY dall'apertura dopo il {i['ultimo'].date()}: {i['w']:.0%}"
                L.append(f"* {n96}: decisione del {i['d'].date()}: {sg}{ora}; prossima decisione l'ultimo giorno di borsa del mese, ordine all'apertura dopo{att}.")
    n116 = LINEE_116[0]
    if n116 in ferme:
        ferma(n116)
    elif n116 in info:
        i = info[n116]
        if i["stato"] == "dati":
            L.append(f"* {n116}: **dati non arrivati** in questo giro ({i['errore'][:110]}); nessuna riga, si riprova al giro dopo.")
        else:
            pr = i["prossimi"]
            dopo = "; ".join(f"{d.date()}: SPY {x['quota']:.0%} (DIX del {x['fonte'].date()})" if x["pronta"] else
                             f"{d.date()}: la decide il DIX del {x['fonte'].date()} (esce verso le 17:59 di New York)" for d, x in pr.iterrows())
            if i["stato"] == "ok":
                o = i["oggi"]
                t = (f"{i['fine'].date()}: quota SPY {o['quota']:.0%} dall'apertura (DIX del {o['fonte'].date()}: {_luci_116(i['segnali'], o['fonte'])}); "
                     f"prossime quote, ordine all'apertura: {dopo}")
            elif i["ultimo"] < INIZIO_116:
                x = pr.iloc[0]
                luci = f": {_luci_116(i['segnali'], x['fonte'])}" if x["pronta"] else ""
                t = (f"**in attesa della prima chiusura** (partenza lunedi' {INIZIO_116.date()}, valore 100; nessuna riga prima); quota del primo giorno "
                     f"dal DIX del {x['fonte'].date()}{luci}; quote, ordine all'apertura: {dopo}")
            else:
                t = f"**in attesa**, nessuna riga ancora; quote, ordine all'apertura: {dopo}"
            if i.get("attesa"):
                t += f"; righe ferme in attesa: {i['attesa']}"
            L.append(f"* {n116}: {t}; ultimo DIX nel file: {i['dix'].date()}.")
    L[a0:] = ["* " + " ".join(x[2:] for x in L[a0:])] if len(L) > a0 else []     # 88, 96 e 116 su una riga (lo stato resta entro 30 righe)
    i = info.get(LINEE_153[0], {})
    if i.get("stato") == "ok" and i["finestra"]:
        a, b = i["finestra"]
        L.append(f"* {LINEE_153[0]}: SPY sempre al 100%; IEF al 95% a debito dalla chiusura del {a.date()} alla chiusura del {b.date()} (interessi 6,75%/360 dal regolamento).")
    elif i.get("stato") == "attesa":
        L.append(f"* {LINEE_153[0]}: **in attesa** della chiusura del {INIZIO_153.date()} (partenza, valore 100).")
    testo = "\n".join(L) + "\n"                        # nessun taglio: fino al 22/12/2026 oltre le 30 righe si perdevano in silenzio le ultime decisioni
    f.write_text(testo, encoding="utf-8")
    return testo


# ------------------------------------------------------------------ principale
def aggiorna(dati: dict | None = None, cartella: Path = QUI, adesso: datetime | None = None) -> dict:
    adesso = adesso or datetime.now(NY)
    tolte = ordine.FERMATE if cartella == QUI else set()  # nel paper vero le linee tolte dal proprietario non si calcolano piu' (i test sulle regole usano altre cartelle)
    m = prepara(dati if dati is not None else scarica_tutto(tolte), adesso)
    non_arrivate = {n: e for n, e in linee_ferme(m).items() if n not in tolte}     # le linee con una fonte non arrivata: nessuna riga in questo giro
    ferme = {**non_arrivate, **{n: "tolta dal proprietario" for n in tolte}}
    righe, info = righe_nuove(m, ferme)
    info = {**_provvisorie(m, ferme), **info}             # prima del 15/12: solo quote provvisorie, per lo stato (nessun rendimento)
    r35, i35 = righe_35(m, ferme)
    r2050, i2050 = righe_20_50(m, ferme)
    r56, i56 = righe_56(m, leggi(cartella / NOME_CSV), ferme)
    r13, i13 = righe_13(m, ferme)
    r8896, i8896 = righe_88_96(m, ferme)
    r116, i116 = righe_116(m, ferme)
    r153, i153 = righe_153(m, ferme)
    righe, info = righe + r35 + r2050 + r56 + r13 + r8896 + r116 + r153, {**info, **i35, **i2050, **i56, **i13, **i8896, **i116, **i153}
    righe = [r for r in righe if r["linea"] not in ferme]   # una linea ferma non scrive mai, nemmeno per sbaglio di un gruppo
    info = {n: i for n, i in info.items() if n not in tolte}
    n, avvisi = scrivi_nuove(cartella / NOME_CSV, righe)
    righe_file = leggi(cartella / NOME_CSV)
    controlla_righe(righe_file)
    stato = scrivi_stato(cartella / NOME_STATO, righe_file, info, m, adesso, n, avvisi, non_arrivate, tolte)
    return {"nuove": n, "avvisi": avvisi, "stato": stato, "info": info, "righe_file": righe_file, "ferme": non_arrivate}


def _provvisorie(m: dict, ferme: dict | None = None) -> dict:
    """Quote che si prenderebbero se si decidesse ora (ultima chiusura prima del 15/12/2026): solo segnali, nessun rendimento. Solo per i
    gruppi (60, 61) con i loro dati e senza ancora la chiusura del 15/12."""
    ferme, info = ferme or {}, {}
    s60, s61, fondi = m.get("SPY_60"), m.get("SPY_61"), m.get("fondi")
    if s60 is not None and len(s60) and s60.index[-1] < DECISIONE_INIZIALE and not any(n in ferme for n in V60):
        d = s60.index[-1]
        for n, v in V60.items():
            sig = P60.sigma(s60["AdjClose"].pct_change(), P60.VARIANTI[v])
            p = P60.VARIANTI[v]
            info[n] = {"q": {d: float(np.clip(p["target"] / sig.iloc[-1], P60.MINIMO, p["tetto"]))}, "sig": sig, "ultimo": d}
    if (s61 is not None and fondi is not None and len(s61) and s61.index[-1] < DECISIONE_INIZIALE
            and not any(n in ferme for n in V61)):
        d = s61.index[-1]
        for n, v in V61.items():
            adj = pd.DataFrame({c: fondi[c]["AdjClose"] for c in P61.CLASSI})
            b = P61.bersagli(adj, P61.VARIANTI[v], pd.DatetimeIndex([d]))
            info[n] = {"bers": b, "od": P61.ordini(b), "ultimo": d}
    return info


if __name__ == "__main__":
    out = aggiorna()
    print(out["stato"][:2500])
    if out["avvisi"]:
        print("avvisi:", len(out["avvisi"]))
    try:                                                  # la notte fra azioni con il modello (prova 176): file suoi, un errore qui non tocca le altre linee
        from stock.paper import notte_t5
        notte_t5.main()
    except Exception as e:                                # noqa: BLE001
        print("notte con il modello NON aggiornata:", type(e).__name__, str(e)[:300])
    try:                                                  # il conto insieme (prova 224): in un processo suo, perché cambia la data di fine e le cartelle delle prove
        if "224-insieme" in ordine.MAI_PARTITE:
            print("conto insieme: spento dal proprietario prima di partire (MAI_PARTITE in stock/paper/ordine.py)")
        else:
            r = subprocess.run([sys.executable, "-m", "stock.paper.insieme"], cwd=QUI.parents[1], capture_output=True, text=True, timeout=600)
            print(r.stdout[-1500:] if r.returncode == 0 else "conto insieme NON aggiornato: " + (r.stderr.strip().splitlines() or ["?"])[-1][:300])
    except Exception as e:                                # noqa: BLE001
        print("conto insieme NON aggiornato:", type(e).__name__, str(e)[:300])
    try:                                                  # la sentinella delle offerte con la precedenza sotto 100 azioni (prova 210): se non risponde il paper va avanti
        from stock.paper import offerte
        offerte.main()
    except Exception as e:                                # noqa: BLE001
        print("offerte: non lette in questo giro:", type(e).__name__)
    sys.exit(0)

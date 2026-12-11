"""Il banco di prova: un programma solo per provare in serie le idee della coda, con le regole comuni di `BANCO.md` (scritte e committate
prima di qualsiasi calcolo) e la scheda di ogni idea (`banco/SCHEDA_Ixxx.md`, committata prima del suo calcolo).

    python -m stock.prove.banco --idea I136              # chiavi di Alpaca e DTB3 di FRED: gira su GitHub (azioni-ricerca, prova=banco-I136)
    python -m stock.prove.banco --idea FINTA_A --finta   # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

**I segnali.** Ogni idea è una funzione registrata con il suo codice: `registra("I136", forma, funzione, parametri della scheda)` mette in
`SEGNALI["I136"]` una `Idea(forma, funzione, parametri, carica)`. Le forme di `BANCO.md`:

* **A** (un segnale per titolo, comprati e venduti): `funzione(vista, giorno, titoli, parametri) -> {titolo: valore}`; i titoli sono i
  membri dell'S&P 500 del giorno; parametri: `verso` (+1: il segnale migliore è il più alto; −1: il più basso), `passo` («mese», o
  «settimana» o «giorno» se la scheda lo dice), `scelta` («20%», o «gruppi» se la scheda dà i due gruppi: +1, −1 o 0 per titolo).
* **B** (lo SPY dentro o fuori): `funzione(vista, giorno, parametri) -> True / False / None` (None: senza il segnale, fuori); `passo`
  («giorno», o «mese» o «settimana»). **I due allargamenti di `BANCO.md`** (7 dicembre 2026, per le schede del lotto 4): `fondo` (un
  fondo diverso dallo SPY, per esempio IWM, SVXY, SHY); `quota` «variabile» (la funzione dà la quota del conto nel fondo, da 0 a 0,98, o
  `Quota(quota, soglia)` con la soglia di ribilanciamento di quel giorno; `soglia` dei parametri, se no); il passo «notte» (comprato
  all'asta di chiusura del giorno e venduto all'asta di apertura del giorno di borsa dopo, `simula_notte`), con facoltativi `costi` (lo
  scarto e lo slittamento di un ordine d'asta, se la scheda li fissa: **da leggere accanto**, l'esito si decide con i costi di due ordini
  a mercato del banco, `BANCO.md`, precisazione dell'8 dicembre 2026) e `prezzi` (il nome dei dati in più con l'apertura e la chiusura
  ufficiali, se la scheda non vuole le barre di Alpaca).
* **C** (un evento seguito per N giorni, coperto con lo SPY): `funzione(vista, parametri) -> [Evento(simbolo, pubblicato)]`, con
  `pubblicato` la data e l'ora (di New York, o con il fuso) in cui l'evento è pubblico; parametri: `verso`, `giorni` (N), `universo`
  («sp500», o None se la scheda dice altro). Una scheda che decide il verso o N evento per evento (la I121: il verso dal punteggio; la
  I80: N è il mese) li scrive nell'evento (`Evento(simbolo, pubblicato, verso, giorni)`); senza, valgono quelli dei parametri. **Il suo
  allargamento di `BANCO.md`** (8 dicembre 2026, per la I149): `ordini` «asta di chiusura» (`ASTA`), l'ingresso e l'uscita all'asta di
  chiusura (pubblico prima delle 15:50 di un giorno di borsa: l'asta di quel giorno), con le barre «all'asta» della prova 73 (`all_asta`).
* **D** (rotazione fra fondi): `funzione(vista, giorno, fondi, parametri) -> {fondo: valore}`; parametri: `fondi`, `k`, `verso`. **I due
  allargamenti di `BANCO.md`** (8 dicembre 2026, per la I126 e la I97): `k` «variabile» (la funzione dà l'elenco dei fondi da tenere, da
  uno a tutti, a pesi uguali; niente `verso`); `coppia` (comprato, venduto): la coppia fissa di fondi della prova 63, il 50% del conto per
  parte riportato a metà all'asta di chiusura dell'ultimo giorno di borsa di ogni mese, senza segnale (la funzione registrata, per esempio
  `nessun_segnale`, non si chiama; niente `fondi`, `k` né `verso`).
* **E** (coppie, come C con l'altra azione al posto dello SPY): `funzione(vista, parametri) -> [Coppia(comprata, venduta, apertura,
  chiusura)]`, con `apertura` e `chiusura` i giorni di borsa delle chiusure in cui la scheda decide (chiusura None: aperta fino alla
  fine); parametri: `quota` (la taglia per lato, 0,02), `massimo` (le coppie aperte insieme, 40).

Per C ed E `simboli` (facoltativo) dà i simboli fuori dall'S&P 500 di cui servono i prezzi (per esempio le altre classi di azioni).
Parametri facoltativi per tutte: `famiglia` e `scheda` (si scrivono nei risultati). `carica(finta=..., simboli=...)`, facoltativa,
restituisce i dati in più della scheda (SEC, FRED, CBOE, ...; il DTB3: `tassi_dei_buoni(finta)[0]`) come serie o tabelle con **la data
(o l'ora) in cui sono pubblici nell'indice**: tutto quello che viene dal 1° gennaio 2025 si toglie appena letto. **La `vista` mostra solo quello che si sa alla chiusura
del giorno** (`Vista`): le chiusure rettificate e le barre fino a quel giorno compreso, i dati in più fino alle 16 di New York di quel
giorno (per le forme C ed E, tutto fino al 31 dicembre 2024: l'evento porta la sua ora, la coppia i suoi giorni); `vista.membri()` dà
l'S&P 500 del giorno (o di un giorno prima), `vista.al(giorno)` la vista di un giorno prima (le forme C ed E decidono ogni evento con i
dati del suo giorno). Il segnale non legge altre fonti.

Il resto è quello della prova 70 (`p070.py`) e delle sorelle: il simulatore, i costi con il prestito, le tre varianti di costo, i titoli
che spariscono chiusi dopo 5 giorni senza barra, la chiusura del 31 dicembre 2024, i contanti al tasso, l'esame da sola e quello della
miscela oltre i contanti (`p070.esami`), le letture accanto. Risultati in `banco/Ixxx_risultati.md`, serie in `serie/BANCO_Ixxx.csv` e
`serie/BANCO_Ixxx_miscela.csv` (entrano nel conto dell'asticella come quelle delle altre prove). Nel repository mai un prezzo. Nel
conto: 2 prove per idea (da sola e nella miscela). In questo file nessun segnale vero: solo i due finti per i test (`FINTA_A`, `FINTA_B`).
"""
from __future__ import annotations

import argparse
import bisect
import math
import re
import sys
import zlib
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from types import MappingProxyType
from typing import Any, NamedTuple
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy import stats

from stock.dati import alpaca, controlli
from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p028 import ritorno
from stock.prove.p030 import membri_al
from stock.prove.p031 import LEVA_PER_IL_CAMBIO, LIQUIDA_DOPO, PRESTITO
from stock.prove.p031 import strategia as strategia_lunga_corta
from stock.prove.p032 import t_di
from stock.prove.p035 import sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p055 import arrotondamento
from stock.prove.p056 import media_t
from stock.prove.p058 import con_i_contanti, prezzi_rettificati
from stock.prove.p059 import esame_da_sola, esame_miscela, esito
from stock.prove.p060 import tabella
from stock.prove.p070 import (
    TRIMESTRI_DAL,
    chiudi_alla_fine,
    con_la_fine,
    contro_lo_spy,
    esami,
    esito_frazioni,
    lati_storti,
    media,
    mesi_dello_spy,
    righe_frazioni,
    scelta,
    senza_il_periodo_chiuso,
    spy_vero,
    strategia_frazionaria,
)
from stock.prove.p073 import nei_giorni
from stock.prove.riesame_contanti import con_la_cassa, oltre_i_contanti
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import RisultatoConto, simula_conto, verso_pesi

FINO = date(2024, 12, 31)                # l'ultimo giorno che si usa: dal 1° gennaio 2025 è il periodo chiuso
CHIUSO_DAL = date(2025, 1, 1)
CALENDARIO_DAL = date(2015, 11, 2)       # i giorni di borsa dal novembre 2015, come le barre di Alpaca (`p027.DAL`): la storia dei segnali
DECISIONI_DAL = date(2016, 1, 1)         # la prima decisione è il primo giorno della decisione del 2016
NY = ZoneInfo("America/New_York")
APERTURA, CHIUSURA = time(9, 30), time(16, 0)
SPY = "SPY"
QUOTA_INVESTITA = 0.98                   # B e D: il 98% del conto (`verso_pesi`); A: 49% per lato, come la prova 70
QUOTA_EVENTO, MASSIMO_EVENTI = 0.02, 40  # C: il 2% del conto per evento, al massimo 40 eventi aperti insieme
MINIMO_A, MASSIMO_A = 100, 50           # A: con meno di 100 titoli con il segnale il periodo in contanti; al massimo 50 per lato
SCELTE_A = ("20%", "gruppi")             # A: il 20% di un ordinamento (BANCO.md), o i due gruppi dati dalla scheda (come la I128)
from stock.simulatore.conto_crypto import RITARDI_SETTIMANE, T_FUORI  # noqa: E402  (lo Sharpe corretto come le crypto: decide)
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
ESITO_SCARTI_FONDI = QUI.parent / "dati" / "ESITO_CONTROLLI.md"  # SPY e QQQ (precisazione dell'8 dicembre 2026, BANCO.md)
CARTELLA = QUI / "banco"                 # schede e risultati
PREFISSO = "BANCO_"                      # le serie: serie/BANCO_Ixxx.csv e serie/BANCO_Ixxx_miscela.csv
CODICE_VERO = re.compile(r"I\d{1,4}")
FORME = {"A": "un segnale per titolo, comprati e venduti", "B": "lo SPY dentro o fuori", "C": "un evento seguito per N giorni, coperto "
         "con lo SPY", "D": "rotazione fra fondi", "E": "coppie: comprata un'azione e venduta l'altra della coppia"}
FORMA_B_CON_IL_FONDO = "un fondo dentro o fuori"      # la forma B con un fondo diverso dallo SPY (BANCO.md, allargamenti del 7 dicembre)
PASSI = ("mese", "settimana", "giorno")
NOTTE = "notte"                          # B: comprato all'asta di chiusura, venduto all'asta di apertura del giorno di borsa dopo
PASSI_AMMESSI = {"A": PASSI, "B": (*PASSI, NOTTE), "C": ("giorno",), "D": ("mese",), "E": ("giorno",)}
VARIABILE = "variabile"                  # B: la quota del conto nel fondo la dà il segnale (entro il 98%); D: k, i fondi dal segnale
COSTI_D_ASTA = ("mezzo_scarto", "slittamento")   # B con il passo «notte»: quello che la scheda può fissare per un ordine d'asta
ASTA = "asta di chiusura"                # C: l'ingresso e l'uscita all'asta di chiusura (BANCO.md, allargamento dell'8 dicembre 2026)
ULTIMA_ORA_ASTA = time(15, 50)           # C all'asta: l'ultimo momento per un ordine all'asta di chiusura della NYSE
# Il limite delle mezze sedute (BANCO.md, 8 dicembre 2026): quando la borsa chiude alle 13 gli ordini all'asta vanno dati entro le 12:50.
# Le 15:50 qui sopra non ne tengono conto (il calendario del banco ha solo i giorni): un'idea della forma C all'asta con eventi pubblicati
# durante la seduta prende prima le ore di chiusura dal calendario di Alpaca. Le 12:50 servono solo a contare i casi nella fascia (I149).
ULTIMA_ORA_ASTA_MEZZA_SEDUTA = time(12, 50)
QUOTA_COPPIA = 0.5                       # D, la coppia fissa: il 50% del conto per parte (come la prova 63)
CONTATORI_COPPIA = ("riporti a metà", "senza la chiusura del giorno")
PREDEFINITI = {"A": {"passo": "mese", "scelta": "20%"}, "B": {"passo": "giorno"},
               "C": {"passo": "giorno", "universo": "sp500", "simboli": ()}, "D": {"passo": "mese"}, "E": {"passo": "giorno", "quota": QUOTA_EVENTO, "massimo": MASSIMO_EVENTI, "simboli": ()}}
VARIANTI = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
FUORI_A = ("senza prezzi", "senza la chiusura della decisione", "senza il segnale")
FUORI_C = ("dopo il 2024 (periodo chiuso)", "lo SPY stesso", "fuori dall'S&P 500", "senza prezzi", "decisione prima del 2016",
           "ingresso dopo il 2024")
FUORI_E = ("dopo il 2024 (periodo chiuso)", "la stessa azione", "senza prezzi", "apertura fuori dal calendario", "decisione prima del 2016",
           "ingresso dopo il 2024", "chiusura non dopo l'apertura")
CONTATORI_C = ("titolo già aperto", "oltre il massimo", "senza la chiusura prima dell'ingresso", "zero azioni", "ingressi non partiti",
               "titoli spariti prima dell'uscita", "coperture non partite o sparite")
# La forma B «dentro o fuori»: la frase sul segnale e sul None, e il resto per la forma B com'è (lo SPY al 98%); con gli allargamenti il
# testo si adatta (`testo_dentro_o_fuori`, revisione separata dei lotti 3-5, 8 dicembre 2026).
SEGNALE_B = ("* **Dentro o fuori** (forma B): il segnale si legge a ogni giorno della decisione; None (o un valore non numerico) vuol dire "
             "senza il segnale, e si sta fuori.")
TESTO_B = (SEGNALE_B + " Acceso e senza lo SPY: comprate le azioni intere del 98% del valore del conto alla chiusura della decisione "
           "(`verso_pesi`); acceso e già dentro: niente (le azioni si tengono e il peso si muove con il prezzo, senza ribilanciare); spento: "
           "venduto tutto. Ordini solo ai cambi, all'apertura del giorno di borsa dopo. Il 2% e i giorni fuori rendono il tasso dei buoni. Da "
           "leggere: lo SPY oltre i contanti nei giorni dentro e fuori (dentro: più di metà del conto nello SPY alla chiusura prima).")
# Il testo comune dell'esecuzione; con gli allargamenti che non eseguono all'apertura (la forma C all'asta, la coppia fissa, il passo
# «notte») il rimando al loro allargamento (`testo_esecuzione`, revisione del banco dell'8 dicembre 2026).
TESTO_ESECUZIONE = (
    "* **L'esecuzione**: il simulatore delle prove 31-73 (`simula_conto`): la decisione alla chiusura del giorno della decisione, gli "
    "ordini a mercato all'apertura del giorno di borsa dopo, azioni intere, prima le vendite poi gli acquisti; il limite di un conto con "
    "margine, 2 volte il valore (un ordine oltre si rifiuta e si conta); un ordine per un titolo senza la barra del giorno non si esegue e "
    "si conta (un'uscita si riprova alla prima barra); **i titoli che spariscono** (5 giorni di borsa di fila senza barra) si chiudono "
    "all'ultima chiusura, senza costi, e si contano (`liquida_dopo` 5, come la prova 70).")
RIMANDI_ESECUZIONE = {
    "asta": (" **Per questa idea** (forma C all'asta di chiusura) gli ordini non vanno all'apertura: l'ordine deciso alla chiusura del "
             "giorno di borsa prima si esegue all'asta di chiusura del giorno dopo, con le barre «all'asta» (l'apertura uguale alla "
             "chiusura); il resto di questo punto vale, e il dettaglio è nell'allargamento «L'asta di chiusura» qui sotto."),
    "coppia": (" **Per questa idea** (la coppia fissa di fondi) solo l'ingresso va all'apertura (del primo giorno di borsa del 2016); i "
               "riporti a metà vanno all'asta di chiusura, con le barre «all'asta» (l'apertura uguale alla chiusura); il resto di questo "
               "punto vale, e il dettaglio è nell'allargamento «La coppia fissa di fondi» qui sotto."),
    "notte": (" **Per questa idea** (il passo «notte») il simulatore non è `simula_conto`: gli acquisti all'asta di chiusura e le vendite "
              "all'asta di apertura del giorno di borsa dopo con `simula_notte`; vale l'allargamento «Il passo notte» qui sotto, non "
              "questo punto."),
}
# I testi della forma C e della forma D che i loro allargamenti (8 dicembre 2026) cambiano: le forme senza allargamenti li tengono uguali.
TESTO_C_INGRESSO = ("* **Il giorno dell'ingresso** (forma C): con la data e l'ora di New York della pubblicazione (o con il fuso), lo "
                    "stesso giorno se è un giorno di borsa e l'ora è prima delle 9:30, altrimenti il primo giorno di borsa dopo la data; "
                    "**con la sola data (senza l'ora) come se fosse pubblico dopo la chiusura** (il giorno di borsa dopo: la lettura più "
                    "prudente). Gli ordini si calcolano con la chiusura del giorno di borsa prima dell'ingresso e il valore del conto di "
                    "allora (noti prima dell'apertura): è la decisione del simulatore alla chiusura prima. **L'uscita** all'apertura del "
                    "giorno di borsa N giorni dopo l'ingresso (il giorno di borsa numero N dopo); se cade dopo il 31 dicembre 2024 vale "
                    "la chiusura di quel giorno. Le decisioni (la chiusura prima dell'ingresso) dal 2016.")
TESTO_C_DA_SOLI = ("* **Il titolo e lo SPY da soli** (forma C, da leggere): per ogni evento entrato, dall'apertura dell'ingresso "
                   "all'apertura dell'uscita (alla chiusura del 31 dicembre per gli eventi ancora aperti), con le aperture e le chiusure "
                   "rettificate (`p058.prezzi_rettificati`), prima dei costi: il lato del titolo (con il verso), il lato dello SPY (con "
                   "il verso opposto) e la somma.")
TESTO_D = ("* **La rotazione** (forma D): ogni mese, alla chiusura dell'ultimo giorno di borsa, i k fondi con il segnale migliore (verso "
           "+1: il più alto), a pari valore in ordine alfabetico, a pesi uguali per il 98% del conto (`verso_pesi`, azioni intere; si "
           "cambia solo dove cambia il numero di azioni). **L'ordine** all'apertura del giorno di borsa dopo (`BANCO.md` non lo dice per "
           "la forma D: come la forma A). **Se un fondo dell'elenco non ha il segnale o la chiusura del giorno**, quel mese si sta in "
           "contanti e si conta (la lettura prudente di «comincia quando la storia basta»). Da leggere: il guadagno del mese dopo dei "
           "fondi scelti meno quello di tutti i fondi dell'elenco a pesi uguali, prima dei costi.")
AMBIGUITA: list[tuple[str, str]] = [   # (le forme a cui vale, il testo): nei risultati di un'idea vanno quelle della sua forma
    ("ABCDE", "* **I giorni**: i giorni di borsa del calendario di Alpaca dal 2 novembre 2015 al 31 dicembre 2024, chiesti solo fino a lì "
     "(i giorni prima del 2016 servono solo alla storia dei segnali). **I giorni della decisione** sono, dal 1° gennaio 2016: per il passo "
     "«mese» l'ultimo giorno di borsa di ogni mese (fino a novembre 2024: la decisione di fine dicembre si eseguirebbe nel 2025); per il "
     "passo «settimana» l'ultimo giorno di borsa di ogni settimana (il venerdì, o il giorno prima se il venerdì la borsa è chiusa: la "
     "lettura che non salta settimane); per il passo «giorno» ogni giorno di borsa fino al 30 dicembre 2024. **La serie dell'esame comincia** "
     "il giorno della prima esecuzione, come le prove 13 e 70 (correzione della revisione del 7 dicembre 2026, prima di qualsiasi calcolo): i "
     "mesi prima che la storia basti, o prima del primo segnale, stanno in contanti e non entrano nell'esame, nei trimestri, "
     "nell'asticella né nella miscela."),
    ("ABCDE", "* **Il periodo chiuso**: barre, chiusure rettificate, giorni, composizione dell'indice, SPY, DTB3 e dati in più della scheda "
     "con la data dal 1° gennaio 2025 in poi si tolgono appena letti, e un controllo ferma il programma se ne resta uno (le righe tolte si "
     "contano sotto). Le barre e le chiusure di un giorno che il calendario non ha si tolgono e si contano (come la prova 73)."),
    ("ABCDE", "* **Niente sguardo nel futuro**: il segnale riceve una vista (`Vista`) con le chiusure rettificate (dividendi, frazionamenti e "
     "scissioni, `p003.prepara_titolo`) e le barre fino al giorno della decisione compreso, e i dati in più della scheda con la data fino a "
     "quel giorno o con l'ora fino alle 16 di New York di quel giorno (senza fuso: ora di New York). I dati in più devono avere nell'indice "
     "la data in cui sono pubblici (lo dice la scheda); quelli senza una data nell'indice non si tagliano e la scheda ne risponde."),
    ("ACDE", "* **I titoli** sono quelli con il simbolo di allora (i prezzi di Alpaca con `asof`, come le prove 31 e 70). **L'S&P 500 del "
     "giorno** è la composizione dell'ultimo fine mese del file `dati/P028_membri.csv.gz` (fja05680/sp500 con i cambi di simbolo) uguale o "
     "prima del giorno (`p030.membri_al`)."),
    ("ABCDE", "* **I costi** sono quelli della prova 70 (`p011.costi_per`) per ogni titolo e fondo, **anche per lo SPY**: per i simboli con lo "
     "scarto misurato metà della mediana più 0,5 punti base di slittamento: i titoli da `dati/ESITO_CONTROLLI_UNIVERSO.md`, lo SPY e il "
     "QQQ da `dati/ESITO_CONTROLLI.md` (0,37 e 0,56 punti base di mediana: precisazione dell'8 dicembre 2026, prima i due fondi pagavano la "
     "lettura più cara; dallo stesso file anche BRK.B, misurato: precisazione del 10 dicembre); per gli altri, anche i fondi senza misura, 5 punti base più "
     "2; Interactive Brokers «fisso»; il prestito dei venduti allo scoperto 0,5% l'anno, ogni notte (diviso 252), sul valore venduto alla "
     "chiusura, anche per lo SPY venduto; i costi doppi raddoppiano tutto (`Costi.raddoppiati`: il prestito all'1%); senza costi, niente."),
    ("ABCDE", TESTO_ESECUZIONE),
    ("ABCDE", "* **La chiusura del 31 dicembre 2024**: le posizioni ancora aperte alla chiusura dell'ultimo giorno si chiudono a quella "
     "chiusura pagando i costi d'uscita di un ordine a mercato (metà scarto e slittamento sul valore, più la commissione; doppi con i costi "
     "doppi, niente senza costi), tolti dal valore del conto di quella sera, cioè dall'ultimo rendimento (`p070.chiudi_alla_fine`)."),
    ("ABCDE", "* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-73): ogni giorno in più la parte del conto in contanti alla "
     "chiusura prima (dal simulatore, compresi i soldi delle vendite allo scoperto) per il DTB3 del giorno prima /360 per i giorni di "
     "calendario. Senza FRED il programma si ferma. Il DTB3 della prova si legge solo fino al 31 dicembre 2024; **l'asticella** passa "
     "oltre i contanti tutte le serie del conto con il DTB3 intero, come le prove 59-73 (alcune serie salvate hanno i giorni del periodo "
     "chiuso: risultati già visti, non prezzi)."),
    ("ABCDE", "* **L'esame** è quello della prova 70 (`p070.esami`, le funzioni delle prove 59 e 60): ogni Sharpe, il t, l'asticella e i "
     "trimestri sui rendimenti meno i contanti dello stesso giorno; le correlazioni sui rendimenti. **Tenere lo SPY** è lo SPY rettificato "
     "di Alpaca sugli stessi giorni, con le barre dal 2025 tolte prima della rettifica (`p070.spy_vero`). **La miscela** è 3/4 la miscela "
     "della prova 25 e 1/4 l'idea con i costi, ogni giorno, sui giorni in comune. Le serie salvate (`BANCO_Ixxx`, `BANCO_Ixxx_miscela`) "
     "sono i rendimenti con i costi e con i contanti al tasso, come le prove prima: nel conto 2 prove. I trimestri sono quelli delle "
     "finestre di `METODO.md` che cominciano dal primo giorno della serie in poi; la soglia dello Sharpe corretto 0,80, con i gruppi che "
     "perdono di sicuro fuori dalla varianza (accanto il valore con tutti i gruppi)."),
    ("ABCDE", "* **La condizione (2) dall'11 dicembre 2026** (decisione del proprietario, `METODO.md` sezione 1: l'asticella non cambia, "
     "ogni idea si giudica solo sui suoi dati): la probabilità che lo Sharpe dell'idea sia davvero più alto di quello dello SPY sugli "
     "stessi giorni, almeno 0,80 (Φ(z) di Jobson e Korkie con Memmel, `confronti.differenza_sharpe`, oltre i contanti); un'idea che la "
     "passa insieme alle altre condizioni va poi ai suoi dati chiusi (dal 2 gennaio 2025 al 30 settembre 2026). Accanto, da leggere, "
     "**lo Sharpe corretto contato come le crypto** (decideva dall'8 all'11 dicembre 2026) e quello di prima: gli stessi gruppi dell'esame (le serie del conto "
     "oltre i contanti, correlazione 0,5); fuori dalla varianza i gruppi con il t dello Sharpe (Sharpe al giorno della serie media del "
     "gruppo × √giorni) sotto −3 **e sopra +3**, che restano nel numero dei gruppi (nelle azioni non c'è un elenco di serie bocciate dal "
     "revisore da togliere, come la 157 delle crypto); la probabilità sui **giorni efficaci** (i giorni × la varianza semplice / la "
     "varianza di lungo periodo di Newey e West, pesi di Bartlett, della serie dell'idea oltre i contanti) e il **t robusto** (Sharpe al "
     "giorno × √giorni efficaci). **Decide la probabilità con 20 giorni di borsa di ritardo** (le 4 settimane delle crypto) contro la "
     "soglia 0,80; accanto, da leggere, quella con i ritardi della regola delle azioni (4·(n/100)^(2/9), come `confronti.alfa_beta`) e il "
     "t robusto con il t da 3 delle crypto (nelle azioni non è una condizione)."),
    ("A", "* **Il segnale e la scelta** (forma A): la funzione riceve i membri del giorno; contano solo i valori finiti dei membri con i "
     "prezzi e con la chiusura del giorno della decisione (gli altri si contano per motivo). Per parte n = i titoli con il segnale diviso "
     "5, per difetto (il 20%), al massimo 50; comprati gli n con il segnale migliore (verso +1: il più alto; −1: il più basso), venduti gli "
     "n con il peggiore, a pari valore in ordine alfabetico (`p070.scelta`). Con meno di 100 titoli con il segnale, alla decisione si "
     "chiude tutto e il periodo si passa in contanti. Una scheda che dà i due gruppi dello studio invece di un ordinamento (`scelta` "
     "«gruppi», come scrive la sua scheda): comprati i titoli con il valore dal verso della scheda, venduti quelli con il valore opposto, "
     "0 in nessun gruppo; al massimo 50 per lato in ordine alfabetico; un lato vuoto, in contanti; la soglia dei 100 sui titoli con un "
     "valore."),
    ("A", "* **Le azioni intere e le frazioni** (forma A, come la prova 70): l'esame con le azioni intere e il 98% del valore investito "
     "(`p031.strategia`: 49% per parte, come le prove sorelle); nessun ribilanciamento fra due decisioni (con il passo settimanale o "
     "giornaliero, a ogni decisione si cambia solo dove cambia il numero di azioni). Da leggere: il peso vero di ogni parte ogni periodo "
     "(`p055.arrotondamento`), con l'avviso se comprati meno venduti supera 2 punti in media o in mediana, e l'esame rifatto con le frazioni "
     "di azione e il 50% per parte (`p070.strategia_frazionaria`), che non cambia l'esito."),
    ("A", "* **I due lati da soli** (forma A, da leggere): per ogni periodo con le posizioni il guadagno medio dei comprati e quello dei "
     "venduti, a pesi uguali, da chiusura a chiusura fino al giorno della decisione dopo (`p028.ritorno`: un titolo che sparisce si ferma "
     "all'ultimo prezzo prima del buco), prima dei costi, contro lo SPY sugli stessi giorni (la differenza con il t, il beta e l'alfa della "
     "regressione sui periodi, `p070.contro_lo_spy`)."),
    ("B", TESTO_B),
    ("C", TESTO_C_INGRESSO),
    ("C", "* **Il 2% e lo SPY** (forma C): azioni del titolo = il 2% del valore del conto diviso la chiusura del titolo, per difetto; SPY = "
     "quelle azioni per la chiusura del titolo divise la chiusura dello SPY, per difetto (come la prova 58); zero azioni: l'evento si salta "
     "e si conta. Lo SPY di tutti gli eventi va in **un solo ordine al giorno** (la somma delle coperture degli eventi aperti meno lo SPY in "
     "mano, come la prova 58: un ordine per evento pagherebbe una commissione in più che nessun ordine vero chiede). Ogni copertura resta "
     "quella dell'ingresso, senza ribilanciare. Verso −1 della scheda: il titolo venduto allo scoperto e lo SPY comprato. Una scheda che "
     "decide il verso o N evento per evento li scrive nell'evento: lo SPY di eventi con versi diversi va nello stesso ordine del giorno "
     "(la somma con il segno)."),
    ("CE", "* **I prezzi** (forme C ed E): quelli dei membri dell'S&P 500 dei giorni della decisione, dello SPY e dei simboli in più della "
     "scheda (`simboli`, per esempio le altre classi di azioni); per la forma C con `universo` None anche quelli dei titoli degli eventi."),
    ("C", "* **Il massimo di 40** (forma C) si conta sugli eventi aperti dopo le uscite della stessa apertura (chi esce lascia il posto); "
     "gli eventi che entrano lo stesso giorno si prendono in ordine di pubblicazione (poi alfabetico); oltre, si saltano e si contano. Un "
     "evento su un titolo già aperto (o ancora in mano) si salta e si conta: un titolo per volta, come la prova 58. **L'S&P 500 del giorno "
     "dell'evento** è quello della data della pubblicazione (se la scheda non dice altro). Un ingresso che non parte (senza la barra, o "
     "rifiutato per il margine) o un titolo chiuso perché sparito perde la copertura alla chiusura dopo, e si conta."),
    ("C", TESTO_C_DA_SOLI),
    ("E", "* **Le coppie** (forma E, `BANCO.md` aggiunta del 7 dicembre): la funzione della scheda dà ogni coppia con l'azione comprata, "
     "quella venduta e i giorni di borsa delle chiusure in cui la scheda apre e chiude; gli ordini all'apertura del giorno di borsa dopo "
     "(una chiusura dopo l'ultimo giorno: la chiusura del 31 dicembre). L'universo e le condizioni della scheda (per esempio le due "
     "azioni nell'S&P 500, `vista.membri`) sono nella funzione. **La taglia** come la forma C: la comprata = la quota della scheda del "
     "valore del conto diviso la sua chiusura, per difetto; la venduta per lo stesso valore (quelle azioni per la chiusura della comprata "
     "divise la chiusura della venduta, per difetto); zero azioni: la coppia si salta e si conta. **Il massimo** della scheda conta le "
     "coppie (`BANCO.md`: «il numero massimo di coppie aperte»), dopo le uscite della stessa apertura, in ordine di decisione e poi "
     "alfabetico; **un'azione in una sola coppia aperta per volta** (una coppia con un'azione già in una coppia aperta, o ancora in mano, si "
     "salta e si conta, come un titolo già aperto nella forma C): con portafogli che si sovrappongono alcune aperture si saltano, e il "
     "numero si scrive. **Una gamba che non parte o che sparisce** (senza la barra, rifiutata per il margine, chiusa perché sparita): "
     "l'altra gamba si chiude all'apertura dopo la chiusura in cui si vede, e si conta. Da leggere: le due gambe da sole, come la forma C."),
    ("D", TESTO_D),
]
# Gli allargamenti della forma B (`BANCO.md`, 7 dicembre 2026, prima di qualsiasi calcolo): (quando valgono, il testo); nei risultati
# solo quelli dei parametri dell'idea («fondo»: un fondo diverso dallo SPY; «variabile»: la quota dal segnale; «notte»: il passo notte).
AMBIGUITA_B: list[tuple[str, str]] = [
    ("fondo", "* **Un fondo diverso dallo SPY** (forma B, primo allargamento di `BANCO.md`): il fondo della scheda prende il posto dello "
     "SPY nel conto (comprato e venduto con le regole della forma B, le sue barre di Alpaca con il simbolo di allora, i suoi costi con "
     "`p011.costi_per`); **l'esame resta quello di `BANCO.md`, contro lo SPY** sugli stessi giorni, con la miscela della prova 25. Senza le "
     "barre del fondo il programma si ferma. Da leggere: il fondo oltre i contanti nei giorni dentro e fuori."),
    ("variabile", "* **La quota che cambia con il segnale** (forma B, primo allargamento di `BANCO.md`): a ogni decisione il segnale dà "
     "la quota del conto voluta nel fondo (0: fuori); una quota oltre il 98% si riduce al 98% e si conta; un numero sotto zero ferma il "
     "programma; None o un valore non numerico: senza il segnale, fuori. **Gli ordini**, all'apertura del giorno di borsa dopo, portano il "
     "conto alla quota voluta (azioni intere del valore del conto alla chiusura della decisione, `verso_pesi`) solo se la quota in mano "
     "alla chiusura (azioni per la chiusura, diviso il valore del conto) differisce da quella voluta **strettamente di più** della soglia "
     "(quella che il segnale dà con `Quota`, o la `soglia` della scheda, 0 se manca), oppure se la quota voluta è zero e il fondo è in "
     "mano (si vende tutto). Il resto del conto in contanti al tasso dei buoni."),
    ("notte", "* **Il passo «notte»** (forma B, secondo allargamento di `BANCO.md`): per ogni giorno della decisione D (ogni giorno di "
     "borsa dal 2016 al 30 dicembre 2024: l'ultimo giorno del periodo non si compra) con il segnale acceso, si comprano all'**asta di "
     "chiusura di D** le azioni intere del fondo per la quota del conto (il valore del conto in quel momento, tutto in contanti, per la "
     "quota, diviso la chiusura di D, per difetto: la chiusura di D cambia solo la taglia), al prezzo della chiusura; si vendono tutte "
     "all'**asta di apertura del giorno di borsa dopo**, al prezzo dell'apertura. **I costi di due ordini a mercato** per ogni notte: a "
     "ogni ordine metà scarto e slittamento sul valore, quelli del banco (`p011.costi_per`, come la prova 73 all'asta di chiusura), più "
     "la commissione di Interactive Brokers «fisso»; doppi con i costi doppi, niente senza costi. **Decidono questi anche quando la scheda "
     "fissa i costi di un ordine d'asta** (`costi`): vince la regola comune (`BANCO.md`, precisazione dell'8 dicembre 2026, prima del "
     "calcolo); i costi d'asta della scheda si leggono accanto, con l'esame rifatto con quei costi, e se l'idea passasse solo con quelli "
     "è una domanda aperta per il revisore e per il proprietario (scritta accanto all'esito). **Il segnale** di una notte "
     "si legge con i dati pubblici alla chiusura del giorno di borsa prima di D (l'ordine d'asta parte prima della chiusura di D, che "
     "quindi non si conosce: la lettura prudente). **I dividendi**: lo stacco di un giorno va a chi ha tenuto la notte prima, accreditato "
     "all'apertura prima della vendita; un frazionamento nella notte moltiplica le azioni (la frazione in contanti). **I prezzi**: le "
     "barre di Alpaca del fondo, o l'apertura e la chiusura dei dati in più che la scheda nomina (`prezzi`), solo nei giorni del "
     "calendario (le righe fuori si contano); un giorno senza la chiusura: quella notte non si compra (si conta); senza l'apertura: la "
     "vendita alla prima apertura dopo, e intanto non si compra (si conta). **Ogni ordine d'asta si esegue**: un ordine d'asta non "
     "eseguito (come quelli visti sul demo) nella prova non c'è, un limite da scrivere accanto ai risultati. **I contanti**: il tasso dei "
     "buoni sulla parte del conto in contanti alla chiusura (dopo l'acquisto, circa il 2%); i contanti di giorno non rendono. Da leggere: "
     "la notte e il giorno del fondo prima dei costi e, se la scheda fissa i costi d'asta, lo Sharpe oltre i contanti e i due esami "
     "rifatti con quei costi."),
]
# Gli allargamenti delle forme C e D (`BANCO.md`, 8 dicembre 2026, prima del calcolo): nei risultati solo quelli dei parametri dell'idea
# (`ambiguita_di`); i testi qui sotto prendono il posto di quelli della forma che cambiano.
TESTO_C_INGRESSO_ASTA = (
    "* **Il giorno dell'ingresso** (forma C all'asta di chiusura, allargamento di `BANCO.md` dell'8 dicembre 2026): con la data e l'ora di "
    "New York della pubblicazione (o con il fuso), lo stesso giorno se è un giorno di borsa e l'ora è **prima delle 15:50** (l'ultimo "
    "momento per un ordine all'asta di chiusura della NYSE; la lettura più stretta vale anche per i titoli del Nasdaq), altrimenti il primo "
    "giorno di borsa dopo la data; **con la sola data (senza l'ora) come se fosse pubblico dopo la chiusura** (il giorno di borsa dopo, "
    "come la forma C). Si entra all'**asta di chiusura del giorno dell'ingresso**, al prezzo di chiusura. Gli ordini si calcolano con la "
    "chiusura del giorno di borsa prima dell'ingresso e il valore del conto di allora (noti prima dell'asta: nessun prezzo del giorno "
    "dell'asta entra nella taglia): è la decisione del simulatore alla chiusura prima. **L'uscita** all'asta di chiusura del giorno di "
    "borsa N giorni dopo l'ingresso (il giorno di borsa numero N dopo: con N = 1 il giorno di borsa dopo); se cade dopo il 31 dicembre 2024 "
    "vale la chiusura di quel giorno. Le decisioni (la chiusura prima dell'ingresso) dal 2016. **Il limite delle mezze sedute** (`BANCO.md`, "
    "8 dicembre 2026): le 15:50 valgono ogni giorno, anche quando la borsa chiude alle 13 e gli ordini all'asta vanno dati entro le 12:50; "
    "un evento pubblicato fra le 12:50 e le 15:50 di una mezza seduta entrerebbe a un'asta già finita. Un'idea con eventi pubblicati "
    "durante la seduta prende prima le ore di chiusura dal calendario di Alpaca; l'ingresso della I149 (pubblicata alle 00:00 del giorno "
    "di borsa prima) non ne è toccato.")
TESTO_C_ASTA = (
    "* **L'asta di chiusura** (forma C, allargamento di `BANCO.md` dell'8 dicembre 2026, `ordini` «asta di chiusura»): il simulatore delle "
    "prove 31-73 con le barre «all'asta» della prova 73 (`all_asta`: apertura, massimo e minimo uguali alla chiusura), così l'ordine a "
    "mercato deciso alla chiusura del giorno di borsa prima si esegue **al prezzo di chiusura del giorno dell'asta**, pagando a ogni ordine "
    "metà scarto e slittamento sul valore, quelli del banco (`p011.costi_per`, come la prova 73), più la commissione di Interactive Brokers "
    "«fisso»; doppi con i costi doppi, niente senza costi. **Lo SPY di tutti gli eventi in un solo ordine al giorno, alla stessa asta** (la "
    "somma con il segno delle coperture degli eventi aperti dopo le entrate e le uscite di quell'asta, meno lo SPY in mano). Il prestito dei "
    "venduti allo scoperto ogni notte sul valore alla chiusura; i dividendi a chi tiene il titolo alla chiusura prima dello stacco "
    "(incassati dal comprato, pagati dal venduto, SPY compreso). Il massimo di 40 si conta dopo le uscite della stessa asta. **Ogni ordine "
    "d'asta si esegue**: un ordine d'asta non eseguito (come quelli visti sul demo) nella prova non c'è, un limite da scrivere accanto ai "
    "risultati. Un ordine per un titolo senza la barra del giorno dell'asta non si esegue e si conta; la copertura di quell'evento si toglie "
    "all'asta dopo.")
TESTO_C_DA_SOLI_ASTA = (
    "* **Il titolo e lo SPY da soli** (forma C all'asta, da leggere): per ogni evento entrato, dalla chiusura dell'ingresso alla chiusura "
    "dell'uscita (alla chiusura del 31 dicembre per gli eventi ancora aperti), con le chiusure rettificate (`p058.prezzi_rettificati`: il "
    "dividendo dentro), prima dei costi: il lato del titolo (con il verso), il lato dello SPY (con il verso opposto) e la somma.")
TESTO_D_VARIABILE = (
    "* **La rotazione con il numero dei fondi dato dal segnale** (forma D, primo allargamento di `BANCO.md` dell'8 dicembre 2026, `k` "
    "«variabile»): ogni mese, alla chiusura dell'ultimo giorno di borsa, il segnale dà l'elenco dei fondi da tenere il mese dopo (da uno a "
    "tutti i fondi dell'elenco della scheda; un fondo scritto due volte conta una volta), a pesi uguali **sempre per il 98% del conto** "
    "(`verso_pesi`, azioni intere; si cambia solo dove cambia il numero di azioni); niente verso (sceglie il segnale). **L'ordine** "
    "all'apertura del giorno di borsa dopo, come la forma D. **Se il segnale non dà un elenco** (None, un elenco vuoto, o un valore che non "
    "è un elenco di simboli) **o un fondo dell'elenco della scheda non ha la chiusura del giorno**, quel mese si sta in contanti e si conta "
    "(i due motivi a parte); un fondo che non è nell'elenco della scheda ferma il programma (un errore del segnale). Da leggere: il guadagno "
    "del mese dopo dei fondi scelti meno quello di tutti i fondi dell'elenco a pesi uguali, prima dei costi (zero nei mesi con tutti i "
    "fondi), e quanti mesi con quanti fondi.")
TESTO_D_COPPIA = (
    "* **La coppia fissa di fondi** (forma D, secondo allargamento di `BANCO.md` dell'8 dicembre 2026, come la prova 63): nessun segnale (la "
    "funzione registrata non si chiama). **L'ingresso** all'apertura del primo giorno di borsa del 2016: alla chiusura dell'ultimo giorno di "
    "borsa del 2015 le azioni intere del 50% del valore del conto (tutto in contanti) diviso la chiusura di ciascun fondo, per difetto; il "
    "primo fondo comprato, il secondo venduto allo scoperto. **Il riporto a metà** all'asta di chiusura dell'ultimo giorno di borsa di ogni "
    "mese, da gennaio 2016 a novembre 2024: l'ordine deciso alla chiusura del giorno di borsa prima si esegue al prezzo di chiusura (le "
    "barre «all'asta» della prova 73, `all_asta`); le azioni volute sono il 50% del valore del conto alle chiusure di quel giorno (contanti "
    "più il comprato meno il venduto, a quelle chiusure) diviso la chiusura di ciascun fondo, per difetto verso lo zero, in azioni di prima "
    "di un frazionamento che stacca quel giorno (la chiusura per il rapporto del frazionamento: il simulatore riporta poi le azioni); le "
    "chiusure di quel giorno servono solo alla taglia, come il passo «notte» e la prova 73. Si scambia solo la differenza con le azioni in "
    "mano. **Senza la chiusura di uno dei due fondi** quel giorno, quel mese non si riporta (le parti restano come sono) e si conta. **A "
    "fine dicembre 2024** non si riporta: vale la chiusura di tutto del 31 dicembre con i costi d'uscita. **I costi**: a ogni ordine metà "
    "scarto e slittamento del banco (`p011.costi_per`) più la commissione; il prestito del venduto 0,5% l'anno ogni notte (diviso 252) sul "
    "valore alla chiusura; doppi con i costi doppi (il prestito all'1%), niente senza costi; i dividendi incassati dal comprato e pagati dal "
    "venduto; i contanti (compresi i soldi della vendita allo scoperto) al tasso dei buoni; il limite di un conto con margine, 2 volte il "
    "valore. **Ogni ordine d'asta si esegue** (un limite della prova). Le differenze dalla prova 63, scritte prima: i costi del banco e non "
    "1 + 2 punti base, il prestito per notte di borsa diviso 252 e non per giorno di calendario diviso 360, le azioni intere, la serie dalla "
    "prima esecuzione. Da leggere: il fondo comprato, quello venduto e la differenza, mese per mese da chiusura a chiusura (per gennaio 2016 "
    "dalla chiusura dell'ultimo giorno di borsa del 2015), con le chiusure rettificate, prima dei costi.")


# --- l'interfaccia dei segnali ---------------------------------------------------------------------------------------------------------
class Idea(NamedTuple):
    forma: str                                           # «A», «B», «C», «D» o «E»
    funzione: Callable                                   # il segnale (la firma dipende dalla forma: vedi in cima)
    parametri: Mapping[str, Any]                         # i parametri della scheda (una sola variante per idea)
    carica: Callable[..., Mapping[str, Any]] | None = None   # i dati in più della scheda: carica(finta=..., simboli=...)


class Evento(NamedTuple):
    simbolo: str
    pubblicato: date | datetime                          # quando l'evento è pubblico: data e ora di New York (o con il fuso), o la data
    verso: int | None = None                             # +1 o −1 per questo evento (la scheda lo decide evento per evento); None: il parametro
    giorni: int | None = None                            # N per questo evento (giorni di borsa); None: il parametro della scheda


class Coppia(NamedTuple):
    comprata: str
    venduta: str
    apertura: date                                       # il giorno di borsa della chiusura in cui la scheda apre (ordini all'apertura dopo)
    chiusura: date | None = None                         # il giorno di borsa della chiusura in cui la scheda chiude; None: aperta fino alla fine


class Quota(NamedTuple):
    """Forma B con la quota «variabile»: la quota del conto voluta nel fondo (0: fuori; al massimo il 98%) e, se la scheda la lega al
    segnale, la soglia di ribilanciamento di quel giorno (None: la `soglia` dei parametri)."""
    quota: float
    soglia: float | None = None


SEGNALI: dict[str, Idea] = {}


def verifica_parametri(forma: str, p: Mapping[str, Any]) -> None:
    """I parametri che la forma vuole, controllati prima del calcolo: un errore qui ferma il programma."""
    if forma not in FORME:
        raise ValueError(f"forma sconosciuta: {forma!r} (A, B, C, D o E)")
    d_allargata = forma == "D" and ("coppia" in p or p.get("k") == VARIABILE)   # gli allargamenti della forma D non hanno il verso
    if forma in "ACD" and not d_allargata and p.get("verso") not in (1, -1):
        raise ValueError(f"forma {forma}: il verso della scheda vuole +1 o −1, non {p.get('verso')!r}")
    if d_allargata and "verso" in p:
        raise ValueError("forma D: con k «variabile» o con la coppia fissa il verso non c'è (sceglie il segnale, o niente)")
    if "ordini" in p and (forma != "C" or p["ordini"] != ASTA):
        raise ValueError(f"«ordini» vale solo nella forma C, e solo «{ASTA}» (BANCO.md, 8 dicembre 2026), non {p.get('ordini')!r}")
    if p.get("passo") not in PASSI_AMMESSI[forma]:
        raise ValueError(f"forma {forma}: passo {p.get('passo')!r} non ammesso ({', '.join(PASSI_AMMESSI[forma])})")
    if forma == "A" and p.get("scelta") not in SCELTE_A:
        raise ValueError(f"forma A: scelta {p.get('scelta')!r} non ammessa ({', '.join(SCELTE_A)})")
    if forma == "B":
        verifica_b(p)
    if forma == "C":
        n = p.get("giorni")
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError(f"forma C: i giorni (N) vogliono un intero da 1 in su, non {n!r}")
        if p.get("universo") not in ("sp500", None):
            raise ValueError(f"forma C: universo «sp500» o None, non {p.get('universo')!r}")
    if forma in "CE":
        if not isinstance(p.get("simboli"), tuple) or not all(isinstance(x, str) and x for x in p["simboli"]):
            raise ValueError(f"forma {forma}: simboli vuole un elenco di simboli, non {p.get('simboli')!r}")
    if forma == "E":
        q, m = p.get("quota"), p.get("massimo")
        if not isinstance(q, (int, float)) or isinstance(q, bool) or not 0 < q <= 0.25:
            raise ValueError(f"forma E: la quota per lato vuole un numero fra 0 e 0,25, non {q!r}")
        if not isinstance(m, int) or isinstance(m, bool) or m < 1:
            raise ValueError(f"forma E: il massimo di coppie vuole un intero da 1 in su, non {m!r}")
    if forma == "D" and "coppia" in p:
        verifica_coppia(p)
    elif forma == "D":
        fondi, k = p.get("fondi"), p.get("k")
        if not isinstance(fondi, (list, tuple)) or len(fondi) < 2 or len(set(fondi)) != len(fondi) or not all(
                isinstance(x, str) and x for x in fondi):
            raise ValueError("forma D: i fondi vogliono un elenco di almeno 2 simboli diversi")
        if k != VARIABILE and (not isinstance(k, int) or isinstance(k, bool) or not 1 <= k < len(fondi)):
            raise ValueError(f"forma D: k vuole un intero da 1 a {len(fondi) - 1} (o «{VARIABILE}»), non {k!r}")


def verifica_coppia(p: Mapping[str, Any]) -> None:
    """La forma D con la coppia fissa di fondi (`BANCO.md`, 8 dicembre 2026): due simboli diversi, il primo comprato e il secondo venduto;
    niente segnale, quindi niente `fondi`, `k` né `verso`."""
    coppia = p.get("coppia")
    if not isinstance(coppia, tuple) or len(coppia) != 2 or coppia[0] == coppia[1] or not all(isinstance(x, str) and x for x in coppia):
        raise ValueError(f"forma D: la coppia vuole due simboli diversi (comprato, venduto), non {coppia!r}")
    altri = sorted({"fondi", "k"} & set(p))
    if altri:
        raise ValueError(f"forma D: la coppia fissa non ha segnale, quindi niente {', '.join(altri)}")


def _numero(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def verifica_b(p: Mapping[str, Any]) -> None:
    """Gli allargamenti della forma B (`BANCO.md`): il fondo, la quota (fissa entro il 98%, o «variabile»), la soglia, e con il passo
    «notte» i costi d'asta e i prezzi; tutti facoltativi (senza: lo SPY al 98%, come prima)."""
    fondo, quota, soglia = p.get("fondo", SPY), p.get("quota", QUOTA_INVESTITA), p.get("soglia", 0.0)
    if not isinstance(fondo, str) or not fondo:
        raise ValueError(f"forma B: il fondo vuole un simbolo, non {fondo!r}")
    if quota != VARIABILE and not (_numero(quota) and 0 < quota <= QUOTA_INVESTITA):
        raise ValueError(f"forma B: la quota vuole un numero fra 0 e {QUOTA_INVESTITA} o «{VARIABILE}», non {quota!r}")
    if not (_numero(soglia) and soglia >= 0):
        raise ValueError(f"forma B: la soglia vuole un numero da 0 in su, non {soglia!r}")
    if "soglia" in p and quota != VARIABILE:
        raise ValueError("forma B: la soglia vale solo con la quota «variabile»")
    for chiave in ("costi", "prezzi"):
        if chiave in p and p.get("passo") != NOTTE:
            raise ValueError(f"forma B: «{chiave}» vale solo con il passo «{NOTTE}»")
    costi = p.get("costi")
    if costi is not None and (not isinstance(costi, Mapping) or not costi or set(costi) - set(COSTI_D_ASTA)
                              or not all(_numero(v) and v >= 0 for v in costi.values())):
        raise ValueError(f"forma B: i costi d'asta vogliono {', '.join(COSTI_D_ASTA)} da 0 in su, non {costi!r}")
    prezzi = p.get("prezzi")
    if prezzi is not None and (not isinstance(prezzi, str) or not prezzi):
        raise ValueError(f"forma B: i prezzi vogliono il nome dei dati in più, non {prezzi!r}")


def registra(codice: str, forma: str, funzione: Callable, parametri: Mapping[str, Any] | None = None,
             carica: Callable[..., Mapping[str, Any]] | None = None, segnali: dict[str, Idea] | None = None) -> Idea:
    """Registra il segnale di un'idea con il suo codice (in `SEGNALI`, o in `segnali`): una sola variante per idea, quindi un codice già
    registrato è un errore. I parametri della scheda si completano con quelli predefiniti della forma e diventano di sola lettura."""
    dove = SEGNALI if segnali is None else segnali
    if forma not in FORME:
        raise ValueError(f"forma sconosciuta: {forma!r} (A, B, C, D o E)")
    if not callable(funzione):
        raise ValueError(f"il segnale dell'idea {codice} non è una funzione")
    if codice in dove:
        raise ValueError(f"l'idea {codice} è già registrata: una sola variante per idea")
    p = {**PREDEFINITI[forma], **dict(parametri or {})}
    for chiave in ("fondi", "simboli", "coppia"):
        if isinstance(p.get(chiave), list):
            p[chiave] = tuple(p[chiave])
    verifica_parametri(forma, p)
    if isinstance(p.get("costi"), Mapping):
        p["costi"] = MappingProxyType(dict(p["costi"]))      # anche i costi d'asta della scheda di sola lettura
    dove[codice] = Idea(forma, funzione, MappingProxyType(p), carica)
    return dove[codice]


# --- i dati che il segnale può vedere ----------------------------------------------------------------------------------------------------
def _quando(v: date | datetime) -> datetime:
    """Data e ora di New York senza fuso: un'ora con il fuso si porta a New York; una data sola vale la mezzanotte di quel giorno."""
    if isinstance(v, datetime):
        return v.astimezone(NY).replace(tzinfo=None) if v.tzinfo is not None else v
    return datetime.combine(v, time())


def _tempi_ny(indice: pd.Index) -> np.ndarray | None:
    """I tempi di New York (datetime64, senza fuso) di un indice di date o di tempi; None se l'indice non è fatto di date."""
    if isinstance(indice, pd.DatetimeIndex):
        t = indice.tz_convert(NY).tz_localize(None) if indice.tz is not None else indice
        return t.to_numpy("datetime64[ns]")
    valori = list(indice)
    if not all(isinstance(v, date) for v in valori):
        return None
    return np.array([np.datetime64(_quando(v), "ns") for v in valori], dtype="datetime64[ns]")


def taglia_extra(extra: Mapping[str, Any]) -> tuple[dict[str, Any], int]:
    """I dati in più della scheda senza niente dal 1° gennaio 2025 (le serie e le tabelle con le date nell'indice), tagliati appena letti e
    poi controllati; con il numero delle righe tolte."""
    limite = np.datetime64(datetime.combine(CHIUSO_DAL, time()), "ns")
    out, tolte = {}, 0
    for k, x in extra.items():
        if isinstance(x, (pd.Series, pd.DataFrame)):
            t = _tempi_ny(x.index)
            if t is not None:
                dentro = t < limite
                tolte += int((~dentro).sum())
                x = x[dentro]
                if (_tempi_ny(x.index) >= limite).any():
                    raise SystemExit(f"banco fermato: i dati in più «{k}» hanno ancora giorni del periodo chiuso")
        out[k] = x
    return out, tolte


class Dati:
    """I dati di un'idea, già senza il periodo chiuso: il calendario, le chiusure rettificate (giorni × simboli, vuoto dove il simbolo non
    ha la barra), le barre (open, high, low, close, dividendo, frazionamento) con l'indice dei giorni di New York, i dati in più."""

    def __init__(self, calendario: Sequence[date], barre: Mapping[str, pd.DataFrame], rett: Mapping[str, pd.Series],
                 extra: Mapping[str, Any] | None = None, membri_di: Callable[[date], set[str]] | None = None):
        self.giorni = sorted(calendario)
        self.membri_di = membri_di
        idx = pd.Index(self.giorni, dtype=object)
        self.chiusure = pd.DataFrame({s: x[~x.index.duplicated(keep="last")].reindex(idx) for s, x in rett.items()}, index=idx,
                                     dtype=float)
        self.barre, self._giorni_barre = {}, {}
        for s, df in barre.items():
            giorni = list(controlli.date_ny(df.index)) if len(df) else []
            self.barre[s] = df.set_axis(pd.Index(giorni, dtype=object))
            self._giorni_barre[s] = np.array(giorni, dtype="datetime64[D]")
        self.extra = dict(extra or {})
        self._tempi = {k: _tempi_ny(v.index) if isinstance(v, (pd.Series, pd.DataFrame)) else None for k, v in self.extra.items()}

    def vista(self, giorno: date) -> Vista:
        return Vista(self, giorno)


class Vista:
    """Quello che un segnale vede alla chiusura di `giorno`, e niente dopo: i giorni di borsa, le chiusure rettificate e le barre fino a
    quel giorno compreso; i dati in più con la data fino a quel giorno o con l'ora fino alle 16 di New York di quel giorno."""

    def __init__(self, dati: Dati, giorno: date):
        self.giorno = giorno
        self._d = dati
        self._k = bisect.bisect_right(dati.giorni, giorno)

    @property
    def giorni(self) -> list[date]:
        return self._d.giorni[: self._k]

    @property
    def chiusure(self) -> pd.DataFrame:
        return self._d.chiusure.iloc[: self._k]

    def chiusura(self, simbolo: str) -> pd.Series:
        """Le chiusure rettificate di un simbolo fino al giorno, senza i giorni senza la barra (vuota se il simbolo non c'è)."""
        if simbolo not in self._d.chiusure.columns:
            return pd.Series(dtype=float)
        return self._d.chiusure[simbolo].iloc[: self._k].dropna()

    def barre(self, simbolo: str) -> pd.DataFrame | None:
        df = self._d.barre.get(simbolo)
        if df is None:
            return None
        return df.iloc[: int(np.searchsorted(self._d._giorni_barre[simbolo], np.datetime64(self.giorno, "D"), side="right"))]

    def extra(self, nome: str) -> Any:
        x, t = self._d.extra[nome], self._d._tempi.get(nome)
        if t is None:
            return x
        return x[t <= np.datetime64(datetime.combine(self.giorno, CHIUSURA), "ns")]

    def simboli(self) -> list[str]:
        return list(self._d.chiusure.columns)

    def al(self, giorno: date) -> Vista:
        """La vista di un giorno uguale o prima (mai dopo): per le forme C ed E, che ricevono la vista fino al 31 dicembre 2024 e decidono
        ogni evento con i soli dati del suo giorno."""
        if giorno > self.giorno:
            raise ValueError(f"la vista del {self.giorno} non vede il {giorno}")
        return Vista(self._d, giorno)

    def membri(self, giorno: date | None = None) -> list[str]:
        """L'S&P 500 del giorno della vista (o di un giorno prima): mai di un giorno dopo."""
        g = self.giorno if giorno is None else giorno
        if g > self.giorno:
            raise ValueError(f"la vista del {self.giorno} non vede la composizione del {g}")
        return sorted(self._d.membri_di(g)) if self._d.membri_di is not None else []


# --- i due segnali finti (solo per i test e la prova locale) -----------------------------------------------------------------------------
def finto_momento(vista: Vista, giorno: date, nomi: Sequence[str], parametri: Mapping[str, Any]) -> dict[str, float]:
    """Segnale finto per le forme A e D: il guadagno delle ultime `giorni` sedute fino a `giorno` (chiusure rettificate), solo per chi ha
    la chiusura di oggi e quella di `giorni` sedute prima."""
    n = int(parametri.get("giorni", 21))
    ch = vista.chiusure
    if len(ch) <= n:
        return {}
    a, b = ch.iloc[-n - 1], ch.iloc[-1]
    return {s: float(b[s] / a[s] - 1) for s in nomi if s in ch.columns and np.isfinite(a[s]) and np.isfinite(b[s]) and a[s] > 0}


def finto_sopra_la_media(vista: Vista, giorno: date, parametri: Mapping[str, Any]) -> bool | None:
    """Segnale finto per la forma B: lo SPY sopra la media delle sue ultime `giorni` chiusure; None con meno chiusure."""
    n = int(parametri.get("giorni", 50))
    x = vista.chiusura(SPY)
    if len(x) < n:
        return None
    return bool(x.iloc[-1] > x.iloc[-n:].mean())


registra("FINTA_A", "A", finto_momento, {"verso": 1, "passo": "mese", "giorni": 21, "famiglia": "finta (solo prove locali)"})
registra("FINTA_B", "B", finto_sopra_la_media, {"giorni": 50, "famiglia": "finta (solo prove locali)"})


# --- il calendario e il periodo chiuso ------------------------------------------------------------------------------------------------
def controlla_fino(giorni: Iterable[date], cosa: str) -> None:
    """Il controllo esplicito: nessun giorno dal 1° gennaio 2025 in poi in `giorni`; se ce n'è uno, il programma si ferma."""
    dopo = [d for d in giorni if (d.date() if isinstance(d, datetime) else d) > FINO]
    if dopo:
        raise SystemExit(f"banco fermato: {cosa} ha {len(dopo)} giorni del periodo chiuso (dal {min(dopo)}): non si usano")


def giorni_della_decisione(calendario: Sequence[date], passo: str, dal: date = DECISIONI_DAL) -> list[tuple[date, date]]:
    """(giorno della decisione, giorno di borsa dopo, quello dell'esecuzione) dal `dal`: per il passo «mese» l'ultimo giorno di borsa di
    ogni mese, per «settimana» l'ultimo di ogni settimana (ISO), per «giorno» ogni giorno; solo i giorni che hanno un giorno di borsa dopo
    nel calendario. Il passo «notte» (forma B) ha i giorni del passo «giorno»: il giorno della decisione è quello dell'asta di chiusura,
    il giorno dopo quello dell'asta di apertura."""
    cal = sorted(calendario)
    chiavi = {"mese": lambda d: (d.year, d.month), "settimana": lambda d: tuple(d.isocalendar())[:2], "giorno": lambda d: d,
              NOTTE: lambda d: d}
    if passo not in chiavi:
        raise ValueError(f"passo sconosciuto: {passo!r}")
    chiave = chiavi[passo]
    ultimi = [d for i, d in enumerate(cal) if i + 1 == len(cal) or chiave(cal[i + 1]) != chiave(d)]
    dopo = dict(zip(cal, cal[1:]))
    return [(g, dopo[g]) for g in ultimi if g >= dal and g in dopo]


def giorno_d_ingresso(pubblicato: date | datetime, calendario: Sequence[date], limite: time = APERTURA) -> date | None:
    """Forma C: il giorno di borsa dell'ingresso (all'apertura). Lo stesso giorno se l'evento è pubblico prima delle 9:30 di New York di
    un giorno di borsa; altrimenti il primo giorno di borsa dopo la data. Con la sola data (senza l'ora) come se fosse pubblico dopo la
    chiusura. None se non c'è un giorno di borsa nel calendario. Con `limite` le 15:50 (`ULTIMA_ORA_ASTA`): il giorno dell'asta di
    chiusura dell'ingresso (la forma C all'asta, `BANCO.md`, 8 dicembre 2026)."""
    if isinstance(pubblicato, datetime):
        t = _quando(pubblicato)
        d, prima = t.date(), t.time() < limite
    else:
        d, prima = pubblicato, False
    i = bisect.bisect_left(calendario, d)
    if prima and i < len(calendario) and calendario[i] == d:
        return d
    j = bisect.bisect_right(calendario, d)
    return calendario[j] if j < len(calendario) else None


# --- le scelte delle forme (senza rete) ----------------------------------------------------------------------------------------------
def valori_validi(grezzi: Mapping[str, Any] | None, nomi: Iterable[str], dati: Dati, g: date) -> tuple[dict[str, float], dict[str, int]]:
    """I valori del segnale che contano: dei `nomi` con i prezzi, con la chiusura del giorno `g` e con un valore finito; gli altri si
    contano per motivo."""
    grezzi = grezzi or {}
    fuori = dict.fromkeys(FUORI_A, 0)
    riga = dati.chiusure.loc[g] if g in dati.chiusure.index else None
    out = {}
    for s in sorted(set(nomi)):
        if s not in dati.chiusure.columns:
            fuori["senza prezzi"] += 1
            continue
        if riga is None or not np.isfinite(riga[s]):
            fuori["senza la chiusura della decisione"] += 1
            continue
        try:
            x = float(grezzi.get(s))
        except (TypeError, ValueError):
            x = float("nan")
        if not math.isfinite(x):
            fuori["senza il segnale"] += 1
            continue
        out[s] = x
    return out, fuori


def scelta_a(valori: Mapping[str, float], verso: int, minimo: int = MINIMO_A, modo: str = "20%") -> tuple[list[str], list[str]]:
    """(comprati, venduti): il 20% con il segnale migliore e il 20% con il peggiore (per difetto), al massimo 50 per lato, a pari valore
    in ordine alfabetico (`p070.scelta`); verso +1: il migliore è il più alto. Con meno di `minimo` titoli con il segnale, niente.
    Con `modo` «gruppi» il segnale dà i gruppi: comprati i titoli con il valore dal verso della scheda, venduti quelli con il valore
    opposto (0: in nessun gruppo), al massimo 50 per lato in ordine alfabetico; un lato vuoto: niente."""
    if modo == "gruppi":
        if len(valori) < minimo:
            return [], []
        comprati = sorted(s for s, v in valori.items() if v * verso > 0)[:MASSIMO_A]
        venduti = sorted(s for s, v in valori.items() if v * verso < 0)[:MASSIMO_A]
        return (comprati, venduti) if comprati and venduti else ([], [])
    bassi, alti = scelta(valori, minimo=minimo, massimo=MASSIMO_A)
    return (alti, bassi) if verso > 0 else (bassi, alti)


def piano_a(idea: Idea, dati: Dati, decisioni: Sequence[tuple[date, date]], membri_di: Callable[[date], set[str]]) -> dict:
    p = idea.parametri
    elenchi, conteggi = {}, []
    for g, _ in decisioni:
        m = sorted(membri_di(g))
        valori, fuori = valori_validi(idea.funzione(dati.vista(g), g, m, p), m, dati, g)
        conteggi.append((g, len(m), *(fuori[x] for x in FUORI_A), len(valori)))
        elenchi[g] = scelta_a(valori, p["verso"], modo=p["scelta"])
    return {"elenchi": elenchi, "conteggi": conteggi}


def quota_voluta(x: Any, fissa: float | str, soglia: float) -> tuple[float | None, float, bool]:
    """Forma B: (la quota voluta nel fondo, o None senza il segnale; la soglia; ridotta al 98%) da quello che dà il segnale. Con la quota
    fissa: acceso (vero) la quota della scheda, spento 0. Con la quota «variabile»: il numero (o `Quota`), oltre il 98% ridotto al 98%;
    sotto zero è un errore del segnale."""
    if fissa != VARIABILE:
        try:
            ok = x is not None and not (isinstance(x, float) and math.isnan(x))
            acceso = bool(x) if ok else False
        except (TypeError, ValueError):
            ok, acceso = False, False
        return (float(fissa) if acceso else 0.0) if ok else None, soglia, False
    s = soglia
    if hasattr(x, "quota") and hasattr(x, "soglia"):     # una `Quota` (non isinstance: con `python -m` questo modulo ha due copie)
        x, s = x.quota, soglia if x.soglia is None else x.soglia
        if not (_numero(s) and s >= 0):
            raise ValueError(f"forma B: la soglia del segnale vuole un numero da 0 in su, non {s!r}")
    if x is None or isinstance(x, bool):
        return None, s, False
    try:
        q = float(x)
    except (TypeError, ValueError):
        return None, s, False
    if not math.isfinite(q):
        return None, s, False
    if q < 0:
        raise ValueError(f"forma B: la quota del segnale vuole un numero da 0 in su, non {q!r}")
    return min(q, QUOTA_INVESTITA), s, q > QUOTA_INVESTITA


def piano_b(idea: Idea, dati: Dati, decisioni: Sequence[tuple[date, date]]) -> dict:
    """Forma B: a ogni decisione lo stato (acceso: una quota sopra zero), la quota voluta nel fondo e la soglia. Con il passo «notte» il
    segnale di una notte si legge alla chiusura del giorno di borsa prima di quello dell'asta di chiusura (l'ordine parte prima della
    chiusura)."""
    p = idea.parametri
    fissa, soglia = p.get("quota", QUOTA_INVESTITA), float(p.get("soglia", 0.0))
    prima = dict(zip(dati.giorni[1:], dati.giorni[:-1])) if p["passo"] == NOTTE else None
    stati, quote, soglie, senza, ridotte = {}, {}, {}, 0, 0
    for g, _ in decisioni:
        quando = g if prima is None else prima.get(g)
        x = None if quando is None else idea.funzione(dati.vista(quando), quando, p)
        q, s, ridotta = quota_voluta(x, fissa, soglia)
        senza += q is None
        ridotte += ridotta
        quote[g], soglie[g] = (0.0 if q is None else q), s
        stati[g] = quote[g] > 0
    return {"stati": stati, "senza_segnale": senza, "quote": quote, "soglie": soglie, "ridotte": ridotte,
            "segnale_letto": "chiusura del giorno di borsa prima" if prima is not None else "chiusura del giorno della decisione"}


def elenco_dei_fondi(x: Any, fondi: Iterable[str]) -> list[str] | None:
    """Forma D con k «variabile»: i fondi da tenere dati dal segnale (un elenco di simboli, uno scritto due volte conta una volta), in ordine
    alfabetico; None senza un elenco (None, vuoto, o un valore che non è un elenco di simboli). Un fondo fuori dall'elenco della scheda è
    un errore del segnale e ferma il programma."""
    if x is None or isinstance(x, (str, bytes, Mapping)) or not isinstance(x, (list, tuple, set, frozenset)):
        return None
    if not all(isinstance(s, str) and s for s in x):
        return None
    scelti = sorted(set(x))
    fuori = sorted(set(scelti) - set(fondi))
    if fuori:
        raise ValueError(f"forma D: il segnale sceglie fondi fuori dall'elenco della scheda ({', '.join(fuori)})")
    return scelti or None


def piano_d(idea: Idea, dati: Dati, decisioni: Sequence[tuple[date, date]]) -> dict:
    p = idea.parametri
    if p["k"] == VARIABILE:
        return piano_d_variabile(idea, dati, decisioni)
    fondi, k = sorted(p["fondi"]), p["k"]
    piani, scelti, mancanti = {}, {}, []
    for g, _ in decisioni:
        valori, _ = valori_validi(idea.funzione(dati.vista(g), g, list(fondi), p), fondi, dati, g)
        if len(valori) < len(fondi):
            piani[g] = {}
            mancanti.append(g)
            continue
        sc = sorted(valori, key=lambda s: (-p["verso"] * valori[s], s))[:k]
        piani[g] = {s: 1.0 / k for s in sc}
        scelti[g] = sorted(sc)
    return {"piani": piani, "scelti": scelti, "mancanti": mancanti}


def piano_d_variabile(idea: Idea, dati: Dati, decisioni: Sequence[tuple[date, date]]) -> dict:
    """Forma D con k «variabile» (`BANCO.md`, primo allargamento dell'8 dicembre 2026): a ogni decisione i fondi dell'elenco che il segnale
    dà, a pesi uguali; senza un elenco dal segnale, o con un fondo dell'elenco della scheda senza la chiusura del giorno, il mese in
    contanti (contati a parte)."""
    p = idea.parametri
    fondi = sorted(p["fondi"])
    piani, scelti, mancanti = {}, {}, []
    senza_elenco, senza_chiusura = [], []
    for g, _ in decisioni:
        sc = elenco_dei_fondi(idea.funzione(dati.vista(g), g, list(fondi), p), fondi)
        riga = dati.chiusure.loc[g] if g in dati.chiusure.index else None
        chiusure = riga is not None and all(s in dati.chiusure.columns and np.isfinite(riga[s]) for s in fondi)
        if sc is None or not chiusure:
            piani[g] = {}
            mancanti.append(g)
            (senza_elenco if sc is None else senza_chiusura).append(g)
            continue
        piani[g] = {s: 1.0 / len(sc) for s in sc}
        scelti[g] = sc
    return {"piani": piani, "scelti": scelti, "mancanti": mancanti, "senza_elenco": senza_elenco, "senza_chiusura": senza_chiusura}


def nessun_segnale(*_: Any) -> None:
    """La funzione da registrare per la forma D con la coppia fissa (`BANCO.md`, 8 dicembre 2026): la coppia non ha segnale e il banco non
    la chiama mai."""
    raise RuntimeError("la coppia fissa non ha segnale: il banco non chiama questa funzione")


def chiusure_in_azioni_di_prima(barre: pd.DataFrame | None) -> dict[date, float]:
    """Giorno di New York → la chiusura (non rettificata) per il rapporto del frazionamento di quel giorno: il prezzo in azioni di prima del
    frazionamento, per la taglia di un ordine che il simulatore riporta poi (come la prova 73); solo i prezzi finiti sopra zero."""
    if barre is None or not len(barre):
        return {}
    pr = prezzi_per_giorno(barre)
    fr = pr["frazionamento"].where(np.isfinite(pr["frazionamento"]) & (pr["frazionamento"] > 0), 1.0)
    x = pr["close"] * fr
    return {g: float(v) for g, v in x.items() if np.isfinite(v) and v > 0}


def piano_coppia(p: Mapping[str, Any], calendario: Sequence[date], decisioni: Sequence[tuple[date, date]],
                 barre: Mapping[str, pd.DataFrame]) -> dict:
    """Forma D con la coppia fissa (`BANCO.md`, secondo allargamento dell'8 dicembre 2026), dalle sole date e dalle chiusure del giorno dei
    riporti: l'ingresso (il giorno della decisione, l'ultimo giorno di borsa prima del 2016, e quello dell'apertura, il primo del 2016); i
    riporti (l'ultimo giorno di borsa di ogni mese delle `decisioni` del passo «mese», da gennaio 2016 a novembre 2024) con il giorno della
    decisione (il giorno di borsa prima, `vigilie`) e le chiusure dei due fondi in azioni di prima di un frazionamento di quel giorno."""
    cal = sorted(calendario)
    dentro = [d for d in cal if d >= DECISIONI_DAL]
    if not dentro or cal.index(dentro[0]) == 0:
        raise SystemExit("banco fermato: per l'ingresso della coppia manca l'ultimo giorno di borsa del 2015 nel calendario")
    primo = dentro[0]
    prima = dict(zip(cal[1:], cal[:-1]))
    riporti = [g for g, _ in decisioni]
    vigilie = {prima[g]: g for g in riporti if g in prima and prima[g] != prima[primo]}
    chiusure = {s: chiusure_in_azioni_di_prima(barre.get(s)) for s in p["coppia"]}
    prezzi = {g: {s: chiusure[s][g] for s in p["coppia"] if g in chiusure[s]} for g in riporti}
    return {"ingresso": (prima[primo], primo), "vigilie": vigilie, "riporti": riporti, "prezzi": prezzi,
            "senza_chiusura": [g for g in riporti if len(prezzi[g]) < 2]}


class Pronto(NamedTuple):
    simbolo: str                # il titolo dell'evento (C) o l'azione comprata della coppia (E)
    quando: datetime            # la pubblicazione, ora di New York (una data sola: le 16, dopo la chiusura): l'ordine fra gli ingressi
    ingresso: date              # l'apertura dell'ingresso
    uscita: date | None         # l'apertura dell'uscita; None: dopo il 31 dicembre 2024 (si chiude alla fine)
    copertura: str = SPY        # lo SPY (C) o l'altra azione della coppia (E)
    verso: int = 1              # +1: il titolo comprato e la copertura venduta; −1: il contrario


def programma_eventi(eventi: Iterable[Evento], calendario: Sequence[date], giorni: int, membri_di: Callable[[date], set[str]],
                     universo: str | None, con_prezzi: Iterable[str], verso: int = 1, asta: bool = False
                     ) -> tuple[dict[date, list[Pronto]], Counter]:
    """Forma C, dalle sole date: per ogni evento il giorno della decisione (la chiusura prima dell'ingresso), l'ingresso e l'uscita;
    quelli tolti prima si contano per motivo. Con `asta` (la forma C all'asta di chiusura) l'ingresso e l'uscita sono i giorni delle aste
    di chiusura: pubblico prima delle 15:50 di un giorno di borsa, l'asta di quel giorno."""
    cal = sorted(calendario)
    pos = {d: i for i, d in enumerate(cal)}
    con_prezzi = set(con_prezzi)
    pronti: dict[date, list[Pronto]] = {}
    conti = Counter(dict.fromkeys(FUORI_C, 0))
    for ev in eventi:
        quando = _quando(ev.pubblicato) if isinstance(ev.pubblicato, datetime) else datetime.combine(ev.pubblicato, CHIUSURA)
        giorno = quando.date()
        if giorno > FINO:
            conti["dopo il 2024 (periodo chiuso)"] += 1
            continue
        if ev.simbolo == SPY:
            conti["lo SPY stesso"] += 1
            continue
        if universo == "sp500" and ev.simbolo not in membri_di(giorno):
            conti["fuori dall'S&P 500"] += 1
            continue
        if ev.simbolo not in con_prezzi:
            conti["senza prezzi"] += 1
            continue
        e = giorno_d_ingresso(ev.pubblicato, cal, ULTIMA_ORA_ASTA if asta else APERTURA)
        if e is None:
            conti["ingresso dopo il 2024"] += 1
            continue
        i = pos[e]
        if i == 0 or cal[i - 1] < DECISIONI_DAL:
            conti["decisione prima del 2016"] += 1
            continue
        n = giorni if ev.giorni is None else ev.giorni
        v = verso if ev.verso is None else ev.verso
        if v not in (1, -1) or not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError(f"evento {ev}: il verso vuole +1 o −1 e N un intero da 1 in su")
        uscita = cal[i + n] if i + n < len(cal) else None
        pronti.setdefault(cal[i - 1], []).append(Pronto(ev.simbolo, quando, e, uscita, SPY, v))
    return pronti, conti


def programma_coppie(coppie: Iterable[Coppia], calendario: Sequence[date], con_prezzi: Iterable[str]) -> tuple[dict[date, list[Pronto]],
                                                                                                                Counter]:
    """Forma E, dalle sole date: ogni coppia con il giorno della decisione d'apertura (una chiusura), l'ingresso all'apertura dopo e
    l'uscita all'apertura dopo la chiusura della scheda; quelle tolte prima si contano per motivo."""
    cal = sorted(calendario)
    pos = {d: i for i, d in enumerate(cal)}
    con_prezzi = set(con_prezzi)
    pronti: dict[date, list[Pronto]] = {}
    conti = Counter(dict.fromkeys(FUORI_E, 0))
    for cp in coppie:
        if cp.apertura > FINO:
            conti["dopo il 2024 (periodo chiuso)"] += 1
            continue
        if cp.comprata == cp.venduta:
            conti["la stessa azione"] += 1
            continue
        if cp.comprata not in con_prezzi or cp.venduta not in con_prezzi:
            conti["senza prezzi"] += 1
            continue
        if cp.apertura not in pos:
            conti["apertura fuori dal calendario"] += 1
            continue
        if cp.apertura < DECISIONI_DAL:
            conti["decisione prima del 2016"] += 1
            continue
        i = pos[cp.apertura]
        if i + 1 >= len(cal):
            conti["ingresso dopo il 2024"] += 1
            continue
        if cp.chiusura is not None and cp.chiusura <= cp.apertura:
            conti["chiusura non dopo l'apertura"] += 1
            continue
        if cp.chiusura is None or cp.chiusura >= cal[-1]:
            uscita = None
        else:
            uscita = cal[bisect.bisect_right(cal, cp.chiusura)]
        pronti.setdefault(cp.apertura, []).append(
            Pronto(cp.comprata, datetime.combine(cp.apertura, CHIUSURA), cal[i + 1], uscita, cp.venduta, 1))
    return pronti, conti


# --- le strategie nel simulatore --------------------------------------------------------------------------------------------------------
def _chiusura_di(storia, s: str, giorno: date) -> float | None:
    """La chiusura del simbolo nel giorno, solo se ha la barra di quel giorno."""
    h = storia(s)
    if h is None or h.empty or h.index[-1] != giorno:
        return None
    p = float(h["close"].iloc[-1])
    return p if np.isfinite(p) and p > 0 else None


def strategia_ai_pesi(piani: Mapping[date, Mapping[str, float]], quota: float = QUOTA_INVESTITA):
    """Ai giorni dei `piani`: il conto ai pesi (frazione del valore, `quota` investita) con azioni intere ai prezzi della chiusura
    (`verso_pesi`); un piano vuoto chiude tutto. Gli altri giorni niente."""
    def decidi(giorno, storia, stato) -> list:
        pesi = piani.get(giorno)
        if pesi is None:
            return []
        prezzi = {}
        for s in set(pesi) | set(stato.azioni):
            h = storia(s)
            if h is not None and not h.empty:
                prezzi[s] = float(h["close"].iloc[-1])
        return verso_pesi(stato, dict(pesi), prezzi, quota=quota, etichetta="banco")
    return decidi


def strategia_dentro_fuori(stati: Mapping[date, bool], fondo: str = SPY, quota: float = QUOTA_INVESTITA):
    """Forma B: acceso e senza il fondo, comprate le azioni intere del `quota` del conto; spento, venduto tutto; altrimenti niente."""
    def decidi(giorno, storia, stato) -> list:
        acceso = stati.get(giorno)
        if acceso is None:
            return []
        q = stato.azioni.get(fondo, 0.0)
        if acceso and q <= 0:
            h = storia(fondo)
            if h is None or h.empty:
                return []
            return verso_pesi(stato, {fondo: 1.0}, {fondo: float(h["close"].iloc[-1])}, quota=quota, etichetta="dentro")
        if not acceso and q > 0:
            return [(fondo, Ordine(-q, "mercato", etichetta="fuori"))]
        return []
    return decidi


def strategia_quota(quote: Mapping[date, float], soglie: Mapping[date, float], fondo: str = SPY):
    """Forma B con la quota «variabile»: quota voluta zero e il fondo in mano, venduto tutto; altrimenti, se la quota in mano alla chiusura
    differisce da quella voluta strettamente di più della soglia, il conto alla quota voluta (azioni intere, `verso_pesi`); se no niente."""
    def decidi(giorno, storia, stato) -> list:
        voluta = quote.get(giorno)
        if voluta is None:
            return []
        q = stato.azioni.get(fondo, 0.0)
        if voluta <= 0:
            return [(fondo, Ordine(-q, "mercato", etichetta="fuori"))] if q else []
        h = storia(fondo)
        if h is None or h.empty:
            return []
        prezzo, v = float(h["close"].iloc[-1]), stato.valore()
        in_mano = q * prezzo / v if v > 0 else 0.0
        if abs(in_mano - voluta) <= soglie.get(giorno, 0.0) + 1e-12:     # «strettamente di più» (1e-12: l'errore dei decimali)
            return []
        return verso_pesi(stato, {fondo: 1.0}, {fondo: prezzo}, quota=voluta, etichetta="quota")
    return decidi


def strategia_eventi(pronti: Mapping[date, Sequence[Pronto]], dopo: Mapping[date, date], registro: dict,
                     quota: float = QUOTA_EVENTO, massimo: int = MASSIMO_EVENTI, condivisa: str = SPY):
    """Forme C ed E. A ogni chiusura: (1) gli ingressi di oggi che non sono partiti e i titoli spariti escono dagli eventi aperti (la loro
    copertura si toglie; nella forma E, se manca la copertura, si chiude il titolo); (2) gli eventi che escono all'apertura di domani si
    chiudono; (3) gli eventi che entrano domani, in ordine di pubblicazione (poi alfabetico), finché ci sono posti: il titolo per il
    `quota` del conto (con il suo verso) e la copertura per lo stesso valore; (4) ogni copertura in un solo ordine: la somma delle coperture
    degli eventi aperti meno quella in mano (lo SPY `condivisa` è di tutti gli eventi della forma C; l'altra azione della coppia è di una
    coppia sola). `registro` conta i salti e tiene gli eventi entrati e quanti sono aperti a ogni chiusura."""
    aperti: list[dict] = []
    coperture: set[str] = set()
    for k in CONTATORI_C:
        registro.setdefault(k, 0)
    eseguiti = registro.setdefault("eseguiti", [])
    quanti = registro.setdefault("aperti", {})

    def decidi(giorno, storia, stato) -> list:
        ordini = []
        for ev in list(aperti):                                              # (1)
            principale = stato.azioni.get(ev["simbolo"], 0.0) * ev["verso"] > 0
            coperta = ev["copertura"] == condivisa or stato.azioni.get(ev["copertura"], 0.0) * ev["verso"] < 0
            if principale and coperta:
                if ev["ingresso"] == giorno:
                    eseguiti.append(dict(ev))
                continue
            aperti.remove(ev)
            if not principale:
                registro["ingressi non partiti" if ev["ingresso"] == giorno else "titoli spariti prima dell'uscita"] += 1
            else:
                ordini.append((ev["simbolo"], Ordine(-stato.azioni[ev["simbolo"]], "mercato", etichetta="gamba mancante")))
                registro["coperture non partite o sparite"] += 1
        domani = dopo.get(giorno)
        for ev in [e for e in aperti if e["uscita"] is not None and e["uscita"] == domani]:     # (2)
            q = stato.azioni.get(ev["simbolo"], 0.0)
            if q:
                ordini.append((ev["simbolo"], Ordine(-q, "mercato", etichetta="uscita")))
            aperti.remove(ev)
        nuovi = sorted(pronti.get(giorno, ()), key=lambda p: (p.quando, p.simbolo, p.copertura))  # (3)
        if nuovi:
            v = stato.valore()
            occupati = {e["simbolo"] for e in aperti} | {e["copertura"] for e in aperti if e["copertura"] != condivisa}
            occupati |= {s for s, _ in ordini}
            for p in nuovi:
                gambe = [p.simbolo] + ([p.copertura] if p.copertura != condivisa else [])
                if any(x in occupati or stato.azioni.get(x) for x in gambe):
                    registro["titolo già aperto"] += 1
                    continue
                if len(aperti) >= massimo:
                    registro["oltre il massimo"] += 1
                    continue
                ps, pc = _chiusura_di(storia, p.simbolo, giorno), _chiusura_di(storia, p.copertura, giorno)
                if ps is None or pc is None:
                    registro["senza la chiusura prima dell'ingresso"] += 1
                    continue
                n = int(quota * v / ps)
                m = int(n * ps / pc)
                if n <= 0 or m <= 0:
                    registro["zero azioni"] += 1
                    continue
                ordini.append((p.simbolo, Ordine(p.verso * n, "mercato", etichetta="ingresso")))
                aperti.append({"simbolo": p.simbolo, "n": n, "m": m, "ingresso": p.ingresso, "uscita": p.uscita, "quando": p.quando,
                               "copertura": p.copertura, "verso": p.verso})
                occupati |= set(gambe)
                coperture.add(p.copertura)
        for h in sorted(coperture):                                                              # (4)
            voluto = -sum(e["verso"] * e["m"] for e in aperti if e["copertura"] == h)
            d = voluto - stato.azioni.get(h, 0.0)
            if d:
                ordini.append((h, Ordine(d, "mercato", etichetta="copertura")))
            elif voluto == 0:
                coperture.discard(h)
        quanti[giorno] = len(aperti)
        return ordini
    return decidi


def all_asta(df: pd.DataFrame, tranne: Iterable[date] = ()) -> pd.DataFrame:
    """Le barre «all'asta» della prova 73 (`p073.all_asta`): apertura, massimo e minimo uguali alla chiusura, così l'ordine a mercato deciso
    alla chiusura di un giorno si esegue alla chiusura del giorno di borsa dopo (l'asta di chiusura), con metà scarto e slittamento come un
    ordine a mercato; dividendi e frazionamenti restano dove sono. Nei giorni `tranne` (di New York) la barra resta quella vera (la coppia
    fissa entra all'apertura del primo giorno di borsa del 2016)."""
    out = df.assign(open=df["close"], high=df["close"], low=df["close"])
    tranne = set(tranne)
    if tranne and len(df):
        giorni = list(controlli.date_ny(df.index)) if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None else [
            g.date() if isinstance(g, datetime) else g for g in df.index]
        vere = np.array([g in tranne for g in giorni], dtype=bool)
        for c in ("open", "high", "low"):
            out[c] = np.where(vere, df[c].to_numpy(float), out[c].to_numpy(float))
    return out


def strategia_coppia(comprato: str, venduto: str, ingresso: date, vigilie: Mapping[date, date],
                     prezzi: Mapping[date, Mapping[str, float]], registro: dict, quota: float = QUOTA_COPPIA):
    """Forma D con la coppia fissa (`BANCO.md`, 8 dicembre 2026). Alla chiusura di `ingresso` (l'ultimo giorno di borsa del 2015): le azioni
    intere di `quota` del valore del conto diviso la chiusura di ciascun fondo, per difetto, comprato il primo e venduto il secondo (eseguite
    all'apertura dopo). Alla chiusura di ogni giorno delle `vigilie` (il giorno di borsa prima di un ultimo giorno del mese): le azioni
    volute con le chiusure di quell'ultimo giorno in azioni di prima di un frazionamento (`prezzi`) e il valore del conto a quelle chiusure
    (contanti più le azioni in mano a quei prezzi), per difetto verso lo zero; l'ordine è la differenza con le azioni in mano (eseguito
    all'asta di chiusura con le barre `all_asta`). Senza una delle due chiusure, niente (si conta). `registro` conta i riporti mandati e
    quelli saltati."""
    for k in CONTATORI_COPPIA:
        registro.setdefault(k, 0)

    def decidi(giorno, storia, stato) -> list:
        if giorno == ingresso:
            pz = {s: _chiusura_di(storia, s, giorno) for s in (comprato, venduto)}
            v = stato.valore()
        elif giorno in vigilie:
            pz = dict(prezzi.get(vigilie[giorno], {}))
            v = stato.contanti + sum(q * (pz.get(s) or stato.ultimo_prezzo.get(s, 0.0)) for s, q in stato.azioni.items())
        else:
            return []
        if not all(pz.get(s) for s in (comprato, venduto)):
            registro["senza la chiusura del giorno"] += 1
            return []
        if giorno != ingresso:
            registro["riporti a metà"] += 1
        voluti = {comprato: float(math.trunc(quota * v / pz[comprato])), venduto: -float(math.trunc(quota * v / pz[venduto]))}
        etichetta = "ingresso" if giorno == ingresso else "riporto a metà"
        return [(s, Ordine(voluti[s] - stato.azioni.get(s, 0.0), "mercato", etichetta=etichetta)) for s in sorted(voluti)
                if voluti[s] != stato.azioni.get(s, 0.0)]
    return decidi


def scarti_del_banco() -> dict[str, float]:
    """Gli scarti misurati: i titoli da `ESITO_CONTROLLI_UNIVERSO.md`, più lo SPY e il QQQ da `ESITO_CONTROLLI.md` (solo i simboli che il
    primo file non ha). Precisazione dell'8 dicembre 2026 (`BANCO.md`): prima lo SPY pagava 5 + 2 punti base a ordine, circa dieci volte
    lo scarto misurato; la regola dice «lo scarto misurato dove c'è»."""
    return {**scarti_misurati(ESITO_SCARTI_FONDI), **scarti_misurati(ESITO_SCARTI)}


def costi_base(simboli: Iterable[str]) -> dict[str, Costi]:
    """I costi della prova 70 per ogni simbolo (`p011.costi_per`), con il prestito dei venduti allo scoperto e gli scarti del banco."""
    base = costi_per(sorted(simboli), scarti_del_banco(), 1)
    return {s: replace(c, prestito_annuo=PRESTITO) for s, c in base.items()}


def prezzi_per_giorno(df: pd.DataFrame) -> pd.DataFrame:
    """Apertura, chiusura, dividendo (0 se manca) e frazionamento (1 se manca) con l'indice dei giorni di New York: da barre con l'ora
    (Alpaca, Yahoo) o da date."""
    if isinstance(df.index, pd.DatetimeIndex):
        giorni = list(controlli.date_ny(df.index)) if df.index.tz is not None else [t.date() for t in df.index]
    else:
        giorni = [g.date() if isinstance(g, datetime) else g for g in df.index]
    col = {c: pd.to_numeric(df[c], errors="coerce").to_numpy(float) if c in df else np.full(len(df), d)
           for c, d in (("open", np.nan), ("close", np.nan), ("dividendo", 0.0), ("frazionamento", 1.0))}
    out = pd.DataFrame(col, index=pd.Index(giorni, dtype=object))
    return out[~out.index.duplicated(keep="last")].sort_index()


def simula_notte(prezzi: pd.DataFrame, fondo: str, quote: Mapping[date, float], costi: Costi, calendario: Sequence[date],
                 capitale: float = CAPITALE) -> RisultatoConto:
    """Il passo «notte» della forma B (`BANCO.md`, secondo allargamento): ogni giorno di borsa del `calendario`, (1) all'apertura il
    dividendo e il frazionamento del giorno a chi ha tenuto la notte, poi la vendita di tutto il fondo al prezzo dell'apertura (senza
    l'apertura si riprova il giorno dopo: `uscite_rimandate`); (2) alla chiusura, se `quote` ha una quota sopra zero per il giorno e il
    fondo non è più in mano, l'acquisto delle azioni intere della quota del valore del conto (tutto in contanti) al prezzo della chiusura
    (senza la chiusura niente acquisto: `senza_barra`). Ogni ordine paga metà scarto e slittamento sul valore più la commissione (`costi`).
    `prezzi`: open, close, dividendo, frazionamento per giorno (`prezzi_per_giorno`). Il risultato ha come `simula_conto` il valore alla
    chiusura (dopo l'acquisto), le esecuzioni e i costi, e in più `cassa`, `prestito` (zero: niente allo scoperto), `fine` (l'ultima sera)
    e `notti` (le notti saltate e le righe dei prezzi fuori dal calendario)."""
    cal = sorted(calendario)
    pr = prezzi_per_giorno(prezzi)
    righe = {g: tuple(x) for g, x in zip(pr.index, pr[["open", "close", "dividendo", "frazionamento"]].to_numpy(float))}
    s = costi.mezzo_scarto + costi.slittamento
    contanti, q, ultimo = float(capitale), 0.0, None
    valori, cassa, prestito, esecuzioni = [], {}, {}, []
    comm = scarto = div_tot = 0.0
    senza_barra = rimandate = in_mano = zero = 0

    def esegui(giorno, quantita, base, tipo, etichetta):
        nonlocal contanti, comm, scarto
        prezzo = base * (1 + s) if quantita > 0 else base * (1 - s)
        c = costi.commissione(quantita, prezzo)
        contanti -= quantita * prezzo + c
        comm += c
        scarto += abs(quantita) * abs(prezzo - base)
        esecuzioni.append({"giorno": giorno, "simbolo": fondo, "quantita": quantita, "prezzo": prezzo, "tipo": tipo, "commissione": c,
                           "scarto": abs(quantita) * abs(prezzo - base), "etichetta": etichetta})

    for g in cal:
        ap, ch, div, fr = righe.get(g, (np.nan, np.nan, 0.0, 1.0))
        if q:
            if np.isfinite(div) and div:
                contanti += q * div
                div_tot += q * div
            if np.isfinite(fr) and fr not in (0.0, 1.0):
                nuove = q * fr
                intere = float(np.trunc(round(nuove, 9)))
                if ultimo is not None:
                    ultimo /= fr
                    contanti += (nuove - intere) * ultimo
                q = intere
            if np.isfinite(ap) and ap > 0:
                if q:
                    esegui(g, -q, ap, "asta di apertura", "mattina")
                q = 0.0
            else:
                rimandate += 1
        if np.isfinite(ch) and ch > 0:
            ultimo = ch
        voluta = quote.get(g, 0.0)
        if voluta > 0:
            if q:
                in_mano += 1
            elif not (np.isfinite(ch) and ch > 0):
                senza_barra += 1
            else:
                n = int(voluta * contanti / ch)
                if n > 0:
                    esegui(g, float(n), ch, "asta di chiusura", "sera")
                    q = float(n)
                else:
                    zero += 1
        v = contanti + q * (ultimo or 0.0)
        valori.append(v)
        cassa[g] = contanti / v if v > 0 else 0.0
        prestito[g] = 0.0
    es = pd.DataFrame(esecuzioni, columns=["giorno", "simbolo", "quantita", "prezzo", "tipo", "commissione", "scarto", "etichetta"])
    r = RisultatoConto(valore=pd.Series(valori, index=pd.Index(cal, name="giorno"), name="valore", dtype=float), esecuzioni=es,
                       rifiutati=0, senza_barra=senza_barra, commissioni=comm, costo_scarto=scarto, dividendi=div_tot,
                       bloccati=[fondo] if q and cal and cal[-1] not in righe else [], uscite_rimandate=rimandate)
    r.cassa, r.prestito = cassa, prestito
    r.fine = {"giorno": cal[-1], "azioni": {fondo: q} if q else {}, "prezzi": {fondo: ultimo} if ultimo is not None else {}} if cal else {}
    r.notti = {"tenute": int((es["etichetta"] == "sera").sum()) if len(es) else 0, "ancora in mano": in_mano, "zero azioni": zero,
               "fuori dal calendario": len(set(pr.index) - set(cal))}
    return r


def prezzi_della_notte(p: Mapping[str, Any], dati: Dati, fondo: str) -> pd.DataFrame:
    """I prezzi del passo «notte»: le barre di Alpaca del fondo, o i dati in più che la scheda nomina (`prezzi`: apertura e chiusura,
    dividendo e frazionamento dove ci sono), già senza il periodo chiuso."""
    nome = p.get("prezzi")
    if nome is None:
        if fondo not in dati.barre:
            raise SystemExit(f"banco fermato: mancano le barre del fondo {fondo} della scheda")
        return prezzi_per_giorno(dati.barre[fondo])
    if nome not in dati.extra or not isinstance(dati.extra[nome], pd.DataFrame):
        raise SystemExit(f"banco fermato: mancano i prezzi «{nome}» che la scheda chiede per il passo «notte»")
    out = prezzi_per_giorno(dati.extra[nome])
    controlla_fino(out.index, f"i prezzi «{nome}»")
    return out


def notte_e_giorno(prezzi: pd.DataFrame, calendario: Sequence[date], giorni: Iterable[date]) -> pd.DataFrame:
    """Da leggere (passo «notte»), prima dei costi: per ogni giorno dei `giorni` la notte del fondo (dalla chiusura del giorno di borsa
    prima all'apertura, con il dividendo e il frazionamento del giorno) e la seduta (dall'apertura alla chiusura)."""
    pr = prezzi_per_giorno(prezzi)
    righe_pr = {g: tuple(x) for g, x in zip(pr.index, pr[["open", "close", "dividendo", "frazionamento"]].to_numpy(float))}
    cal = sorted(calendario)
    prima = dict(zip(cal[1:], cal[:-1]))
    righe = []
    for g in giorni:
        p0 = prima.get(g)
        if p0 not in righe_pr or g not in righe_pr:
            continue
        ch0 = righe_pr[p0][1]
        ap, ch, div, fr = righe_pr[g]
        if not all(np.isfinite(v) and v > 0 for v in (ch0, ap, ch)):
            continue
        fr = fr if np.isfinite(fr) and fr > 0 else 1.0
        div = div if np.isfinite(div) else 0.0
        righe.append((g, (ap * fr + div) / ch0 - 1, ch / ap - 1))
    return pd.DataFrame(righe, columns=["giorno", "notte", "seduta"]).set_index("giorno")


def simula_la_notte(prezzi: pd.DataFrame, fondo: str, calendario: Sequence[date]) -> Callable:
    """Per `conti`: il passo «notte» con la firma del simulatore (la «strategia» è la quota voluta per ogni giorno della decisione)."""
    def simula(barre, quote, costi, capitale=CAPITALE, **_):
        return simula_notte(prezzi, fondo, quote, costi[fondo], calendario, capitale)
    return simula


def conti(barre: Mapping[str, pd.DataFrame], fabbrica: Callable[[], tuple[Callable, dict]], base: Mapping[str, Costi],
          varianti=VARIANTI, frazionarie: bool = False, simula: Callable | None = None) -> dict:
    """Il conto per ogni variante di costo, con la parte in contanti, il prestito pagato e l'ultima sera (`con_la_cassa`, `con_la_fine`) e
    la chiusura del 31 dicembre pagando i costi d'uscita (`chiudi_alla_fine`). `fabbrica()` dà una strategia nuova e il suo registro.
    `simula` (facoltativo) prende il posto del simulatore con la stessa firma (il passo «notte»: `simula_la_notte`)."""
    simula = simula or con_la_cassa(con_la_fine(simula_conto))
    out, uscita, registri = {}, {}, {}
    for nome, fn in varianti:
        costi = {s: fn(base[s]) for s in barre}
        strategia_, registri[nome] = fabbrica()
        out[nome] = simula(dict(barre), strategia_, costi, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                           leva_massima=LEVA_PER_IL_CAMBIO, frazionarie=frazionarie)
        uscita[nome] = chiudi_alla_fine(out[nome], costi)
    return {"out": out, "uscita": uscita, "registri": registri}


def serie_del_conto(out: Mapping[str, Any], inizio: date, tassi: pd.Series) -> tuple[dict, dict]:
    """I rendimenti di ogni variante dal giorno `inizio` (il giorno della prima esecuzione): con i contanti a zero (da leggere) e
    con i contanti al tasso (l'esame)."""
    zero = {k: rendimenti(v.valore[v.valore.index >= inizio]) for k, v in out.items()}
    return zero, {k: con_i_contanti(zero[k], out[k].cassa, tassi) for k in zero}


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    fini: list[date]
    membri: dict[date, set[str]]
    prezzi: Callable[[list[str]], tuple[dict, dict, list[str]]]
    giorni: Callable[[], list[date]]
    spy: Callable[[date, date], pd.Series]


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    """Le barre (con dividendi e frazionamenti) e le chiusure rettificate di Alpaca con il simbolo di allora, come la prova 70; un errore
    passeggero di Alpaca ferma il programma prima di scrivere."""
    rimandati = scarica(list(simboli), TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — simbolo senza prezzi: si conta
            senza.append(f"{s} ({'errore passeggero di Alpaca' if s in rimandati else type(e).__name__})")
    passeggeri = [x for x in senza if "errore passeggero" in x]
    if passeggeri:
        raise SystemExit(f"banco fermato prima di scrivere: {len(passeggeri)} simboli senza prezzi per un errore passeggero di Alpaca "
                         f"({', '.join(passeggeri[:10])}). Rilanciare il lavoro.")
    return barre, rett, senza


def giorni_di_borsa() -> list[date]:
    """I giorni di borsa del calendario di Alpaca dal 2 novembre 2015 al 31 dicembre 2024, chiesti solo fino a lì."""
    try:
        cal = alpaca.calendario(CALENDARIO_DAL.isoformat(), FINO.isoformat())
    except Exception as e:                              # noqa: BLE001 — senza il calendario non si fa niente
        raise SystemExit(f"banco fermato: il calendario di Alpaca non è disponibile ({type(e).__name__}: {str(e)[:150]})") from e
    giorni = sorted(cal.index)
    if not giorni or giorni[0] > date(2015, 12, 31) or giorni[-1] < FINO - timedelta(days=5):
        raise SystemExit(f"banco fermato: il calendario di Alpaca non copre il 2015-2024 ({giorni[:1]} → {giorni[-1:]})")
    return giorni


def spy_dell_esame(dal: date, al: date) -> pd.Series:
    """Tenere lo SPY: lo SPY rettificato di Alpaca (`1Day_raw`), con le barre dal 2025 tolte prima della rettifica (`p070.spy_vero`)."""
    scarica([SPY])
    return spy_vero(dal, al)


def fonti_vere() -> Fonti:
    fini, membri = fine_mese()
    return Fonti(fini, membri, prezzi_veri, giorni_di_borsa, spy_dell_esame)


SPARISCE_FINTO = date(2020, 7, 15)       # l'ultima barra del titolo finto che sparisce
FRAZIONA_FINTO = date(2019, 6, 14)       # il frazionamento 2:1 del titolo finto T005
FONDI_FINTI = ("F1", "F2", "F3", "F4", "F5")


def calendario_finto() -> list[date]:
    return [d.date() for d in pd.bdate_range("2015-11-02", "2025-03-31") if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]


def fonti_finte(seme: int = 11, titoli: int = 130, fondi: Iterable[str] = ()) -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste, dal novembre 2015 al marzo 2025 (i mesi dal 2025 ci
    sono apposta: si devono togliere); `titoli` aziende finte (ogni mese 1 su 20 fuori dall'indice, a giro) più MANCA (nell'indice, senza
    prezzi) e SPARISCE (nell'indice fino a giugno 2020, le barre finiscono il 15 luglio 2020); T005 si fraziona 2:1 il 14 giugno 2019; lo
    SPY e cinque fondi F1-F5; più i `fondi` chiesti (il fondo di una scheda della forma B), ognuno con un suo seme (i prezzi degli altri
    non cambiano)."""
    rng = np.random.default_rng(seme)
    cal = calendario_finto()
    fini = [d for i, d in enumerate(cal) if (i + 1 == len(cal) or cal[i + 1].month != d.month) and date(2016, 1, 1) <= d <= FINO]
    nomi = [f"T{i:03d}" for i in range(titoli)]
    membri = {}
    for k, g in enumerate(fini):
        m = {s for i, s in enumerate(nomi) if (i + k) % 20 != 0} | {"MANCA"}
        membri[g] = m | ({"SPARISCE"} if g < SPARISCE_FINTO else set())
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal]).tz_localize("UTC")
    barre, rett = {}, {}
    for s in [*nomi, "SPARISCE", SPY, *FONDI_FINTI]:
        r = rng.normal(0.0003, 0.006 if s == SPY or s in FONDI_FINTI else 0.012, len(cal))
        rettificata = (20 + 80 * rng.random()) * np.exp(np.cumsum(r))
        fattore = np.where(np.array(cal) < FRAZIONA_FINTO, 2.0, 1.0) if s == "T005" else np.ones(len(cal))
        close = rettificata * fattore
        rapporto = np.concatenate([[1.0], fattore[:-1] / fattore[1:]])          # 2 il giorno del frazionamento: l'apertura è già divisa
        apertura = np.concatenate([[close[0]], close[:-1]]) / rapporto * (1 + rng.normal(0, 0.002, len(cal)))
        df = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003, "low": np.minimum(apertura, close) * 0.997,
                           "close": close, "dividendo": 0.0, "frazionamento": [2.0 if s == "T005" and d == FRAZIONA_FINTO else 1.0
                                                                                for d in cal]}, index=t)
        x = pd.Series(rettificata, index=pd.Index(cal, dtype=object))
        tieni = np.array([d <= SPARISCE_FINTO for d in cal]) if s == "SPARISCE" else np.ones(len(cal), dtype=bool)
        barre[s], rett[s] = df[tieni], x[tieni]
    for s in sorted(set(fondi) - set(barre)):
        r_f = np.random.default_rng(zlib.crc32(s.encode()))
        close = (20 + 80 * r_f.random()) * np.exp(np.cumsum(r_f.normal(0.0003, 0.008, len(cal))))
        apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + r_f.normal(0, 0.002, len(cal)))
        barre[s] = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003, "low": np.minimum(apertura, close) * 0.997,
                                 "close": close, "dividendo": 0.0, "frazionamento": 1.0}, index=t)
        rett[s] = pd.Series(close, index=pd.Index(cal, dtype=object))

    def prezzi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        dentro = [s for s in simboli if s in barre]
        return ({s: barre[s] for s in dentro}, {s: rett[s] for s in dentro},
                [f"{s} (FileNotFoundError)" for s in simboli if s not in barre])

    def spy(a: date, b: date) -> pd.Series:
        x = rett[SPY]
        return x[(x.index >= a) & (x.index <= min(b, FINO))].pct_change().dropna()
    return Fonti(fini, membri, prezzi, lambda: list(cal), spy)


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
        raise SystemExit(f"banco fermato: il tasso dei buoni del Tesoro (DTB3 di FRED) non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). L'esame vuole i contanti al tasso e lo Sharpe oltre i contanti (METODO.md, sezione 4): non "
                         "si fa senza. Rilanciare il lavoro quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


# --- il calcolo ------------------------------------------------------------------------------------------------------------------------
def idea_di(codice: str, segnali: Mapping[str, Idea] | None = None) -> Idea:
    dove = SEGNALI if segnali is None else segnali
    if codice not in dove:
        raise SystemExit(f"banco: l'idea {codice} non è registrata (registrate: {', '.join(sorted(dove)) or 'nessuna'})")
    return dove[codice]


def calcola(codice: str, finta: bool = False, segnali: Mapping[str, Idea] | None = None) -> dict:
    idea = idea_di(codice, segnali)
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima dei prezzi: senza FRED ci si ferma subito
    tassi_prova = tassi[[d < CHIUSO_DAL for d in tassi.index]]
    controlla_fino(tassi_prova.index, "il DTB3 della prova")
    f = fonti_finte(fondi=fondi_della_scheda(idea)) if finta else fonti_vere()
    return {**calcola_con(idea, f, tassi_prova, finta), "tassi": tassi, "tassi_prova": tassi_prova, "fonte_tassi": fonte_tassi,
            "codice": codice}


def fondi_della_scheda(idea: Idea) -> list[str]:
    """I fondi che la scheda nomina (il fondo della forma B, i fondi o la coppia della forma D): per la prova locale con dati finti, che ha
    i prezzi finti solo dello SPY, dei fondi F1-F5 e di quelli chiesti."""
    p = idea.parametri
    if idea.forma == "B":
        return [p.get("fondo", SPY)]
    if idea.forma == "D":
        return list(p.get("coppia") or p.get("fondi") or ())
    return []


def carica_prezzi(f: Fonti, simboli: Sequence[str], cal: Sequence[date]) -> tuple[dict, dict, list[str], int, int]:
    """I prezzi dei simboli, senza il periodo chiuso (tagliato appena letto e controllato) e solo nei giorni del calendario."""
    barre, rett, senza = f.prezzi(sorted(set(simboli)))
    barre, rett, tolte = senza_il_periodo_chiuso(barre, rett)
    barre, rett, fuori = nei_giorni(barre, rett, cal)
    return barre, rett, senza, tolte, fuori


def calcola_con(idea: Idea, f: Fonti, tassi: pd.Series, finta: bool = False) -> dict:
    """Il conto di un'idea con le fonti `f` e il DTB3 `tassi` (già senza il periodo chiuso)."""
    controlla_fino(tassi.index, "il DTB3")
    p, forma = idea.parametri, idea.forma
    letti = f.giorni()
    cal = sorted(d for d in letti if d <= FINO)
    tolte = len(letti) - len(cal)
    controlla_fino(cal, "il calendario")
    fini = sorted(g for g in f.fini if g <= FINO)
    controlla_fino(fini, "la composizione dell'indice")

    def membri_di(g: date) -> set[str]:
        return membri_al(g, fini, f.membri)
    decisioni = giorni_della_decisione(cal, p["passo"])
    if not decisioni:
        raise SystemExit("banco fermato: nessun giorno della decisione nel calendario")
    if forma in "ACE":
        simboli = sorted(set().union(*[membri_di(g) for g, _ in decisioni]) | {SPY} | set(p.get("simboli", ())))
    elif forma == "B":
        simboli = sorted({SPY, p.get("fondo", SPY)})     # lo SPY (l'esame e i segnali che lo leggono) e il fondo della scheda
    else:
        simboli = sorted(set(p.get("coppia") or p["fondi"]) | {SPY})
    barre, rett, senza, t, fuori_cal = carica_prezzi(f, simboli, cal)
    tolte += t
    extra, tolte_extra = taglia_extra(idea.carica(finta=finta, simboli=list(simboli)) if idea.carica else {})
    dati = Dati(cal, barre, rett, extra, membri_di)
    base_dati = {"forma": forma, "parametri": dict(p), "decisioni": decisioni, "giorni": len(cal), "calendario": (cal[0], cal[-1]),
                 "simboli": len(simboli), "senza": senza, "tolte": tolte, "tolte_extra": tolte_extra, "fuori_calendario": fuori_cal}
    dopo = dict(zip(cal, cal[1:]))
    verso = p.get("verso", 1)
    simula, fondo, prezzi_n = None, p.get("fondo", SPY), None
    asta = forma == "C" and p.get("ordini") == ASTA     # la forma C all'asta di chiusura (BANCO.md, 8 dicembre 2026)
    coppia = tuple(p["coppia"]) if forma == "D" and "coppia" in p else None
    vere: set[date] = set()                              # i giorni con la barra vera quando le altre sono «all'asta» (la coppia)
    if forma == "A":
        piano = piano_a(idea, dati, decisioni, membri_di)
        usati = set().union(*[set(a) | set(b) for a, b in piano["elenchi"].values()])
        sim = sorted(usati | {SPY})

        def fabbrica():
            return strategia_lunga_corta(piano["elenchi"]), {}
    elif forma == "B":
        piano = piano_b(idea, dati, decisioni)
        if fondo not in barre:
            raise SystemExit(f"banco fermato: mancano le barre del fondo {fondo} della scheda")
        sim = sorted({SPY, fondo})
        if p["passo"] == NOTTE:                          # comprato all'asta di chiusura, venduto all'asta di apertura dopo
            prezzi_n = prezzi_della_notte(p, dati, fondo)
            simula = simula_la_notte(prezzi_n, fondo, cal)

            def fabbrica():
                return dict(piano["quote"]), {}
        elif p.get("quota") == VARIABILE:

            def fabbrica():
                return strategia_quota(piano["quote"], piano["soglie"], fondo), {}
        else:

            def fabbrica():
                return strategia_dentro_fuori(piano["stati"], fondo, p.get("quota", QUOTA_INVESTITA)), {}
    elif forma == "C":
        eventi = list(idea.funzione(dati.vista(FINO), p) or [])
        if p["universo"] is None:                        # titoli fuori dall'S&P 500: i loro prezzi in più
            altri = sorted({ev.simbolo for ev in eventi} - set(simboli))
            if altri:
                b2, r2, s2, t2, c2 = carica_prezzi(f, altri, cal)
                barre, rett = {**barre, **b2}, {**rett, **r2}
                base_dati.update(senza=senza + s2, tolte=base_dati["tolte"] + t2, fuori_calendario=fuori_cal + c2,
                                 simboli=base_dati["simboli"] + len(altri))
        pronti, conti_c = programma_eventi(eventi, cal, p["giorni"], membri_di, p["universo"], barre, verso, asta=asta)
        piano = {"pronti": pronti, "conti": conti_c, "eventi": len(eventi)}
        sim = sorted({x.simbolo for v in pronti.values() for x in v} | {SPY})

        def fabbrica():
            registro: dict = {}
            return strategia_eventi(pronti, dopo, registro), registro
    elif forma == "E":
        coppie = list(idea.funzione(dati.vista(FINO), p) or [])
        pronti, conti_e = programma_coppie(coppie, cal, barre)
        piano = {"pronti": pronti, "conti": conti_e, "eventi": len(coppie)}
        sim = sorted({x for v in pronti.values() for pr in v for x in (pr.simbolo, pr.copertura)} | {SPY})

        def fabbrica():
            registro: dict = {}
            return strategia_eventi(pronti, dopo, registro, quota=p["quota"], massimo=p["massimo"], condivisa=""), registro
    elif coppia:
        mancano = [s for s in coppia if s not in barre]
        if mancano:
            raise SystemExit(f"banco fermato: mancano le barre dei fondi della coppia ({', '.join(mancano)})")
        piano = piano_coppia(p, cal, decisioni, barre)
        sim = sorted(set(coppia) | {SPY})
        vere = {piano["ingresso"][1]}

        def fabbrica():
            registro: dict = {}
            return strategia_coppia(*coppia, piano["ingresso"][0], piano["vigilie"], piano["prezzi"], registro), registro
    else:
        piano = piano_d(idea, dati, decisioni)
        sim = sorted(set(p["fondi"]) | {SPY})

        def fabbrica():
            return strategia_ai_pesi(piano["piani"]), {}
    base_dati["piano"] = piano
    if SPY not in barre:
        raise SystemExit("banco fermato: mancano le barre dello SPY")
    b = {s: barre[s] for s in sim if s in barre}
    if asta or coppia:                                   # gli ordini all'asta di chiusura, come la prova 73
        b = {s: all_asta(x, vere) for s, x in b.items()}
    base_dati["asta"] = bool(asta or coppia)
    base = costi_base(b)               # decidono sempre i costi del banco, anche per il passo «notte» (BANCO.md, precisazione dell'8 dic)
    cc = conti(b, fabbrica, base, simula=simula)
    out = cc["out"]
    controlla_fino(out["costi"].valore.index, "il conto")
    if out["costi"].esecuzioni.empty:
        return {**base_dati, "g": None, "out": out}
    inizio = out["costi"].esecuzioni["giorno"].min()    # dalla prima esecuzione, come le prove 13 e 70 (revisione del 7 dic 2026)
    zero, g = serie_del_conto(out, inizio, tassi)
    spy_g = f.spy(g["costi"].index.min(), g["costi"].index.max())
    controlla_fino(spy_g.index, "lo SPY")
    c = {**base_dati, "g": g, "zero": zero, "out": out, "uscita": cc["uscita"], "registri": cc["registri"], "spy": spy_g,
         "prestito": {k: float(sum(v.prestito.values())) for k, v in out.items()}, "fine": out["costi"].valore.index[-1],
         "inizio": inizio, "base": base}
    if forma == "A":
        spy_r = f.spy(decisioni[0][0], FINO)
        controlla_fino(spy_r.index, "lo SPY")
        fr = conti(b, lambda: (strategia_frazionaria(piano["elenchi"]), {}), base, VARIANTI[:2], frazionarie=True)
        controlla_fino(fr["out"]["costi"].valore.index, "il conto con le frazioni")
        _, g_fr = serie_del_conto(fr["out"], inizio, tassi)
        arr = arrotondamento(piano["elenchi"], b, out["costi"].valore)
        c.update(frazioni={"g": g_fr, "out": fr["out"], "uscita": fr["uscita"]}, arrotondamento=arr, lati_storti=lati_storti(arr),
                 lati=lati_a(piano["elenchi"], decisioni, rett, spy_r))
    elif forma in "CE":
        c["lati"] = lati_eventi(cc["registri"]["costi"].get("eseguiti", []), barre, rett, alla_chiusura=asta)
        c["barre"] = barre                               # per i controlli dei dati dei lotti (I149: il dividendo nelle barre)
    elif coppia:
        c["lati"] = lati_coppia(piano["riporti"], piano["ingresso"][0], rett, *coppia)
    elif forma == "D":
        c["lati"] = lati_d(piano["scelti"], decisioni, rett, p["fondi"])
    elif forma == "B":
        c["fondo"] = fondo
        if fondo != SPY:                                 # da leggere: il fondo oltre i contanti nei giorni dentro e fuori
            x = rett[fondo].reindex(pd.Index(cal, dtype=object)).dropna()
            r = (x / x.shift(1) - 1).reindex(g["costi"].index).dropna()
            c["fondo_o"] = oltre_i_contanti(r, tassi) if len(r) else r
        if prezzi_n is not None:
            c["notte"] = {"registro": dict(out["costi"].notti), "lati": notte_e_giorno(prezzi_n, cal, g["costi"].index),
                          "prezzi": p.get("prezzi") or f"barre di Alpaca di {fondo}"}
            if p.get("costi"):                           # da leggere, non decide: con i costi d'asta della scheda (e doppi)
                asta = {**base, fondo: replace(base[fondo], **dict(p["costi"]))}
                m = conti(b, fabbrica, asta, VARIANTI[:2], simula=simula)
                _, gm = serie_del_conto(m["out"], inizio, tassi)
                c["notte"]["asta"] = {"g": gm, "out": m["out"], "costi": asta[fondo], "sr": sr(oltre_i_contanti(gm["costi"], tassi))}
    return c


# --- le letture accanto (senza costi) ----------------------------------------------------------------------------------------------------
def _prossime(decisioni: Sequence[tuple[date, date]]) -> dict[date, date]:
    """Il giorno della decisione dopo di ogni decisione (per l'ultima, il 31 dicembre 2024): il periodo tenuto."""
    g = [x for x, _ in decisioni]
    return {a: b for a, b in zip(g, [*g[1:], FINO])}


def lati_a(elenchi: Mapping[date, tuple[list[str], list[str]]], decisioni: Sequence[tuple[date, date]], rett: Mapping[str, pd.Series],
           spy_r: pd.Series) -> list[tuple[date, float, float, float]]:
    """Forma A, da leggere: per ogni periodo con le posizioni (giorno di arrivo, comprati, venduti, SPY), il guadagno medio a pesi uguali
    da chiusura a chiusura fino alla decisione dopo, prima dei costi."""
    prossima = _prossime(decisioni)
    coppie = [(g, prossima[g]) for g, (a, _) in elenchi.items() if a and g in prossima]
    spy_m = mesi_dello_spy(spy_r, coppie)
    out = []
    for g, g1 in coppie:
        comprati, venduti = elenchi[g]
        rit = {s: ritorno(rett[s], g, g1) for s in [*comprati, *venduti]}
        out.append((g1, media(comprati, rit), media(venduti, rit), spy_m[g1]))
    return out


def lati_eventi(eseguiti: Iterable[Mapping], barre: Mapping[str, pd.DataFrame], rett: Mapping[str, pd.Series],
                alla_chiusura: bool = False) -> dict:
    """Forme C ed E, da leggere: per ogni evento (o coppia) entrato il lato del titolo (con il suo verso) e quello della copertura (con il
    verso opposto), dall'apertura dell'ingresso all'apertura dell'uscita (alla chiusura del 31 dicembre se ancora aperto), con le
    aperture e le chiusure rettificate (`p058.prezzi_rettificati`), prima dei costi. Con `alla_chiusura` (la forma C all'asta) dalla
    chiusura dell'ingresso alla chiusura dell'uscita."""
    cache: dict[str, tuple[dict, dict]] = {}

    def prezzi(s):
        if s not in cache:
            cache[s] = prezzi_rettificati(barre.get(s), rett.get(s, pd.Series(dtype=float)))
        return cache[s]
    righe, senza = [], 0
    for ev in eseguiti:
        (a_t, c_t), (a_s, c_s) = prezzi(ev["simbolo"]), prezzi(ev["copertura"])
        if alla_chiusura:
            a_t, a_s = c_t, c_s
        g0, g1 = ev["ingresso"], ev["uscita"]
        t0, s0 = a_t.get(g0), a_s.get(g0)
        t1, s1 = (a_t.get(g1), a_s.get(g1)) if g1 is not None else (c_t.get(FINO), c_s.get(FINO))
        if None in (t0, s0, t1, s1):
            senza += 1
            continue
        righe.append((g0, ev["verso"] * (t1 / t0 - 1), -ev["verso"] * (s1 / s0 - 1)))
    return {"righe": righe, "senza": senza}


def lati_d(scelti: Mapping[date, list[str]], decisioni: Sequence[tuple[date, date]], rett: Mapping[str, pd.Series],
           fondi: Sequence[str]) -> list[tuple[date, float, float]]:
    """Forma D, da leggere: per ogni mese con i fondi scelti (giorno di arrivo, scelti, tutti), il guadagno medio a pesi uguali da
    chiusura a chiusura fino alla decisione dopo, prima dei costi."""
    prossima = _prossime(decisioni)
    out = []
    for g, sc in scelti.items():
        g1 = prossima[g]
        rit = {s: ritorno(rett[s], g, g1) for s in fondi if s in rett and len(rett[s].loc[g:g1]) > 0}
        if not all(s in rit for s in sc):
            continue
        out.append((g1, float(np.mean([rit[s] for s in sc])), float(np.mean(list(rit.values())))))
    return out


def lati_coppia(riporti: Sequence[date], ingresso: date, rett: Mapping[str, pd.Series], comprato: str, venduto: str
                ) -> dict:
    """Forma D con la coppia fissa, da leggere: per ogni mese (dalla chiusura del giorno della decisione dell'ingresso, poi da un riporto
    al dopo, l'ultimo fino al 31 dicembre 2024) il guadagno del fondo comprato e di quello venduto da chiusura a chiusura, con le chiusure
    rettificate (`p028.ritorno`), prima dei costi; i mesi senza una delle quattro chiusure si contano."""
    punti = [ingresso, *[g for g in riporti if g > ingresso], FINO]
    righe, senza = [], 0
    for g0, g1 in zip(punti, punti[1:]):
        ok = all(s in rett and g0 in rett[s].index and g1 in rett[s].index and np.isfinite(rett[s].loc[g0])
                 and np.isfinite(rett[s].loc[g1]) for s in (comprato, venduto))
        if not ok or g1 <= g0:
            senza += 1
            continue
        righe.append((g1, ritorno(rett[comprato], g0, g1), ritorno(rett[venduto], g0, g1)))
    return {"righe": righe, "senza": senza}


# --- lo Sharpe corretto contato come le crypto: in `stock/simulatore/conto_crypto.py` dall'8 dicembre 2026 (decide) ----------------
from stock.simulatore.conto_crypto import come_le_crypto, rapporto_robusto, varianza_lunga  # noqa: E402,F401  (chi li usa da qui)


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def chiavi_b(parametri: Mapping[str, Any] | None) -> set[str]:
    """Gli allargamenti della forma B che un'idea usa («fondo», «variabile», «notte»)."""
    p = parametri or {}
    return ({"fondo"} if p.get("fondo", SPY) != SPY else set()) | ({"variabile"} if p.get("quota") == VARIABILE else set()) | (
        {"notte"} if p.get("passo") == NOTTE else set())


def testo_dentro_o_fuori(parametri: Mapping[str, Any] | None = None) -> str:
    """Il testo comune della forma B «dentro o fuori», adattato agli allargamenti che l'idea usa (revisione separata dei lotti 3-5, 8
    dicembre 2026): senza allargamenti quello di sempre; con un fondo, il fondo al posto dello SPY; con la quota «variabile» senza le
    regole degli ordini della quota fissa (le dà il suo allargamento); con il passo «notte» solo la frase sul segnale e sul None."""
    p = parametri or {}
    k = chiavi_b(p)
    if not k:
        return TESTO_B
    if "notte" in k:
        return SEGNALE_B
    fondo = p.get("fondo", SPY)
    nome, in_nome, letti = ("lo SPY", "nello SPY", "lo SPY") if fondo == SPY else (fondo, f"in {fondo}", f"lo SPY e {fondo}")
    if "variabile" in k:
        return (f"{SEGNALE_B} Gli ordini, la quota del conto {in_nome} e i contanti sono quelli della quota che cambia con il segnale (qui "
                f"sotto). Da leggere: {letti} oltre i contanti nei giorni dentro e fuori (dentro: {nome} in mano alla chiusura prima).")
    quota = p.get("quota", QUOTA_INVESTITA)
    return (f"{SEGNALE_B} Acceso e senza {nome}: comprate le azioni intere di {nome} per il {quota:.0%} del valore del conto alla chiusura "
            f"della decisione (`verso_pesi`); acceso e già dentro: niente (le azioni si tengono e il peso si muove con il prezzo, senza "
            f"ribilanciare); spento: venduto tutto. Ordini solo ai cambi, all'apertura del giorno di borsa dopo. Il resto del conto e i "
            f"giorni fuori rendono il tasso dei buoni. Da leggere: {letti} oltre i contanti nei giorni dentro e fuori (dentro: più di metà "
            f"del conto {in_nome} alla chiusura prima).")


def ambiguita_di(forma: str, parametri: Mapping[str, Any] | None = None) -> list[str]:
    """Le chiusure dei punti aperti della forma; per la forma B il testo comune adattato e quelle degli allargamenti che l'idea usa (dai
    suoi parametri); per le forme C e D allargate (8 dicembre 2026) i testi che cambiano al posto di quelli della forma."""
    out = [testo for forme, testo in AMBIGUITA if forma in forme]
    if forma == "B":
        k = chiavi_b(parametri)
        out = [testo_dentro_o_fuori(parametri) if testo is TESTO_B else testo for testo in out]
        out += [testo for chiave, testo in AMBIGUITA_B if chiave in k]
    k = chiavi_cd(forma, parametri)
    if "asta" in k:                                      # la forma C all'asta di chiusura (BANCO.md, 8 dicembre 2026)
        cambia = {id(TESTO_C_INGRESSO): TESTO_C_INGRESSO_ASTA, id(TESTO_C_DA_SOLI): TESTO_C_DA_SOLI_ASTA}
        out = [cambia.get(id(testo), testo) for testo in out] + [TESTO_C_ASTA]
    if k & {"variabile", "coppia"}:                      # la forma D allargata (BANCO.md, 8 dicembre 2026)
        nuovo = TESTO_D_COPPIA if "coppia" in k else TESTO_D_VARIABILE
        out = [nuovo if testo is TESTO_D else testo for testo in out]
    esecuzione = testo_esecuzione(forma, parametri)
    return [esecuzione if testo is TESTO_ESECUZIONE else testo for testo in out]


def testo_esecuzione(forma: str, parametri: Mapping[str, Any] | None = None) -> str:
    """Il testo comune «L'esecuzione», con il rimando all'allargamento quando gli ordini non vanno all'apertura (la forma C all'asta, la
    coppia fissa, il passo «notte»): così i risultati non hanno due descrizioni che si contraddicono (revisione del banco, 8 dicembre
    2026). Senza allargamenti, il testo di sempre."""
    chiavi = chiavi_cd(forma, parametri) | (chiavi_b(parametri) if forma == "B" else set())
    return TESTO_ESECUZIONE + "".join(RIMANDI_ESECUZIONE[x] for x in ("asta", "coppia", "notte") if x in chiavi)


def chiavi_cd(forma: str, parametri: Mapping[str, Any] | None) -> set[str]:
    """Gli allargamenti delle forme C e D che un'idea usa (`BANCO.md`, 8 dicembre 2026): «asta» (la forma C all'asta di chiusura),
    «variabile» (la forma D con k dal segnale), «coppia» (la forma D con la coppia fissa)."""
    p = parametri or {}
    if forma == "C":
        return {"asta"} if p.get("ordini") == ASTA else set()
    if forma == "D":
        return ({"coppia"} if "coppia" in p else set()) | ({"variabile"} if p.get("k") == VARIABILE else set())
    return set()


def righe_dei_lotti(funzione: str, codice: str, *altro: Any) -> list[str]:
    """Le righe di un'idea scritte nel suo file `banco_lotto*.py` (la funzione `funzione(codice, ...)` del file, se caricato e se ce l'ha):
    le ambiguità della scheda (`ambiguita_di`), le letture accanto (`righe_accanto`) e le righe accanto all'esito (`righe_esito`)."""
    from pathlib import Path
    out: list[str] = []
    for p in sorted(Path(__file__).resolve().parent.glob("banco_lotto*.py")):
        m = sys.modules.get(f"stock.prove.{p.stem}")
        if m is not None and hasattr(m, funzione):
            out += list(getattr(m, funzione)(codice, *altro))
    return out


def ambiguita_idea(codice: str) -> list[str]:
    """Le ambiguità della scheda di un'idea, scritte nel suo file `banco_lotto*.py` (funzione `ambiguita_di(codice)`), se caricato."""
    return righe_dei_lotti("ambiguita_di", codice)


def esame_dal(c: dict, tutte_o: Mapping[str, pd.Series], dal: date) -> dict | None:
    """Da leggere, non decide: l'esame da sola (`p059.esame_da_sola`, come quello vero) rifatto sui soli giorni dal `dal`, per esempio
    quelli in cui un dato della scheda era pubblicato davvero; None con meno di 60 giorni."""
    g = {k: v[v.index >= dal] for k, v in c["g"].items()}
    if len(g["costi"]) < 60:
        return None
    return esame_da_sola(g, c["spy"][c["spy"].index >= dal], tutte_o, c["tassi_prova"], TRIMESTRI_DAL, CHIUSO_DAL)


def corretto_di(e: dict) -> str:
    """La condizione (2) di un esame in parole: dall'11 dicembre 2026 la probabilità di battere lo SPY che decide, con lo Sharpe
    corretto come le crypto e quello di prima accanto (un esame calcolato prima mostra quello che aveva)."""
    cr, cs = e.get("crypto"), e.get("contro_spy")
    if not cr:
        return f"{e['ast']['sharpe_corretto']:.2f}"
    crypto = f"{cr['conti']['20 giorni']['probabilita']:.2f} come le crypto (prima {e['ast']['sharpe_corretto']:.2f})"
    if not cs:
        return crypto
    return f"probabilità di battere lo SPY {cs['probabilita']:.2f}, che decide (corretto {crypto})"


def riga_esame(e: dict) -> str:
    """Un esame da sola in una riga: le quattro condizioni e l'esito."""
    return (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY sugli stessi giorni; "
            f"Sharpe corretto {corretto_di(e)}; con i costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri in guadagno "
            f"{sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) → {esito(e['passa'])}")


def per_evento(x: np.ndarray) -> str:
    if len(x) == 0:
        return "nessun evento"
    return f"{x.mean():+.2%} per evento (t {t_di(x):.2f}), positivi {(x > 0).mean():.0%} su {len(x)}"


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se l'idea non ha mai una posizione."""
    d, piano, forma = c["decisioni"], c["piano"], c["forma"]
    senza = c["senza"]
    out = [(f"* Decisioni {len(d)} ({d[0][0]} → {d[-1][0]}, passo {c['parametri']['passo']}); giorni di borsa {c['giorni']} (dal "
            f"{c['calendario'][0]} al {c['calendario'][1]}); simboli chiesti {c['simboli']}, senza prezzi {len(senza)}"
            + (f" ({', '.join(senza[:10])}{'…' if len(senza) > 10 else ''})" if senza else "")
            + f". **Righe del periodo chiuso tolte appena lette** (barre, chiusure e giorni dal 1° gennaio 2025): {c['tolte']}; dei dati in "
            f"più della scheda: {c['tolte_extra']}. Righe di giorni fuori dal calendario tolte: {c['fuori_calendario']}.")]
    if forma == "A":
        cont = pd.DataFrame([(g.year, *x) for g, *x in piano["conteggi"]], columns=["anno", "membri", *FUORI_A, "con_il_segnale"])
        per = cont.groupby("anno").mean()
        vuoti = [g for g, (a, _) in piano["elenchi"].items() if not a]
        out += [(f"* Periodi senza posizioni (meno di {MINIMO_A} titoli con il segnale, o con «gruppi» un lato vuoto): {len(vuoti)}"
                 + (f" ({', '.join(map(str, vuoti[:12]))}{'…' if len(vuoti) > 12 else ''})" if vuoti else "") + "."),
                "* **I membri, per anno** (media per decisione): " + "; ".join(
                    f"{y}: membri {x.membri:.0f}, senza prezzi {x['senza prezzi']:.1f}, senza la chiusura "
                    f"{x['senza la chiusura della decisione']:.1f}, "
                    f"senza il segnale {x['senza il segnale']:.1f}, con il segnale {x.con_il_segnale:.0f}" for y, x in per.iterrows()) + "."]
    elif forma == "B":
        st = piano["stati"]
        cambi = sum(1 for a, b in zip([False, *st.values()], st.values()) if a != b)
        out.append(f"* Decisioni con il segnale acceso {sum(st.values())}, spento {len(st) - sum(st.values())} (di cui senza il segnale "
                   f"{piano['senza_segnale']}); cambi di stato {cambi}.")
        k = chiavi_b(c["parametri"])
        if k:
            q = [v for v in piano["quote"].values() if v > 0]
            out.append(f"* **Gli allargamenti della forma B**: fondo {c['parametri'].get('fondo', SPY)}; il segnale letto alla "
                       f"{piano['segnale_letto']}"
                       + (f"; quota voluta quando acceso in media {np.mean(q):.1%} (da {min(q):.1%} a {max(q):.1%}); quote oltre il 98% "
                          f"ridotte {piano['ridotte']}" if "variabile" in k and q else "") + ".")
    elif forma in "CE":
        pr = sum(len(v) for v in piano["pronti"].values())
        out.append(f"* {'Eventi' if forma == 'C' else 'Coppie'} della scheda {piano['eventi']}; tolti prima del conto: "
                   + ", ".join(f"{k} {v}" for k, v in piano["conti"].items()) + f"; pronti per il conto {pr}.")
    elif "coppia" in c["parametri"]:
        a, b = c["parametri"]["coppia"]
        r = piano["riporti"]
        out.append(f"* **La coppia fissa** ({a} comprato, {b} venduto): l'ingresso deciso alla chiusura del {piano['ingresso'][0]}, "
                   f"all'apertura del {piano['ingresso'][1]}; riporti a metà all'asta di chiusura dell'ultimo giorno di borsa del mese "
                   f"{len(r)}" + (f" (dal {r[0]} al {r[-1]})" if r else "") + f"; di cui senza la chiusura di un fondo quel giorno "
                   f"{len(piano['senza_chiusura'])}.")
    else:
        sc = Counter(s for v in piano["scelti"].values() for s in v)
        out.append(f"* Mesi in contanti (un fondo senza il segnale o senza la chiusura): {len(piano['mancanti'])}; mesi con i fondi "
                   f"{len(piano['scelti'])}; quante volte è stato scelto ogni fondo: "
                   + ", ".join(f"{s} {sc.get(s, 0)}" for s in sorted(c["parametri"]["fondi"])) + ".")
        if c["parametri"].get("k") == VARIABILE:
            quanti = Counter(len(v) for v in piano["scelti"].values())
            out.append(f"* **Il numero dei fondi dal segnale** (k «variabile»): mesi in contanti senza un elenco dal segnale "
                       f"{len(piano['senza_elenco'])}, con un fondo senza la chiusura del giorno {len(piano['senza_chiusura'])}; mesi per "
                       "numero di fondi: " + (", ".join(f"{n} fondi {quanti[n]}" for n in sorted(quanti)) or "nessuno") + ".")
    return out


def righe_del_conto(c: dict) -> list[str]:
    r = c["out"]["costi"]
    out = [(f"* Ordini eseguiti {len(r.esecuzioni)}; senza barra {r.senza_barra}; rifiutati per il limite di margine {r.rifiutati}; "
            f"chiusi all'ultimo prezzo perché spariti dal listino {len(r.liquidati)}; uscite rimandate {r.uscite_rimandate}; rimasti in "
            f"mano {', '.join(r.bloccati) or 'nessuno'}. Chiusura di tutto il {c['fine']}.")]
    if c.get("notte"):
        n = c["notte"]["registro"]
        out.append(f"* **Le notti** (passo «notte», prezzi: {c['notte']['prezzi']}): tenute {n['tenute']}; non comprate perché il fondo era "
                   f"ancora in mano (vendita senza l'apertura) {n['ancora in mano']}; senza la chiusura del giorno {r.senza_barra}; zero "
                   f"azioni {n['zero azioni']}; vendite rimandate {r.uscite_rimandate}; righe dei prezzi fuori dal calendario "
                   f"{n['fuori dal calendario']}; dividendi incassati {r.dividendi:,.0f} dollari. Ogni ordine d'asta si esegue (nessun ordine "
                   "non eseguito: un limite della prova).")
    if c.get("asta"):
        out.append("* **All'asta di chiusura** (`BANCO.md`, allargamento dell'8 dicembre 2026): ogni ordine all'asta di chiusura si esegue al "
                   "prezzo di chiusura con metà scarto e slittamento del banco (nessun ordine d'asta non eseguito: un limite della prova).")
    if "coppia" in c["parametri"]:
        reg = c["registri"]["costi"]
        out.append(f"* **La coppia nel conto**: riporti a metà mandati {reg.get('riporti a metà', 0)}; saltati senza la chiusura di un "
                   f"fondo {reg.get('senza la chiusura del giorno', 0)}; dividendi netti incassati {r.dividendi:,.0f} dollari (pagati dal "
                   "venduto compresi).")
    if c["forma"] in "CE":
        reg = c["registri"]["costi"]
        aperti = pd.Series(reg.get("aperti", {}), dtype=float)
        aperti = aperti[aperti.index >= c["inizio"]] if len(aperti) else aperti
        out.append(f"* **{'Gli eventi' if c['forma'] == 'C' else 'Le coppie'} nel conto**: entrati " + f"{len(reg.get('eseguiti', []))}; "
                   + ", ".join(f"{k} {reg.get(k, 0)}" for k in CONTATORI_C)
                   + (f"; eventi aperti alla chiusura in media {aperti.mean():.1f}, al massimo {aperti.max():.0f}" if len(aperti) else "")
                   + ".")
    return out


def righe_lati(c: dict, e: dict) -> list[str]:
    forma = c["forma"]
    if forma == "A":
        if not c["lati"]:
            return ["* **I due lati**: nessun periodo con le posizioni."]
        x = np.array([(a, b, s) for _, a, b, s in c["lati"]], dtype=float)
        mensile = c["parametri"]["passo"] == "mese"

        def mt(v):                                                   # «al mese» solo con il passo mensile
            t = media_t(v)
            return t if mensile else t.replace("al mese", "al periodo").replace("mesi positivi", "periodi positivi")
        unita = "al mese" if mensile else "al periodo"
        out = [f"* **Comprati meno venduti, il periodo dopo, prima dei costi: {mt(x[:, 0] - x[:, 1])}**."]
        for nome, v in (("Il lato comprato", x[:, 0]), ("Il lato venduto (il guadagno delle azioni vendute: il conto ne perde la metà)",
                                                         x[:, 1])):
            r = contro_lo_spy(v, x[:, 2])
            out.append(f"* **{nome}**: {mt(v)}; lo SPY negli stessi periodi {x[:, 2].mean():+.2%}; **meno lo SPY "
                       f"{mt(r['diff'])}**; beta {r['beta']:.2f}, alfa {r['alfa']:+.2%} {unita} (t {r['t_alfa']:.2f}).")
        return out
    if forma == "B":
        return righe_lati_b(c, e)
    if forma in "CE":
        lc = c["lati"]
        x = np.array([(a, b) for _, a, b in lc["righe"]], dtype=float).reshape(-1, 2)
        nomi = ("Il titolo e lo SPY da soli", "il lato del titolo", "il lato dello SPY") if forma == "C" else (
            "Le due azioni della coppia da sole", "l'azione comprata", "l'azione venduta")
        quando = ("dalla chiusura dell'ingresso alla chiusura dell'uscita" if c.get("asta") else
                  "dall'apertura dell'ingresso all'apertura dell'uscita")
        return [(f"* **{nomi[0]}** (prima dei costi, {quando}; senza un prezzo "
                 f"{lc['senza']}): {nomi[1]} {per_evento(x[:, 0])}; {nomi[2]} {per_evento(x[:, 1])}; **tutti e due "
                 f"{per_evento(x[:, 0] + x[:, 1])}**.")]
    if "coppia" in c["parametri"]:
        a, b = c["parametri"]["coppia"]
        x = np.array([(ra, rb) for _, ra, rb in c["lati"]["righe"]], dtype=float).reshape(-1, 2)
        return [(f"* **I due fondi della coppia da soli** (mese per mese da chiusura a chiusura, chiusure rettificate, prima dei costi; mesi "
                 f"senza un prezzo {c['lati']['senza']}): {a} {media_t(x[:, 0])}; {b} {media_t(x[:, 1])}; **{a} meno {b} "
                 f"{media_t(x[:, 0] - x[:, 1])}** (il conto ne prende la metà, più i contanti al tasso).")]
    x = np.array([(a, b) for _, a, b in c["lati"]], dtype=float).reshape(-1, 2)
    return [f"* **I fondi scelti meno tutti i fondi dell'elenco** (il mese dopo, a pesi uguali, prima dei costi): {media_t(x[:, 0] - x[:, 1])}"
            f"; i scelti da soli {media_t(x[:, 0])}."]


def _annuo_t(x: pd.Series | np.ndarray) -> str:
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    return f"{x.mean() * 252:+.1%} l'anno (t {t_di(x):.2f}, {len(x)} giorni)" if len(x) > 2 else f"{len(x)} giorni"


def righe_lati_b(c: dict, e: dict) -> list[str]:
    """Forma B, da leggere: lo SPY (e il fondo della scheda) nei giorni dentro e fuori; con il passo «notte», la notte e la seduta del
    fondo e, se la scheda fissa i costi d'asta, lo Sharpe con quelli di un ordine a mercato del banco."""
    go, spo = e["go"]["costi"], e["spy_o"]
    p = c["parametri"]
    k = chiavi_b(p)
    fondo = c.get("fondo", p.get("fondo", SPY))
    strategia = f"La strategia oltre i contanti, con i costi: {go.mean() * 252:+.1%} l'anno."
    if c.get("notte"):
        ns = c["notte"]["lati"]
        out = [(f"* **La notte e la seduta di {fondo}** (prima dei costi, prezzi: {c['notte']['prezzi']}; i giorni dell'esame): la notte "
                f"(dalla chiusura all'apertura dopo, con i dividendi) {_annuo_t(ns['notte'])}; la seduta (dall'apertura alla chiusura) "
                f"{_annuo_t(ns['seduta'])}; tutto il giorno {_annuo_t((1 + ns['notte']) * (1 + ns['seduta']) - 1)}. {strategia}")]
        a = c["notte"].get("asta")
        if a:
            k_b = c.get("base", {}).get(fondo)
            banco_pb = f" (invece di {(k_b.mezzo_scarto + k_b.slittamento) * 1e4:.1f} del banco, che decidono)" if k_b else ""
            out.append(f"* **Con i costi d'asta della scheda** (da leggere, non decide: `BANCO.md`, precisazione dell'8 dicembre 2026; metà "
                       f"scarto {a['costi'].mezzo_scarto * 1e4:.1f} e slittamento {a['costi'].slittamento * 1e4:.1f} punti base per "
                       f"ordine{banco_pb}): Sharpe oltre i contanti {a['sr']:.2f}"
                       + (f"; l'esame da sola con questi costi: {riga_esame(a['esame'])}" if a.get("esame") else "")
                       + (f"; la miscela con questi costi: {'entrerebbe' if a['miscela']['entra'] else 'non entrerebbe'}"
                          if a.get("miscela") else "") + ".")
        return out
    cassa = pd.Series(c["out"]["costi"].cassa, dtype=float).sort_index()
    investito = (1 - cassa).shift(1).reindex(spo.index)
    dentro = investito > (1e-9 if "variabile" in k else 0.5)

    def parti(serie: pd.Series, nome_serie: str) -> list[str]:
        out = []
        for nome, msk in (("dentro", dentro), ("fuori", ~dentro)):
            x = serie.reindex(spo.index)[msk.to_numpy()].dropna()
            out.append(f"{nome} {len(x)} giorni, {nome_serie} oltre i contanti {x.mean() * 252:+.1%} l'anno (t {t_di(x.to_numpy()):.2f})"
                       if len(x) > 2 else f"{nome} {len(x)} giorni")
        return out
    if not k:
        return [f"* **Lo SPY nei giorni dentro e fuori** (dentro: più di metà del conto nello SPY alla chiusura prima; prima dei costi): "
                + "; ".join(parti(spo, "SPY")) + f". {strategia}"]
    regola = f"{fondo} in mano alla chiusura prima" if "variabile" in k else f"più di metà del conto in {fondo} alla chiusura prima"
    righe = ["; ".join(parti(spo, "SPY"))]
    if fondo != SPY and c.get("fondo_o") is not None:
        righe.append(f"**{fondo}**: " + "; ".join(parti(c["fondo_o"], fondo)))
    titolo = "Lo SPY nei giorni dentro e fuori" if fondo == SPY else f"Lo SPY e {fondo} nei giorni dentro e fuori"
    return [f"* **{titolo}** (dentro: {regola}; prima dei costi): " + " — ".join(righe) + f". {strategia}"]


def righe_come_le_crypto(cr: dict) -> str:
    parti = [f"con i ritardi {nome} ({k['ritardi']}): probabilità **{k['probabilita']:.2f}** sui {k['giorni_efficaci']} giorni efficaci "
             f"(rapporto {k['rapporto']:.2f}), t robusto {k['t']:.2f} → {'passerebbe' if k['passerebbe'] else 'non passerebbe'} 0,80 e t 3"
             for nome, k in cr["conti"].items()]
    return (f"* **Lo Sharpe corretto contato come le crypto** (da leggere dall'11 dicembre 2026; {cr['gruppi']} gruppi, nella "
            f"varianza {cr['in_v']}: fuori {cr['fuori_perdenti']} con il t sotto −3 e {cr['fuori_vincenti']} con il t sopra +3; lo Sharpe "
            f"annuo del migliore fra prove senza vantaggio {cr['soglia_giornaliera'] * math.sqrt(252):.2f}): " + "; ".join(parti) + ".")


def righe_costi(c: dict) -> list[str]:
    r, gc = c["out"]["costi"], c["g"]["costi"]
    cassa_media = float(pd.Series(r.cassa, dtype=float).reindex(gc.index).mean())
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - r.valore.iloc[-1])
    return [(f"* **I costi pagati**: commissioni {r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}, prestito dei "
             f"venduti {c['prestito']['costi']:,.0f} (con i costi doppi {c['prestito']['costi doppi']:,.0f}), chiusura del {c['fine']} "
             f"{c['uscita']['costi']:,.0f}; in tutto il conto con i costi finisce {costo_tutto:,.0f} dollari sotto quello senza costi "
             f"(capitale {CAPITALE:,.0f}; cifre con i contanti a zero, come nel simulatore)."),
            (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa_media:.0%} del conto; guadagno totale con i costi "
             f"{tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a zero.")]


def nome_della_forma(forma: str, p: Mapping[str, Any]) -> str:
    """Il nome della forma nei risultati; per la forma B con gli allargamenti, il fondo, la quota e il passo; per le forme C e D con gli
    allargamenti dell'8 dicembre 2026, quello che cambia."""
    k = chiavi_cd(forma, p)
    if "asta" in k:
        return f"{FORME['C']}, con l'ingresso e l'uscita all'asta di chiusura"
    if "coppia" in k:
        return (f"coppia fissa di fondi: {p['coppia'][0]} comprato e {p['coppia'][1]} venduto allo scoperto, il 50% del conto per parte, "
                "riportati a metà all'asta di chiusura dell'ultimo giorno di borsa di ogni mese")
    if "variabile" in k:
        return f"{FORME['D']}, con il numero dei fondi dato dal segnale ogni mese, a pesi uguali"
    if forma != "B" or not chiavi_b(p):
        return FORME[forma]
    fondo = p.get("fondo", SPY)
    pezzi = [FORME["B"] if fondo == SPY else f"{FORMA_B_CON_IL_FONDO}: {fondo}"]
    if p.get("quota") == VARIABILE:
        pezzi.append("con la quota data dal segnale, entro il 98%")
    if p.get("passo") == NOTTE:
        pezzi.append("solo di notte, dall'asta di chiusura all'asta di apertura dopo")
    return ", ".join(pezzi)


def intestazione(codice: str, c: dict) -> list[str]:
    p = c["parametri"]

    def parametro(k: str, v: Any) -> str:
        if k == "costi" and isinstance(v, Mapping):               # passo «notte»: da leggere accanto (BANCO.md, 8 dicembre 2026)
            return ("costi d'asta della scheda, da leggere accanto (decidono quelli del banco): "
                    + ", ".join(f"{x} {float(y) * 1e4:.1f} punti base" for x, y in v.items()))
        return f"{k} {v}"
    par = "; ".join(parametro(k, v) for k, v in p.items() if k not in ("famiglia", "scheda"))
    return [f"# Banco di prova — idea {codice}: risultati", "",
            (f"Calcolato da `python -m stock.prove.banco --idea {codice}` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole comuni "
             f"di `BANCO.md` e la scheda `banco/SCHEDA_{codice}.md` (committate prima del calcolo). Forma **{c['forma']}** "
             f"({nome_della_forma(c['forma'], p)}); parametri della scheda: {par}; famiglia: {p.get('famiglia', '—')}. "
             f"{c.get('fonte_tassi', '')}. "
             "**Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto: 2 prove (l'idea "
             "da sola e nella miscela).")]


def risultati(codice: str, c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series], cr: dict) -> list[str]:
    gc = c["g"]["costi"]
    entra = mi["entra"]
    return [
        *intestazione(codice, c), "",
        f"Dal {gc.index.min()} al {gc.index.max()}. Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti.", "",
        "**Le ambiguità chiuse così** (scelte nel programma comune prima della prima esecuzione):", "", *ambiguita_di(c["forma"], c["parametri"]), *ambiguita_idea(codice), "",
        "## I dati", "", *righe_dei_dati(c), *righe_del_conto(c), "",
        "## L'esame da sola", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "",
        (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
         f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
         f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
         f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte {mi['t_parte']:.2f}, "
         f"senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel {mi['vinte']:.0%} dei "
         f"campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
         f"{'entra (prima il revisore)' if entra else 'non entra'}**"), "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        *righe_lati(c, e), righe_come_le_crypto(cr), *righe_costi(c),
        *(righe_frazioni(c, e) if c["forma"] == "A" else []), *righe_dei_lotti("righe_accanto", codice, c, e), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if entra else 'non entra'}.**",
        *(esito_frazioni(c, e) if c["forma"] == "A" else []), *righe_esito_notte(c, e, mi),
        *righe_dei_lotti("righe_esito", codice, c, e), "",
        ("Se passa uno dei due esami: revisore separato sui conti, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una "
         "volta per famiglia, poi la proposta al proprietario per il demo (`BANCO.md`). Nel conto: 2 prove (l'idea da sola e la miscela)."),
    ]


def righe_esito_notte(c: dict, e: dict, mi: dict) -> list[str]:
    """Il passo «notte» con i costi d'asta fissati dalla scheda: accanto all'esito vero (con i costi del banco) quello con i costi della
    scheda; se l'esito con quelli è diverso, in un verso o nell'altro, la domanda aperta per il revisore e per il proprietario (`BANCO.md`,
    8 dicembre 2026; dalla stessa sera lo SPY paga lo scarto misurato, meno dei costi d'asta della I9)."""
    a = (c.get("notte") or {}).get("asta")
    if not a or not a.get("esame") or not a.get("miscela"):
        return []
    da_sola, entra = a["esame"]["passa"], a["miscela"]["entra"]
    riga = (f"* Con i costi d'asta della scheda (da leggere, non decide): da sola {esito(da_sola)}; per la miscela "
            f"{'entrerebbe' if entra else 'non entrerebbe'}.")
    if da_sola and not e["passa"] or entra and not mi["entra"]:
        riga += (" **Passerebbe solo con i costi della scheda: è una domanda aperta per il revisore e per il proprietario** (`BANCO.md`, "
                 "precisazione dell'8 dicembre 2026), non un sì.")
    elif e["passa"] and not da_sola or mi["entra"] and not entra:
        riga += (" **Con i costi della scheda, più cari di quelli misurati, non passerebbe: è una domanda aperta per il revisore e per il "
                 "proprietario** (`BANCO.md`, precisazione dell'8 dicembre 2026), da guardare prima di ogni sì.")
    return [riga]


def riassunto(c: dict, e: dict, mi: dict, cr: dict) -> list[str]:
    k = cr["conti"]["regola delle azioni"]
    a = (c.get("notte") or {}).get("asta")
    asta = ([f"con i costi d'asta della scheda (da leggere): Sharpe {sr(a['esame']['go']['costi']):.2f} → "
             f"{esito(a['esame']['passa'])}; miscela {'entra' if a['miscela']['entra'] else 'non entra'}"]
            if a and a.get("esame") and a.get("miscela") else [])
    return [(f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
             f"{corretto_di(e)}; costi doppi "
             f"{sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → {esito(e['passa'])}"),
            (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
             f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}"),
            f"come le crypto con i ritardi della regola delle azioni (da leggere): probabilità {k['probabilita']:.2f}, t robusto {k['t']:.2f}", *asta]


def percorsi(codice: str) -> tuple[str, str, Any]:
    return f"{PREFISSO}{codice}", f"{PREFISSO}{codice}_miscela", CARTELLA / f"{codice}_risultati.md"


def esegui(codice: str, finta: bool = False, segnali: Mapping[str, Idea] | None = None) -> dict:
    """Il banco su un'idea: il calcolo, le serie salvate, l'esame e i risultati (con `finta`: dati finti, niente rete, niente scritto)."""
    idea_di(codice, segnali)
    if not finta:
        if not CODICE_VERO.fullmatch(codice):
            raise SystemExit(f"banco: {codice} non è il codice di un'idea della coda (Ixxx): i segnali finti girano solo con --finta")
        if not (CARTELLA / f"SCHEDA_{codice}.md").exists():
            raise SystemExit(f"banco: manca la scheda banco/SCHEDA_{codice}.md (va scritta e committata prima del calcolo)")
    nome, nome_m, file_risultati = percorsi(codice)
    c = calcola(codice, finta, segnali)
    if c["g"] is None:
        testo = [*intestazione(codice, c), "", "**Nessuna posizione in tutto il periodo: niente da esaminare** (da controllare i dati e il "
                 "segnale).", "", "**Le ambiguità chiuse così**:", "", *ambiguita_di(c["forma"], c["parametri"]), *ambiguita_idea(codice), "", "## I dati", "", *righe_dei_dati(c)]
        if not finta:
            CARTELLA.mkdir(exist_ok=True)
            file_risultati.write_text("\n".join(testo) + "\n")
        print(f"idea {codice}: nessuna posizione, niente da esaminare" + (" (prova locale, nessun file scritto)" if finta else ""))
        return {"c": c}
    gc = c["g"]["costi"]
    tutte = carica_serie()
    miscela = tutte["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte[nome], tutte[nome_m] = gc, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    else:
        salva_serie(nome, gc)
        salva_serie(nome_m, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
        tutte = carica_serie()
    e, mi, tutte_o = esami(c, tutte, c["tassi"], c["tassi_prova"])
    e["tutte_o"] = tutte_o                                     # per le letture accanto dei lotti (`righe_dei_lotti`, `esame_dal`)
    a = (c.get("notte") or {}).get("asta")
    if a:                                                      # da leggere, non decide: i due esami con i costi d'asta della scheda
        a["esame"] = esame_da_sola(a["g"], c["spy"], tutte_o, c["tassi_prova"], TRIMESTRI_DAL, CHIUSO_DAL)
        a["miscela"] = esame_miscela(a["g"]["costi"], a["g"]["costi doppi"], miscela, c["spy"], c["tassi_prova"])
    cr = come_le_crypto(e["go"]["costi"], tutte_o)
    testo = risultati(codice, c, e, mi, tutte, cr)             # anche nella prova locale: così si prova tutto il testo
    if finta:
        r = c["out"]["costi"]
        print(f"PROVA LOCALE del banco (idea {codice}, forma {c['forma']}) con dati finti, senza rete ({c['fonte_tassi']}): non è il "
              "risultato, nessun file scritto.")
        print(f"decisioni {len(c['decisioni'])}; righe del periodo chiuso tolte {c['tolte']}; dal {gc.index.min()} al {gc.index.max()}; "
              f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}; chiusura finale "
              f"{c['uscita']['costi']:,.0f}; testo dei risultati {len(testo)} righe (non scritto)")
        print("\n".join(riassunto(c, e, mi, cr)))
        return {"c": c, "e": e, "mi": mi, "cr": cr, "testo": testo}
    CARTELLA.mkdir(exist_ok=True)
    file_risultati.write_text("\n".join(testo) + "\n")
    print("\n".join([*riassunto(c, e, mi, cr), f"risultati in banco/{file_risultati.name}"]))
    return {"c": c, "e": e, "mi": mi, "cr": cr, "testo": testo}


def carica_lotti() -> dict[str, Idea]:
    """I segnali veri: i file `banco_lotto*.py` accanto a questo, che importati registrano le loro idee in `SEGNALI` del modulo
    `stock.prove.banco` (con `python -m` questo file gira come `__main__`, un'altra copia: per questo si restituiscono quelli)."""
    import importlib
    from pathlib import Path
    for p in sorted(Path(__file__).resolve().parent.glob("banco_lotto*.py")):
        importlib.import_module(f"stock.prove.{p.stem}")
    return importlib.import_module("stock.prove.banco").SEGNALI


def main(argv: Sequence[str] | None = None) -> None:
    a = argparse.ArgumentParser(prog="python -m stock.prove.banco", description="Il banco di prova delle idee della coda (BANCO.md).")
    a.add_argument("--idea", required=True, help="il codice dell'idea registrata, per esempio I136")
    a.add_argument("--finta", action="store_true", help="prova locale con dati finti, senza rete: non scrive niente")
    x = a.parse_args(argv)
    esegui(x.idea, finta=x.finta, segnali=carica_lotti())


if __name__ == "__main__":
    main(sys.argv[1:])

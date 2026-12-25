"""La strategia sul conto vero di Binance (future USDⓈ-M; F5 dal 3 dicembre 2026, `STRATEGIA` sotto): ordini veri con soldi veri.
**Nasce spento.**

Il proprietario, 8 novembre 2026: «procedi anche con il setup del trade live». Il piano è `docs/conto_vero.md` (fase 2) con
`docs/backlog.md`, P26. **Preparare non è accendere**: questo codice manda ordini solo dopo la richiesta esplicita, ripetuta e
consapevole del proprietario (la regola di `DRY_RUN` in `CLAUDE.md`), con le quattro condizioni qui sotto. Seconda tornata dopo la
revisione dell'8 novembre 2026 (`reviews/reports/2026-11-08-fase2-conto-vero.md`, problemi 53-63).

* **Riusa il demo** (`demo_binance.DemoG1`, approvato con la fase 1 l'8 novembre 2026): lo stesso ribilancio di G1 alla decisione del
  giorno (ordini limite al prezzo mark per un'ora, poi a mercato), le stesse protezioni: margine unico, stop sul conto a −35% dal
  massimo con il pavimento del 65% del capitale di partenza, il pulsante che chiude tutto, da fermo le chiusure ogni minuto fino al
  conto vuoto, «riparti» solo a conto vuoto e sopra il pavimento (dopo lo stop sul conto riparte da solo, `RIPARTENZA_DA_SOLA`; dopo il
  pulsante o altri fermi serve il «riparti» del proprietario), gli allarmi per tipo. Qui cambiano l'indirizzo, le chiavi,
  l'interruttore, i file, il ramo di Firebase (`/conto_vero`), i comandi, i limiti e il valore del conto (sotto).
* **Solo `fapi.binance.com`**: `_url` rifiuta qualunque altro indirizzo (anche `http` senza la «s»); `ContoVeroG1` accetta solo il
  suo cliente (`ClienteVero`). Le chiavi sono quelle che `bot/config.py` usa per Binance (`BINANCE_API_KEY`, `BINANCE_API_SECRET`).
* **Gli ordini nuovi partono solo con tutte e quattro**:
  (a) il file `ops/conto_vero_acceso`;
  (b) `DRY_RUN` falso (letto con `bot.config._get_bool_sicuro`: solo «false» scritto così);
  (c) i file del repository caricati nel processo (`file_caricati`) e quelli del percorso degli ordini (`PERCORSI_DEGLI_ORDINI`)
      identici a quelli della **versione approvata dal proprietario**: un commit che scrive lui dalla dashboard, con il suo
      accesso a Firebase, in `/commands/conto_vero_versione_approvata` (`{commit, ora}`; decisione del 12 novembre 2026: «ok
      pulsante in dashboard»). Non più un tag di git: un tag lo sposta qualunque sessione (su GitHub le sessioni agiscono come il
      suo utente, revisione dell'8 novembre, problema 54). **Chi può scrivere quel percorso**: dalla dashboard solo lui (le regole,
      `firebase/database.rules.json`, valgono per chi entra con un utente); ma la chiave di amministratore di Firebase ignora le
      regole, e ce l'hanno il bot, `scripts/ops_agent.py` (sulla macchina, riletto dal branch a ogni minuto) e i flussi di GitHub
      che usano Firebase. Il codice del repository non scrive mai i quattro comandi del conto vero (lo controlla un test,
      `tests/test_conto_vero.py`): l'approvazione protegge dagli errori, non da chi cambiasse il codice per aggirarla (revisione
      del 12 novembre 2026, 54 parte ii: la protezione vera è una decisione del proprietario). Il bot legge soltanto. All'avvio il
      processo deve avere in memoria un commit riconoscibile (HEAD del repository, file uguali, nessun file cambiato dopo l'avvio:
      altrimenti serve un riavvio); ogni minuto (ogni 10 da spento) si rilegge il commit approvato e si confrontano con quello il
      commit in memoria e i file di adesso (la macchina scarica il branch ogni minuto). Commit assente, non valido, non presente
      nel repository della macchina o diverso: niente ordini nuovi. **Se Firebase non risponde** vale solo un'approvazione letta
      davvero da Firebase negli ultimi ``APPROVAZIONE_SENZA_RISPOSTA_S`` (10 minuti; problema 74: un buco di pochi secondi non fa
      saltare il ribilancio né lo lascia a metà), sempre con il confronto di git; oltre, niente ordini nuovi finché non risponde
      (`leggi_rtdb_davvero`: l'ultimo valore noto del client non vale mai);
  (d) il capitale letto da Binance (28 novembre 2026, sotto): il saldo del portafoglio USDT dei future leggibile e sopra zero, e il
      file facoltativo `ops/conto_vero_capitale`, se c'è, un numero positivo fino a `CAPITALE_MASSIMO`.
  Senza una delle quattro niente ordini nuovi, con l'allarme `ordini_vietati`, e il cliente rifiuta ogni ordine che non sia «solo
  riduzione». Le protezioni (stop sul conto, pulsante, chiusure da fermo, margine unico) restano attive. **Senza (a) o (b)** (problema
  53): se il conto vero non è mai stato acceso, nessuna richiesta a Binance e nessuna chiave letta; se è stato acceso, le protezioni
  restano finché Binance non dice il conto vuoto (posizioni e ordini), poi nessuna richiesta.
* **Parte vuoto e compra solo alla mezzanotte** (il proprietario, 7 novembre 2026): alla prima accensione il conto aspetta la prima
  decisione della strategia dopo (00:05 UTC). **La settimana non si salta mai** (il proprietario, 13 dicembre 2026,
  `docs/da_fare_proprietario.md` punto 8): se alla decisione il conto è bloccato (versione non approvata, Binance o Firebase che non
  rispondono, dati mancanti, spento dopo un'accensione), la decisione non ancora eseguita si esegue appena il blocco finisce, in
  qualunque giorno (`_ordini_nuovi_ammessi`); uno stop sul conto non è un blocco (la ripartenza da sola compra alla prima decisione
  con data dopo il giorno dello stop, anche se la ripartenza arriva in ritardo). Alla prima accensione il conto dei future deve essere
  vuoto: con posizioni o ordini non del bot niente ordini e l'allarme `conto_non_vuoto` (problema 59). Un ribilancio in corso quando
  arriva un blocco non si annulla: gli ordini limite vivono la loro ora, poi quelli non eseguiti si annullano senza il resto a
  mercato (problema 56). **Niente eventi.**
* **Il valore del conto** (problema 58): il capitale più i redditi del conto da quando la fase è partita (utili e perdite realizzati,
  funding, commissioni: `REDDITI_DEL_CONTO`, letti da `/fapi/v1/income`), più gli utili non realizzati; non il saldo. Versamenti e
  ogni altro movimento non cambiano il valore (si scrivono in `/conto_vero/movimenti_non_contati`). **Un prelievo** (il proprietario,
  13 dicembre 2026, punto 6: «il valore è sempre il saldo letto da Binance») non chiude niente: appena si vede (il saldo vero sotto il
  valore del bot in ``LETTURE_SALDO_SOTTO`` letture, spiegato dalle righe dei movimenti) il capitale diventa il saldo nuovo e il
  massimo dello stop e il capitale di partenza (il pavimento del 65%) scendono della stessa cifra (`_prelievo_subito`); un saldo
  sotto il valore del bot che i movimenti non spiegano ferma gli ordini nuovi e fa partire una fase nuova alla decisione dopo, come
  prima (sotto).
* **Il capitale** (28 novembre 2026, il proprietario: «250 non è il valore esatto, il sistema deve leggere il valore in Binance
  future»): non si scrive più a mano. Ogni fase parte dal conto vuoto alla decisione di G1 (`parti_da_zero`, dopo le chiusure) con
  il capitale = il più basso fra il saldo del portafoglio dei future in USDT (`demo.saldo_usdt`: ``walletBalance`` della riga USDT
  di `/fapi/v2/account`, non il margine disponibile né gli utili non realizzati), `CAPITALE_MASSIMO` (il tetto del codice) e il
  numero del file `ops/conto_vero_capitale`, che resta solo come limite più basso facoltativo. Saldo sopra il tetto: il conto
  lavora con il tetto e lo scrive nel log e in `/conto_vero/conto_ridotto` (``limitato_dal_tetto``). Saldo non letto o a zero:
  niente ordini nuovi. **Una fase nuova parte** (il bot rilegge il saldo) solo: alla prima accensione; con il saldo vero sotto il
  valore del bot in ``LETTURE_SALDO_SOTTO`` letture senza un prelievo letto nei movimenti (niente ordini nuovi subito, e alla
  decisione dopo chiude tutto e riparte con il saldo che c'è), o con un prelievo che porta il capitale sotto `CAPITALE_MINIMO`;
  con un numero nuovo nel file (o il file tolto), la richiesta esplicita del proprietario.
  **Non** dopo uno stop e «riparti»: le perdite sono già nel valore del bot (che a conto vuoto è il saldo vero) e il pavimento del
  65% resta sul capitale di partenza della fase (decisione dell'8 novembre 2026); sotto il pavimento serve la sua richiesta. **Un
  versamento** (3 dicembre 2026, il proprietario: «non esiste un massimo il conto vero userà sempre il valore presente su Binance
  future per USDT») non fa una fase nuova: il saldo vero sopra il valore del bot in ``LETTURE_SALDO_SOTTO`` letture non ferma gli
  ordini, e alla decisione dopo il versato si aggiunge al capitale, al capitale di partenza e al massimo dello stop, senza chiudere
  niente (`_aggiungi_versamento`); con il file del capitale la fase è limitata da lui e il versamento non conta. `CAPITALE_MASSIMO`
  non è più un tetto voluto: è solo un limite tecnico (10 milioni) contro un saldo letto sbagliato. Il prelievo e il valore oltre
  ``VALORE_MASSIMO_PER_ORDINI`` non fermano la partenza della fase nuova (che chiude tutto e riparte da zero); gli altri motivi sì.
* **Lo stato non si perde** (il proprietario, 13 dicembre 2026, punto 9: «fai in modo che non accada»): a ogni salvataggio, dopo
  l'accensione, una copia dello stato va su Firebase in `/conto_vero/stato_copia` (``{ora, stato}``, lo stato come testo JSON). Senza
  `data/conto_vero.json` (o con il file illeggibile) dopo un'accensione già avvenuta (Firebase `/conto_vero/acceso_dal` o
  `/conto_vero/fermo`) il bot si rimette dall'ultimo stato salvato da questo processo, o dalla copia su Firebase; se la copia è più
  vecchia dell'ultimo fermo scritto su Firebase, resta fermo (problema 57: chiusure fino al conto vuoto, poi «riparti»). Senza copia
  e senza fermo su Firebase **non chiude niente**: lo stop resta attivo con il saldo di Binance come nuovo massimo e capitale di
  partenza, le posizioni restano e la decisione dopo procede normalmente, con l'allarme `stato_perso`. Se lo stato locale non dice
  niente e Firebase non risponde, niente prima accensione finché non risponde (problema 66).
* **Filtri veri**: dal vero `exchangeInfo` di `fapi.binance.com`, riletti a ogni ribilancio e a ogni resto a mercato.
* **Stato e comandi suoi**: `data/conto_vero.json`, RTDB `/conto_vero`, il pulsante `/commands/conto_vero_chiudi_tutto` (o un testo
  nuovo in `ops/conto_vero_chiudi_tutto`). **«Riparti» in due passi, solo dalla dashboard** (12 novembre 2026): la richiesta in
  `/commands/conto_vero_riparti` (vero) e poi la conferma in `/commands/conto_vero_riparti_conferma`, che deve essere il testo
  esatto di questo fermo (`codice_riparti`: l'ora del fermo pubblicata dal bot, in secondi interi); nessun file del repository fa
  ripartire il conto vero (lo potrebbe scrivere una sessione).
* **La versione in dashboard**: `/conto_vero/versione` dice il commit in esecuzione (HEAD all'avvio del processo: hash, data,
  titolo), se i file caricati sono uguali a quel commit, il commit approvato letto e se coincidono; si scrive anche da spento.
* **I limiti** sono le costanti qui sotto, ognuna fissata da un test di guardia (`tests/test_conto_vero.py`); i limiti fissi del
  vecchio sistema (`bot/risk/hard_limits.py`, `circuit_breakers.py`, `kill_switch.py`) non c'entrano e non si toccano.
* **Dall'audit del 26 novembre 2026** (ereditato dal demo, `demo_binance.py`): l'allarme `ordini_rifiutati` (moneta, errore, peso,
  decisioni di fila) quando il peso rifiutato a una decisione supera l'1% del conto o la stessa moneta è rifiutata per due decisioni
  di fila (con G1 due giorni), con i resti a mercato rifiutati in `/conto_vero/ribilanciamenti/{chiave}/resti_rifiutati`; ogni
  allarme nuovo (fermo, stop, 418, conto non vuoto, errori ripetuti, ordini rifiutati, ordini vietati e gli altri) anche su Telegram,
  una volta quando si accende. Il conto vero non salta le monete che il demo non può avere e non fa la lettura di ogni ora.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse

import requests

from bot.config import _get_bool_sicuro
from bot.portafoglio import demo_binance as demo
from bot.portafoglio import miscela

_IMPORTATO_ALLE = time.time()          # se l'ora d'avvio del processo non si legge, i file cambiati dopo l'import di questo modulo
RADICE = demo.RADICE
VERO = "https://fapi.binance.com"
HOST_VERO = "fapi.binance.com"
INTERRUTTORE = RADICE / "ops" / "conto_vero_acceso"
FILE_CAPITALE = RADICE / "ops" / "conto_vero_capitale"
FILE_STATO = RADICE / "data" / "conto_vero.json"
FILE_CHIUDI = RADICE / "ops" / "conto_vero_chiudi_tutto"
NESSUN_FILE = Path(os.devnull)         # il «riparti» del conto vero non ha un file: alla classe del demo si passa questo, sempre vuoto
COMANDO_CHIUDI = "/commands/conto_vero_chiudi_tutto"
# i comandi del proprietario dalla dashboard (decisione del 12 novembre 2026). Le regole (firebase/database.rules.json) li lasciano
# scrivere, fra gli utenti, solo a lui; la chiave di amministratore di Firebase le ignora (il bot, scripts/ops_agent.py, i flussi di
# GitHub): nessun codice del repository li scrive, salvo il falso con cui il bot consuma «chiudi tutto» e «riparti» e la conferma
# che toglie; sulla versione approvata il bot non scrive mai (lo controllano due test in tests/test_conto_vero.py)
COMANDO_RIPARTI = "/commands/conto_vero_riparti"                       # primo passo: vero
COMANDO_RIPARTI_CONFERMA = "/commands/conto_vero_riparti_conferma"     # secondo passo: il testo esatto di `codice_riparti`
COMANDO_VERSIONE = "/commands/conto_vero_versione_approvata"           # {commit: 40 caratteri esadecimali, ora}
CHIAVE_ENV, SEGRETO_ENV = "BINANCE_API_KEY", "BINANCE_API_SECRET"     # gli stessi nomi di bot/config.py
RE_COMMIT = re.compile(r"[0-9a-f]{40}")
PERCORSI_DEGLI_ORDINI = ("bot/portafoglio", "bot/execution", "bot/risk", "bot/config.py", "bot/main.py")
FUORI_DAL_CODICE = (".venv", "venv", "site-packages", "dist-packages", "__pycache__")   # l'ambiente Python sta dentro la cartella
OGNI_CONTROLLO_CODICE_S = 60           # il codice contro la versione approvata: ogni minuto (il git pull della macchina)
OGNI_CONTROLLO_CODICE_DA_SPENTO_S = 600   # da spento ogni 10 minuti (problema 75: niente ordini possibili, solo la dashboard)
APPROVAZIONE_SENZA_RISPOSTA_S = 600    # problema 74: senza risposta di Firebase vale l'approvazione letta davvero fino a 10 minuti fa
SECONDA_LETTURA_ENTRO_S = 5.0          # problema 75: la seconda lettura subito solo se la prima non ha aspettato più di così
TEMPO_GIT_S = 15                       # ogni comando git del controllo; al primo che non risponde il controllo vale «non approvato»
LETTURE_VERSIONE_PRIMA_DELL_ALLARME = 3   # controlli di fila senza risposta di Firebase prima dell'allarme «versione_approvata»
TITOLO_MASSIMO = 140                   # caratteri del titolo del commit scritti in /conto_vero/versione
PERCORSI_ORDINE = ("/fapi/v1/order", "/fapi/v1/batchOrders")
# i redditi che fanno il valore del conto (problema 58): tutto il resto (versamenti, prelievi, premi, rimborsi, tipi nuovi) non conta
REDDITI_DEL_CONTO = ("REALIZED_PNL", "FUNDING_FEE", "COMMISSION", "INSURANCE_CLEAR", "DELIVERED_SETTELMENT",
                     "POSITION_LIMIT_INCREASE_FEE")
PAGINE_REDDITI_MAX = 10                # 1.000 righe per pagina: al massimo 10 pagine per lettura (il resto alla lettura dopo)
# problema 64: i redditi si leggono fino a un minuto fa, ogni volta con 15 minuti già letti (le righe che Binance scrive in ritardo,
# anche con la stessa ora di altre già viste), e i doppioni si tolgono con il tipo e l'identificativo della riga (tranId)
RITARDO_REDDITI_S = 60
SOVRAPPOSIZIONE_REDDITI_S = 900
FINESTRA_REDDITI_S = 6 * 86400         # la finestra di una richiesta dei redditi: sotto i 7 giorni, oltre i quali Binance può rifiutarla
ERRORI_REDDITI_PRIMA_DELL_ALLARME = 3  # letture dei redditi fallite di fila prima dell'allarme «redditi»

# ---- i limiti del conto vero: ognuno ha il suo test di guardia in tests/test_conto_vero.py ----
LEVA = 5                               # come il demo e la ricerca (prova 56): i due lati insieme fanno il 200% del capitale
CAPITALE_MASSIMO = 10_000_000.0        # USDT. 3 dicembre 2026, il proprietario: «non esiste un massimo il conto vero userà sempre il valore
                                       # presente su Binance future per USDT»: il capitale è tutto il saldo USDT letto da Binance. Questo numero
                                       # non è un tetto voluto: è solo un limite tecnico contro un saldo letto sbagliato (prima 300, poi 1.000)
VALORE_MASSIMO_PER_ORDINI = 2 * CAPITALE_MASSIMO   # oltre (con i guadagni), niente ordini nuovi: serve un capitale nuovo
STOP_CONTO = 0.35                      # il proprietario, 1° novembre 2026: chiude tutto a −35% dal massimo del conto
PAVIMENTO_RIPARTI = 0.65               # lo stop scatta anche sotto il 65% del capitale di partenza; «riparti» non riaccende lì sotto
RIPARTENZA_DA_SOLA = True              # il proprietario, 12 dicembre 2026 («va bene il lunedì dopo»): dopo lo STOP SUL CONTO (non dopo il
                                       # pulsante, lo stato perso o altri fermi) il conto vero riparte da solo, senza il «riparti» in due
                                       # passi: dal giorno dopo lo stop, a conto vuoto e sopra il pavimento, e compra alla prima decisione di
                                       # F5 con data dopo il giorno dello stop (il primo lunedì dopo), come la ripartenza delle prove 187-188.
                                       # Se il controllo del «riparti» lo rifiuta (sotto il pavimento) non riprova: serve il proprietario
SOMMA_PESI_MASSIMA = 3.0               # i due lati da 1,5 ciascuno: 300% dal 7 dicembre 2026 (il proprietario: «cambiare tutte le strategie
                                       # attuali a 300%»); prima 2,0 («non oltre il 200%»); niente eventi qui
CAPITALE_MINIMO = 500.0                # USDT (revisione del 3 dicembre, C285 e C304; proposta della sessione nella lista del proprietario):
                                       # sotto, F5 regge male (a 280-300 USDT i minimi di Binance rifiutano più di metà delle variazioni,
                                       # `audits/reports/2026-11-27-F5_CONTO_VERO.md`). Mai un blocco delle chiusure: la prima accensione
                                       # non parte; una fase nuova sotto il minimo chiude tutto e non riapre; si riparte quando il saldo
                                       # torna sopra, alla decisione dopo
# 3 dicembre 2026, il proprietario: «F5 performò sempre meglio di G1 per cui nel caso in live andremo con quella e partiremo con 1k live»
# (`docs/decisioni_del_proprietario.md`): il conto vero torna a F5 (come dal 25 al 28 novembre; G1 dal 28 novembre al 3 dicembre) e
# legge lo stato del paper di F5; il demo resta su G1. Il codice resta generico: la strategia, il suo file e l'età massima della
# decisione sono questi quattro (i test di G1 lo provano con una sottoclasse, `tests/test_conto_vero_g1.py`).
# 18 dicembre 2026, il proprietario: «F5 e prepara la miscela» (F5 per l'apertura di gennaio; la miscela F5 e G11 metà e metà pronta,
# da accendere solo con il suo sì): la seconda riga di ``STRATEGIE`` (`bot/portafoglio/miscela.py`, un file di decisione composto ogni
# giorno da quelli del paper di F5 e di G11). Si sceglie solo cambiando ``STRATEGIA`` qui sotto, in un commit che passa dalla
# revisione del codice degli ordini e che il proprietario approva dalla dashboard (la condizione (c) in cima).
# 23 dicembre 2026: pronta e SPENTA anche F5 con la tendenza e il tetto al 50% per moneta (prova 282 B, la strategia del secondo demo),
# perché il 4 gennaio il proprietario scelga fra le due senza aspettare il codice: decide il lunedì come F5, dal file del suo paper.
FILE_PAPER_F5 = RADICE / "data" / "paper_f5.json"     # scritto da `f5.PaperF5` il lunedì
FILE_PAPER_G11 = RADICE / "data" / "paper_g11.json"   # scritto da `f5.PaperG11` ogni giorno
FILE_PAPER_F5TB = RADICE / "data" / "paper_f5tb.json"   # scritto da `f5.PaperF5TB` il lunedì, dalla decisione di F5
STRATEGIA_TENDENZA = "F5 con la tendenza e il tetto al 50%"   # lo stesso nome del secondo demo (`demo_binance_2.STRATEGIA`)
FILE_MISCELA = RADICE / "data" / "miscela_f5_g11.json"   # scritto da `miscela.aggiorna` nel giro del conto vero, solo con la miscela
# ``peso_massimo``: il limite per moneta del controllo indipendente dei pesi (frazione del capitale). 90% per F5: al 300% i limiti salgono di
# 1,5 volte (prima 60%; al 200% il peso più alto di G1 sul passato è il 47,8%, BLZ, 5 febbraio 2024; al 300% F5 arriva al 66% il lunedì, prova
# 174). 51% per la tendenza (C445, 24 dicembre 2026): il suo paper non supera mai il 50%, un punto di margine; oltre è un errore del tetto.
# ``decide_il_lunedi`` (C443): una decisione mai eseguita non passa alla settimana dopo (`demo_binance.DemoG1._settimana_persa`)
STRATEGIE = {
    # F5 decide il lunedì alle 00:05 UTC; oltre 8 giorni e 2 ore il paper si è fermato
    "F5": {"file": FILE_PAPER_F5, "eta_s": 8 * 86400 + 2 * 3600, "quando": "il lunedì a mezzanotte UTC, alle 00:05",
           "riparte_il_lunedi": False, "decide_il_lunedi": True, "peso_massimo": 0.90},
    # la stessa settimana di F5: decide pochi secondi dopo, dallo stesso giro (`bot/main.py`: i paper con la tendenza prima del conto vero)
    STRATEGIA_TENDENZA: {"file": FILE_PAPER_F5TB, "eta_s": 8 * 86400 + 2 * 3600, "quando": "il lunedì a mezzanotte UTC, alle 00:05",
                         "riparte_il_lunedi": False, "decide_il_lunedi": True, "peso_massimo": 0.51},
    # la miscela decide ogni giorno (G11 ogni giorno, F5 il lunedì): oltre 26 ore la decisione è vecchia, come G1 sul demo; dopo lo stop
    # sul conto riparte il primo lunedì dopo il giorno dello stop, come F5 («va bene il lunedì dopo», 12 dicembre 2026)
    miscela.STRATEGIA: {"file": FILE_MISCELA, "eta_s": 26 * 3600,
                        "quando": "ogni giorno alle 00:05 UTC (metà G11 del giorno, metà F5 del lunedì)",
                        "riparte_il_lunedi": True, "decide_il_lunedi": False, "peso_massimo": 0.90},
}
STRATEGIA = "F5"
FILE_STRATEGIA = STRATEGIE[STRATEGIA]["file"]
ETA_MASSIMA_DECISIONE_S = STRATEGIE[STRATEGIA]["eta_s"]
QUANDO_DECIDE = STRATEGIE[STRATEGIA]["quando"]   # nel log dell'accensione
RIPARTE_IL_LUNEDI = STRATEGIE[STRATEGIA]["riparte_il_lunedi"]
DECIDE_IL_LUNEDI = STRATEGIE[STRATEGIA]["decide_il_lunedi"]
PESO_MASSIMO_MONETA = STRATEGIE[STRATEGIA]["peso_massimo"]
# problema 64: «saldo vero sotto il valore del bot» (un prelievo) ferma gli ordini nuovi solo oltre lo 0,5% del valore (almeno 1 USDT)
# e in 3 letture di fila a un minuto l'una dall'altra. Con 280 USDT la tolleranza è 1,40: un giro di funding di G1 (40 monete, 560
# USDT lordi, 0,01%) muove 0,06 USDT, le commissioni di un ribilancio intero (circa 150 USDT a 0,05%) 0,08; un utile o una perdita
# realizzati nell'ultimo minuto (i redditi si leggono con un minuto di ritardo) spariscono alla lettura dopo
TOLLERANZA_SALDO = 0.005
TOLLERANZA_SALDO_MINIMA = 1.0
LETTURE_SALDO_SOTTO = 3
# il proprietario, 13 dicembre 2026 (punto 9, «fai in modo che non accada»): la copia dello stato su Firebase, da cui il bot si rimette
# se il file di stato si perde. Ripresa da una copia con il saldo di Binance sotto il valore del bot (una copia vecchia), niente
# ordini nuovi per ``ATTESA_DOPO_LA_COPIA_S``: intanto si rileggono i redditi e i movimenti, e un ribilancio non parte su un capitale vecchio
RAMO_COPIA = "stato_copia"
ATTESA_DOPO_LA_COPIA_S = 300
# 25 dicembre 2026 (C371 e C372): alla ripresa di uno stato perso, e finché uno stato ripreso dalla copia non ha passato un giro intero di
# protezioni, un errore che non è di Binance per tanti giri di fila (un minuto l'uno) vale il fermo dello stato perso; prima, un campo
# storto della copia lasciava il pulsante e lo stop fermi senza fine, e una sola risposta storta di Binance chiudeva tutto
GIRI_STORTI_DOPO_LA_COPIA = 3
# 25 dicembre 2026 (C312): la fase nuova di un prelievo aspetta i redditi che non si leggono al massimo tanto; poi parte, e il prelevato si
# misura da quanto il saldo di Binance è sotto il valore del bot
ATTESA_REDDITI_PER_LA_FASE_S = 6 * 3600


def _url(percorso: str) -> str:
    url = VERO + percorso
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != HOST_VERO:
        raise ValueError(f"indirizzo non ammesso per il conto vero: {url}")
    return url


def file_caricati(radice: Path = RADICE) -> list:
    """I file del repository caricati in questo processo (i moduli di ``sys.modules`` con ``__file__`` dentro la radice), relativi
    alla radice; fuori l'ambiente Python (`.venv` sta dentro la cartella dell'app sulla macchina) e le cartelle nascoste."""
    radice = Path(radice).resolve()
    out = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        try:
            rel = Path(f).resolve().relative_to(radice)
        except (ValueError, OSError):
            continue
        if any(p in FUORI_DAL_CODICE or p.startswith(".") for p in rel.parts[:-1]):
            continue
        out.add(rel.as_posix())
    return sorted(out)


def avvio_del_processo() -> Optional[float]:
    """L'ora (epoch) in cui questo processo è partito, da `/proc` (Linux); None se non si legge."""
    try:
        campi = Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()
        btime = next(int(r.split()[1]) for r in Path("/proc/stat").read_text().splitlines() if r.startswith("btime "))
        return btime + int(campi[19]) / os.sysconf("SC_CLK_TCK")
    except Exception:  # noqa: BLE001
        return None


def _git(radice, *argomenti):
    return subprocess.run(["git", "--literal-pathspecs", "-C", str(radice), *argomenti], capture_output=True, text=True,
                          timeout=TEMPO_GIT_S)


def commit_in_esecuzione(radice: Path = RADICE) -> dict:
    """HEAD del repository adesso: ``{"commit", "data", "titolo"}`` (hash intero, data ISO del commit, titolo accorciato); se git
    non risponde ``{"errore": motivo}``. Chiamato all'avvio del processo dice quale commit il processo sta eseguendo, se
    `codice_approvato` con ``cambiati_dopo`` conferma che i file caricati sono i suoi. Non solleva mai."""
    try:
        r = _git(radice, "log", "-1", "--format=%H%n%cI%n%s", "HEAD")
        righe = r.stdout.split("\n")
        if r.returncode != 0 or len(righe) < 3 or not RE_COMMIT.fullmatch(righe[0]):
            return {"errore": f"HEAD del repository non letto ({r.stderr.strip()[:120] or 'risposta di git non attesa'})"}
        return {"commit": righe[0], "data": righe[1], "titolo": righe[2][:TITOLO_MASSIMO]}
    except Exception as exc:  # noqa: BLE001
        return {"errore": f"HEAD del repository non letto ({type(exc).__name__})"}


def _letto_davvero(fb, percorso: str) -> tuple:
    """(vero solo se Firebase ha risposto davvero a QUESTA lettura, valore). Lo dice il client (`leggi_rtdb_davvero` di
    `bot/core/firebase_client.py`); senza Firebase, con un client che non lo sa dire o con un errore vale falso (con l'ultimo
    valore noto, se c'è): chi decide sui soldi veri non prende mai per risposta un valore vecchio."""
    try:
        davvero = getattr(fb, "leggi_rtdb_davvero", None)
        if callable(davvero):
            risposto, valore = davvero(percorso)
            return risposto is True, valore
        return False, (fb.get_rtdb(percorso) if fb is not None else None)
    except Exception:  # noqa: BLE001
        return False, None


def versione_approvata(fb) -> tuple:
    """Il commit che il proprietario ha approvato dalla dashboard, da `/commands/conto_vero_versione_approvata` (`{commit, ora}`):
    ``(commit, None, True)``; altrimenti ``(None, motivo, ha_risposto)``. Senza risposta di Firebase non c'è mai un commit, nemmeno
    quello letto un minuto prima. Non solleva mai."""
    risposto, v = _letto_davvero(fb, COMANDO_VERSIONE)
    if not risposto:
        return None, "Firebase non risponde: la versione approvata dal proprietario non si legge", False
    if v is None or v == "" or v == {}:
        return None, "nessuna versione approvata dal proprietario (dashboard, scheda del conto vero, «Approva questa versione»)", True
    commit = v.get("commit") if isinstance(v, dict) else None
    if not isinstance(commit, str) or not RE_COMMIT.fullmatch(commit):
        return None, "la versione approvata scritta su Firebase non è valida (serve un commit di 40 caratteri esadecimali)", True
    return commit, None, True


def codice_riparti(fermo) -> Optional[str]:
    """Il testo esatto che conferma il «riparti» di QUESTO fermo: l'ora del fermo che il bot pubblica in `/conto_vero/fermo/ora`,
    in secondi interi (la dashboard scrive `String(Math.floor(ora))`). None se il fermo non ha un'ora leggibile: senza, il
    «riparti» non si può confermare."""
    try:
        ora = float((fermo or {}).get("ora"))
    except (TypeError, ValueError, AttributeError):
        return None
    return str(int(ora)) if math.isfinite(ora) and ora > 0 else None


def codice_approvato(radice: Path = RADICE, commit: Optional[str] = None, percorsi: tuple = PERCORSI_DEGLI_ORDINI,
                     caricati=(), cambiati_dopo: Optional[float] = None, in_memoria: Optional[str] = None,
                     nome: str = "la versione approvata") -> Optional[str]:
    """None se il codice è quello del commit ``commit`` (la versione approvata dal proprietario su Firebase, `versione_approvata`;
    all'avvio, con ``nome`` diverso, il commit in esecuzione); altrimenti il motivo. Il commit deve essere di 40 caratteri
    esadecimali e presente nel repository della macchina. Si confrontano i percorsi degli ordini e i file ``caricati`` (problema
    54): identici al commit (`git diff --quiet <commit> -- ...`), nessun file nuovo non ignorato nei percorsi, ogni file caricato
    presente nel commit; con ``in_memoria`` (il commit che il processo ha caricato all'avvio) anche quel commit uguale a questo
    negli stessi file, perché i file di adesso possono essere già quelli nuovi mentre il processo esegue ancora i vecchi; con
    ``cambiati_dopo`` (l'avvio del processo, problema 61) anche nessun file cambiato dopo quell'ora, perché il processo potrebbe
    avere in memoria la versione di prima. Non solleva mai: un errore di git vale «non approvato»."""
    if not isinstance(commit, str) or not RE_COMMIT.fullmatch(commit):
        return f"{nome} non c'è o non è un commit valido (40 caratteri esadecimali)"
    corto = commit[:8]
    da_nome = {"la versione approvata": "dalla versione approvata", "il commit in esecuzione": "dal commit in esecuzione"}.get(
        nome, f"da {nome}")

    def git(*argomenti):
        return _git(radice, *argomenti)

    caricati = [f for f in caricati if f]
    tutti = list(percorsi) + [f for f in caricati if f not in percorsi]
    try:
        r = git("rev-parse", "-q", "--verify", f"{commit}^{{commit}}")
        if r.returncode != 0:
            return (f"{nome} ({corto}) non è un commit del repository della macchina"
                    + (f" ({r.stderr.strip()[:120]})" if r.stderr.strip() else ""))
        if in_memoria and in_memoria != commit:
            if not RE_COMMIT.fullmatch(str(in_memoria)):
                return "il commit in esecuzione non si conosce: serve un riavvio"
            m = git("diff", "--quiet", in_memoria, commit, "--", *tutti)
            if m.returncode == 1:
                nomi = git("diff", "--name-only", in_memoria, commit, "--", *tutti).stdout.split()
                return (f"il processo esegue il commit {in_memoria[:8]}, diverso {da_nome} ({corto}) in: "
                        f"{', '.join(nomi[:5]) or '?'}" + (f" e altri {len(nomi) - 5}" if len(nomi) > 5 else "")
                        + ": serve un riavvio su quella versione, o l'approvazione di quella in esecuzione")
            if m.returncode != 0:
                return f"confronto fra il commit in esecuzione e {nome} ({corto}) non riuscito: {m.stderr.strip()[:120]}"
        d = git("diff", "--quiet", commit, "--", *tutti)
        if d.returncode == 1:
            nomi = git("diff", "--name-only", commit, "--", *tutti).stdout.split()
            return (f"file del codice diversi {da_nome} ({corto}): {', '.join(nomi[:5]) or '?'}"
                    + (f" e altri {len(nomi) - 5}" if len(nomi) > 5 else ""))
        if d.returncode != 0:
            return f"confronto con {nome} ({corto}) non riuscito: {d.stderr.strip()[:120]}"
        n = git("ls-files", "--others", "--exclude-standard", "--", *percorsi)
        if n.returncode != 0:
            return f"file nuovi non controllati: {n.stderr.strip()[:120]}"
        if n.stdout.split():
            return f"file nuovi nel percorso degli ordini, fuori {da_nome} ({corto}): {', '.join(n.stdout.split()[:5])}"
        if caricati:
            t = git("ls-tree", "-r", "--name-only", commit, "--", *caricati)
            if t.returncode != 0:
                return f"file caricati non controllati: {t.stderr.strip()[:120]}"
            fuori = sorted(set(caricati) - set(t.stdout.split()))
            if fuori:
                return f"file caricati nel processo che {nome} ({corto}) non ha: {', '.join(fuori[:5])}"
        if cambiati_dopo is not None:
            nel_percorso = git("ls-files", "--", *percorsi).stdout.split()
            dopo = sorted(f for f in set(nel_percorso) | set(caricati)
                          if (Path(radice) / f).exists() and (Path(radice) / f).stat().st_mtime >= cambiati_dopo)
            if dopo:
                return f"file cambiati dopo l'avvio del processo (in memoria forse la versione di prima): {', '.join(dopo[:5])}"
    except Exception as exc:  # noqa: BLE001
        return f"git non eseguito ({type(exc).__name__})"
    return None


class ClienteVero(demo.ClienteDemo):
    """Le richieste al conto vero dei future, firmate con la chiave del conto vero. ``blocco``: se c'è un motivo, ogni ordine che non
    sia «solo riduzione» si rifiuta qui, prima di partire (le chiusure passano); lo aggiorna `ContoVeroG1` a ogni giro e nasce chiuso."""

    NOME = "conto_vero"

    def __init__(self, chiave: str, segreto: str, http: Callable = requests.request) -> None:
        super().__init__(chiave, segreto, http)
        self.blocco: Optional[str] = "condizioni del conto vero non ancora controllate"

    @staticmethod
    def _url(percorso: str) -> str:
        return _url(percorso)

    def chiedi(self, metodo: str, percorso: str, parametri: Optional[dict] = None, firmata: bool = False):
        if (self.blocco and metodo in ("POST", "PUT") and percorso in PERCORSI_ORDINE
                and str((parametri or {}).get("reduceOnly", "")).lower() != "true"):
            raise RuntimeError(f"{metodo} {percorso}: ordine rifiutato dal conto vero ({self.blocco}); passano solo le chiusure")
        return super().chiedi(metodo, percorso, parametri, firmata)


class ContoVeroG1(demo.DemoG1):
    NOME = "conto_vero"
    HOST = HOST_VERO
    COMANDO_CHIUDI, COMANDO_RIPARTI = COMANDO_CHIUDI, COMANDO_RIPARTI
    INTERRUTTORE_DI_SERIE, FILE_CAPITALE_DI_SERIE = INTERRUTTORE, FILE_CAPITALE
    FILE_COMANDI_DI_SERIE = (FILE_CHIUDI,)
    LEVA, STOP_CONTO, PAVIMENTO_RIPARTI, CAPITALE_MASSIMO = LEVA, STOP_CONTO, PAVIMENTO_RIPARTI, CAPITALE_MASSIMO
    RIPARTENZA_DA_SOLA = RIPARTENZA_DA_SOLA
    SOMMA_PESI_MASSIMA, PESO_MASSIMO_MONETA = SOMMA_PESI_MASSIMA, PESO_MASSIMO_MONETA
    STRATEGIA = STRATEGIA                       # F5 (dal 3 dicembre 2026, decisione del proprietario; G1 dal 28 novembre al 3 dicembre)
    ETA_MASSIMA_DECISIONE_S, QUANDO_DECIDE = ETA_MASSIMA_DECISIONE_S, QUANDO_DECIDE
    RIPARTE_IL_LUNEDI, DECIDE_IL_LUNEDI = RIPARTE_IL_LUNEDI, DECIDE_IL_LUNEDI
    VALORE_MASSIMO_PER_ORDINI = VALORE_MASSIMO_PER_ORDINI
    CAPITALE_MINIMO = CAPITALE_MINIMO
    TOLLERANZA_SALDO, TOLLERANZA_SALDO_MINIMA, LETTURE_SALDO_SOTTO = TOLLERANZA_SALDO, TOLLERANZA_SALDO_MINIMA, LETTURE_SALDO_SOTTO
    MANCA_CHIAVE = f"manca la chiave del conto vero ({CHIAVE_ENV} e {SEGRETO_ENV} nell'ambiente del bot)"
    CHIAVE_ILLEGGIBILE = "chiave del conto vero non leggibile"
    CHIAVE_VALORE_VERO = "valore_vero_del_conto"
    # audit del 26 novembre 2026 (correzioni del 27 novembre, `demo_binance.py` in cima): il conto vero non salta le monete che il demo
    # non può avere (ogni rifiuto qui è vero e va nell'allarme `ordini_rifiutati`) e non fa la lettura di ogni ora del demo; gli
    # allarmi nuovi vanno al telefono come quelli del demo
    SALTA_NON_DISPONIBILI = False
    LETTURA_ORARIA = False
    CHI_AL_TELEFONO = "CONTO VERO di Binance"

    def __init__(self, fb, cliente: Optional[ClienteVero] = None, file_stato: Path = FILE_STATO, file_g1: Path = FILE_STRATEGIA,
                 interruttore: Path = INTERRUTTORE, file_chiudi: Path = FILE_CHIUDI,
                 file_capitale: Path = FILE_CAPITALE, verifica_codice: Optional[Callable[[], Optional[str]]] = None,
                 radice: Path = RADICE, avvisa: Optional[Callable[[str], None]] = None,
                 file_f5: Path = FILE_PAPER_F5, file_g11: Path = FILE_PAPER_G11) -> None:
        if cliente is not None and not isinstance(cliente, ClienteVero):
            raise TypeError("il conto vero parla solo con ClienteVero (fapi.binance.com)")
        # nessun file per il «riparti» (12 novembre 2026): alla classe del demo va un file sempre vuoto, e `_comando_file` qui sotto
        # non lo guarda nemmeno
        super().__init__(fb, cliente=cliente, file_stato=file_stato, file_g1=file_g1, interruttore=interruttore,
                         file_chiudi=file_chiudi, file_riparti=NESSUN_FILE, file_capitale=file_capitale, avvisa=avvisa)
        self.radice = Path(radice)
        self.file_f5, self.file_g11 = Path(file_f5), Path(file_g11)   # le due parti della miscela (solo con ``STRATEGIA`` «F5+G11»)
        self._versione: dict = {}                         # HEAD del repository all'avvio del processo (`commit_in_esecuzione`)
        self._approvata: Optional[str] = None             # il commit approvato letto da Firebase all'ultimo controllo
        self._versione_muta = 0                           # controlli di fila senza risposta di Firebase
        self._versione_scritta: Optional[dict] = None     # l'ultima `/conto_vero/versione` arrivata davvero su Firebase
        self._conferma_attesa: Optional[str] = None       # la conferma del «riparti» del fermo in corso (`_da_fermo`)
        self._riparti_da_solo = False                     # in questo giro il «riparti» lo dà la ripartenza dopo lo stop (12 dicembre)
        self._giri_storti = 0                             # giri di fila con un errore dopo uno stato perso (C371, C372)
        self._pulsante_visto = False                      # in questo giro il pulsante è stato premuto (C350: da fermo tiene fermo)
        self._esito_da_solo: Optional[bool] = None        # l'esito del controllo del «riparti» in quel giro
        self._verifica_finta = verifica_codice is not None   # solo nei test: nessuna versione da leggere o da pubblicare
        # il codice che questo processo ha in memoria deve essere un commit riconoscibile: HEAD del repository all'avvio, con i file
        # caricati uguali e nessuno cambiato dopo l'avvio. Altrimenti niente ordini finché non si riavvia, anche se dopo i file
        # tornano uguali (problemi 54 e 61): quello che gira non è una versione che il proprietario possa approvare
        if verifica_codice is None:
            self._versione = commit_in_esecuzione(self.radice)
            self._verifica_codice = self._verifica_versione
            self._codice_all_avvio = self._versione.get("errore") or codice_approvato(
                radice=self.radice, commit=self._versione.get("commit"), caricati=file_caricati(self.radice),
                cambiati_dopo=avvio_del_processo() or _IMPORTATO_ALLE, nome="il commit in esecuzione")
        else:
            self._verifica_codice = verifica_codice
            self._codice_all_avvio = verifica_codice()
        # problema 77: prima del primo controllo il codice non vale «approvato»
        self._codice_ora: Optional[str] = self._codice_all_avvio or "versione approvata non ancora letta"
        self._codice_controllato = 0.0
        self._controllato_da_spento = False               # l'ultimo controllo era da spento: all'accensione se ne fa uno subito
        self._letta_davvero: Optional[tuple] = None        # (commit approvato o None, ora) dall'ultima risposta vera di Firebase
        self._fermo_da_riscrivere = False                  # problema 76: l'ultima scrittura di /conto_vero/fermo non è arrivata
        self.cronometro: Callable[[], float] = time.monotonic   # quanto dura una lettura (problema 75); nei test uno finto
        self._spento_scritto: Optional[str] = None
        self._motivo_spento_ora: Optional[str] = None
        self._blocco_ora: Optional[str] = None
        self._firebase_letto: Optional[dict] = None      # /conto_vero/acceso_dal o /conto_vero/fermo, letto una volta
        self._capitale_cr: Optional[float] = None         # il capitale della fase in corso (None prima della prima fase)
        self._redditi = 0.0                               # i redditi del conto dalla partenza della fase (problema 58)
        self._redditi_letti = 0.0
        self._dry_run_letto: tuple = (object(), True)
        self._solo_della_fase = False                     # 28 novembre 2026: i motivi del blocco li toglie una fase nuova
        self._saldo_della_fase: Optional[float] = None    # il saldo USDT letto per la fase nuova (`_capitale_dopo_le_chiusure`)
        self._info_capitale: Optional[dict] = None        # il capitale della fase in corso, per `/conto_vero/stato`
        self.orologio: Callable[[], float] = time.time   # l'ora vera (problema 65); nei test un orologio finto
        # 13 dicembre 2026 (punto 9): l'ultimo stato salvato da questo processo (dopo l'accensione) e l'ultima copia arrivata su Firebase
        self._in_memoria: Optional[str] = None
        self._copia_scritta: Optional[str] = None

    # ---- niente eventi sul conto vero ----
    def eventi_accesi(self) -> bool:
        return False

    def eventi_aperti(self) -> dict:
        return {}

    # ---- (a) e (b) ----
    def acceso(self) -> bool:
        """Per il giro ereditato dal demo, che lo decide qui sopra: `tick` gira anche senza interruttore, nel solo modo protezione."""
        return True

    def interruttore_acceso(self) -> bool:
        return demo.DemoG1.acceso(self)

    def _dry_run(self) -> bool:
        """`DRY_RUN` con `_get_bool_sicuro`, riletto solo quando il valore cambia (problema 63: l'avviso di un valore scritto male una
        volta, non a ogni giro)."""
        grezzo = os.environ.get("DRY_RUN")
        if self._dry_run_letto[0] != grezzo:
            self._dry_run_letto = (grezzo, _get_bool_sicuro("DRY_RUN"))
        return self._dry_run_letto[1]

    def motivo_spento(self) -> Optional[str]:
        if not self.interruttore_acceso():
            return f"manca l'interruttore ops/{self.interruttore.name}"
        if self._dry_run():
            return "DRY_RUN vale vero (solo «false» scritto così lo spegne)"
        return None

    def cliente(self) -> Optional[ClienteVero]:
        if self._cliente is None:
            k, s = os.environ.get(CHIAVE_ENV, ""), os.environ.get(SEGRETO_ENV, "").replace("\\n", "\n")
            if k and s:
                self._cliente = ClienteVero(k, s)
        return self._cliente

    def tick(self, now: float) -> None:
        self._ora_del_giro = now
        self._aggiorna_miscela()
        try:
            self._giro_del_conto_vero(now)
        finally:                                       # C364: la copia dello stato una volta per giro, dopo le chiusure
            self._copia_su_firebase()

    def _aggiorna_miscela(self) -> None:
        """Con la miscela (``STRATEGIA`` «F5+G11»), prima del giro: il file della decisione (``file_g1``) composto da quelli del paper di
        F5 e di G11 (`miscela.aggiorna`), solo se c'è una decisione nuova con le due parti giuste; con F5 niente. Un errore qui non
        ferma il giro: il file resta quello di prima, e una decisione vecchia non si esegue (``ETA_MASSIMA_DECISIONE_S``)."""
        if self.STRATEGIA != miscela.STRATEGIA:
            return
        try:
            # C388: il file della decisione non è mai uno dei due file del paper (la miscela li leggerebbe e ne riscriverebbe uno)
            if Path(self.file_g1).resolve() in {Path(self.file_f5).resolve(), Path(self.file_g11).resolve()}:
                raise ValueError(f"il file della decisione {self.file_g1} è un file del paper")
            miscela.aggiorna(self.file_f5, self.file_g11, self.file_g1)
        except Exception as exc:  # noqa: BLE001
            print(f"[{self.NOME}] miscela: file della decisione non aggiornato ({type(exc).__name__}: {exc})")

    def _compra_dal_dopo_lo_stop(self, giorno_stop: int) -> Optional[int]:
        """Con la miscela, che decide ogni giorno, il primo giorno in cui si compra dopo lo stop sul conto: il primo lunedì dopo il
        giorno dello stop (il proprietario, 12 dicembre 2026: «va bene il lunedì dopo»; F5 decide solo il lunedì e ci arriva da sola).
        Con F5 None: vale ``ultimo_giorno`` come prima. Revisione del 18 dicembre, C387: un campo a parte (``compra_dal``), perché un
        ``ultimo_giorno`` nel futuro il giro del demo lo azzera (problema 45) e la miscela ricomprerebbe il giorno dopo."""
        if not self.RIPARTE_IL_LUNEDI:
            return None
        return miscela.lunedi_di(giorno_stop) + 7

    def _aspetta_il_lunedi(self, st: dict, giorno: int) -> bool:
        """Vero se la decisione del giorno ``giorno`` viene prima di ``compra_dal`` (la miscela dopo lo stop aspetta il lunedì): niente
        ordini nuovi, senza allarme. Alla prima decisione da ``compra_dal`` in poi il campo si toglie."""
        try:
            compra_dal = int(st.get("compra_dal") or 0)
        except (TypeError, ValueError):
            compra_dal = 0
        if not compra_dal:
            st.pop("compra_dal", None)
            return False
        if giorno and int(giorno) >= compra_dal:
            st.pop("compra_dal", None)
            return False
        return True

    def _decisione_da_non_eseguire(self, st: dict, now: float, giorno: int, fuori: Optional[str]) -> bool:
        da_non = super()._decisione_da_non_eseguire(st, now, giorno, fuori)
        return self._aspetta_il_lunedi(st, giorno) or da_non

    def _giro_del_conto_vero(self, now: float) -> None:
        self._esiti_del_telefono()                     # problema 211: anche da spento, quando il giro del demo qui sotto non parte
        self._controlla_versione(now)                  # anche da spento: la dashboard mostra la versione prima dell'accensione
        motivo = self.motivo_spento()
        self._motivo_spento_ora = motivo
        if motivo and not self._protezioni_da_spento(now, motivo):
            return
        if not motivo:
            self._spento_scritto = None
        if self._cliente is not None:                  # il freno del cliente si riapre solo dopo il controllo di questo giro
            self._cliente.blocco = "condizioni di questo giro non ancora controllate"
        super().tick(now)
        if self._fermo_da_riscrivere:                  # problema 76: senza il fermo su Firebase la dashboard non può far ripartire
            self._scrivi("fermo", self.carica().get("fermo") or None)
        if motivo:                                     # da fermo il conto vuoto lo dice `_da_fermo`; lo stato lo scrive il giro dopo
            st = self.carica()
            if (st.get("fermo") or {}).get("vuoto") and not st.get("spento_vuoto"):
                st["spento_vuoto"] = now
                self.salva(st)
                print(f"[{self.NOME}] spento ({motivo}) e conto vuoto: da adesso nessuna richiesta a Binance")

    # ---- (c): la versione approvata dal proprietario su Firebase ----
    def _verifica_versione(self) -> Optional[str]:
        """Il controllo del minuto: None se il commit approvato dal proprietario c'è, Firebase ha risposto adesso, e sia il commit
        che il processo ha in memoria sia i file di adesso sono quelli di quel commit; altrimenti il motivo. Una lettura persa
        capita: si riprova una volta, subito, se la prima non ha aspettato oltre ``SECONDA_LETTURA_ENTRO_S`` (problema 75). Senza
        risposta vale solo il commit dell'ultima risposta vera, se è di non oltre ``APPROVAZIONE_SENZA_RISPOSTA_S`` fa (problema
        74), sempre con il confronto di git qui sotto; una risposta vera senza approvazione (revocata) vale subito."""
        ora = self.orologio()
        for _ in range(2):
            inizio = self.cronometro()
            commit, motivo, risposto = versione_approvata(self.fb)
            if risposto or self.cronometro() - inizio > SECONDA_LETTURA_ENTRO_S:
                break
        self._versione_muta = 0 if risposto else self._versione_muta + 1
        if risposto:
            self._letta_davvero = (commit, ora)
        elif self._letta_davvero and self._letta_davvero[0]:
            if 0 <= ora - self._letta_davvero[1] <= APPROVAZIONE_SENZA_RISPOSTA_S:
                commit, motivo = self._letta_davvero[0], None
            else:
                motivo = (f"Firebase non risponde e l'approvazione letta l'ultima volta è di oltre "
                          f"{APPROVAZIONE_SENZA_RISPOSTA_S // 60} minuti fa: la versione approvata dal proprietario non si legge")
        self._approvata = commit
        if motivo:
            return motivo
        return codice_approvato(radice=self.radice, commit=commit, caricati=file_caricati(self.radice),
                                in_memoria=self._versione.get("commit"))

    def _controlla_versione(self, now: float) -> None:
        """Ogni ``OGNI_CONTROLLO_CODICE_S`` (da spento ogni ``OGNI_CONTROLLO_CODICE_DA_SPENTO_S``, problema 75; all'accensione subito):
        rilegge la versione approvata e rifà il confronto; a ogni giro scrive `/conto_vero/versione` se è cambiata o se la
        scrittura di prima non è arrivata. Non solleva mai: le protezioni del giro non si fermano per questo."""
        spento = self.motivo_spento() is not None
        intervallo = OGNI_CONTROLLO_CODICE_DA_SPENTO_S if spento else OGNI_CONTROLLO_CODICE_S
        if not (0 <= now - self._codice_controllato < intervallo) or (self._controllato_da_spento and not spento):
            self._codice_controllato, self._controllato_da_spento = now, spento
            try:
                self._codice_ora = self._verifica_codice()
            except Exception as exc:  # noqa: BLE001
                self._codice_ora = f"controllo della versione non riuscito ({type(exc).__name__})"
        self._pubblica_versione(now)

    def _blocco_del_codice(self) -> Optional[str]:
        """Perché il codice ferma gli ordini nuovi, in una frase; None se è quello approvato."""
        if self._codice_all_avvio:
            return (f"il codice caricato all'avvio non è una versione che si possa approvare ({self._codice_all_avvio}): serve un "
                    f"riavvio")
        return self._codice_ora

    def _pubblica_versione(self, now: float) -> None:
        """`/conto_vero/versione` per la dashboard: il commit in esecuzione (HEAD all'avvio del processo: hash, data, titolo), se i
        file caricati sono uguali a quel commit (``pulito``), il commit approvato letto e se coincidono (altrimenti ``blocco``).
        Si scrive quando cambia e si riprova finché la scrittura non è confermata; non mentre Firebase non risponde (problema 75)."""
        if self._verifica_finta or self.fb is None or self._versione_muta:
            return
        blocco = self._blocco_del_codice()
        v = {"commit": self._versione.get("commit"), "data": self._versione.get("data"), "titolo": self._versione.get("titolo"),
             "strategia": self.STRATEGIA,             # problema 183: la strategia che questo codice esegue
             "pulito": self._codice_all_avvio is None, "motivo": self._codice_all_avvio, "approvata": self._approvata,
             "coincidono": blocco is None, "blocco": blocco}
        v = {k: x for k, x in v.items() if x is not None}
        if v == self._versione_scritta:
            return
        try:
            if self.fb.set_rtdb(f"/{self.NOME}/versione", {**v, "aggiornato": now}) is not False:
                self._versione_scritta = v
        except Exception:  # noqa: BLE001
            pass

    def _protezioni_da_spento(self, now: float, motivo: str) -> bool:
        """Problema 53: senza interruttore o con `DRY_RUN` vero niente ordini nuovi. Se il conto vero è stato acceso almeno una volta
        e Binance non ha ancora detto il conto vuoto, restano stop, pulsante e chiusure da fermo (solo ordini «solo riduzione»): vero.
        Mai acceso, o già vuoto: nessuna richiesta e nessuna chiave letta (falso)."""
        st = self.carica()
        if st.get("spento_vuoto") or not self._acceso_una_volta(st):
            if self._cliente is not None:
                self._cliente.blocco = motivo
            self._scrivi_spento(now, motivo, "conto vuoto: nessuna richiesta a Binance" if st.get("spento_vuoto") else None)
            return False
        chiave = f"protezioni|{motivo}"
        if self._spento_scritto != chiave:
            self._spento_scritto = chiave
            print(f"[{self.NOME}] spento ({motivo}): niente ordini nuovi; stop sul conto, pulsante e chiusure restano attivi finché "
                  f"Binance non dice il conto vuoto")
        return True

    def _scrivi_spento(self, now: float, motivo: str, aggiunta: Optional[str]) -> None:
        chiave = f"{motivo}|{aggiunta}"
        if self._spento_scritto == chiave:
            return
        self._spento_scritto = chiave
        testo = f"spento: {motivo}" + (f"; {aggiunta}" if aggiunta else "")
        print(f"[{self.NOME}] {testo}")
        self._scrivi("stato", {"stato": testo, "acceso": False, "aggiornato": now})
        st = self.carica()
        if st and st.get("blocco") != motivo:          # alla riaccensione la decisione non ancora eseguita si esegue (13 dicembre)
            st["blocco"] = motivo
            self.salva(st)

    def _acceso_su_firebase(self) -> Optional[dict]:
        """`/conto_vero/acceso_dal` o `/conto_vero/fermo` su Firebase (letti una volta per processo, aggiornati quando li scrive questo
        processo): il segno che il conto vero è già stato acceso, anche con il file di stato perso."""
        if self._firebase_letto is None:
            if self.fb is None:
                return None
            (risposto_a, a), (risposto_f, f) = (_letto_davvero(self.fb, f"/{self.NOME}/acceso_dal"),
                                                _letto_davvero(self.fb, f"/{self.NOME}/fermo"))
            trovato = (a if isinstance(a, dict) and a else None) or (f if isinstance(f, dict) and f else None)
            # problema 66: il «mai acceso» si tiene solo se Firebase ha risposto davvero a tutte e due le letture; altrimenti si
            # rilegge al giro dopo (un segno trovato vale anche dall'ultimo valore noto: è il lato prudente)
            if trovato or (risposto_a and risposto_f):
                self._firebase_letto = trovato or {}
            return trovato
        return self._firebase_letto or None

    def _acceso_una_volta(self, st: dict) -> bool:
        return bool(st.get("acceso_dal") or st.get("fermo") or self._acceso_su_firebase())

    def _mai_acceso_detto_da_firebase(self) -> bool:
        """Problema 66 (prova r1 della revisione dell'8 novembre 2026): vero solo quando Firebase ha risposto davvero sulla traccia
        dell'accensione. Con lo stato locale che non dice niente e Firebase muto non si sa se il conto era già acceso (e magari
        fermo): la prima accensione aspetta la risposta."""
        self._acceso_su_firebase()
        return self._firebase_letto is not None

    def _scrivi(self, ramo: str, valore) -> None:
        self._ricorda_scritto(ramo, valore)            # problema 211, come il demo
        if ramo in ("acceso_dal", "fermo") and isinstance(valore, dict) and valore:
            self._firebase_letto = valore
        if ramo == "stato" and isinstance(valore, dict) and valore.get("stato") == "acceso" and self._blocco_ora:
            valore = {**valore, "stato": f"solo protezioni, niente ordini nuovi: {self._blocco_ora}"}
        if ramo == "stato" and isinstance(valore, dict) and valore.get("equity") is not None and self._info_capitale:
            valore = {**valore, "capitale_della_fase": self._info_capitale}   # 28 novembre 2026: saldo letto, tetto, limitato
        if self.fb is None:                            # come il demo (`DemoG1._scrivi`), più l'esito del fermo
            return
        try:                                           # C360: un Firebase che solleva vale come una scrittura non arrivata
            arrivata = self.fb.set_rtdb(f"/{self.NOME}/{ramo}", valore) is not False
        except Exception as exc:  # noqa: BLE001
            print(f"[{self.NOME}] scrittura di /{self.NOME}/{ramo} su Firebase non riuscita ({type(exc).__name__})")
            arrivata = False
        if ramo == "fermo":                            # problema 76: si riscrive a ogni giro finché non arriva
            self._fermo_da_riscrivere = not arrivata

    # ---- lo stato perso (57) e il valore del conto (58), a ogni giro prima delle protezioni ----
    def conto_ridotto(self, c: ClienteVero, st: dict, now: float) -> dict:
        st = self._stato_perso(c, st, now)

        def passo(x: dict) -> dict:
            x = self._fase_dal_saldo(x, now)
            self._aggiorna_redditi(c, x, now)
            return x
        return self._passo_dopo_la_copia(st, now, passo)

    def _passo_dopo_la_copia(self, st: dict, now: float, passo: Callable[[dict], dict]) -> dict:
        """C371 (revisione del 16 dicembre 2026): finché uno stato ripreso dalla copia su Firebase non ha passato un giro intero
        (``da_provare``), un errore che non è di Binance in ``GIRI_STORTI_DOPO_LA_COPIA`` giri di fila vale il fermo dello stato perso
        (chiusure fino al conto vuoto), e il passo si rifà da lì nello stesso giro. Uno stato non ripreso dalla copia: niente cambia."""
        if not (st.get("ripreso_dalla_copia") or {}).get("da_provare"):
            return passo(st)
        try:
            return passo(st)
        except (demo.LimiteBinance, requests.RequestException, RuntimeError):
            raise
        except Exception as exc:  # noqa: BLE001
            self._giri_storti += 1
            if self._giri_storti < GIRI_STORTI_DOPO_LA_COPIA:
                raise
            errore = f"{type(exc).__name__}: {demo.senza_firma(exc)[:120]}"
            print(f"[{self.NOME}] lo stato ripreso dalla copia dà errore da {self._giri_storti} giri ({errore}): fermo dello stato perso")
            nuovo = self._fermo_dello_stato_perso({}, now, self._acceso_su_firebase(), (
                f"stato del conto vero perso e la copia su Firebase non si usa ({errore}): fermo, chiusure fino al conto vuoto, poi "
                f"«Riparti» in due passi dalla dashboard"))
            self._giri_storti, self._capitale_cr, self._redditi = 0, None, 0.0
            return passo(nuovo)

    def capitale_voluto(self) -> Optional[float]:
        """Il file facoltativo del capitale come nel demo; in più (revisione del 3 dicembre, C306) un numero sotto il capitale minimo non
        vale: si tratta come un file sbagliato (niente ordini nuovi, l'allarme `capitale` lo dice)."""
        v = super().capitale_voluto()
        if v is not None and v < self.CAPITALE_MINIMO:
            self.capitale_errato = (f"capitale nel file {self.file_capitale.name} ({v:g} USDT) sotto il minimo di "
                                    f"{self.CAPITALE_MINIMO:,.0f} con cui la strategia è stata provata")
            return None
        return v

    def _fase_dal_saldo(self, st: dict, now: float) -> dict:
        """28 novembre 2026 (in cima, «Il capitale»): al posto del capitale del file del demo (`DemoG1.conto_ridotto`), se serve una
        fase nuova. ``capitale_in_attesa`` è il tetto della fase nuova (`CAPITALE_MASSIMO`, o il numero più basso del file); il
        capitale lo fissa `parti_da_zero` dal saldo dopo le chiusure, alla decisione di G1. Una fase nuova serve alla prima
        accensione (nessuna fase), dopo un prelievo (``st['prelievo']``, da `motivo_niente_ordini`) e con un numero nuovo nel file
        (o il file tolto). Un file che non vale (`capitale_errato`) ferma gli ordini nuovi (`motivo_niente_ordini`) e non cambia
        niente qui."""
        limite = self.capitale_voluto()
        self._allarme(st, now, "capitale", self.capitale_errato and (
            f"{self.capitale_errato}: niente ordini nuovi finché il file non si corregge o si toglie (il capitale è il saldo letto "
            f"da Binance; il file è solo un limite più basso facoltativo)"), file=self.file_capitale.name)
        cr = st.get("conto_ridotto")
        self._scarto = float(cr["valore_vero_all_avvio"]) - float(cr["capitale"]) if cr else 0.0
        if self.capitale_errato:
            return st
        if not cr:
            perche = "prima fase"
        elif limite != cr.get("limite_del_file"):     # revisione del 3 dicembre, C299: il file nuovo vince sul prelievo (niente
            perche = "file tolto" if limite is None else f"numero nuovo nel file ({limite:g})"   # stop portato su quel capitale)
        elif st.get("prelievo"):
            perche = "prelievo"
        elif st.get("sopra_il_minimo"):
            perche = "saldo tornato sopra il minimo"
        else:
            perche = None
        if perche is None:
            if st.pop("capitale_in_attesa", None) is not None:
                self._scrivi("capitale_in_attesa", None)
            st.pop("fase_nuova", None)
            return st
        tetto = min(self.CAPITALE_MASSIMO, limite) if limite is not None else self.CAPITALE_MASSIMO
        if st.get("capitale_in_attesa") != tetto or (st.get("fase_nuova") or {}).get("perche") != perche:
            st["capitale_in_attesa"] = tetto
            st["fase_nuova"] = {"perche": perche, "chiesta": now}
            self._scrivi("capitale_in_attesa", {"capitale": tetto, "tetto": tetto, "perche": perche, "chiesto": now,
                                                "nota": f"il capitale sarà il saldo USDT dei future alla decisione di "
                                                        f"{self.STRATEGIA} dopo, al massimo {tetto:g}"})
            print(f"[{self.NOME}] fase nuova ({perche}): alla prossima decisione di {self.STRATEGIA} si parte dal conto vuoto con "
                  f"il saldo USDT dei future letto da Binance" + (f", al massimo {tetto:g} USDT (il file)" if limite is not None else
                                                                   ", tutto"))
        return st

    # ---- lo stato non si perde (il proprietario, 13 dicembre 2026, punto 9) ----
    def salva(self, st: dict) -> None:
        """Come il demo (il file locale, scritto per intero e poi sostituito); in più, dopo l'accensione (``acceso_dal`` o ``fermo``
        nello stato), lo stato resta in memoria (anche quando il file non si scrive, C360) e alla fine del giro va su Firebase in
        `/conto_vero/stato_copia` (`_copia_su_firebase`). Prima dell'accensione niente copia: così uno stato perso e non ancora ripreso
        (quasi vuoto) non cancella la copia buona."""
        try:
            super().salva(st)
        finally:
            if st.get("acceso_dal") or st.get("fermo"):
                self._in_memoria = json.dumps(st, ensure_ascii=False, sort_keys=True)

    def _copia_su_firebase(self) -> None:
        """La copia dello stato (``{ora, stato}``, lo stato come testo JSON: Firebase non accetta tutte le chiavi dello stato e perde liste
        e oggetti vuoti), quando cambia e finché la scrittura non arriva. C364 (revisione del 15 dicembre 2026): una volta per giro, alla
        fine di `tick`, dopo le chiusure (prima era a ogni salvataggio, anche prima delle chiusure dello stop). Non solleva mai."""
        testo = self._in_memoria
        if self.fb is None or testo is None or testo == self._copia_scritta:
            return
        try:
            if self.fb.set_rtdb(f"/{self.NOME}/{RAMO_COPIA}", {"ora": self.orologio(), "stato": testo}) is not False:
                self._copia_scritta = testo
        except Exception as exc:  # noqa: BLE001
            print(f"[{self.NOME}] copia dello stato su Firebase non scritta ({type(exc).__name__}): si riprova al giro dopo")

    @staticmethod
    def _stato_da_testo(testo) -> Optional[dict]:
        """Lo stato da una copia (il testo JSON): solo un oggetto con ``acceso_dal`` o ``fermo``; altrimenti None."""
        if not isinstance(testo, str) or not testo:
            return None
        try:
            st = json.loads(testo)
        except ValueError:
            return None
        return st if isinstance(st, dict) and (st.get("acceso_dal") or st.get("fermo")) else None

    def _stato_perso(self, c: ClienteVero, st: dict, now: float) -> dict:
        """Il file di stato manca (o non si legge) ma il conto vero era già stato acceso (Firebase): il proprietario, 13 dicembre 2026
        (punto 9): la memoria non si deve perdere. In ordine: (1) l'ultimo stato salvato da questo processo; (2) la copia su Firebase
        (`salva`), se Firebase risponde davvero: se il fermo scritto su Firebase non è quello della copia (un fermo arrivato dopo
        l'ultima copia), il conto resta fermo come prima (problema 57: chiusure fino al conto vuoto, poi «riparti» in due passi);
        (3) senza copia, con un fermo su Firebase, lo stesso fermo dello stato perso; senza copia e senza fermo niente si chiude: lo stop
        resta attivo con il saldo di Binance come nuovo massimo (`_stato_ricostruito`). Con Firebase che non risponde la copia non si
        legge: lo stato resta segnato (``stato_da_riprendere``, nel file: vale anche dopo un riavvio), niente ordini nuovi
        (`motivo_niente_ordini`) e si riprova al giro dopo. Uno stato che c'è, anche senza ``acceso_dal`` né ``fermo`` (prima
        dell'accensione), non è perso: perso vuol dire il file mancante o illeggibile (``carica`` dà {}), o il segno."""
        if st.get("acceso_dal") or st.get("fermo"):
            return st
        segno_perso = st.get("stato_da_riprendere")
        if st and not segno_perso:
            return st
        illeggibile = bool(segno_perso.get("illeggibile")) if segno_perso else self.file_stato.exists()
        prima = self._acceso_su_firebase()
        if not (illeggibile or prima):
            if self._firebase_letto is None:           # Firebase non ha ancora detto se il conto era acceso (66): si riguarda dopo
                st["stato_da_riprendere"] = {"ora": now, "illeggibile": False}
            else:                                      # ha risposto: mai acceso, niente da riprendere
                st.pop("stato_da_riprendere", None)
            return st
        nome = f"{self.file_stato.name} {'illeggibile' if illeggibile else 'mancante'}"
        # C363 (revisione del 15 dicembre 2026): la ripresa gira prima del pulsante e dello stop; se non riesce per un dato che non va
        # (la copia malformata, la riga USDT del saldo che manca o a zero) vale il fermo dello stato perso di prima (problema 57: fermo,
        # chiusure fino al conto vuoto, «riparti» in due passi), che non ha bisogno né di Binance né della copia. Binance che limita,
        # rifiuta o non risponde: si riprova al giro dopo (lì nemmeno le chiusure potrebbero partire)
        # (dal 25 dicembre, C372: per ``GIRI_STORTI_DOPO_LA_COPIA`` giri di fila; una sola risposta storta di Binance non chiude tutto)
        try:
            ripreso = self._riprendi_lo_stato(c, st, now, nome, illeggibile, segno_perso, prima)
            self._giri_storti = 0
            return ripreso
        except (demo.LimiteBinance, requests.RequestException, RuntimeError):
            raise
        except Exception as exc:  # noqa: BLE001
            self._giri_storti += 1
            if self._giri_storti < GIRI_STORTI_DOPO_LA_COPIA:
                raise
            self._giri_storti = 0
            errore = f"{type(exc).__name__}: {demo.senza_firma(exc)[:120]}"
            print(f"[{self.NOME}] ripresa dello stato perso non riuscita ({errore}): fermo dello stato perso")
            return self._fermo_dello_stato_perso({}, now, prima, (
                f"stato del conto vero perso ({nome}) e ripresa non riuscita ({errore}): fermo, chiusure fino al conto vuoto, poi "
                f"«Riparti» in due passi dalla dashboard"))

    @staticmethod
    def _controlla_la_copia(st: dict) -> None:
        """C363: le parti e i numeri della copia su Firebase che il giro usa subito dopo la ripresa; una copia malformata solleva
        ``ValueError`` (o ``TypeError``, ``KeyError``) e vale il fermo dello stato perso."""
        for k in ("conto_ridotto", "redditi", "fermo", "allarmi", "obiettivi", "ordini", "stop_da_ricontare"):
            if st.get(k) is not None and not isinstance(st[k], dict):
                raise ValueError(f"copia malformata: «{k}» non è un oggetto")
        cr = st.get("conto_ridotto")
        numeri = [st.get("massimo"), st.get("capitale_iniziale"), st.get("ultimo_giorno"), (st.get("redditi") or {}).get("somma"),
                  st.get("compra_dal")]
        numeri += [cr["capitale"], cr["valore_vero_all_avvio"]] if cr else []
        r = st.get("redditi")
        if r:                                          # C371: la forma dei redditi, letti a ogni giro prima del pulsante e dello stop
            numeri += [int(r["inizio_ms"]), int(r["letto_fino_ms"])]
            for k in ("visti", "non_contati"):
                if r.get(k) is not None and not isinstance(r[k], dict):
                    raise ValueError(f"copia malformata: «redditi.{k}» non è un oggetto")
                numeri += list((r.get(k) or {}).values())
        for v in numeri:
            if v is not None and not math.isfinite(float(v)):
                raise ValueError("copia malformata: un numero non finito")

    def _riprendi_lo_stato(self, c: ClienteVero, st: dict, now: float, nome: str, illeggibile: bool, segno_perso: Optional[dict],
                           prima: Optional[dict]) -> dict:
        """La ripresa dello stato perso di `_stato_perso` (dalla memoria, dalla copia o ricostruito); un errore risale."""
        ripreso, da = self._stato_da_testo(self._in_memoria), "dall'ultimo stato salvato da questo processo"
        if ripreso is None:
            risposto_c, copia = _letto_davvero(self.fb, f"/{self.NOME}/{RAMO_COPIA}")
            risposto_f, fermo_fb = _letto_davvero(self.fb, f"/{self.NOME}/fermo")
            if not (risposto_c and risposto_f):
                motivo = (f"stato del conto vero perso ({nome}) e Firebase non risponde: la copia dello stato non si legge; niente "
                          f"ordini nuovi finché non risponde (il pulsante resta)")
                if (segno_perso or {}).get("motivo") != motivo:
                    print(f"[{self.NOME}] {motivo}")
                st["stato_da_riprendere"] = {"ora": now, "illeggibile": illeggibile, "motivo": motivo}
                return st
            fermo_fb = fermo_fb if isinstance(fermo_fb, dict) and fermo_fb else None
            ripreso = self._stato_da_testo(copia.get("stato") if isinstance(copia, dict) else None)
            if ripreso is None:
                if fermo_fb:
                    return self._fermo_dello_stato_perso({}, now, prima, (
                        f"stato del conto vero perso ({nome}), nessuna copia su Firebase e un fermo su Firebase: fermo, chiusure fino "
                        f"al conto vuoto, poi «Riparti» in due passi dalla dashboard"))
                if not prima:
                    # il file illeggibile ma per Firebase il conto non è mai stato acceso (nessuna traccia, nessuna copia): la prima
                    # accensione di sempre, con il conto da trovare vuoto (problema 59); con la traccia non ancora letta si riguarda
                    if self._firebase_letto is None:
                        st["stato_da_riprendere"] = {"ora": now, "illeggibile": illeggibile}
                    else:
                        st.pop("stato_da_riprendere", None)
                    return st
                return self._stato_ricostruito(c, now, nome, prima)
            self._controlla_la_copia(ripreso)          # C363
            ora_copia = float(copia.get("ora") or 0)
            da = f"dalla copia su Firebase delle {time.strftime('%H:%M UTC del %Y-%m-%d', time.gmtime(ora_copia))}"
            if fermo_fb and (ripreso.get("fermo") or {}).get("ora") != fermo_fb.get("ora"):
                return self._fermo_dello_stato_perso(ripreso, now, prima, (
                    f"stato del conto vero perso ({nome}); la copia su Firebase è più vecchia dell'ultimo fermo: fermo, chiusure fino "
                    f"al conto vuoto, poi «Riparti» in due passi dalla dashboard"))
        segno = {"ora": now, "da": da}
        if da.startswith("dalla copia"):
            segno["da_provare"] = True                 # C371: tolto al primo giro intero di protezioni riuscito (`protezioni`)
        cr = ripreso.get("conto_ridotto")
        if cr and da.startswith("dalla copia"):
            # una copia vecchia: il saldo di adesso sotto il valore del bot della copia (oltre la tolleranza) vuol dire perdite o
            # prelievi non ancora letti, e un ribilancio su quel valore sarebbe troppo grande: niente ordini nuovi per
            # ``ATTESA_DOPO_LA_COPIA_S``, intanto si rileggono redditi e movimenti (un saldo più alto è il verso prudente: si aspetta
            # la regola del versamento)
            self._capitale_cr = None
            self._conto(c)
            base = float(cr.get("capitale") or 0) + float((ripreso.get("redditi") or {}).get("somma") or 0)
            if base - float(self._saldo_conto()) > max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base):
                segno["attesa_fino"] = now + ATTESA_DOPO_LA_COPIA_S
        tolti = ""
        if da.startswith("dalla copia"):
            # C366 (revisione del 15 dicembre 2026): gli ordini di una copia (vecchia, o scritta da chi ha la chiave di Firebase) non
            # diventano ordini veri: il ribilancio in corso della copia si toglie (niente resto a mercato verso i suoi obiettivi) e gli
            # ordini aperti su Binance si annullano (non finiscono eseguiti all'insaputa del bot); gli obiettivi restano solo per il
            # confronto di ogni ora (il conto vero non ha eventi: nessun ordine parte da loro) e il ribilancio vero li rifà
            ordini = ripreso.pop("ordini", None)
            ripreso.pop("ultimo_controllo_stop", None)       # C454: lo stop si controlla in questo giro, qualunque ora dica la copia
            aperti = sorted({o["symbol"] for o in c.chiedi("GET", "/fapi/v1/openOrders", firmata=True) or []})
            for s in aperti:
                c.chiedi("DELETE", "/fapi/v1/allOpenOrders", {"symbol": s}, firmata=True)
            if ordini or aperti:
                segno["ordini_tolti"] = {"dalla_copia": bool(ordini), "annullati": aperti}
                tolti = (f"; il ribilancio in corso della copia tolto (niente resto a mercato) e {len(aperti)} monete con ordini aperti "
                         f"annullati")
            fatta = int(ripreso.get("ultimo_giorno") or 0)
            if ordini and fatta and not ripreso.get("fermo") and self._giorno_g1(now) == fatta:
                # C373 (revisione del 16 dicembre 2026): il ribilancio era a metà; senza finirlo il conto resterebbe con una gamba sola
                # fino alla decisione dopo (con F5 una settimana). La decisione si rifà dal file della strategia (non dagli obiettivi
                # della copia), con tutti i controlli del ribilancio di sempre: solo la differenza dalle posizioni vere
                ripreso["ultimo_giorno"] = fatta - 1
                segno["decisione_da_rifare"] = fatta
                tolti += f"; la decisione di {self.STRATEGIA} a metà si rifà dal suo file"
        if ripreso.get("fermo"):                       # C368: la dashboard legge il fermo da Firebase, che può non averlo più
            self._fermo_da_riscrivere = True
        ripreso["ripreso_dalla_copia"] = segno
        self._allarme(ripreso, now, "stato_perso", f"stato del conto vero perso ({nome}): ripreso {da}; niente chiusure"
                      + (f", niente ordini nuovi per {ATTESA_DOPO_LA_COPIA_S // 60} minuti (il saldo di Binance è sotto il valore "
                         f"del bot della copia: si rileggono redditi e movimenti)" if "attesa_fino" in segno else "") + tolti)
        self._salva_senza_fermare(ripreso)            # C363: il disco pieno non diventa il fermo dello stato perso
        print(f"[{self.NOME}] stato perso ({nome}): ripreso {da}")
        return ripreso

    def _fermo_dello_stato_perso(self, st: dict, now: float, prima: Optional[dict], motivo: str) -> dict:
        """Problema 57: il conto fermo (chiusure fino al conto vuoto), la richiesta di «riparti» che c'era non vale, serve un «riparti»
        nuovo in due passi dalla dashboard. ``st``: lo stato della copia (capitale, massimo, pavimento restano) o vuoto."""
        st = dict(st)
        for k in ("ordini", "stato_da_riprendere"):
            st.pop(k, None)
        st["fermo"] = {"motivo": motivo, "ora": now, "equity": None, "chiuse": 0, "errori": [], "tentativi": 0,
                       "ultimo_controllo": 0.0, "riparti_pulito": False}
        st["stato_perso"] = now
        if not st.get("acceso_dal") and prima and prima.get("ora") and "compra_alla_decisione_di_g1_dopo_il" in prima:
            st["acceso_dal"] = float(prima["ora"])
        st["fermo"]["riparti_pulito"] = self._pulisci_riparti(st)   # la richiesta e la conferma che c'erano non contano
        try:
            st["eseguito_chiudi"] = self.file_chiudi.read_text(encoding="utf-8").strip() if self.file_chiudi.exists() else ""
        except Exception:  # noqa: BLE001
            pass
        self._scrivi("fermo", st["fermo"])
        self._allarme(st, now, "stato_perso", motivo)
        self._salva_senza_fermare(st)                 # C360: prima delle chiusure del fermo (in memoria se il disco è pieno)
        print(f"[{self.NOME}] ALLARME: {motivo}")
        return st

    def _stato_ricostruito(self, c: ClienteVero, now: float, nome: str, prima: Optional[dict]) -> dict:
        """Il proprietario, 13 dicembre 2026 (punto 9): stato perso, nessuna copia e nessun fermo su Firebase. Niente si chiude: una fase
        dal saldo USDT dei future letto adesso (al massimo il tetto e il file del capitale), con quello come massimo dello stop e capitale
        di partenza (lo stop resta attivo); le posizioni restano; la decisione della strategia nel file si conta come eseguita e la dopo
        procede normalmente. Allarme `stato_perso`, tolto alla decisione dopo. Saldo USDT che manca o a zero: ``ValueError``, e
        `_stato_perso` dà il fermo dello stato perso (C363); Binance che non risponde: l'errore risale, si riprova al giro dopo."""
        self._capitale_cr = None                       # il valore vero del conto, non quello di una fase di prima
        self._conto(c)
        saldo = self._saldo_usdt
        if saldo is None or not saldo > 0:             # C363: un dato che manca, non un errore di Binance: vale il fermo dello stato perso
            raise ValueError(f"stato del conto vero perso e saldo del portafoglio USDT non letto o a zero ({saldo}): lo stato non si "
                             f"ricostruisce")
        limite = self.capitale_voluto()
        tetto = min(self.CAPITALE_MASSIMO, limite) if limite is not None else self.CAPITALE_MASSIMO
        capitale = min(float(saldo), tetto)
        self._saldo_della_fase = float(saldo)
        cr = {"capitale": capitale, "valore_vero_all_avvio": float(self._valore_vero), "dal": now,
              "data": time.strftime("%Y-%m-%d", time.gmtime(now)), "da_zero": False, "chiuse_prima": 0, "errori_di_chiusura": [],
              **self._dati_della_fase(tetto), "perche": "stato perso"}
        inizio = int(self.orologio() * 1000) + int(getattr(c, "scarto_ora_ms", 0) or 0)
        acceso = (float(prima["ora"]) if prima and prima.get("ora") and "compra_alla_decisione_di_g1_dopo_il" in prima else now)
        st = {"acceso_dal": acceso, "conto_ridotto": cr, "capitale_iniziale": capitale, "ultimo_giorno": self._giorno_g1(now),
              "redditi": {"fase": now, "inizio_ms": inizio, "letto_fino_ms": inizio, "somma": 0.0, "visti": {}, "non_contati": {}},
              "stato_ricostruito": now}
        try:
            st["eseguito_chiudi"] = self.file_chiudi.read_text(encoding="utf-8").strip() if self.file_chiudi.exists() else ""
        except Exception:  # noqa: BLE001
            pass
        self._fissa_massimo(st, capitale, now, nuova_serie=True)
        self._capitale_cr, self._redditi = capitale, 0.0
        self._scrivi("conto_ridotto", cr)
        testo = (f"stato del conto vero perso ({nome}) e nessuna copia su Firebase: niente chiusure; lo stop resta attivo con il saldo "
                 f"di Binance ({capitale:,.2f} USDT) come nuovo massimo e capitale di partenza; le posizioni restano; la decisione di "
                 f"{self.STRATEGIA} dopo procede normalmente")
        self._allarme(st, now, "stato_perso", testo)
        self._salva_senza_fermare(st)                 # C363: il disco pieno non diventa il fermo dello stato perso
        print(f"[{self.NOME}] ALLARME: {testo}")
        return st

    def _aggiorna_redditi(self, c: ClienteVero, st: dict, now: float) -> None:
        """Problemi 58 e 64: i redditi del conto dalla partenza della fase, letti ogni minuto da `/fapi/v1/income` fino a
        ``RITARDO_REDDITI_S`` fa, ripartendo ``SOVRAPPOSIZIONE_REDDITI_S`` prima della fine della lettura di prima; una riga si conta
        una volta sola (tipo e tranId). Contano solo `REDDITI_DEL_CONTO` in USDT; il resto va in `/conto_vero/movimenti_non_contati`.
        Un errore di lettura tiene i redditi di prima (le protezioni non si fermano per questo) e dopo
        ``ERRORI_REDDITI_PRIMA_DELL_ALLARME`` errori di fila scrive l'allarme `redditi`; i limiti di Binance risalgono."""
        cr = st.get("conto_ridotto")
        if not cr:
            self._capitale_cr, self._redditi, self._info_capitale = None, 0.0, None
            return
        self._info_capitale = {k: cr.get(k) for k in ("capitale", "saldo_usdt_letto", "tetto", "tetto_del_codice", "limite_del_file",
                                                       "limitato_dal_tetto", "perche", "data") if k in cr}
        r = st.get("redditi")
        if not isinstance(r, dict) or r.get("fase") != cr.get("dal") or "inizio_ms" not in r:
            inizio = int(float(cr.get("dal") or now) * 1000)
            r = {"fase": cr.get("dal"), "inizio_ms": inizio, "letto_fino_ms": inizio, "somma": 0.0, "visti": {}, "non_contati": {}}
            st["redditi"] = r
        self._capitale_cr, self._redditi = float(cr["capitale"]), float(r.get("somma") or 0.0)
        if now - self._redditi_letti < demo.OGNI_CONTROLLO_STOP_S and now >= self._redditi_letti:
            return
        fine = int((now - RITARDO_REDDITI_S) * 1000)
        da = max(int(r["inizio_ms"]), int(r["letto_fino_ms"]) - SOVRAPPOSIZIONE_REDDITI_S * 1000)
        if fine <= da:
            return
        self._redditi_letti = now
        try:
            visti, cambiati = r.setdefault("visti", {}), False
            righe, fine = self._righe_dei_redditi(c, da, fine)
            for x in righe:
                tipo, valuta, v = x.get("incomeType") or "?", x.get("asset") or "USDT", float(x.get("income") or 0)
                ms, chiave = int(x.get("time") or 0), self._chiave_del_reddito(x)
                if chiave in visti or ms <= int(r["inizio_ms"]):   # già contata, o della fase di prima
                    continue
                visti[chiave] = ms
                if tipo in REDDITI_DEL_CONTO and valuta == "USDT":
                    r["somma"] = round(float(r.get("somma") or 0.0) + v, 8)
                else:
                    nc = r.setdefault("non_contati", {})
                    nc[f"{tipo} {valuta}"] = round(float(nc.get(f"{tipo} {valuta}") or 0.0) + v, 8)
                    cambiati = True
            r["letto_fino_ms"] = fine
            r["visti"] = {k: ms for k, ms in visti.items() if ms >= fine - SOVRAPPOSIZIONE_REDDITI_S * 1000}
            r["errori"] = 0
            (st.get("fase_nuova") or {}).pop("aspetta_i_redditi_dal", None)      # C452: l'attesa è di errori di fila
            self._redditi = float(r["somma"])
            self._allarme(st, now, "redditi", None)
            if cambiati:
                self._scrivi("movimenti_non_contati", {"ora": now, "movimenti": r["non_contati"]})
                print(f"[{self.NOME}] movimenti del conto non contati nel valore del bot: {r['non_contati']}")
        except (RuntimeError, requests.RequestException) as exc:
            r["errori"] = int(r.get("errori") or 0) + 1
            testo_errore = demo.senza_firma(exc)[:150]
            print(f"[{self.NOME}] redditi del conto non letti, resta il valore di prima: {testo_errore}")
            if r["errori"] >= ERRORI_REDDITI_PRIMA_DELL_ALLARME:
                attesa = (f"; alla decisione la fase nuova del prelievo aspetta i redditi, al massimo {ATTESA_REDDITI_PER_LA_FASE_S // 3600} ore"
                          if (st.get("fase_nuova") or {}).get("perche") == "prelievo" else "")
                self._allarme(st, now, "redditi", f"i redditi del conto non si leggono da {r['errori']} letture: il valore del "
                                                  f"bot non conta le entrate e le uscite più recenti ({testo_errore}){attesa}")
            return
        try:
            self._riconta_lo_stop(c, st, now)
        except demo.LimiteBinance:
            raise
        except Exception as exc:  # noqa: BLE001  (C455: gira prima del pulsante e dello stop, non li deve mai fermare)
            print(f"[{self.NOME}] lo stop non si riconta ({type(exc).__name__}: {demo.senza_firma(exc)[:120]}): resta quello di adesso")

    def _riconta_lo_stop(self, c: ClienteVero, st: dict, now: float) -> None:
        """C450 (25 dicembre 2026): una fase nuova partita con i redditi illeggibili ha fatto scendere lo stop di tutto quello che mancava nel
        saldo (`_prelevato`), anche se era una perdita. Alla prima lettura buona si leggono i movimenti di quel periodo
        (``st['stop_da_ricontare']``) e il massimo dello stop e il capitale di partenza tornano quelli di prima più i versamenti e meno i
        prelievi veri; se la perdita era oltre il limite, lo stop scatta in questo stesso giro. Un errore: si riprova al giro dopo."""
        p, cr = st.get("stop_da_ricontare"), st.get("conto_ridotto")
        if not p or not cr:
            return
        visti, netto = set(p.get("visti") or []), float(p["gia_letti"])
        inizio_fase, fino = int(p["inizio_ms"]), int(p["fino_ms"])
        inizio = max(inizio_fase, int(p["da_ms"]) - SOVRAPPOSIZIONE_REDDITI_S * 1000)
        try:
            righe, arrivato = self._righe_dei_redditi(c, inizio, fino)
        except (RuntimeError, requests.RequestException) as exc:
            print(f"[{self.NOME}] movimenti del periodo non letto non riletti, si riprova: {demo.senza_firma(exc)[:150]}")
            return
        for x in righe:
            chiave, ms = self._chiave_del_reddito(x), int(x.get("time") or 0)
            if chiave in visti or ms <= inizio_fase or ms > fino:
                continue
            visti.add(chiave)
            if (x.get("incomeType") or "?") not in REDDITI_DEL_CONTO and (x.get("asset") or "USDT") == "USDT":
                netto += float(x.get("income") or 0)
        if arrivato < fino:                            # periodo lungo: si continua da qui al giro dopo
            p.update(da_ms=arrivato, visti=sorted(visti), gia_letti=round(netto, 8))
            return
        spostati = netto + float(cr.get("movimenti_aggiunti") or 0.0)       # i movimenti di allora e quelli già contati dopo
        massimo, iniziale = float(p["massimo"]) + spostati, float(p["capitale_iniziale"]) + spostati
        prima = float(st.get("massimo") or 0.0)
        if massimo > prima:
            self._fissa_massimo(st, massimo, now)
        if iniziale > float(st.get("capitale_iniziale") or 0.0):
            st["capitale_iniziale"] = round(iniziale, 8)
        st.pop("stop_da_ricontare", None)
        self._allarme(st, now, "stop_sceso", None)
        print(f"[{self.NOME}] movimenti del periodo non letto: {netto:+,.2f} USDT fra versamenti e prelievi; massimo dello stop "
              f"{prima:,.2f} → {float(st['massimo']):,.2f}, capitale di partenza {float(st['capitale_iniziale']):,.2f}")

    @staticmethod
    def _righe_dei_redditi(c: ClienteVero, da: int, fino: int) -> tuple:
        """Le righe di `/fapi/v1/income` fra ``da`` e ``fino`` (millisecondi) e fin dove si è arrivati, con al massimo
        ``PAGINE_REDDITI_MAX`` richieste (il resto alla lettura dopo). Le richieste coprono al massimo ``FINESTRA_REDDITI_S`` ciascuna:
        dopo una macchina ferma a lungo una finestra troppo larga sarebbe rifiutata a ogni lettura. La stessa ora si rilegge fra una
        pagina e l'altra: i doppioni li toglie chi conta."""
        tutte, inizio = [], int(da)
        for _ in range(PAGINE_REDDITI_MAX):
            fine = min(int(fino), inizio + FINESTRA_REDDITI_S * 1000)
            righe = c.chiedi("GET", "/fapi/v1/income", {"startTime": inizio, "endTime": fine, "limit": 1000}, firmata=True) or []
            tutte += righe
            ultima = max((int(x.get("time") or 0) for x in righe), default=0)
            if len(righe) >= 1000 and ultima > inizio:
                inizio = ultima
            elif fine >= int(fino):
                return tutte, int(fino)
            else:
                inizio = fine
        return tutte, inizio

    @staticmethod
    def _chiave_del_reddito(x: dict) -> str:
        """Il nome di una riga di `/fapi/v1/income`, per contarla una volta sola: tipo e tranId (o tipo, ora, moneta e importo)."""
        tipo = x.get("incomeType") or "?"
        return (f"{tipo}:{x['tranId']}" if x.get("tranId") is not None
                else f"{tipo}:{int(x.get('time') or 0)}:{x.get('symbol')}:{x.get('income')}")

    def _livello_di_stop(self, st: dict) -> float:
        """Problema 69: prima della prima accensione il conto non ha posizioni del bot; lo stop non chiude quelle del proprietario (il
        59 non le tocca con il ribilancio, lo stop nemmeno). Il pulsante resta: è un comando suo."""
        if not st.get("acceso_dal"):
            return 0.0
        return super()._livello_di_stop(st)

    def protezioni(self, c: ClienteVero, st: dict, now: float) -> dict:
        del_demo = super().protezioni

        def passo(x: dict) -> dict:
            self._pulsante_visto = False
            try:
                x = del_demo(c, x, now)
            finally:
                self._pulsante_visto = False
            self._prelievo_subito(x, now)              # 13 dicembre 2026: a ogni giro, anche da fermo o spento con le protezioni
            return x
        st = self._passo_dopo_la_copia(st, now, passo)
        if (st.get("ripreso_dalla_copia") or {}).pop("da_provare", None):   # C371: la copia ha passato un giro intero
            self._giri_storti = 0
        return st

    # ---- il prelievo (il proprietario, 13 dicembre 2026, punto 6 di docs/da_fare_proprietario.md) ----
    def _prelievo_subito(self, st: dict, now: float) -> None:
        """Il saldo vero sotto il valore del bot in ``LETTURE_SALDO_SOTTO`` letture (problema 64), con la lettura del conto più recente:
        se le righe dei movimenti (`/fapi/v1/income`, `_prelevato`) lo spiegano, il prelievo vale subito (`_applica_prelievo`), senza
        chiudere niente; se non lo spiegano (o i redditi sono in errore) resta la regola di prima: ``st['prelievo']``, niente ordini nuovi
        e fase nuova alla decisione dopo (`_fase_dal_saldo`, `motivo_niente_ordini`). Il saldo tornato al valore del bot toglie il segno,
        salvo quello di un prelievo che ha portato il capitale sotto il minimo (lo toglie la fase nuova)."""
        cr = st.get("conto_ridotto")
        if not cr or self._capitale_cr is None or self._valore_vero is None or self._saldo_vero is None:
            return
        _, base = self._valori(float(self._valore_vero), float(self._saldo_vero))
        if not self._saldo_sotto(st, now, base):
            if "saldo_sotto" not in st and st.get("prelievo") and not st["prelievo"].get("sotto_il_minimo"):
                st.pop("prelievo", None)
                self._fase_dal_saldo(st, now)          # la fase nuova chiesta per quel saldo si toglie in questo giro, non al dopo
                print(f"[{self.NOME}] il saldo vero è tornato al valore del bot: niente fase nuova per il prelievo")
            return
        prelevato = self._prelevato(st, cr)
        if prelevato > max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base):
            self._applica_prelievo(st, cr, base, prelevato, now)
        elif not st.get("prelievo"):
            st["prelievo"] = {"visto": now, "saldo": self._saldo_usdt, "valore_del_bot": round(base, 2)}
            self._fase_dal_saldo(st, now)              # la fase nuova si chiede subito

    def _applica_prelievo(self, st: dict, cr: dict, base: float, prelevato: float, now: float) -> None:
        """Il proprietario, 13 dicembre 2026: «il valore è sempre il saldo letto da Binance. Un prelievo non chiude niente: il bot usa
        subito il saldo nuovo e abbassa il riferimento dello stop della stessa cifra». Il capitale della fase diventa il valore del bot
        meno il prelevato (i redditi della fase entrano nel capitale: un prelievo degli utili non porta il capitale sotto zero), il
        massimo dello stop e il capitale di partenza (il pavimento del 65%) scendono del prelevato (non sotto zero), il movimento si
        segna aggiunto (``movimenti_aggiunti``, come il versamento). Le quantità restano fino alla decisione dopo. Con il capitale
        nuovo sotto `CAPITALE_MINIMO` resta il segno ``prelievo`` (``sotto_il_minimo``): alla decisione dopo la fase nuova chiude tutto e
        il conto resta vuoto finché non si versa (la regola del minimo)."""
        nuovo = round(base - prelevato, 8)
        if nuovo <= max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base):
            # C361 (revisione del 15 dicembre 2026): prelevato tutto (o quasi). Il capitale, il massimo e il capitale di partenza non
            # vanno a zero (lo stop andava in errore a ogni giro e il capitale zero bloccava per sempre anche la fase nuova): vale la
            # regola di prima del prelievo, il segno ``prelievo`` (``tutto``) e la fase nuova alla decisione dopo, che rilegge il saldo di
            # Binance (con il saldo a zero niente ordini finché non si versa); un versamento che riporta il saldo al valore del bot
            # toglie il segno, come sempre
            if not (st.get("prelievo") or {}).get("tutto"):
                st["prelievo"] = {"visto": now, "saldo": self._saldo_usdt, "valore_del_bot": round(base, 2), "tutto": True}
                self._fase_dal_saldo(st, now)
                print(f"[{self.NOME}] prelievo di {prelevato:,.2f} USDT su {base:,.2f}: resta {nuovo:,.2f}, niente chiuso; capitale, "
                      f"massimo dello stop e capitale di partenza restano, alla decisione dopo si riparte dal saldo di Binance")
                self.salva(st)
            return
        r = st.setdefault("redditi", {})
        cr["movimenti_aggiunti"] = round(float(cr.get("movimenti_aggiunti") or 0.0) - prelevato, 8)
        cr["redditi_nel_capitale"] = round(float(cr.get("redditi_nel_capitale") or 0.0) + float(r.get("somma") or 0.0), 8)
        cr["capitale"] = nuovo
        if "saldo_usdt_letto" in cr:
            cr["saldo_usdt_letto"] = round(float(cr["saldo_usdt_letto"]) - prelevato, 8)
        cr["valore_vero_all_avvio"] = float(cr["valore_vero_all_avvio"]) - prelevato
        cr["prelievi"] = (cr.get("prelievi") or []) + [{"ora": now, "usdt": round(prelevato, 2)}]
        r["somma"], self._redditi = 0.0, 0.0
        massimo = max(float(st.get("massimo", base)) - prelevato, 0.0)
        # C362 (revisione del 15 dicembre 2026): una serie nuova del massimo (``massimo_dal`` adesso), così se questa scrittura su
        # Firebase si perde il massimo di prima del prelievo non torna al riavvio (`_unisci_massimo` prende solo la stessa serie)
        self._fissa_massimo(st, massimo, now, nuova_serie=True)
        st["capitale_iniziale"] = max(float(st.get("capitale_iniziale") or 0.0) - prelevato, 0.0)
        self._capitale_cr = nuovo
        self._scarto = float(cr["valore_vero_all_avvio"]) - nuovo
        for k in ("prelievo", "saldo_sotto"):
            st.pop(k, None)
        if nuovo < self.CAPITALE_MINIMO:
            st["prelievo"] = {"visto": now, "saldo": self._saldo_usdt, "valore_del_bot": round(nuovo, 2), "sotto_il_minimo": True}
        self._fase_dal_saldo(st, now)                  # toglie la fase nuova di un prelievo segnato prima (o la chiede, sotto il minimo)
        self._scrivi("conto_ridotto", cr)
        print(f"[{self.NOME}] prelievo di {prelevato:,.2f} USDT: capitale {nuovo:,.2f}, massimo dello stop {massimo:,.2f} e capitale "
              f"di partenza {float(st['capitale_iniziale']):,.2f} scesi della stessa cifra, niente chiuso"
              + (f"; sotto il minimo di {self.CAPITALE_MINIMO:,.0f}: alla decisione dopo si chiude tutto" if nuovo < self.CAPITALE_MINIMO
                 else ""))
        self.salva(st)

    def _da_fermo(self, c: ClienteVero, st: dict, now: float) -> dict:
        if self._pulsante_visto and st.get("fermo") and not st["fermo"].get("pulsante"):
            # C350 (revisione del 12 dicembre 2026): il pulsante premuto (dashboard o file) durante il fermo dello stop tiene fermo il
            # conto: niente ripartenza da sola, serve il «riparti» in due passi del proprietario
            st["fermo"]["pulsante"] = now
            self._scrivi("fermo", st["fermo"])
            self._salva_senza_fermare(st)              # C360: prima delle chiusure del fermo, un file che non si scrive non le ferma
            print(f"[{self.NOME}] pulsante premuto da fermo: il conto resta fermo fino al «riparti» del proprietario")
        fermo = dict(st.get("fermo") or {})
        ultimo_prima = int(st.get("ultimo_giorno") or 0)   # C354: la decisione eseguita prima dello stop
        self._conferma_attesa = codice_riparti(st.get("fermo"))   # la conferma che vale per QUESTO fermo, e solo in questo giro
        self._riparti_da_solo, self._esito_da_solo = self._ripartenza_da_sola_dovuta(st, now), None
        try:
            st = super()._da_fermo(c, st, now)
        finally:
            self._conferma_attesa = None
            da_solo, esito, self._riparti_da_solo, self._esito_da_solo = self._riparti_da_solo, self._esito_da_solo, False, None
        if da_solo:
            self._dopo_la_ripartenza_da_sola(st, fermo, esito, now, ultimo_prima)
        if not st.get("fermo"):                        # problema 68: il «riparti» accettato spegne l'allarme dello stato perso
            st.pop("stato_perso", None)
            self._allarme(st, now, "stato_perso", None)
        return st

    # ---- la ripartenza da sola dopo lo stop sul conto (decisione del proprietario del 12 dicembre 2026) ----
    def _ripartenza_da_sola_dovuta(self, st: dict, now: float) -> bool:
        """Vero quando il fermo è lo stop sul conto (non il pulsante, non lo stato perso), il conto è già vuoto, la ripartenza da sola
        non è già stata rifiutata per questo fermo, ed è almeno il giorno dopo quello dello stop (UTC)."""
        fermo = st.get("fermo") or {}
        if not self.RIPARTENZA_DA_SOLA or not fermo or st.get("stato_perso"):
            return False
        if not str(fermo.get("motivo") or "").startswith("stop sul conto"):
            return False
        if not fermo.get("vuoto") or fermo.get("ripartenza_da_sola_rifiutata") or fermo.get("pulsante"):
            return False
        try:
            giorno_stop = int(float(fermo["ora"]) // 86400)
        except (KeyError, TypeError, ValueError):
            return False
        return int(now // 86400) > giorno_stop

    def _dopo_la_ripartenza_da_sola(self, st: dict, fermo: dict, esito: Optional[bool], now: float, ultimo_prima: int = 0) -> None:
        """Ripartito: il conto compra solo alla prima decisione di F5 con data DOPO il giorno dello stop (una decisione dello stesso
        giorno, presa prima dello stop, non vale). Rifiutato dal controllo del «riparti» (sotto il pavimento): non riprova, serve il
        proprietario. Non letto (None) o comando non consumato: riprova al minuto dopo. C354 (revisione del 12 dicembre; il
        proprietario, 13 dicembre: «la settimana non si salta mai»): ``ultimo_giorno`` è il più alto fra la decisione eseguita prima
        dello stop (``ultimo_prima``) e il giorno dello stop, non la decisione nel file al momento della ripartenza: una ripartenza
        arrivata in ritardo (Firebase o Binance che non rispondono a mezzanotte) dopo la decisione del lunedì dopo la esegue."""
        giorno_stop = int(float(fermo.get("ora") or now) // 86400)
        if not st.get("fermo"):
            st["ultimo_giorno"] = max(int(ultimo_prima or 0), giorno_stop)
            compra_dal = self._compra_dal_dopo_lo_stop(giorno_stop)
            dopo_il = giorno_stop
            if compra_dal is not None:
                st["compra_dal"] = compra_dal
                dopo_il = compra_dal - 1
            nota = {"ora": now, "stop": fermo.get("ora"), "motivo": fermo.get("motivo"),
                    "compra_alla_decisione_dopo_il": time.strftime("%Y-%m-%d", time.gmtime(dopo_il * 86400))}
            self._scrivi("ripartenza_da_sola", nota)
            print(f"[{self.NOME}] ripartito da solo dopo lo stop ({fermo.get('motivo')}): compra alla prima decisione di "
                  f"{self.STRATEGIA} dopo il {nota['compra_alla_decisione_dopo_il']}")
            self._telefono("stop", f"ripartito da solo dopo lo stop ({fermo.get('motivo')}): compra alla prima decisione di "
                                   f"{self.STRATEGIA} dopo il {nota['compra_alla_decisione_dopo_il']}", now,
                           nodo=("ripartenza_da_sola", fermo.get("ora")))
            self.salva(st)
        elif esito is False:
            st["fermo"]["ripartenza_da_sola_rifiutata"] = now
            self._scrivi("fermo", st["fermo"])
            self.salva(st)
            print(f"[{self.NOME}] ripartenza da sola rifiutata dal controllo del «riparti»: serve il proprietario")

    # ---- «riparti» in due passi, solo dalla dashboard (decisione del proprietario del 12 novembre 2026) ----
    def _comando_file(self, f: Path, st: dict, chiave: str) -> bool:
        if chiave == "eseguito_riparti":               # nessun file fa ripartire il conto vero: lo potrebbe scrivere una sessione
            return False
        visto = super()._comando_file(f, st, chiave)
        if visto and chiave == "eseguito_chiudi":
            self._pulsante_visto = True
        return visto

    def _comando(self, percorso: Optional[str]) -> bool:
        if percorso == self.COMANDO_RIPARTI:
            return self._riparti_da_solo or self._riparti_confermato()
        visto = super()._comando(percorso)
        if visto and percorso == self.COMANDO_CHIUDI:
            self._pulsante_visto = True
        return visto

    def _dopo_il_fermo(self, motivo: str) -> str:
        if self.RIPARTENZA_DA_SOLA and str(motivo).startswith("stop sul conto"):
            quando = "il primo lunedì dopo il giorno dello stop" if self.RIPARTE_IL_LUNEDI else "dopo il giorno dello stop"
            return ("riparte da solo dal giorno dopo, a conto vuoto e sopra il pavimento, e compra alla prima decisione di "
                    f"{self.STRATEGIA} {quando}; per tenerlo fermo premi «Tieni fermo» nella dashboard entro la "
                    "mezzanotte UTC")
        return "il conto resta fermo fino al «riparti» in due passi dalla dashboard"

    def _riparti_confermato(self) -> bool:
        """Vero solo con la richiesta (`/commands/conto_vero_riparti` vero) E la conferma (`/commands/conto_vero_riparti_conferma`
        uguale al testo esatto di questo fermo, `codice_riparti`). Li scrive solo il proprietario dalla dashboard, e le regole di
        Firebase accettano la conferma solo con la richiesta già scritta. La richiesta senza conferma, o con la conferma di un
        altro fermo, non fa niente e resta dov'è (la dashboard mostra il secondo passo)."""
        atteso = self._conferma_attesa
        if self.fb is None or not atteso:
            return False
        try:
            chiesto, conferma = self.fb.get_rtdb(self.COMANDO_RIPARTI), self.fb.get_rtdb(COMANDO_RIPARTI_CONFERMA)
        except Exception:  # noqa: BLE001
            return False
        return chiesto is True and isinstance(conferma, str) and conferma == atteso

    def _riparti_ammesso(self, c: ClienteVero, st: dict, now: float) -> Optional[bool]:
        """Come il demo; ma la fase nuova chiesta da un prelievo (28 novembre 2026) non vale come il capitale nuovo del proprietario:
        sotto il pavimento del 65% il «riparti» resta rifiutato (serve la sua richiesta, un numero nuovo nel file)."""
        # C351 (revisione del 12 dicembre 2026): nella ripartenza da sola il pavimento conta sempre, come dopo un prelievo: un capitale
        # nuovo nel file (che il repository può cambiare) non la fa passare sotto il 65%
        if (((st.get("fase_nuova") or {}).get("perche") == "prelievo" or self._riparti_da_solo)
                and st.get("capitale_in_attesa") is not None):
            tetto = st.pop("capitale_in_attesa")
            try:
                esito = super()._riparti_ammesso(c, st, now)
            finally:
                st["capitale_in_attesa"] = tetto
        else:
            esito = super()._riparti_ammesso(c, st, now)
        saldo = self._saldo_usdt
        if esito is True and saldo is not None and saldo < self.CAPITALE_MINIMO:
            # il proprietario, 13 dicembre 2026: si riparte «sopra il 65% del capitale e da 500 USDT in su» (C352, C311). Conta il saldo vero
            # di Binance (a conto vuoto), così un versamento basta; poi serve il suo «riparti»
            self._allarme(st, now, "riparti", f"«riparti» non eseguito: nel conto ci sono {saldo:,.2f} USDT, sotto il minimo di "
                                              f"{self.CAPITALE_MINIMO:,.0f}; il conto resta fermo e vuoto: versa e poi «Riparti» in due passi")
            esito = False
        if self._riparti_da_solo:
            self._esito_da_solo = esito
        return esito

    def _riparti(self, st: dict) -> bool:
        """Come il demo (la richiesta si consuma con la scrittura del falso confermata, altrimenti niente «riparti»); in più si
        toglie la conferma: vale una volta sola."""
        consumato = super()._riparti(st)
        if consumato:
            try:
                self.fb.set_rtdb(COMANDO_RIPARTI_CONFERMA, None)
            except Exception:  # noqa: BLE001
                pass
        return consumato

    def _pulisci_riparti(self, st: dict, solo_firebase: bool = False) -> bool:
        """All'entrata nel fermo la richiesta e la conferma che c'erano non valgono: si tolgono da Firebase. Vero solo se le due
        scritture sono confermate; finché non lo sono il «riparti» non si accetta e si riprova a ogni giro (`_da_fermo` del demo).
        Nessun file."""
        if self.fb is None:
            return True
        try:
            return (self.fb.set_rtdb(self.COMANDO_RIPARTI, False) is not False
                    and self.fb.set_rtdb(COMANDO_RIPARTI_CONFERMA, None) is not False)
        except Exception:  # noqa: BLE001
            return False

    def _valori(self, margine: float, saldo: float) -> tuple:
        """Problema 58: con una fase in corso il valore è il capitale più i redditi più gli utili non realizzati (margine − saldo),
        e il saldo è il capitale più i redditi: versamenti e prelievi non contano. Prima della prima fase, il conto intero (senza
        ordini possibili: il ribilancio vuole il capitale fissato)."""
        if self._capitale_cr is None:
            return super()._valori(margine, saldo)
        base = self._capitale_cr + self._redditi
        return base + (margine - saldo), base

    def parti_da_zero(self, c: ClienteVero, st: dict, now: float) -> dict:
        """Come il demo, con il capitale letto dal saldo (28 novembre 2026: `_capitale_dopo_le_chiusure`); i redditi della fase nuova
        si contano da dopo le chiusure della fase di prima."""
        if not st.get("capitale_in_attesa") and st.get("versamento") and st.get("conto_ridotto"):
            st = self._aggiungi_versamento(c, st, now)
        prima = st.get("conto_ridotto")
        perche = (st.get("fase_nuova") or {}).get("perche") if st.get("capitale_in_attesa") else None
        # 3 dicembre 2026 (revisione, C287 per il prelievo): la fase nuova del prelievo non rimette il massimo dello stop e il capitale di
        # partenza al capitale nuovo: li porta avanti (`_porta_avanti_lo_stop`; dal 13 dicembre meno il prelevato, non in proporzione)
        vecchi = None
        if perche == "prelievo" and prima and st.get("massimo") is not None:
            self._conto(c)                             # il saldo di adesso, per il prelevato misurato alla decisione (C298)
            vecchi = {"massimo": float(st["massimo"]), "massimo_dal": st.get("massimo_dal"),
                      "capitale_iniziale": float(st.get("capitale_iniziale") or 0.0), "prelevato": self._prelevato(st, prima, now)}
            vecchi["da_ricontare"] = self._periodo_da_ricontare(st, prima, vecchi, now)
        st = super().parti_da_zero(c, st, now)
        cr = st.get("conto_ridotto")
        if cr is not None and cr is not prima:
            cr["perche"] = perche
            for k in ("prelievo", "saldo_sotto", "versamento", "saldo_sopra", "fase_nuova", "sopra_il_minimo"):
                st.pop(k, None)
            if vecchi:
                self._porta_avanti_lo_stop(st, cr, vecchi, now)
            self._scrivi("conto_ridotto", cr)
            # problema 65: l'ora vera dopo le chiusure (e l'attesa che le segue), nell'ora di Binance: le righe delle chiusure della
            # fase di prima hanno un'ora più bassa e restano fuori
            inizio = int(self.orologio() * 1000) + int(getattr(c, "scarto_ora_ms", 0) or 0)
            st["redditi"] = {"fase": cr["dal"], "inizio_ms": inizio, "letto_fino_ms": inizio, "somma": 0.0, "visti": {},
                             "non_contati": {}}
            self._capitale_cr, self._redditi = float(cr["capitale"]), 0.0
            da_ricontare = (vecchi or {}).get("da_ricontare")
            if da_ricontare:                           # C450: il periodo dei movimenti mai letti finisce qui
                st["stop_da_ricontare"] = {**da_ricontare, "fino_ms": inizio}
                sceso = float(da_ricontare["massimo"]) - float(st["massimo"])
                self._allarme(st, now, "stop_sceso", None)       # C457: ogni discesa nuova è un avviso nuovo, anche al telefono
                self._allarme(st, now, "stop_sceso", (
                    f"il massimo da cui si misura lo stop è sceso di {sceso:,.2f} USDT (da {float(da_ricontare['massimo']):,.2f} a "
                    f"{float(st['massimo']):,.2f}) senza poter leggere i movimenti di Binance: se non hai prelevato {sceso:,.2f} USDT è una "
                    f"perdita; appena i movimenti si leggono il bot rifà il conto da solo"))
            elif st.pop("stop_da_ricontare", None):
                self._allarme(st, now, "stop_sceso", None)
            self.salva(st)
        return st

    def _periodo_da_ricontare(self, st: dict, cr: dict, vecchi: dict, now: float) -> Optional[dict]:
        """C450: il periodo dei redditi mai letti della fase che finisce, da rifare quando si leggono (`_riconta_lo_stop`): quello già aperto
        da una fase di prima continua, con il suo massimo; altrimenti uno nuovo se il prelevato è stato misurato dal solo saldo."""
        if st.get("stop_da_ricontare"):
            return {k: v for k, v in st["stop_da_ricontare"].items() if k != "fino_ms"}
        r = st.get("redditi") or {}
        if not (int(r.get("errori") or 0) > 0 and vecchi["prelevato"] > 0):
            return None
        return {"massimo": vecchi["massimo"], "capitale_iniziale": vecchi["capitale_iniziale"], "inizio_ms": int(r["inizio_ms"]),
                "da_ms": int(r["letto_fino_ms"]), "visti": sorted(r.get("visti") or {}),
                "gia_letti": round(self._movimenti_da_aggiungere(r, cr), 8)}

    def _aggiungi_versamento(self, c: ClienteVero, st: dict, now: float) -> dict:
        """3 dicembre 2026 (il proprietario: «il conto vero userà sempre il valore presente su Binance future per USDT»; revisione del
        3 dicembre, C287 e C290): alla decisione, il denaro versato (il saldo USDT di adesso meno il capitale più i redditi della
        fase) si aggiunge al capitale della fase, al capitale di partenza (il pavimento del 65%) e al massimo dello stop, senza
        chiudere niente: lo stop resta −35% dal massimo vero più il versamento, e il ribilancio che segue apre con tutto. Se il saldo
        è tornato nella tolleranza, o non si legge, niente."""
        cr = st["conto_ridotto"]
        r = st.get("redditi") or {}
        self._conto(c)
        if self._saldo_usdt is None or int(r.get("errori") or 0) > 0:
            return st                                  # saldo o redditi non letti: si riprova alla decisione dopo (C293)
        base = float(cr["capitale"]) + self._redditi
        tolleranza = max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base)
        sopra = float(self._saldo_conto()) - base
        # revisione del 3 dicembre, C293: il versato sono i movimenti del conto non contati nel valore del bot (le righe TRANSFER e
        # simili di `/fapi/v1/income`) non ancora aggiunti, al massimo quanto il saldo è sopra il valore del bot; così un reddito
        # non ancora letto non diventa capitale (e poi un prelievo falso quando si legge)
        versato = min(self._movimenti_da_aggiungere(r, cr), sopra)
        if versato <= tolleranza:
            if sopra <= tolleranza:                    # il saldo è tornato al valore del bot
                st.pop("versamento", None)
                st.pop("saldo_sopra", None)
            print(f"[{self.NOME}] alla decisione nessun versamento da aggiungere (movimenti letti "
                  f"{self._movimenti_da_aggiungere(r, cr):,.2f}, saldo sopra il valore del bot {sopra:,.2f})")
            return st
        st.pop("versamento", None)
        st.pop("saldo_sopra", None)
        cr["movimenti_aggiunti"] = round(float(cr.get("movimenti_aggiunti") or 0.0) + versato, 8)
        cr["capitale"] = round(float(cr["capitale"]) + versato, 8)
        cr["saldo_usdt_letto"] = round(float(cr.get("saldo_usdt_letto") or 0.0) + versato, 8)
        cr["valore_vero_all_avvio"] = float(cr["valore_vero_all_avvio"]) + versato
        cr["versamenti"] = (cr.get("versamenti") or []) + [{"ora": now, "usdt": round(versato, 2)}]
        # il proprietario, 13 dicembre 2026 (`docs/da_fare_proprietario.md`, punto 4: «il riferimento dello stop sale della stessa
        # cifra»; prima, dalla revisione del 3 dicembre, C300, in proporzione): il massimo dello stop e il capitale di partenza salgono
        # del versato, come il prelievo li fa scendere della stessa cifra (`_applica_prelievo`): versare e poi riprendere la stessa somma
        # riporta tutto com'era
        iniziale = float(st.get("capitale_iniziale") or 0.0)
        st["capitale_iniziale"] = iniziale + versato
        self._fissa_massimo(st, float(st.get("massimo", iniziale)) + versato, now)
        self._capitale_cr = float(cr["capitale"])
        self._scarto = float(cr["valore_vero_all_avvio"]) - float(cr["capitale"])
        self._scrivi("conto_ridotto", cr)
        print(f"[{self.NOME}] versamento di {versato:,.2f} USDT aggiunto al capitale ({float(cr['capitale']):,.2f}), al capitale di "
              f"partenza e al massimo dello stop, senza chiudere niente")
        self.salva(st)
        return st

    @staticmethod
    def _movimenti_da_aggiungere(r: dict, cr: dict) -> float:
        """I movimenti in USDT del conto non contati nel valore del bot (versamenti, prelievi, premi: `non_contati` dei redditi della
        fase) meno quelli già aggiunti al capitale della fase."""
        nc = r.get("non_contati") or {}
        netto = sum(float(v) for k, v in nc.items() if str(k).endswith(" USDT"))
        return netto - float(cr.get("movimenti_aggiunti") or 0.0)

    def _prelevato(self, st: dict, cr: dict, alla_fase: Optional[float] = None) -> float:
        """Il prelevato della fase che finisce: dai movimenti letti (C293), al massimo quanto il saldo era sotto il valore del bot
        quando il prelievo si è visto; senza movimenti letti (redditi in errore) quella differenza."""
        # revisione del 3 dicembre, C298: misurato adesso, alla decisione (non alla prima lettura: un secondo prelievo nella stessa
        # settimana conta), al massimo quanto il saldo di adesso è sotto il valore del bot; con i redditi in errore zero (una perdita
        # non letta non diventa «prelevato»: lo stop resta dov'era, la scelta prudente)
        # C312 (25 dicembre 2026): alla fase nuova (``alla_fase``, l'ora) con i redditi muti da troppo tempo vale tutta la differenza fra il
        # valore del bot e il saldo, altrimenti lo stop della fase nuova resterebbe sul massimo di prima del prelievo e scatterebbe subito
        r = st.get("redditi") or {}
        if self._saldo_usdt is None:
            return 0.0
        if int(r.get("errori") or 0) > 0:
            if alla_fase is None or not self._redditi_muti_da_troppo(st, alla_fase):
                return 0.0
            return max(float(cr["capitale"]) + self._redditi - float(self._saldo_conto()), 0.0)
        base = float(cr["capitale"]) + self._redditi
        sotto = max(base - float(self._saldo_conto()), 0.0)
        netto = self._movimenti_da_aggiungere(r, cr)
        return min(-netto, sotto) if netto < 0 else 0.0

    def _porta_avanti_lo_stop(self, st: dict, cr: dict, vecchi: dict, now: float) -> None:
        """Revisione del 3 dicembre 2026, C287: dopo la fase nuova di un prelievo il massimo dello stop e il capitale di partenza (il
        pavimento del 65%) restano quelli della fase di prima (dal 16 dicembre in una serie nuova del massimo, C362): un prelievo non
        sposta lo stop in basso fino al capitale nuovo. Dal 13 dicembre 2026 (il proprietario, punto 6: «abbassa il riferimento dello
        stop della stessa cifra») scendono del prelevato, non più in proporzione; il prelievo letto nei movimenti vale già prima, appena si vede
        (`_applica_prelievo`), e qui il prelevato è quello rimasto (di solito zero: lo stop resta dov'era, la scelta prudente)."""
        cap, prelevato = float(cr["capitale"]), float(vecchi["prelevato"])
        massimo = max(vecchi["massimo"] - prelevato, cap)
        # C362 (revisione del 15 dicembre 2026): una serie nuova del massimo (prima restava quella della fase di prima): se questa
        # scrittura su Firebase si perde, al riavvio non torna il massimo di prima del prelievo
        self._fissa_massimo(st, massimo, now, nuova_serie=True)
        st["capitale_iniziale"] = max(vecchi["capitale_iniziale"] - prelevato, 0.0) if vecchi["capitale_iniziale"] > 0 else cap
        cr["prelievo_portato_avanti"] = {"prelevato": round(prelevato, 2), "massimo": round(massimo, 2),
                                         "capitale_iniziale": round(float(st["capitale_iniziale"]), 2)}
        print(f"[{self.NOME}] fase nuova dopo un prelievo ({prelevato:,.2f} USDT ancora da contare): massimo dello stop "
              f"{massimo:,.2f} e capitale di partenza {float(st['capitale_iniziale']):,.2f} portati avanti dalla fase di prima")

    # ---- il capitale della fase nuova dal saldo di Binance (28 novembre 2026), per `DemoG1.parti_da_zero` ----
    def _capitale_oltre_il_valore(self, voluto: float, vero_prima: float) -> bool:
        """Prima delle chiusure: senza un saldo USDT leggibile e sopra zero la fase nuova non parte (niente chiusure, niente ordini;
        il giro riprova dopo l'attesa degli errori). Il confronto con il valore vero non serve: il capitale non supera mai il saldo
        letto dopo le chiusure."""
        if self._saldo_usdt is None or not self._saldo_usdt > 0:
            raise RuntimeError(f"saldo del portafoglio USDT dei future non letto o a zero ({self._saldo_usdt}): la fase nuova non "
                               f"parte, niente ordini")
        return False

    def _capitale_dopo_le_chiusure(self, voluto: float) -> float:
        """Il capitale della fase nuova: il saldo USDT del portafoglio dei future letto adesso, dopo le chiusure, al massimo ``voluto``
        (il tetto: `CAPITALE_MASSIMO` o il numero più basso del file). Saldo sopra il tetto: si lavora con il tetto, e lo dicono il log
        e `/conto_vero/conto_ridotto` (non si usa mai di più). Saldo non letto o a zero: errore, la fase non parte."""
        saldo = self._saldo_usdt
        if saldo is None or not saldo > 0:
            raise RuntimeError(f"saldo del portafoglio USDT dei future non letto o a zero dopo le chiusure ({saldo}): la fase "
                               f"nuova non parte, niente ordini")
        self._saldo_della_fase = float(saldo)
        capitale = min(float(voluto), float(saldo))
        if saldo > voluto:
            print(f"[{self.NOME}] saldo del portafoglio USDT {saldo:,.2f} sopra il tetto di {voluto:g}: il conto vero lavora con "
                  f"{capitale:g} USDT (non usa mai di più)")
        else:
            print(f"[{self.NOME}] capitale della fase nuova: il saldo del portafoglio USDT, {capitale:,.2f} (tetto {voluto:g})")
        return capitale

    def _dati_della_fase(self, voluto: float) -> dict:
        saldo = float(self._saldo_della_fase or 0.0)
        return {"saldo_usdt_letto": round(saldo, 8), "tetto": float(voluto), "tetto_del_codice": self.CAPITALE_MASSIMO,
                "limite_del_file": self.capitale_voluto(), "limitato_dal_tetto": saldo > float(voluto)}

    # ---- (c) e (d): niente ordini nuovi, le protezioni restano ----
    def motivo_niente_ordini(self, c: ClienteVero, st: dict, now: float) -> Optional[str]:
        ragioni = []
        self._controlla_versione(now)                  # già fatto in cima al giro: qui solo se è passato un minuto
        if self._codice_all_avvio:
            ragioni.append(self._blocco_del_codice())
        if self._codice_ora and self._codice_ora != self._codice_all_avvio:
            ragioni.append(self._codice_ora)
        self._allarme(st, now, "versione_approvata", None if self._versione_muta < LETTURE_VERSIONE_PRIMA_DELL_ALLARME else (
            f"Firebase non risponde da almeno {LETTURE_VERSIONE_PRIMA_DELL_ALLARME} controlli di fila: la versione approvata dal "
            f"proprietario non si legge; vale l'ultima letta fino a {APPROVAZIONE_SENZA_RISPOSTA_S // 60} minuti dalla lettura, poi "
            f"niente ordini nuovi finché non risponde; stop sul conto, pulsante a file e chiusure restano attivi"))
        if not st.get("acceso_dal") and not self._mai_acceso_detto_da_firebase():
            ragioni.append("Firebase non risponde e lo stato locale non dice se il conto vero è già stato acceso: niente prima "
                           "accensione finché non risponde")
        elif (st.get("stato_da_riprendere") or {}).get("motivo"):     # 13 dicembre 2026: la copia dello stato non si legge
            ragioni.append(st["stato_da_riprendere"]["motivo"])
        ripreso_attesa = float((st.get("ripreso_dalla_copia") or {}).get("attesa_fino") or 0)
        if now < ripreso_attesa:                       # 13 dicembre 2026: una copia vecchia, il saldo ancora da riconciliare
            ragioni.append(f"stato ripreso dalla copia su Firebase con il saldo di Binance sotto il valore del bot: niente ordini "
                           f"nuovi fino alle {time.strftime('%H:%M UTC', time.gmtime(ripreso_attesa))} (si rileggono redditi e movimenti)")
        # (d) il capitale (28 novembre 2026): dal saldo USDT del portafoglio dei future; il file, se c'è, è solo un limite più basso
        self.capitale_voluto()                         # un file che non vale: `capitale_errato`
        cr = st.get("conto_ridotto")
        if self._valore_vero is None or self._saldo_usdt is None:
            self._conto(c)                             # il saldo vero, prima di qualunque ordine
        if self.capitale_errato:
            ragioni.append(self.capitale_errato)
        saldo = self._saldo_usdt
        if saldo is None or not saldo > 0:
            ragioni.append(f"il saldo del portafoglio USDT dei future non si legge o è zero ({saldo}): il capitale non si può "
                           f"leggere da Binance")
        elif not cr and saldo < self.CAPITALE_MINIMO:
            ragioni.append(f"il saldo del portafoglio USDT dei future ({saldo:,.2f}) è sotto il minimo di {self.CAPITALE_MINIMO:,.0f} "
                           f"con cui la strategia è stata provata: il conto vero non parte finché non si versa")
        della_fase = []                                # i motivi che una fase nuova toglie (non ne fermano la partenza)
        if cr:
            cap = float(cr.get("capitale") or 0)
            valore, base = self._valori(float(self._valore_vero), float(self._saldo_vero))
            # 13 dicembre 2026: il saldo sotto il valore del bot si guarda a ogni giro dopo le protezioni (`_prelievo_subito`); un
            # prelievo letto nei movimenti vale subito e non ferma niente; qui restano il saldo sotto senza movimenti (la regola di
            # prima) e il prelievo che ha portato il capitale sotto il minimo
            prelievo = st.get("prelievo") or {}
            if prelievo.get("sotto_il_minimo"):
                della_fase.append(f"un prelievo ha portato il capitale della fase ({cap:,.2f} USDT) sotto il minimo di "
                                  f"{self.CAPITALE_MINIMO:,.0f}: alla prossima decisione di {self.STRATEGIA} il bot chiude tutto e il "
                                  f"conto resta vuoto finché il saldo non torna sopra (un versamento)")
            elif prelievo.get("tutto"):                # C361: prelevato tutto (o quasi)
                della_fase.append(f"un prelievo ha lasciato nel conto {float(self._saldo_conto()):,.2f} USDT, sotto la tolleranza del "
                                  f"valore del bot ({base:,.2f}): alla prossima decisione di {self.STRATEGIA} il bot chiude tutto, "
                                  f"rilegge il saldo di Binance e riparte da zero")
            elif prelievo:
                della_fase.append(f"il saldo vero del conto ({float(self._saldo_conto()):,.2f} USDT) è sotto il valore del bot "
                                  f"({base:,.2f}) in {self.LETTURE_SALDO_SOTTO} letture di fila senza un prelievo nei movimenti letti: "
                                  f"alla prossima decisione di {self.STRATEGIA} il bot chiude tutto, rilegge il saldo di Binance e "
                                  f"riparte da zero")
            # 3 dicembre 2026, il proprietario: il conto vero usa sempre il valore su Binance. Un versamento (il saldo vero sopra il
            # valore del bot in `LETTURE_SALDO_SOTTO` letture di fila, oltre la tolleranza) non ferma niente: alla decisione dopo si
            # aggiunge al capitale, al capitale di partenza e al massimo dello stop, senza chiudere niente (`_aggiungi_versamento`;
            # revisione del 3 dicembre, C287 e C290). Con il file `ops/conto_vero_capitale` la fase è limitata da lui e un saldo più
            # alto non è un versamento (C286)
            if not st.get("prelievo") and cr.get("limite_del_file") is None:
                if self._saldo_sopra(st, now, base):
                    if not st.get("versamento"):
                        st["versamento"] = {"visto": now, "saldo": saldo, "valore_del_bot": round(base, 2)}
                        print(f"[{self.NOME}] il saldo vero ({float(self._saldo_conto()):,.2f} USDT) è sopra il valore del bot "
                              f"({base:,.2f}): un versamento; alla prossima decisione di {self.STRATEGIA} si aggiunge al capitale, "
                              f"senza chiudere niente")
                elif "saldo_sopra" not in st and st.pop("versamento", None):
                    print(f"[{self.NOME}] il saldo vero è tornato al valore del bot: niente versamento")
            else:
                st.pop("saldo_sopra", None)
                st.pop("versamento", None)
            if 0 < cap < self.CAPITALE_MINIMO:
                # revisione del 3 dicembre, C304: la fase nuova (di un prelievo) ha già chiuso tutto e non ha riaperto
                # (`ribilancia`); il conto resta vuoto. Con il saldo di nuovo sopra il minimo (un versamento) si riparte alla
                # decisione dopo con tutto (anche con il file `ops/conto_vero_capitale`: la fase prende il file, C310); altrimenti
                # niente ordini
                if saldo is not None and saldo >= self.CAPITALE_MINIMO:
                    if not st.get("sopra_il_minimo"):
                        st["sopra_il_minimo"] = {"visto": now, "saldo": saldo}
                        self._fase_dal_saldo(st, now)
                    della_fase.append(f"il capitale della fase ({cap:,.2f} USDT) è sotto il minimo di {self.CAPITALE_MINIMO:,.0f}, ma il "
                                      f"saldo ({saldo:,.2f}) è tornato sopra: alla prossima decisione di {self.STRATEGIA} si riparte con tutto")
                elif prelievo.get("sotto_il_minimo"):
                    pass                               # 13 dicembre: le posizioni ci sono ancora; la fase nuova le chiude (sopra)
                else:
                    st.pop("sopra_il_minimo", None)
                    ragioni.append(f"il capitale della fase ({cap:,.2f} USDT) è sotto il minimo di {self.CAPITALE_MINIMO:,.0f}: il conto "
                                   f"resta vuoto finché il saldo non torna sopra (un versamento)")
            if not 0 < cap <= self.CAPITALE_MASSIMO:
                ragioni.append(f"capitale in corso {cap:g} USDT fuori dal limite tecnico di {self.CAPITALE_MASSIMO:,.0f}")
            elif valore > self.VALORE_MASSIMO_PER_ORDINI:
                della_fase.append(f"il conto del bot vale {valore:,.2f} USDT, oltre {self.VALORE_MASSIMO_PER_ORDINI:,.0f}: serve una "
                                  f"fase nuova (un numero nuovo nel file ops/{self.file_capitale.name}: il bot rilegge il saldo e "
                                  f"riparte da zero)")
        self._solo_della_fase = bool(della_fase) and not ragioni
        if st.get("acceso_dal"):
            self._allarme(st, now, "conto_non_vuoto", None)
        elif not ragioni and not della_fase:           # problema 59: alla prima accensione il conto dei future dev'essere vuoto
            _, _, posizioni = self._conto(c)
            aperti = sorted({o["symbol"] for o in c.chiedi("GET", "/fapi/v1/openOrders", firmata=True) or []})
            non_vuoto = None
            if posizioni or aperti:
                non_vuoto = (f"il conto non è vuoto alla prima accensione (posizioni: {', '.join(sorted(posizioni)) or 'nessuna'}; "
                             f"ordini aperti: {', '.join(aperti) or 'nessuno'}): niente ordini finché il proprietario non lo svuota")
                ragioni.append(non_vuoto)
            self._allarme(st, now, "conto_non_vuoto", non_vuoto)   # con altri motivi resta com'era all'ultimo controllo
            self._solo_della_fase = False
        return "; ".join(ragioni + della_fase) or None

    def _saldo_conto(self) -> float:
        """Il saldo vero per il controllo del prelievo: quello del portafoglio in USDT (`demo.saldo_usdt`), se si legge; altrimenti
        ``totalWalletBalance``. Il capitale viene dalla riga USDT: il prelievo si misura sulla stessa."""
        return float(self._saldo_usdt if self._saldo_usdt is not None else self._saldo_vero)

    def _saldo_sotto(self, st: dict, now: float, base: float) -> bool:
        """Problema 64: vero se il saldo vero è sotto il valore del bot di oltre la tolleranza in ``LETTURE_SALDO_SOTTO`` letture di fila,
        a un minuto l'una dall'altra (il saldo si rilegge ogni minuto); una lettura nella tolleranza azzera il conto."""
        tolleranza = max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base)
        if self._saldo_conto() >= base - tolleranza:
            st.pop("saldo_sotto", None)
            return False
        sotto = st.setdefault("saldo_sotto", {"dal": now, "volte": 0, "ultima": 0.0})
        if now - float(sotto["ultima"]) >= demo.OGNI_CONTROLLO_STOP_S or now < float(sotto["ultima"]):
            sotto["volte"], sotto["ultima"] = int(sotto["volte"]) + 1, now
        return int(sotto["volte"]) >= self.LETTURE_SALDO_SOTTO

    def _saldo_sopra(self, st: dict, now: float, base: float) -> bool:
        """3 dicembre 2026: come `_saldo_sotto`, verso l'alto (un versamento): vero se il saldo vero è sopra il valore del bot di oltre la
        tolleranza in ``LETTURE_SALDO_SOTTO`` letture di fila, a un minuto l'una dall'altra; una lettura nella tolleranza azzera il conto."""
        tolleranza = max(self.TOLLERANZA_SALDO_MINIMA, self.TOLLERANZA_SALDO * base)
        if self._saldo_conto() <= base + tolleranza:
            st.pop("saldo_sopra", None)
            return False
        sopra = st.setdefault("saldo_sopra", {"dal": now, "volte": 0, "ultima": 0.0})
        if now - float(sopra["ultima"]) >= demo.OGNI_CONTROLLO_STOP_S or now < float(sopra["ultima"]):
            sopra["volte"], sopra["ultima"] = int(sopra["volte"]) + 1, now
        return int(sopra["volte"]) >= self.LETTURE_SALDO_SOTTO

    def _ordini_nuovi_ammessi(self, c: ClienteVero, st: dict, now: float) -> bool:
        st.setdefault("entrate_chiuse_fino", int(now // 86400) - 1)   # funding e commissioni dal primo giorno di questo conto
        self._solo_della_fase = False
        if self._motivo_spento_ora:
            motivo = self._motivo_spento_ora
            self._vuoto_da_spento(c, st, now)
        else:
            st.pop("spento_vuoto", None)
            motivo = self.motivo_niente_ordini(c, st, now)
            if motivo and self._solo_della_fase and self._fase_nuova_adesso(st, now):
                # 28 novembre 2026: il prelievo o il valore oltre il massimo non fermano la fase nuova, che a questa decisione chiude
                # tutto, rilegge il saldo di Binance e riparte da zero (`parti_da_zero`); ogni altro motivo la ferma
                print(f"[{self.NOME}] fase nuova alla decisione di {self.STRATEGIA} ({motivo}): si chiude tutto, si rilegge il saldo "
                      f"e si riparte da zero")
                motivo = None
                st.pop("blocco", None)
        self._blocco_ora = motivo
        c.blocco = motivo
        self._allarme(st, now, "ordini_vietati", motivo and (
            f"niente ordini nuovi: {motivo}; stop sul conto, pulsante e chiusure restano attivi"))
        if motivo:
            if st.get("blocco") != motivo:
                print(f"[{self.NOME}] niente ordini nuovi: {motivo}")
            if not self._solo_della_fase:
                st["blocco_duro"] = True               # un motivo che la fase nuova non toglie
            else:                                      # tolto quello: la fase nuova parte alla decisione non ancora eseguita, anche
                st.pop("blocco_duro", None)            # questa settimana (13 dicembre 2026: la settimana non si salta mai)
            st["blocco"] = motivo
            if st.get("ordini") and now >= float(st["ordini"]["piazzati"]) + demo.VALIDITA_LIMITE_S:
                self._ordini_scaduti_senza_mercato(c, st, now)
            return False
        if "blocco" in st or not st.get("acceso_dal"):
            st.pop("blocco", None)
            st.pop("blocco_duro", None)
            giorno = self._giorno_g1(now)
            if st.get("acceso_dal"):
                # la fine di un blocco dopo l'accensione (il proprietario, 13 dicembre 2026, punto 8: «la settimana non si salta mai»):
                # la decisione della strategia non ancora eseguita si esegue adesso, in qualunque giorno; quella già eseguita resta
                ultimo = int(st.get("ultimo_giorno") or 0)
                dopo = time.strftime("%Y-%m-%d", time.gmtime(ultimo * 86400))
                print(f"[{self.NOME}] blocco finito: " + (
                    f"esegue adesso la decisione di {self.STRATEGIA} del {time.strftime('%Y-%m-%d', time.gmtime(giorno * 86400))}"
                    if giorno > ultimo and not self._settimana_persa(st, now, giorno) else
                    f"la decisione di {self.STRATEGIA} del {dopo} era già eseguita; ordini dalla prossima" if giorno <= ultimo else
                    f"la settimana della decisione di {self.STRATEGIA} non eseguita è finita; ordini dalla prossima"))
            else:
                # la prima accensione: si compra solo alla prima decisione della strategia dopo, mai a metà settimana (7 novembre)
                st["ultimo_giorno"] = max(int(st.get("ultimo_giorno") or 0), giorno)
                dopo = time.strftime("%Y-%m-%d", time.gmtime(giorno * 86400))
                print(f"[{self.NOME}] acceso: ordini solo dalla prima decisione di {self.STRATEGIA} dopo quella del {dopo} "
                      f"({self.QUANDO_DECIDE})")
            st["acceso_dal"] = now
            self._scrivi("acceso_dal", {"ora": now, "compra_alla_decisione_di_g1_dopo_il": dopo})
        return True

    def _fase_nuova_adesso(self, st: dict, now: float) -> bool:
        """Vero se a questo giro parte la fase nuova chiesta (``capitale_in_attesa``): una decisione della strategia nuova nel file,
        nessun ribilancio in corso e nessun blocco per un motivo che la fase nuova non toglie. Con una decisione della settimana
        finita (C443) non parte: aspetta quella nuova."""
        if not st.get("capitale_in_attesa") or st.get("ordini") or st.get("blocco_duro"):
            return False
        # revisione del 3 dicembre, C307: con l'ultima lettura dei redditi in errore la fase nuova del prelievo aspetta (il prelevato si
        # misura dai movimenti letti): niente ordini in questo giro, si riprova al giro dopo
        # (C312: dalla decisione, al massimo ``ATTESA_REDDITI_PER_LA_FASE_S``; poi la fase parte e il prelevato si misura dal saldo)
        try:
            giorno = int(json.loads(self.file_g1.read_text(encoding="utf-8")).get("ultimo_lunedi", 0))
        except Exception:  # noqa: BLE001
            return False
        try:
            compra_dal = int(st.get("compra_dal") or 0)       # C387: la miscela dopo lo stop aspetta il lunedì anche qui
        except (TypeError, ValueError):
            compra_dal = 0
        if not (giorno > int(st.get("ultimo_giorno") or 0) and giorno >= compra_dal and not self._settimana_persa(st, now, giorno)):
            return False
        fase = st.get("fase_nuova") or {}
        if fase.get("perche") == "prelievo" and int((st.get("redditi") or {}).get("errori") or 0) > 0:
            fase.setdefault("aspetta_i_redditi_dal", now)
            return self._redditi_muti_da_troppo(st, now)
        return True

    @staticmethod
    def _redditi_muti_da_troppo(st: dict, now: float) -> bool:
        """C312: la fase nuova, pronta alla decisione, aspetta i redditi in errore da almeno ``ATTESA_REDDITI_PER_LA_FASE_S``."""
        dal = (st.get("fase_nuova") or {}).get("aspetta_i_redditi_dal")
        return dal is not None and now - float(dal) >= ATTESA_REDDITI_PER_LA_FASE_S

    def _vuoto_da_spento(self, c: ClienteVero, st: dict, now: float) -> None:
        """Senza interruttore o con `DRY_RUN` vero, ogni minuto: se Binance dice il conto vuoto (niente posizioni, niente ordini
        aperti), da adesso nessuna richiesta (problema 53)."""
        if now - float(st.get("vuoto_controllato") or 0) < demo.OGNI_CONTROLLO_STOP_S:
            return
        st["vuoto_controllato"] = now
        _, _, posizioni = self._conto(c)
        if posizioni or c.chiedi("GET", "/fapi/v1/openOrders", firmata=True):
            return
        st.pop("ordini", None)
        st["spento_vuoto"] = now                       # lo stato lo scrive il giro dopo, senza richieste
        print(f"[{self.NOME}] spento ({self._motivo_spento_ora}) e conto vuoto: da adesso nessuna richiesta a Binance")

    def _ordini_scaduti_senza_mercato(self, c: ClienteVero, st: dict, now: float) -> None:
        """Problema 56: con un blocco gli ordini limite di un ribilancio in corso non si annullano subito: vivono la loro ora, come
        in G1; dopo, quelli non eseguiti si annullano e il resto a mercato non parte (sarebbe un ordine nuovo): parte finito il blocco,
        con la stessa decisione (C449)."""
        ordini = st["ordini"]
        lista = ordini.get("lista") or []
        simboli = sorted({o.get("simbolo") for o in lista if o.get("simbolo")})
        aperti = {o["symbol"] for o in c.chiedi("GET", "/fapi/v1/openOrders", firmata=True) or []}
        a_meta = [o["simbolo"] for o in lista if o.get("simbolo") and not o.get("mercato_fatto") and (
            o["simbolo"] in aperti or o.get("rifiutato_per_margine") or (o.get("controllato") and not o.get("a_limite")))]
        for s in simboli:
            c.chiedi("DELETE", "/fapi/v1/allOpenOrders", {"symbol": s}, firmata=True)
        self._scrivi(f"ribilanciamenti/{ordini.get('chiave') or 'in_corso'}/scaduti_senza_mercato",
                     {"ora": now, "monete": simboli, "motivo": st.get("blocco")})
        st.pop("ordini")
        self._allarme(st, now, "ordini", None)
        fatta = int(st.get("ultimo_giorno") or 0)
        rifa = bool(a_meta and fatta and self._giorno_g1(now) == fatta)
        if rifa:
            # C449 (25 dicembre 2026; il proprietario, 13 dicembre: «la settimana non si salta mai»): un ribilancio fermato a metà non
            # resta con una gamba sola fino alla decisione dopo: finito il blocco la decisione si rifà, solo la differenza dalle
            # posizioni vere. Con tutti gli ordini eseguiti non c'è niente da finire e la decisione resta fatta
            st["ultimo_giorno"] = fatta - 1
        print(f"[{self.NOME}] ordini limite scaduti annullati, niente resto a mercato ({len(simboli)} monete, {len(a_meta)} non finite): "
              f"{st.get('blocco')}" + (f"; la decisione di {self.STRATEGIA} si finisce appena il blocco si toglie" if rifa else ""))

    # ---- gli ordini: solo con il capitale fissato, solo con i filtri veri ----
    def ribilancia(self, c: ClienteVero, st: dict, pesi: dict, giorno: int, now: float, solo: Optional[set] = None) -> dict:
        if solo is not None:
            raise RuntimeError("niente eventi sul conto vero")
        cap = float((st.get("conto_ridotto") or {}).get("capitale") or 0)
        if not 0 < cap <= self.CAPITALE_MASSIMO:
            raise RuntimeError(f"conto vero senza un capitale fissato fino a {self.CAPITALE_MASSIMO:,.0f} USDT: niente ordini")
        if cap < self.CAPITALE_MINIMO:
            # revisione del 5 dicembre, C309: se Binance ha rifiutato una chiusura della fase nuova, quella posizione non resta aperta
            # per settimane con l'allarme «vuoto»: si chiude tutto e il fermo richiude ogni minuto finché il conto non è vuoto. Sesto giro,
            # C314: anche con un rifiuto segnato dalla fase o con la lettura fallita (dal giro dopo il minimo blocca prima di qui e
            # questo controllo non tornerebbe più)
            errori = (st.get("conto_ridotto") or {}).get("errori_di_chiusura")
            try:
                _, _, rimaste = self._conto(c)
                aperti = c.chiedi("GET", "/fapi/v1/openOrders", firmata=True)
            except (RuntimeError, OSError, demo.LimiteBinance):
                rimaste = aperti = None
            if errori or rimaste or aperti or rimaste is None:
                return self.chiudi_tutto(c, st, now, f"capitale della fase {cap:,.2f} USDT sotto il minimo di "
                                                     f"{self.CAPITALE_MINIMO:,.0f} con posizioni o ordini forse rimasti dopo le "
                                                     f"chiusure: si richiude ogni minuto")
            # revisione del 3 dicembre, C304: una fase nuova sotto il minimo ha già chiuso tutto; qui non si riapre (il conto resta vuoto,
            # la decisione si segna fatta, l'allarme lo dice al giro dopo da `motivo_niente_ordini`)
            st["ultimo_giorno"] = max(int(st.get("ultimo_giorno") or 0), int(giorno))
            print(f"[{self.NOME}] capitale della fase {cap:,.2f} USDT sotto il minimo di {self.CAPITALE_MINIMO:,.0f}: nessuna apertura, "
                  f"il conto resta vuoto")
            self.salva(st)
            return st
        if getattr(c, "blocco", None):
            raise RuntimeError(f"niente ordini nuovi: {c.blocco}")
        st = super().ribilancia(c, st, pesi, giorno, now, solo)
        # 13 dicembre 2026 (punto 9): la prima decisione eseguita dopo uno stato ripreso o ricostruito toglie l'allarme `stato_perso`
        # (25 dicembre, C373: non la decisione a metà rifatta dopo la ripresa, altrimenti l'allarme durerebbe meno di un minuto)
        if (st.get("ripreso_dalla_copia") or {}).get("decisione_da_rifare") == int(giorno):
            return st
        segni = [st.pop(k, None) for k in ("stato_ricostruito", "ripreso_dalla_copia")]
        if any(s is not None for s in segni):
            self._allarme(st, now, "stato_perso", None)
        return st

    def _filtri_degli_ordini(self, info: dict, st: dict, now: float, ribilancio: bool = False) -> dict:
        """I filtri del vero exchangeInfo di fapi.binance.com, riletto a ogni ribilancio e a ogni resto a mercato; mai la copia fissa
        `filtri_conto_vero.json` del demo."""
        f = demo.filtri(info)
        if not f:
            raise RuntimeError("exchangeInfo del conto vero senza filtri leggibili: niente ordini")
        if ribilancio:
            st["filtri_letti"] = now
            self._scrivi("filtri", {"letti": now, "monete": len(f), "da": HOST_VERO})
        return f

    def _ambiente(self, now: float) -> dict:
        amb = super()._ambiente(now)
        amb.pop("filtri_del_conto_vero_del", None)
        amb.update({"filtri": f"exchangeInfo di {HOST_VERO} a ogni ribilancio",
                    "versione_approvata": f"il commit scritto dal proprietario in {COMANDO_VERSIONE}",
                    "commit_in_esecuzione": self._versione.get("commit"),
                    "codice_all_avvio": self._codice_all_avvio or "uguale al commit in esecuzione",
                    "valore_massimo_per_ordini": self.VALORE_MASSIMO_PER_ORDINI,
                    "valore": "capitale più redditi del conto (versamenti e prelievi esclusi)",
                    "capitale": (f"il saldo USDT del portafoglio dei future (walletBalance) all'inizio di ogni fase, al massimo "
                                 f"{self.CAPITALE_MASSIMO:,.0f} (limite tecnico) e il numero facoltativo in ops/{self.file_capitale.name}"),
                    "riparti": "in due passi dalla dashboard (richiesta e conferma), nessun file",
                    "dopo_lo_stop_sul_conto": self._dopo_il_fermo("stop sul conto"),      # C353
                    # le tre decisioni del proprietario del 13 dicembre 2026 (docs/da_fare_proprietario.md, punti 6, 8 e 9)
                    "settimana_dopo_un_blocco": "la decisione non ancora eseguita si esegue appena il blocco finisce, in qualunque giorno",
                    "prelievo": ("subito, senza chiudere niente: il capitale diventa il saldo nuovo, massimo dello stop e capitale di "
                                 "partenza scendono della stessa cifra"),
                    "stato_perso": (f"si riprende dalla copia su Firebase (/{self.NOME}/{RAMO_COPIA}); senza copia niente chiusure, lo "
                                    f"stop resta con il saldo di Binance come nuovo massimo")})
        return amb


_ULTIMO_ERRORE_DI_CREAZIONE = [None]                # l'ultimo errore scritto nel log
_ERRORE_DI_CREAZIONE_SCRITTO = [None]               # l'ultimo errore arrivato davvero su Firebase
ALLARME_DI_CREAZIONE = f"/{ContoVeroG1.NOME}/allarmi/creazione"


def _allarme_di_creazione(fb, valore) -> bool:
    """Scrive (o toglie, con None) l'allarme della creazione su Firebase; vero solo se la scrittura è confermata. Non solleva mai."""
    try:
        return fb is not None and fb.set_rtdb(ALLARME_DI_CREAZIONE, valore) is not False
    except Exception:  # noqa: BLE001
        return False


def crea_conto_vero(fb, classe=None) -> Optional["ContoVeroG1"]:
    """Crea il conto vero senza poter fermare il bot (revisione dell'8 novembre 2026, problema 71): un errore nel costruttore non
    deve impedire l'avvio del demo e dei paper (la regola del proprietario dell'8 novembre: nessuna strategia in corso si perde).
    Torna None e lo scrive nel log (una volta per errore diverso) e su Firebase, in `/conto_vero/allarmi/creazione` (problema 73:
    la dashboard e lo stato lo mostrano fra gli allarmi del conto vero; si riscrive finché la scrittura non è confermata e si
    toglie alla prima creazione riuscita); il bot riprova a ogni giro."""
    try:
        conto = (classe or ContoVeroG1)(fb)
    except Exception as exc:  # noqa: BLE001
        testo = demo.senza_firma(f"{type(exc).__name__}: {exc}")[:300]
        if testo != _ULTIMO_ERRORE_DI_CREAZIONE[0]:
            _ULTIMO_ERRORE_DI_CREAZIONE[0] = testo
            _ERRORE_DI_CREAZIONE_SCRITTO[0] = None
            print(f"[conto_vero] ERRORE nella creazione, il conto vero non gira (si riprova a ogni giro): {testo}")
        if _ERRORE_DI_CREAZIONE_SCRITTO[0] != testo and _allarme_di_creazione(fb, {
                "ora": time.time(), "testo": f"il conto vero non è stato creato e non gira (demo e paper continuano; si riprova a "
                                             f"ogni giro): {testo}"}):
            _ERRORE_DI_CREAZIONE_SCRITTO[0] = testo
        return None
    _ULTIMO_ERRORE_DI_CREAZIONE[0] = None
    _ERRORE_DI_CREAZIONE_SCRITTO[0] = None
    _allarme_di_creazione(fb, None)                    # anche quello lasciato da un processo di prima
    return conto

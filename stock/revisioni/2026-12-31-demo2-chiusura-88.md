# Revisione 31 dicembre 2026: la 88 (IEF) fra le strategie chiuse del secondo conto demo

## Riepilogo e verdetto
**APPROVE.** Nessun Bloccante, nessun Alto, due Medi, quattro Bassi.

La modifica al programma degli ordini è una riga: la 88 entra in `CHIUSE` (`stock/demo2/esegui.py:73`), dove c'è già la 56 dal 23 dicembre. Il meccanismo è lo
stesso e regge anche per un fondo rimasto senza strategie aperte: vende tutto l'IEF alla quantità esatta, poi non ne compra più, e lo SPY va avanti come prima.
I due ordini di tempo (installazione prima o dopo il giro di stasera) portano alla stessa vendita.

Due cose da sapere: finché l'installatore non viene rilanciato la macchina ha il codice di prima, e **il 26 gennaio 2027 ricomprerebbe l'IEF** (Medio 1); a parte
vuota il giro chiede ancora il prezzo dell'IEF, che non serve più a nessuno (Medio 2).

## Oggetto
* Copia di lavoro non salvata sul branch di lavoro. Salvataggio di partenza non annotato: la storia di git è esclusa dall'incarico.
* Cambiati: `stock/demo2/esegui.py` (una riga e un commento), `stock/demo2/test_esegui.py`, `stock/test_demo2_dashboard.py`, `stock/ricerca/prova_118/risultati/singole_leva2.csv`
  (quattro righe «20+50+96»), `stock/demo2/README.md`.
* Letti e non cambiati: `stock/demo2_dashboard.py`, `stock/demo2/macchina/*`, `stock/paper/aggiorna.py` e `ordine.py` (già salvati oggi).
* Richiesta del proprietario («Togli anche dal demo quelle che non battono SPY», 31/12): riferita dalla sessione, da qui non si verifica.
* Invarianti coinvolti: lista chiusa dei simboli, mai corti, vendita alla quantità esatta, un ordine per giorno e simbolo, stato su disco prima dell'ordine, somma delle parti
  uguale alla posizione vera, prestito del gruppo.

## Cosa è stato eseguito
* `python3 -m pytest stock/demo2/test_esegui.py -q`: **86 passed**.
* `python3 -m pytest stock/demo2/macchina -q`: **32 passed** (compresi l'elenco dei file e la copia isolata).
* `python3 -m pytest stock/test_demo2_dashboard.py -q`: **11 passed**.
* Due calcoli del revisore nel blocco note della sessione, con le sole funzioni di calcolo (`quota_88`, `quota_20`, `quote_strategie`, `piano`, `ripartisci`, `interessi`, `costruisci`):
  nessun cliente Alpaca, nessuna rete, nessun file del repository scritto. Uno gira dentro una copia dei soli file di `file.txt`. Prezzi finti: SPY 727, IEF 90,8.

**Non eseguito**: `esegui.py` in modalità vera o `--prova`, `giro.sh`, l'installatore, `controllo.py` da solo (letto; lo lancia l'installatore, e se non riesce resta il codice di
prima), la suite intera delle azioni. **Non visto**: lo stato vero sulla macchina. Le quantità (54,8 SPY e 220,2 IEF) sono quelle dell'incarico; la copia nel repository è ferma al 22/12.

## I quattro casi chiesti

### 1. Installazione prima o dopo il giro di stasera: vanno bene tutti e due
| | Installato prima delle 15:33 di New York | Installato dopo il giro |
|---|---|---|
| Peso della 88 stasera | 0 perché chiusa (`esegui.py:404-407`) | 0 per la regola: «fuori; prossima finestra 26/1 -> 29/1/2027» (calcolato) |
| Ordine sull'IEF | vendita di tutta la posizione | la stessa |
| Interessi 30/12 -> 31/12 | la 88 ha ancora quote, quindi è nel gruppo | uguale |
| Giro del 4/1/2027 | nessun ordine sull'IEF | nessun ordine sull'IEF |

* Differenza a favore del codice nuovo: se stasera mancasse la chiusura del 30/12 dello SPY su Yahoo, il codice di prima fermerebbe la 88 e terrebbe l'IEF; il nuovo vende lo stesso.
  Con il codice di prima l'IEF uscirebbe al primo giro dopo l'installazione.
* Installazione a cavallo dei due orari: il giro già partito resta nella sua cartella, l'installatore tiene le ultime tre versioni, il giro fatto non si ripete e l'ordine del giorno ha un nome
  unico. Meglio comunque evitare la fascia 15:30-15:50 di New York.
* Lo stato della macchina non viene toccato: le parti restano cinque, quindi il controllo sul formato (`:773`) passa; il repository è più vecchio della macchina, quindi l'installatore non si ferma.

### 2. Primo giro dopo l'installazione
* **IEF in mano**: `piano` dà somma voluta zero e vende la quantità esatta di Alpaca (`:544-546`; provato con 220,200123456). La parte finisce a zero quote con i contanti della vendita.
  Lo SPY si muove solo per riportare la leva a 2.
* **IEF già a zero**: nessun ordine, «posizione già giusta», contanti fermi.
* **Vendita non partita** (prezzo vecchio, ordine rifiutato, interruttore `FERMO`): la 88 conserva le quote nello stato e ci riprova al giro dopo. Non serve altro.
* **Ordini in volo** (letto, `:803-823`): una vendita dell'IEF lasciata aperta dal codice di prima si chiude con il suo identificativo e le quantità salvate, che non dipendono da `CHIUSE`; se è ancora
  aperta blocca tutto il giro, come prima. `avvia.py:107` salta il confronto per quel simbolo.
* **Interessi**: finché ha quote la 88 è nel gruppo; da vuota ne esce (`:476`). Esempio con 20 e 50 dentro e 96 fuori: debito da 0 a circa 10.000 $, cioè circa 1,9 $ al giorno e 7,50 $ dal 31/12
  al 4/1. Il conto parte dall'ultimo giro, quindi installando dopo stasera quei quattro giorni si pagano già con la regola nuova: coerente con la data di chiusura. È un prestito finto: Alpaca non presta di più.

### 3. Nessuna strategia aperta sull'IEF
* Il simbolo resta nella lista chiusa (`:48`), quindi vendita e lettura del prezzo funzionano. A parte vuota il blocco «tutte ferme» non scatta (`:862-863`).
* Prezzi dell'IEF di Yahoo mancanti: nessun blocco, servono solo alla misura (`:81`).
* Ultimo prezzo dell'IEF su Alpaca mancante o vecchio: ancora un problema, Medio 2.
* `avvia.py`: confronto fra quote e posizione, esiti e pagina reggono. `controllo.py`: chiede cinque parti e pesi 0 o 1, tutti e due veri; nella copia isolata pesi e pagina si calcolano (31/12, 4/1, 26/1).
* Pagina: la 88 resta con la scritta «Chiusa da te il 31/12/2026», conta nel totale finché ha quote, poi esce; il passato del gruppo si legge (18,0% e −27,9%; 18,8% e −18,7%).

### 4. Chiudere allo stesso modo la 50, che ha quote di SPY: il meccanismo reggerebbe
| Caso calcolato (50 chiusa) | Ordine | Parti dopo |
|---|---|---|
| 20 dentro | vende 27,2897 SPY | 20 con 27,5103, 50 a zero, somma uguale alla posizione |
| 20 ferma | vende 27,4 SPY | 20 con 27,4 invariata, 50 a zero |
| 20 esce lo stesso giorno | vende tutto, 54,8 | tutte a zero |
| 96 entra lo stesso giorno | compra 0,2206 | quote della 50 passate alla 96 senza vendere e ricomprare |

VIX e VIX a 9 giorni non si scaricherebbero più. Da fare insieme, se si decide: la riga «20+96» in `singole_leva2.csv` (**oggi non c'è**: la pagina non mostrerebbe il passato del gruppo, senza cadere),
i test che usano `CHIUSE_VERE`, README e `strategie_dashboard.py`. Poi una revisione corta.

## I moduli del paper cambiati oggi
* Le parole nuove (`tolte`, `FERMATE`, `ordine.`) compaiono solo in `controlla_righe`, `scarica_tutto`, `nota_fonti`, `scrivi_stato` e `aggiorna`. Il demo, la sua pagina e `avvia.py` non chiamano
  nessuna di queste: usano `_yahoo`, `_cboe`, `_fred_epu`, `riempi_buchi`, `barre_da_json`, `giorni_chiusi`, `futuri`, `prossimo_giorno`, `linea_20`, `linea_56`, `_Periodo`, `_fine_mese_96`, `_soglia_96` e costanti.
* `ordine.py` all'importazione definisce solo costanti e non apre file; è in `file.txt` (chiude la voce del backlog «prima della prossima reinstallazione», per la parte di questo demo). `vault.py`: il giro usa solo la data di fine sviluppo.
* Limite: senza la storia non ho confrontato il testo di prima con quello di oggi. La conclusione viene dalla lettura delle funzioni usate, dai test e dalla copia isolata.

## Checklist A-F
### A. Limiti fissi e interruttori
* OK: leva 2, tetto dell'ordine 110%, finestra 5-30 minuti e parte da 10.000 $ invariati e nel codice (`:49-55`).
* OK: `FERMO` controllato due volte (`:837`, `:914`), anche senza Firebase. Blocca anche le vendite: già nel backlog.
* NON APPLICABILE: `hard_limits.py`, Firestore (sono delle crypto).
### B. Ordini
* OK: vendita alla quantità esatta (`:544-546`), parziali per difetto a 4 decimali, minimo 1 $, mai corti.
* OK: identificativo per giorno e simbolo (`:735`), stato su disco prima dell'ordine (`:928`).
* OK: leva esplicita. «Solo riduzione»: NON APPLICABILE (azioni; la vendita non supera la posizione).
* Stop per posizione: assente, decisione già registrata; invariato.
### C. Stato e resilienza
* OK: la posizione vera prevale (`avvia.py:95-109`); ordini in volo riconciliati (`:803-823`); decisioni su chiusure passate.
* PROBLEMA: dipendenza dal prezzo dell'IEF senza più motivo (Medio 2).
* OK: una scrittura fallita su Firebase non tocca il giro (`avvia.py`, invariato).
### D. Separazione
* OK: indirizzo unico del demo (`:44-47`), invariato.
### E. Segreti
* OK: nessuna chiave nel diff; nessuna credenziale letta. Chiavi senza prelievo e regole di Firebase: da confermare con il proprietario, come già scritto il 23/12.
### F. Test
* OK: 129 superati. I test nuovi coprono vendita, giro dopo, dato mancante, prestito e pagina. Non coperti: ordine dell'IEF in volo a cavallo del cambio, prezzo dell'IEF vecchio a parte vuota.

## Problemi
**Medio 1. Fino all'installazione la 88 è ancora viva sulla macchina** (`stock/demo2/macchina/INSTALLARE.md`, «Aggiornare»). Scenario: il cambio resta nel repository; il 26 gennaio 2027 alle 15:33 di New York il codice
vecchio compra circa 220 IEF, contro la richiesta. Intanto parti fisse della dashboard dicono «tre parti» e la pagina viva dice ancora «compra». Correzione: chiedere al proprietario di rilanciare l'installatore prima del 26 gennaio, e
controllare la versione con la richiesta `demo2-versione`; fino ad allora non dichiarare fatto il cambio sul demo.

**Medio 2. A parte vuota il giro dipende ancora dal prezzo dell'IEF** (`esegui.py:830`, `:520`, `:848-849`; `avvia.py:125`, `:178`). Scenario: la richiesta del prezzo dell'IEF cade a tutti e due gli orari, e il giro finisce in errore (con allarme) prima di
ordinare lo SPY: se quel giorno la 50 doveva uscire, resta a leva 2 fino al giorno dopo. Oppure l'ultimo scambio ha più di 10 minuti: alle 15:33 il giro si rimanda, alle 15:43 lo SPY ordina, ma parte un allarme per un fondo che non si usa più. C'era già
prima; ora non serve a niente. Probabilità bassa. Correzione, con il prossimo gruppo: saltare prezzo, controlli e riga di un simbolo senza strategie aperte, senza quote e con posizione vera zero, con un test.

**Basso 1.** `esegui.py:81`, `:110`; `avvia.py:253`: i prezzi dell'IEF di Yahoo si scaricano per sempre e, se mancano, la prova dell'installazione dice «PROBLEMI». Servono solo a misurare l'ultima vendita: toglierli dopo.

**Basso 2.** `esegui.py:574-590`: se la vendita dell'IEF si esegue solo in parte, la parte va a zero e incassa tutto, ma sul conto restano quote. Dal giro dopo `avvia.py` blocca tutti e due i fondi, con allarme, fino alla correzione a mano. Già noto
e descritto in `INSTALLARE.md` («Se le quote non tornano»); uguale nel codice di prima. Per circa 20.000 $ di IEF a mercato è molto improbabile.

**Basso 3.** Testi rimasti a cinque strategie: `esegui.py:1-6` e `:961`, `INSTALLARE.md:3` e `:13` («82 quote di SPY»), messaggi dell'installatore. Nel README manca il numero del gruppo di tre.

**Basso 4.** `test_esegui.py:883`, `test_demo2_dashboard.py:168`: i test della 88 usano l'elenco vero delle chiuse; alla prossima chiusura cadrebbero per un motivo estraneo. Meglio l'elenco scritto, come per la 56.

## Invarianti modificati
| Invariante | Dove | Cambio |
|---|---|---|
| Strategie che possono comprare | `esegui.py:73` | da 20, 50, 88, 96 a **20, 50, 96**; l'IEF si può solo vendere |
| Esposizione massima voluta | `:49-51`, `:504` | da 4 a 3 parti a leva 2: circa 60.000 $ più i guadagni, tutta SPY |
| Gruppo del prestito finto | `:470-483` | senza i contanti della 88 quando è vuota |

Tutti gli altri invariati. La mappa del percorso degli ordini delle azioni non esiste come file: valgono queste righe e quelle del rapporto del 23/12.

## Decisioni per Alessio
1. **Rilanciare l'installatore sulla macchina, prima del 26 gennaio 2027**, non fra le 15:30 e le 15:50 di New York. Prima o dopo il giro di stasera è uguale.
2. **La 50 rientra in «quelle che non battono SPY»?** Dal 2016 a oggi lo batte di poco (14,1% contro 13,8% l'anno) con una discesa un po' peggiore (−34,2% contro −33,7%); nel solo 2016-2024 no (13,3% contro 14,4%). La sessione ha tolto solo la 88.
3. Da sapere: senza la 88 il gruppo rende di più ma scende di più: 18,0% e −27,9% invece di 16,6% e −24,0% (2016-2024); 18,8% e −18,7% invece di 16,7% e −15,2% (2025-2026, SPY −18,8%).

## Domande aperte
1. Lo stato sulla macchina ha davvero 54,8 SPY, 220,2 IEF e nessun ordine in volo? Da qui non si vede: lo dice la prova dopo l'installazione («PROVA, TUTTO A POSTO»).
2. Le funzioni di `aggiorna.py` usate dal demo sono rimaste identiche parola per parola con il salvataggio di oggi? Lo può confermare chi può leggere la storia.

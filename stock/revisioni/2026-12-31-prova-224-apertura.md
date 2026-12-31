# Revisione dell'apertura del 2025-2026 della prova 224 (versione A, undici strategie in un conto solo)

31 dicembre 2026, revisore dell'area azioni. Codice: `/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura/` (esiti in `esiti.txt`). File della prova non toccati.

## Riepilogo e verdetto
* **Verdetto sui numeri e sul codice dell'apertura: PASS.** Dal 2/1/2025 al 30/11/2026 A rende 17,54% l'anno con discesa −15,43%, contro 13,64% e −18,76% dello SPY e 16,46% e −16,12% delle parti uguali (U). Le tre condizioni della sezione 8 sono vere.
* Nessun problema Bloccante, nessun Alto. Due Medi, sei Bassi.
* PASS vuol dire «i numeri sono veri». Non vuol dire «da promuovere»: A non aveva passato la lettura del 2016-2024 (7 condizioni su 8).

| Cosa regge | Cosa non regge |
|---|---|
| Il conto rifatto da zero, con posizioni e motore miei dai file grezzi: 479 giorni su 479, scarto massimo 2e-8 | La 56 usa ancora l'indice dei giornali corretto dopo: con i valori di allora A perde 0,28-0,35 punti l'anno (17,2%) |
| Le posizioni di tutte e undici le strategie sono quelle della loro prova e delle funzioni del paper: 0 giorni diversi | Il vantaggio di A su U (1,1 punti) non si distingue dal caso: t 0,55 |
| Le tre condizioni restano vere con spese triple, azioni intere, orari veri, debito più caro e tutte le scelte prudenti insieme (A 15,0%, U 14,6%, SPY 13,6%) | Quel vantaggio viene dalla 20 (le feste): senza la 20 A fa 15,17% e U 15,42% |
| Nessuno sguardo in avanti nei prezzi e negli indici; dividendi e frazionamenti a posto | Le tre condizioni sono larghe: le passano 78 terne a turno su 165, e lo SPY da solo passa la terza |
| Risultato piatto cambiando quote, tetto e finestra del 10-20%: A fra 16,6% e 17,9% | La terna scelta scende dal 98,8° percentile (2016-2024) al 73,9° |

## Cosa regge
1. **Conto indipendente** (`conto_mio.py`): dollari e quote, nessun modulo della prova. Legge i file scaricati il 16-17/12, non quelli incollati di `p224`.

| | l'anno | totale | discesa | Sharpe oltre i contanti | 2025 | 2026 (a novembre) | scarto massimo dalla serie salvata |
|---|---|---|---|---|---|---|---|
| A | 17,54% | 35,97% | −15,43% | 0,833 | 23,23% | 10,34% | 2,1e-8 |
| U | 16,46% | 33,59% | −16,12% | 0,791 | 21,68% | 9,78% | 1,4e-8 |
| SPY | 13,64% | 27,51% | −18,76% | 0,590 | 17,72% | 8,32% | 3e-16 |
| VIX da sola | 12,66% | 25,43% | −17,24% | 0,571 | 7,52% | 16,66% | 5e-16 |
| A con un giorno di ritardo | 17,31% | 35,46% | −14,54% | 0,837 | 25,17% | 8,21% | 2,1e-8 |

2. **Le tre condizioni**: (1) 17,54 contro 13,64 e −15,43 contro −18,76: vera. (2) 17,54 contro 16,46: vera. (3) 0,833 contro 0,552: vera.
3. **Non è rischio in più**: A oscilla meno dello SPY (16,3% contro 17,7% l'anno) e ne segue l'88%.
4. **Non dipende dal giorno di fine**: a tutte le 17 fini mese da luglio 2025 a novembre 2026 A è sopra lo SPY e sopra U.
5. **I prezzi eseguibili non lo peggiorano**: SPY e QQQ alle 9:35 e alle 15:50 danno A 18,37% e −15,28%, U 16,85% e −16,07%.
6. **I mesi buoni pesano meno che nello SPY**: i tre migliori fanno il 67% del guadagno di A e l'87% di quello dello SPY. Senza i 5 giorni migliori A fa 5,0%, lo SPY 0,5%.

## Oggetto
Versione A, più U, VIX da sola e SPY. File: `stock/insieme/apertura_224.py`, `calcolo_224.py`, `posizioni.py`; 10.000 $; 479 sedute; ordini all'apertura e alla chiusura. Regola: `REGOLE_224.md`, sezione 8.
Apertura decisa dal proprietario (`aperture.json`, `domande/risposte.json`, 30/12 21:57 UTC). Il brief non conteneva giudizi sul risultato. La storia di git era esclusa dall'incarico.

## Risposte alle domande tecniche

### 1. È lo stesso codice?
Sì. `apertura_224.py` importa motore, quote, posizioni e misure senza cambiarli (righe 18-19, 226-233). `posizioni.py` e `calcolo_224.py` sono fermi al 30/12 (11:24 e 11:29). Cambiano la data di fine e i file letti.
* **Parità rilanciata**: con la fine al 31/12/2024, A, U, VIX e SPY sono uguali alle salvate (1e-16, 2.182 giorni).
* **I giorni che cambiano (17-31/12/2024)**: sono dieci, tutti per la finestra di Natale della 20. Compra alla chiusura del 17/12/2024 e vende a quella del 2/1/2025. Nel calcolo del 2016-2024 i dati finivano il 31/12, quindi l'uscita non esisteva e la finestra era stata scartata. Il 17/12 cambia per il costo d'acquisto, gli altri nove giorni per la posizione.
* Tolta quella finestra, il mio conto torna uguale al loro in tutto il 2016-2024 (1e-6). La serie giusta è quella con la finestra: lo SPY in quei giorni perde il 2,7%, quindi A 2016-2024 fa **20,70%** invece di 20,84% (Sharpe 1,094 invece di 1,103) e U 18,17% invece di 18,23%. La soglia della condizione 3 cambia di 0,005: niente.
* **File prolungati**: rendimenti uguali ai file grezzi entro 2e-6 su 2.752 sedute per tutti e sette i fondi; nessun salto alla giuntura del 2/1/2025.

### 2. A, U e SPY rifatti da zero
Tabella sopra.

### 3. Le posizioni, strategia per strategia
Il controllo che mancava. Tre confronti: (a) le mie contro quelle del conto insieme; (b) contro la serie 2025-2026 salvata dalla singola prova, rifatta con le **sue** spese; (c) contro le funzioni di segnale che usa il paper (`posizioni_singole.py`, `venti_e_ottantotto.py`, `varie.py`).

| Strategia | Sedute dentro su 479 | (a) giorni diversi | (b) contro la prova | (c) paper, giorni diversi |
|---|---|---|---|---|
| 20 feste | 158, 17 finestre | 0 | stessi giorni; correlazione 0,99999 con il suo modo di contare (guadagno sul prezzo d'entrata) | 0 |
| 35 rimbalzo QQQ | 62, 31 operazioni | 0 | 3e-16 | 0 |
| 50 VIX a 9 giorni | 399 | 0 | 3e-16 | 0 |
| 56 giornali | 451, 6 settimane fuori | 0 | 3e-16 | 0 |
| 60 volatilità | 479 | 0 (quote entro 3e-6) | quote entro 1,3e-5 | 0 |
| 61 tendenza | 479 | 0 (quote entro 2e-6) | gamba 2,5e-16 | 0 su tutti e quattro i fondi |
| 88 fine mese | 69, 23 finestre | 0 | 1e-16 (la serie salvata è oltre i contanti) | 0 |
| 96 soglia | 437, 2 cambi | 0 | 3e-16 | 0 |
| 116 DIX e GEX | 479 | 0 | quote identiche | 0 |
| 153 SPY e IEF | 69 con IEF | 0 | stessi giorni | 0 |
| VIX (primo demo) | 409 | 0 | 5e-16 | 0 (funzione `premio` del servizio) |

* Le correlazioni 0,9951 (88) e gli scarti annui di `APERTURA_224.md` venivano dal confronto con spese e interessi diversi, non dalle posizioni.
* Le funzioni `linea_*` del paper rifiutano di calcolare rendimenti prima di dicembre 2026. Quel blocco non l'ho toccato: ho usato solo le funzioni di segnale, che il blocco non copre.

### 4. Sguardo in avanti e dati
* **Prezzi e indici**: 40 giorni a caso, dati tagliati quel giorno, posizioni ricalcolate: nessuna cambia. Le strategie di calendario (20, 88, 153) usano solo date note prima.
* **Chiusura straordinaria del 9/1/2025**: non dà nessun vantaggio. La sua finestra (dal 31/12) si sovrappone a quella di Natale e viene saltata.
* **Indice dei giornali (56)**: vedi Medio 1.
* **DIX e GEX (116)**: il file del 20/12 e quello pubblicato oggi hanno 3.933 righe in comune, tutte uguali. Prova che non riscrivono in 11 giorni, non che non l'abbiano mai fatto: per il passato resta **non verificabile** (nessuna copia vecchia trovata). Peso: con la riga di un giorno prima A fa 17,48%; con errori a caso 17,46%; con la 116 ferma al 100% 16,81%. Le condizioni non cambiano.
* **Dividendi**: le date nei file coincidono con quelle dichiarate da Yahoo per tutti e sette i fondi (SPY 8, QQQ 8, IEF 25, TLT 25, DBC 2, UUP 2, GLD nessuno, dal 2/12/2024 all'11/12/2026). Il dividendo di SPY del 20/12/2024 c'è, sia in Yahoo sia nelle barre corrette di Alpaca.
* **Frazionamenti**: nessuno sui sette fondi, neanche a dicembre 2025.
* **Seconda fonte**: Alpaca contro Yahoo su SPY, QQQ e GLD, 0 giorni oltre 0,05%. Per IEF, TLT, DBC e UUP non c'è un secondo file: non verificato.
* **Contanti**: buoni del Tesoro del giorno prima, nessun buco oltre 4 giorni, media 3,9% l'anno. Pesano 0,17 punti l'anno su A.

### 5. Spese, debito, margine, azioni intere con 10.000 $
Voci di A l'anno, rifatte: spese 1,08 punti, debito 1,35, prestito dei corti 0,11, interessi incassati 0,17. Uguali alle loro.

| Prova (2025-2026) | A | U | A meno U | condizioni |
|---|---|---|---|---|
| come la prova | 17,54% / −15,43% | 16,46% / −16,12% | +1,09 | sì sì sì |
| spese doppie | 16,27% / −15,58% | 15,61% / −16,22% | +0,65 | sì sì sì |
| spese triple | 15,01% / −15,73% | 14,77% / −16,32% | +0,24 | sì sì sì |
| debito all'8,25% | 17,20% / −15,45% | 16,13% / −16,13% | +1,07 | sì sì sì |
| interessi dal regolamento | 17,52% / −15,43% | 16,43% / −16,12% | +1,09 | sì sì sì |
| contanti senza interessi (come il demo) | 17,35% / −15,51% | 16,34% / −16,16% | +1,01 | sì sì sì |
| azioni intere anche comprate, 10.000 $ | 16,70% / −14,96% | 16,17% / −15,35% | +0,53 | sì sì sì |
| azioni intere, 30.000 $ | 17,28% / −15,20% | 16,23% / −15,93% | +1,05 | sì sì sì |
| ordini sotto 100 $ saltati | 17,56% / −15,48% | 16,50% / −16,12% | +1,06 | sì sì sì |
| indice della sera prima, spese doppie, azioni intere, contanti fermi, interessi dal regolamento, tutti insieme | 15,04% / −14,86% | 14,56% / −15,51% | +0,48 | sì sì sì |

* **Margine**: al massimo 1,91 volte il conto; mai sotto il minimo, né al 25% del codice né al 30% giusto per i fondi. A 1,91 volte servirebbe un crollo del 32% in un colpo per la chiamata di margine e del 52% per azzerare il conto. Il giorno peggiore è −4,95%.
* **Corti**: da 231 a 734 $ (TLT, DBC, UUP), azioni intere. In 89 ordini su 917 l'arrotondamento sposta oltre il 20%, come dichiarato.
* **Ordini**: 5.019 in 479 sedute, metà sotto 3 $; il 97% dei dollari passa in ordini sopra 100 $.
* **Vendite prima degli acquisti**: in 8 momenti su 958 gli acquisti, se partissero prima, porterebbero oltre 2 volte il conto (fino a 2,46). In 16 casi un fondo passa da comprato a venduto: servono due ordini.

### 6. Prima di una riga «insieme» nel paper
**Deve essere uguale al calcolo**
1. Le posizioni, calcolate dalle stesse funzioni, e **sommate per fondo prima delle spese**. Mai i rendimenti delle righe singole: sommati per quota danno 19,2% invece di 17,5%, perché mancano debito e spese del conto.
2. La storia di 60 e 61. Le loro posizioni dipendono da quelle di prima (banda e soglia di 0,10). Le righe del paper sono partite da zero il 15/12: oggi la 61 ha TLT −0,344, il calcolo aveva −0,424 all'11/12. La riga insieme segue la storia del calcolo.
3. Il moltiplicatore: 63 sedute fino al giorno prima della decisione di fine mese, libro a moltiplicatore 1, in vigore due sedute dopo. All'avvio servono le posizioni delle 63 sedute precedenti.
4. Quote 1/3 e 1/8, tetto 1,9 a ogni ordine, IEF della 153 al 100% (la riga del paper usa 95%).
5. Costi di `stock/README.md` sul solo scambio netto; debito 6,75% su 360 giorni sul comprato oltre il 100%, i corti non lo riducono; corti in azioni intere; 10.000 $ all'inizio.
6. Righe scritte una volta sola, con i dati di quel giorno salvati (indice dei giornali, DIX, moltiplicatore).
7. **Prova d'ammissione**: il codice del paper, sul 2/1/2025-30/11/2026, deve ridare i 479 giorni di `risultati_224/apertura/serie.csv.gz` entro 1e-6.

**Può divergere, e di quanto sul 2025-2026 (A, punti l'anno)**

| Differenza | Effetto |
|---|---|
| indice dei giornali com'era il giorno dell'ordine / la sera prima | −0,28 / −0,35 |
| ordini alle 9:35 e alle 15:50 | +0,83 (era −0,25 nel 2016-2024: non è un vantaggio da aspettarsi) |
| azioni intere anche comprate | −0,84 |
| contanti senza interessi | −0,19 |
| 60 e 61 ripartite da zero | fra −0,10 e +0,05 (12 partenze provate) |
| IEF al 95% e interessi dal regolamento | −0,01 |
| VIX del Cboe invece di Yahoo | 0 (nessun giorno diverso) |

**Da decidere prima di partire, per iscritto**: che cosa fa la riga quando una fonte non arriva (l'indice dei giornali è mancato in 6 decisioni su 102); l'ora esatta degli ordini; da dove prende il VIX, che nel paper non ha una riga; da quale giorno parte se una finestra è già aperta.

## Checklist A-F
| Punto | Esito | Evidenza |
|---|---|---|
| A. Buchi, doppi, ordine, valori anomali | OK | `dati_controlli.py`: 0 vuoti, 0 doppi; salti massimi veri (SPY +10,5% il 9/4/2025) |
| A. Dividendi, frazionamenti, seconda fonte | OK; NON VERIFICABILE la seconda fonte per IEF, TLT, DBC, UUP | `yahoo_oggi.py` |
| A. Dato com'era allora | PROBLEMA (56), NON VERIFICABILE (116) | `indice_di_allora.py`, `dix_oggi.py` |
| A. Periodo dichiarato | OK | 2/1/2025-30/11/2026, come la sezione 8 |
| A. Funding | non si applica | azioni: debito e prestito al suo posto |
| B. Ordine dopo il segnale | OK | `posizioni.py:84-162`; `robustezza.py`, 40 tagli |
| B. Indicatori e scale di tempo | OK | finestre solo sul passato; settimane e mesi usati dopo la chiusura |
| B. Stop e obiettivo nella stessa seduta | non si applica | nessuno stop |
| C. Commissioni, scarto, tasse | OK | valori di `stock/README.md`; regge a spese triple |
| C. Ordini eseguibili | OK con nota | niente frazioni alle aste; misurato con prezzi delle 9:35 e 15:50 (`orari_veri.py`) |
| C. Leva, margine, liquidazione | OK | `esecuzione.py` |
| C. Quantità e minimi | OK | corti interi; comprato anche intero misurato |
| C. Dimensionamento | OK | capitale che si compone; tetto 1,9 rispettato |
| D. Annualizzazione | OK | 252 sedute (borsa americana) |
| D. Misure | OK | Sharpe 0,83, Sortino 1,23, giorni in guadagno 54%, 86 sedute il tratto più lungo sotto il massimo |
| D. Concentrazione | OK | sopra |
| D. Climi | OK | media a 200 giorni: sopra (419 sedute) A 12,2% e SPY 8,4%; sotto (60) A 54,3% e SPY 55,6% |
| E. Conto delle prove | OK | A più i confronti; B e C non calcolate |
| E. Esame | non richiesto dalla sezione 8 | t di A contro zero 1,15 in 479 giorni: periodo troppo corto per l'esame |
| E. Sensibilità ±10% e ±20% | OK | quote a turno 17,2-17,8%; fondo 17,3-17,9%; tetto 16,6-17,7%; finestra 50-76 sedute 17,5-17,9% |
| E. Divisione del periodo | OK | A sopra U e SPY nel 2025 e nel 2026 |
| F. Riproducibilità | OK | parità 1e-16; conto mio 2e-8 |
| F. Scelte prima dei risultati | OK dagli orari dei file; NON VERIFICABILE con git | scelte 00:45:43, risultati 00:45:56 |
| F. Stesso calcolo fra ricerca e paper | OK per le undici posizioni | domanda 3; la riga insieme non esiste ancora |

## Problemi
**Bloccanti**: nessuno. **Alti**: nessuno.

**Medio 1. La 56 usa l'indice dei giornali corretto dopo la pubblicazione.** Dichiarato in `APERTURA_224.md`, ma non misurato.
* Con l'indice pubblicato il giorno dell'ordine cambiano 2 decisioni su 102 (13 e 20 novembre 2026: la serie di oggi dice «fuori», quella di allora «dentro»). A 17,26%, −15,43%, Sharpe 0,810; U 16,18%.
* Non so a che ora esca il dato. Con quello certo della sera prima cambiano 7 decisioni: A 17,19%, −15,31%, 0,807; U 16,10%. Le tre condizioni restano vere.
* La 56 da sola passa da 16,4% a 14,2%. Era già stata bocciata per questo. Senza la 56 A fa 17,42% e −14,59%, U 16,32%.
* Correzione: riportare in `RISULTATI_224.md` A 17,2-17,3% accanto a 17,5%.

**Medio 2. Il passaggio delle tre condizioni dice poco sulla scelta delle tre a turno** (dubbio sul futuro, non errore di conto).
* 78 terne su 165 passano tutte e tre le condizioni; la terna mediana fa 16,39%, come U. A è al 73,9° percentile per Sharpe e all'86,7° per rendimento.
* Lo SPY ha Sharpe 0,59: passa anche lui la soglia di 0,55.
* Rimescolando i giorni a pezzi di 21: la prima condizione è vera nell'82% dei casi, la seconda nel 77%, tutte e tre nel 45%.
* Il vantaggio su U viene dalla 20 (17 finestre, 10 in guadagno). Nel 2016-2024 l'appoggio principale era la 35.
* Quanto pesa: 1,1 punti l'anno fra A e U. Regge meglio la parte comune: anche U batte lo SPY (16,5% contro 13,6%, discesa minore).
* Per arrivare a t 2 con questo passo servirebbero circa 12 anni contro lo SPY e 25 contro U: il paper non lo deciderà in fretta.

**Bassi**
1. Il controllo (c) non era stato fatto come scritto e il comando `apertura_224 posizioni` si ferma. Il controllo ora c'è (domanda 3); il comando resta da correggere o da togliere.
2. `APERTURA_224.md` data i controlli «00:46 UTC», ma il file è salvato alle 00:45:43 e il calcolo è delle 00:45:56. L'ordine è giusto, l'ora scritta no.
3. In cima a `RISULTATI_224.md` c'è ancora «Il 2025-2026 non si apre» e «Nessun revisore»; `insieme/INDEX.md` dice «2025-2026 non aperto».
4. «A meno U 1,0 punti, meno SPY 3,2» sono medie semplici. Composti, come nella tabella sopra, fanno 1,1 e 3,9: va scritto quale dei due.
5. L'ordine dell'ultima chiusura (30/11/2026) non è pagato: −0,01 punti l'anno.
6. Il codice controlla il margine al 25%; per i fondi è il 30%. Qui non cambia niente.

## Problemi tornati da audit precedenti
* Indice dei giornali corretto dopo (61 dell'elenco) e strategia bocciata dentro un conto insieme (82): Medio 1.
* Scelta fatta dopo i risultati (80): nel 2025-2026 il vantaggio sulla terna mediana scende da 2,6 a 1,1 punti.
* Interessi dal regolamento (54): −0,02 punti. Frazioni alle aste (81): misurate, non peggiorano.
* Moltiplicatore che ridà il rischio (79): qui nessuna crisi lunga; A con moltiplicatore 1 fa 17,05% e −17,06%. Il dubbio del 2008 resta com'era.

## Segnalazioni per live-path-reviewer
Solo se un giorno la riga diventa ordini: vendite prima degli acquisti, due ordini per cambiare verso, soglia minima per ordine (100 $ non cambia il risultato), niente frazioni alle aste.

## Decisioni per Alessio
1. **Paper di A**: ha passato il 2025-2026 ma non il 2016-2024. Per aprire c'è stata una sua eccezione; per il paper `VAULT.md` chiede tutti e due. Il controllo nel codice (`paper/ordine.py`) guarda solo il 2025-2026, quindi non lo fermerebbe: serve una sua parola.
2. **A o U**: A rende 1,1 punti in più ma non si distingue dal caso; U è più semplice e non dipende dalla scelta delle tre. Nel 2016-2024 però U non passava l'esame. Seguirle tutte e due nel paper risponde meglio di scegliere ora.
3. **La 56 nel conto insieme**: tenerla usando l'indice com'è quel giorno, oppure toglierla. Toglierla costa 0,1 punti. Va deciso prima di partire, non dopo aver guardato il paper.

Raccomandazione: non ritoccare A dopo questo esito e non riprovarla sul 2025-2026.

## Domande aperte
1. A che ora di New York la Fed di St. Louis pubblica l'indice del giorno prima? Se dopo le 15:50, il paper deve usare quello della sera prima.
2. DIX e GEX sono mai stati corretti dopo la pubblicazione, prima di dicembre 2026? Serve una copia salvata ogni giorno da ora in poi.
3. La sessione principale può confermare con git che `APERTURA_224.md` era scritto prima delle 00:45:56?

## Note di lavoro
* **Blocco incontrato**: il controllo delle aree ha fermato un mio comando che creava una cartella temporanea, letta come area crypto. Non l'ho rifatto: ho letto le fonti pubbliche tenendole in memoria.
* Alcuni programmi di `repro_prova224_apertura/` li ho scritti da riga di comando e non con lo strumento indicato; sono tutti e soli nella cartella assegnata.
* Letture dalla rete, senza credenziali: archivio pubblico della Fed di St. Louis, SqueezeMetrics, Cboe, Yahoo. Nessun ordine, nessuna chiamata ad Alpaca, niente git.
* La memoria del revisore (`INDEX.md`, `AUDIT_LOG.md`, `KNOWN_PITFALLS.md`) è fuori dal permesso di scrittura di questo incarico: **non aggiornata**. Righe proposte:
  * `INDEX.md`: «Prova 224, apertura 2025-2026, versione A | 2026-12-31 | PASS sui numeri (le tre condizioni sono vere) | rifatta da zero (2e-8); posizioni delle undici strategie uguali a prove e paper; Medio 1 la 56 con l'indice corretto dopo (17,2-17,3%); Medio 2 le condizioni le passano 78 terne su 165; `2026-12-31-prova-224-apertura.md`, codice in `repro_prova224_apertura/`».
  * `KNOWN_PITFALLS.md` 86: «Conto insieme fatto sommando le righe nette delle strategie (224): 19,2% invece di 17,5%. Cercare: somme di rendimenti per quota senza debito del conto».
  * `KNOWN_PITFALLS.md` 87: «Condizione che passa anche il confronto (224): soglia di Sharpe 0,55 con lo SPY a 0,59. Cercare: applicare ogni condizione allo SPY e a scelte a caso».
  * `KNOWN_PITFALLS.md` 88: «Strategie con memoria fatte ripartire da zero nel paper (60, 61): posizioni diverse dalla prova per mesi. Cercare: bande e soglie sul cambio, data di partenza».

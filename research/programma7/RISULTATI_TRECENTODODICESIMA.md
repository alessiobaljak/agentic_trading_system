# Risultati della prova 312: ordine in attesa dove si liquidano i compratori a leva appena entrati (idea 344)

Calcolo del 29 dicembre 2026. **Solo 2022-2024: tre anni, non quattro** (l'interesse aperto parte da dicembre 2021). Il periodo chiuso non è stato letto.

## Riepilogo
* **A (10% sotto): NON PROMETTENTE**: 2023 negativo; t robusto 1,16 (serve 3). Probabilità 0,95.
* **B (5% sotto): NON PROMETTENTE**: t robusto 1,47 (serve 3). Probabilità 0,92. Ogni anno positivo, ma il 2022 è zero (+0,04%).
* **Il ruolo della leva nuova non è dimostrato**: l'ordine qualunque lontano fa meglio di tutte e due le varianti nel netto medio per entrata.
* Il guadagno di A dipende da **una sola entrata** (PNUT, 13 novembre 2024, +302% sulla posizione, +15,1 punti di conto sui 21,9 sommati).
* La probabilità supera 0,80 mentre il t no; in A la spinge anche la forte asimmetria (7,1) data da quella entrata.

## La prova come è scritta, e scala di tempo
Candele da 1 ora, decisioni alle 00:00 UTC. Testo delle regole (`research/programma7/TRECENTODODICESIMA.md`); valgono anche i 13 punti di «Chiuso prima del calcolo» in fondo a quel file.

> ## Segnale (ogni giorno alle 00:00 UTC, sulle 24 ore appena chiuse)
> * Interesse aperto in monete salito almeno del **20%** e prezzo salito almeno del **5%** (fine su fine delle 24 ore; l'ultimo dato è quello delle 23:55).
> * Prezzo d'ingresso stimato `E` = media del prezzo tipico orario `(massimo + minimo + chiusura)/3`, pesata con i soli aumenti orari di interesse aperto.
> 
> ## L'ordine
> * Acquisto limite a `P = E × (1 − k)`, con `k` della variante. Se all'apertura il prezzo è già a `P` o sotto, non si mette.
> * Dura **72 ore**. Si toglie prima (dall'ora dopo quella in cui si vede) se l'interesse aperto torna al livello di partenza delle 24 ore o sotto: quei compratori sono usciti. Un segnale nuovo sulla stessa moneta sostituisce l'ordine; nessun ordine nuovo se la moneta è già in posizione.
> * Riempito se il minimo dell'ora va **sotto** `P`, al prezzo `P`.
> 
> ## Uscita
> * A mercato all'apertura della 24ª ora dopo quella d'entrata.
> * Stop a mercato al 10% sotto l'entrata, attivo dall'ora d'entrata stessa (se il minimo di quell'ora lo tocca, si assume colpito); eseguito al livello di stop o all'apertura dell'ora se già peggio.
> * Moneta senza più dati: ultimo prezzo. Il 31 dicembre 2024 si chiude tutto alla chiusura.
> 
> ## Varianti (due, fisse, tutte riportate)
> * **A**: k = 10%. **B**: k = 5%.
> 
> ## Controlli (scritti prima, non sono varianti)
> 1. **Ordine qualunque lontano**: stesse regole nei giorni-moneta con prezzo salito almeno del 5% ma interesse aperto salito al massimo del 5% (`E` pesato sul volume orario; l'ordine non si toglie per l'interesse aperto; scelta dei 20 per salita di prezzo). Per togliere la differenza data dal ritiro, si riporta il confronto anche con la variante senza ritiro. Se la variante non fa meglio del controllo nel netto medio per entrata, si scrive che **il ruolo della leva nuova non è dimostrato**.
> 2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10%. Se la variante che passa l'esame qui ha netto non positivo, si dice subito e non va avanti senza il parere del revisore.
> 3. Descrittivo: in quante entrate l'interesse aperto scende almeno del 5% fra l'ora prima e le due ore dopo (le liquidazioni c'erano davvero?).
> 
> ## Esame
> 2022-2024, serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano), settimane dal 3 gennaio 2022 al 29 dicembre 2024, `controlla_serie`. Verdetto
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.

## Implementazione
* Codice: `research/programma7/trecentododicesima.py` (non ancora committato al momento del calcolo; la colonna commit del registro è il commit del ramo in quel momento).
* Dati: pannello `vault.pannello_sviluppo()`; candele orarie con il caricatore della prova (stesse fonti di `esecuzione.ore_di`, più `p312ore` e il volume, tagliato al rilancio);
  interesse aperto a 5 minuti in `research/data/p312oi` (115.158 file, impronte in `risultati_trecentododicesima/misure.json`); funding per regolamento da `seconda._regolamenti`.
* Lo scarico è stato fatto con un programma provvisorio con la stessa logica; il comando `scarico` del modulo non è stato rieseguito da zero.
* File: `risultati_trecentododicesima/settimane_A.csv.gz` e `settimane_B.csv.gz` (colonne netto, lordo, spese, funding, entrate), `entrate_A.csv.gz`, `entrate_B.csv.gz`, `misure.json` (tutte le misure, anche dei controlli).
* Controlli sul programma: entrate identiche ai conteggi della verifica; netto = lordo + spese + funding ogni giorno; somma delle entrate = conto finale;
  riempimento, uscita e stop di tutte le 1.837 entrate rifatti a parte dalle candele, zero differenze; `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 48 superati.

## Varianti provate
2, quelle scritte: A (10%) e B (5%). Registro: `research/trials/trecentododicesima.csv` (due righe). I controlli non sono varianti.

## Risultati
Netto, lordo, spese e funding dell'anno sono in percentuale del conto. Il netto è composto; lordo, spese e funding sono somme dei contributi giornalieri, quindi non tornano al centesimo con il netto.

### Per variante e anno
| | A 2022 | A 2023 | A 2024 | B 2022 | B 2023 | B 2024 |
|---|---|---|---|---|---|---|
| netto composto % | 4,11 | -2,62 | 21,03 | -0,56 | 15,24 | 13,43 |
| netto come lo conta l'esame (media settimanale per 52) % | 4,22 | -2,42 | 20,35 | 0,04 | 14,78 | 13,03 |
| lordo % | 4,78 | -2,23 | 21,25 | 1,09 | 14,07 | 14,22 |
| spese % | -1,08 | -0,97 | -0,72 | -2,06 | -2,07 | -1,36 |
| funding % | +0,78 | +0,78 | -0,10 | +1,10 | +2,81 | +0,09 |
| t dell'anno (semplice, solo descrittivo) | 0,69 | -0,35 | 1,23 | 0,00 | 1,37 | 1,42 |
| entrate | 240 | 216 | 162 | 458 | 457 | 304 |
| netto medio per entrata % | 0,37 | -0,22 | 2,46 | 0,01 | 0,65 | 0,86 |
| quota vinte % | 45,4 | 41,7 | 48,1 | 46,5 | 49,9 | 50,0 |
| stop | 39 | 39 | 34 | 74 | 68 | 53 |
| entrata peggiore, % della posizione | -10,1 | -10,2 | -10,4 | -10,1 | -10,5 | -10,4 |
| settimana peggiore % | -1,86 | -1,65 | -1,89 | -4,42 | -3,49 | -2,36 |

La probabilità si calcola solo sui tre anni insieme.

### Tre anni
| | A | B |
|---|---|---|
| netto annuo % | 7,38 | 9,28 |
| conto finale (partenza 1) | 1,221 | 1,304 |
| Sharpe su 52 settimane | 0,68 | 0,90 |
| t robusto / semplice | 1,16 / 1,17 | 1,47 / 1,56 |
| probabilità che non sia fortuna (settimane efficaci) | 0,95 (154) | 0,92 (139) |
| discesa più grande, settimane % | -11,0 | -10,8 |
| entrate (al giorno) | 618 (0,56) | 1.219 (1,11) |
| durata media, ore | 21,5 | 22,1 |
| vincita media / perdita media, % della posizione | 8,32 / -5,47 | 6,69 / -5,44 |
| spese per entrata % | 0,09 | 0,09 |

Fuori dalla serie d'esame: A 30 dicembre -0,68%, 31 dicembre +0,15%; B 2 gennaio 2022 +0,27%, 30 dicembre +0,06%, 31 dicembre +0,02%; gli altri giorni zero.

### Il conto ora per ora (posizioni al minimo dell'ora)
| | A | B |
|---|---|---|
| minimo del conto (partenza 1) | 0,973 (1 novembre 2023) | 0,910 (26 luglio 2022) |
| peggiore ora | -2,98% (13 novembre 2024, 14:00) | -2,71% (9 febbraio 2023, 19:00) |
| peggiore giorno alla chiusura / ai minimi | -2,35% (8 novembre 2022) / -2,93% | -3,83% (9 febbraio 2023) / -4,00% |
| discesa massima ai minimi / alle chiusure giornaliere | -12,1% / -11,7% | -11,7% / -11,5% |
| massimo posizioni insieme (con gli ordini) | 9 (17) | 8 (16) |
| esposizione massima | 46% | 40% |

Perdite peggiori (tutte stop, circa -0,5% del conto ciascuna): A GLM 5/3/2024, SPELL e CELO 14/3/2024, AUCTION 28/12/2023, TOKEN 5/11/2023; B TOKEN 5/11/2023, GLM 4/3/2024, GRASS 12/11/2024, STEEM 11/11/2023, WIF 20/1/2024.

### Ordini (2022 / 2023 / 2024)
| | A | B |
|---|---|---|
| segnali | 920 / 955 / 630 | uguali |
| ordini nuovi | 835 / 850 / 581 | 835 / 849 / 572 |
| sostituzioni | 74 / 98 / 47 | 62 / 85 / 45 |
| ritirati per interesse aperto | 178 / 167 / 77 | 104 / 92 / 39 |
| scaduti | 416 / 466 / 341 | 273 / 298 / 226 |
| esclusi dal tetto | 0 | 0 |

### Controllo 1: ordine qualunque lontano
Netto medio per entrata, % della posizione (tra parentesi le entrate).

| | 2022 | 2023 | 2024 | tre anni |
|---|---|---|---|---|
| A | 0,37 (240) | -0,22 (216) | 2,46 (162) | 0,71 (618) |
| A senza ritiro | 0,47 (277) | -0,21 (244) | 2,38 (181) | 0,72 (702) |
| controllo di A (tetto 20) | 1,60 (319) | 1,92 (297) | 0,24 (512) | 1,07 (1.128) |
| controllo di A senza tetto | 1,55 (622) | 1,69 (379) | 0,85 (799) | 1,27 (1.800) |
| B | 0,01 (458) | 0,65 (457) | 0,86 (304) | 0,46 (1.219) |
| B senza ritiro | 0,30 (488) | 0,74 (493) | 0,87 (314) | 0,61 (1.295) |
| controllo di B (tetto 20) | 0,43 (617) | 0,44 (587) | 0,70 (952) | 0,55 (2.156) |
| controllo di B senza tetto | 0,10 (1.182) | 0,77 (799) | 1,11 (1.649) | 0,71 (3.630) |

Sui tre anni nessuna variante fa meglio del suo controllo, con o senza ritiro e con o senza tetto: **il ruolo della leva nuova non è dimostrato**.
Anno per anno: A lo supera solo nel 2024; B lo supera (con tetto) nel 2023 e 2024.
Conto del controllo con tetto: A netto annuo 19,75%, Sharpe 1,21, discesa -13,9%; B 20,09%, 1,00, -15,2% (descrittivo: l'esame non si fa sui controlli).

Il ritiro dell'ordine, in queste serie, non ha aiutato: senza ritiro netto annuo A 8,55% (contro 7,38%), B 12,98% (contro 9,28%). Anche senza ritiro 2023 di A è negativo (-2,84%).

### Controllo 2: riempito solo se passa di 0,10%
| | entrate | netto annuo % | 2022 / 2023 / 2024 composto % | Sharpe |
|---|---|---|---|---|
| A | 613 | 6,82 | 3,33 / -2,54 / 19,82 | 0,62 |
| B | 1.204 | 7,04 | -2,63 / 10,79 / 12,74 | 0,69 |

Il netto dei tre anni resta positivo; in B il 2022 diventa negativo. Nessuna variante ha passato l'esame, quindi la clausola sul revisore non scatta.

### Controllo 3: le liquidazioni c'erano?
Interesse aperto sceso almeno del 5% fra l'ora prima e le due ore dopo l'entrata: A 200 su 618 (32%), B 440 su 1.218 (36%). In due entrate su tre il calo non c'è.

### Conti descrittivi chiesti (non cambiano il verdetto)
Netto medio per entrata % (entrate) e somma dei contributi al conto in punti.

| | A 2022 | A 2023 | A 2024 | A tre anni | B 2022 | B 2023 | B 2024 | B tre anni |
|---|---|---|---|---|---|---|---|---|
| monete sotto 30 giorni | -2,09 (16) | -0,94 (43) | 7,22 (50) | 2,64 (109), +14,4 | -0,81 (27) | -0,14 (76) | 0,05 (71) | -0,17 (174), -1,5 |
| le altre | 0,54 (224) | -0,04 (173) | 0,33 (112) | 0,30 (509), +7,6 | 0,07 (431) | 0,80 (381) | 1,11 (233) | 0,57 (1.045), +29,7 |
| con un'ora oltre +50% | 0,18 (22) | 1,16 (27) | 6,07 (9) | 1,55 (58), +4,5 | 1,45 (38) | -0,23 (42) | 3,33 (13) | 0,95 (93), +4,4 |
| senza | 0,39 (218) | -0,42 (189) | 2,25 (153) | 0,62 (560), +17,4 | -0,12 (420) | 0,74 (415) | 0,75 (291) | 0,42 (1.126), +23,8 |

Ultimo dato alle 23:50 invece che alle 23:55:

| | entrate | netto annuo % | 2022 / 2023 / 2024 composto % | Sharpe |
|---|---|---|---|---|
| A | 621 | 6,35 | 3,86 / -4,24 / 19,65 | 0,59 |
| B | 1.215 | 6,97 | -2,54 / 11,14 / 12,12 | 0,70 |

B è fragile: con cinque minuti di margine in più il netto annuo scende da 9,28% a 6,97% e il 2022 diventa negativo.

## Variante migliore e sensibilità
Nessuna passa. Fra le due, B ha il t più alto (1,47) e non dipende da una sola entrata. Vicine di B: coda 0,10% (7,04% annuo), ultimo dato 23:50 (6,97%), senza ritiro (12,98%).
Niente scelta per il periodo chiuso: **non si apre**.

## Anomalie e possibili errori di motore o dati
* **Una entrata fa il risultato di A**: PNUT, segnale del 13 novembre 2024 (quotata dall'11), comprata a 0,420 nella prima ora (minimo 0,415) e venduta a 1,692 dopo 24 ore.
  Le candele orarie coincidono con quelle giornaliere del pannello: è un movimento vero, non un errore. Senza, il netto medio per entrata di A sarebbe circa 0,22% invece di 0,71% (conto a mano, non una variante).
  La settimana dell'11 novembre 2024 vale +15,7%; le 5 settimane migliori di A sommano 25,5 punti su 22,1 totali.
* Candele orarie mancanti il 26 febbraio e il 1 aprile 2022 (34-35 monete), non colmate.
* Funding mancante per le vecchie BNXUSDT e TLMUSDT: 3 entrate di A e 5 di B a zero.
* `esecuzione.ore_di` non ha 49 monete dell'universo (colmate in una cartella della prova) e per BNXUSDT e TLMUSDT restituisce ore di prima del rilancio (tagliate qui).
* File dell'interesse aperto spesso non in ordine di orario (riordinati). L'ora di pubblicazione del dato non si può verificare sul passato.

## Varianti non previste che proporrei
Nessuna. Il controllo che fa meglio è un risultato visto: farne una strategia sarebbe un'idea nata dal risultato, da trattare come prova nuova se la sessione principale lo ritiene.

## Domande aperte
Nessuna che cambi il verdetto.

## Letture delle regole che ho dovuto scegliere (oltre ai 13 punti)
1. Netto per entrata = (differenza di prezzo - commissioni - scarto + funding) diviso il valore della posizione all'entrata; anno = quello dell'entrata.
2. Lordo, spese e funding per anno = somme dei contributi giornalieri in percentuale del conto del giorno prima.
3. I conti «monete giovani» e «salto oltre +50%» sono le entrate dello stesso conto divise in due, non conti separati; giovane = meno di 30 giorni dalla prima chiusura nel pannello al giorno del segnale (un contratto rilanciato conta come nuovo).
4. Con il dato alle 23:50 ogni valore orario dell'interesse aperto (segnale e ritiro) è l'ultima riga entro :50.
5. Funding pagato = tasso per quantità per chiusura dell'ora precedente.
6. Stop nell'ora d'entrata con apertura già sotto lo stop: si vende all'apertura (nessun caso).
7. Il 31 dicembre 2024 si chiude alla chiusura dell'ora 23 con commissione a mercato e scarto; il funding delle 00:00 del 2025 non si legge.
8. Alle 00:00 il valore del conto per il 5% si prende dopo le uscite di quell'ora.
9. Registro: un file per la prova con una riga per variante.
10. L'esame è la funzione ufficiale; di ciò che restituisce si è salvata e stampata solo la parte `in_vigore`.

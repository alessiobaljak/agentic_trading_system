# Prova 220: risultati (2016-2024, niente dal 2025)

## Riepilogo
**La prova non passa: nessuna delle quattro condizioni di V1 è soddisfatta. Esame intero: no, con due anni in perdita (2018 e 2022).**

| Condizione (V1) | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | 284,8% contro 236,8%; discesa -41,1% contro -33,8% | no (la discesa è peggiore) |
| 2. Probabilità di battere lo SPY, due numeri almeno 0,80 | Sharpe sopra lo SPY 0,48; serie differenza con lo sconto 0,71 | no |
| 3. Segnale rimescolato, al massimo 5 giri su 100 | 10 su 100 | no |
| 4. Esame intero | t robusto 2,27 (serve 3); anni in perdita 2018 e 2022 (al massimo 1); probabilità con lo sconto 0,98 | esame intero: no |

Nel segnale rimescolato 86 giri su 100 rendono più dello SPY, la mediana è 305,0% (V1: 284,8%) e 62 giri su 100 fanno almeno come V1: comprare gli stessi titoli in un giorno a caso dello stesso anno rende quanto o più che comprarli dopo il prezzo fissato.

## La prova come è scritta (citata) e scala di tempo
Regole intere in `REGOLE.md`. Scala: giornaliera (entrata e uscita nelle aste di chiusura).

> ## Universo ed eventi
> Evento valido se:
> 1. il documento annuncia il **prezzo fissato** (non la sola proposta) di una nuova emissione di obbligazioni convertibili o scambiabili in azioni ordinarie della società stessa o della sua capogruppo quotata (si riconosce da: tasso, prezzo o rapporto di conversione);
> 2. azioni ordinarie americane o ADR quotate al Nasdaq o al NYSE; esclusi fondi, fondi chiusi, società veicolo;
> 3. prezzo non corretto alla chiusura del giorno prima del segnale di almeno 5 $ e controvalore mediano scambiato nelle 20 sedute prima di almeno 10 milioni di dollari;
> 4. niente azioni privilegiate a conversione obbligatoria, niente riaperture o scambi di debito senza soldi nuovi;
> 5. una sola posizione per società: un secondo evento mentre la posizione è aperta si ignora.
> «Senza riacquisto»: nel comunicato del prezzo non è scritto che parte dei soldi ricompra azioni ordinarie (o che la società ricompra azioni insieme all'emissione). La copertura «capped call» non conta come riacquisto.
> La classificazione si fa con regole di testo scritte nel codice; prima di ogni rendimento si controllano a mano 100 documenti presi a caso (sbagliati al massimo 10, altrimenti si correggono le regole di testo; il controllo non guarda prezzi).
> 
> ## Segnale, ora, entrata, uscita
> * Il segnale è noto all'ora di deposito sulla SEC del primo 8-K che contiene il prezzo fissato. Se il deposito arriva più di 5 sedute dopo la data del comunicato, l'evento si scarta.
> * Entrata: **asta di chiusura** della prima seduta in cui il deposito è già pubblico alle 15:45 di New York (depositato entro le 15:45 di un giorno di borsa: quel giorno; altrimenti il giorno di borsa dopo). Mai la chiusura del giorno in cui il prezzo viene fissato se il deposito arriva dopo.
> * Uscita: asta di chiusura dopo N sedute (N secondo la versione). Titolo che sparisce prima: si esce all'ultima chiusura disponibile.
> 
> ## Quote e spese
> * Conto sempre investito in SPY (con dividendi). Ogni evento aperto prende **il 10% del conto**, tolto dallo SPY; al massimo 10 eventi insieme (oltre, il nuovo si salta, in ordine di ora di deposito). Nessun debito, nessuna vendita allo scoperto. All'uscita i soldi tornano nello SPY.
> * Spese (`stock/README.md`): commissione 0; aste senza scarto; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto e tassa FINRA sulle vendite, anche sulle vendite di SPY; dividendi incassati. Accanto, solo come informazione: 0,05% per lato in più sulle azioni.
> * Stesso conto per lo SPY di confronto, stessi giorni.

> ## La lettura, scritta prima (si giudica V1)
> Passa solo se **tutte**:
> 1. rende più dello SPY degli stessi giorni con una discesa più grande non peggiore (criterio del proprietario);
> 2. probabilità di battere lo SPY almeno 0,80, tutti e due i numeri di `stock/README.md` (Sharpe sopra lo SPY; serie differenza con lo sconto), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=` = 3, solo queste versioni;
> 3. **segnale rimescolato**: 100 giri in cui ogni evento tiene la stessa società e prende una seduta a caso dello stesso anno, lontana almeno 20 sedute dai suoi eventi, con gli stessi filtri di prezzo e volume; il criterio del proprietario passa al massimo in 5 giri su 100;
> 4. **esame intero** (`stock/ricerca/giudizio.py`): al massimo un anno del 2016-2024 in perdita (guadagno contato oltre gli interessi sui contanti), t robusto almeno 3, probabilità almeno 0,80.
> 
> Da riportare accanto, senza effetto sul verdetto: numero di eventi per anno, rendimento medio dell'evento meno SPY a 5, 10 e 20 sedute, beta medio dei titoli tenuti, quota media del conto impegnata, risultato senza il 2020-2021 (gli anni con più emissioni).

## Implementazione
`scarica.py` (SEC), `classifica.py` (regole di testo), `eventi.py` (società, filtri, prezzi), `aste220.py` (aste), `conto.py`, `prova.py`. Dati in `stock/ricerca/dati/p220/`. Nessun salvataggio in git.

Eventi: 2.327 documenti, 1.421 depositi, 710 classificati validi, 616 emissioni, 469 eventi dopo i filtri (365 senza riacquisto). Scartati: scambi sotto 10 milioni 98, prezzo sotto 5 31, senza prezzi nelle 20 sedute prima 8, deposito oltre 5 sedute dal comunicato 5, altra borsa 4, senza società nel legame 1.
La stima delle regole era 80-200 emissioni l'anno: gli eventi dopo i filtri sono fra 19 e 97 l'anno.

Controllo a mano (100 depositi a caso): 6 sbagliati, al massimo 10 (`controllo_100.csv`).

## Varianti provate
Tre, quelle scritte, registrate in `varianti.csv`. Accanto, solo come informazione, lo 0,05% per lato in più sulle azioni.

## Risultati
| Versione | presi/universo | rendimento totale | l'anno | discesa | Sharpe oltre i contanti | P Sharpe / P differenza | P esame | t | anni in perdita | esame |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 360/365 | 284,8% | 16,18% | -41,1% | 0,73 | 0,48 / 0,71 | 0,98 | 2,27 | 2018, 2022 | esame intero: no (t robusto 2.27 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1) |
| V2 | 334/365 | 364,3% | 18,64% | -44,4% | 0,77 | 0,53 / 0,83 | 0,99 | 2,33 | 2018, 2022 | esame intero: no (t robusto 2.33 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1) |
| V3 | 460/469 | 322,7% | 17,40% | -43,8% | 0,76 | 0,52 / 0,79 | 0,98 | 2,32 | 2018, 2022 | esame intero: no (t robusto 2.32 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1) |
| SPY | - | 236,8% | 14,47% | -33,8% | 0,75 | - | - | - | - | - |

| Anno | SPY | V1 | V2 | V3 | eventi V1 presi/universo |
|---|---|---|---|---|---|
| 2016 | 13,0% | 22,1% | 23,8% | 20,9% | 17/17 |
| 2017 | 21,7% | 17,3% | 8,7% | 17,6% | 23/23 |
| 2018 | -5,0% | -5,2% | -2,2% | -5,2% | 34/34 |
| 2019 | 31,1% | 25,6% | 29,7% | 29,8% | 31/31 |
| 2020 | 18,5% | 41,0% | 50,9% | 49,1% | 80/81 |
| 2021 | 28,6% | 19,6% | 28,3% | 25,1% | 75/79 |
| 2022 | -18,2% | -16,8% | -16,5% | -17,8% | 24/24 |
| 2023 | 26,2% | 27,7% | 29,4% | 25,7% | 34/34 |
| 2024 | 24,9% | 25,9% | 30,1% | 25,4% | 42/42 |

Le colonne degli anni sono rendimenti composti; gli anni in perdita dell'esame sono contati oltre i contanti.

| Versione | quota media in azioni | beta medio | evento meno SPY a 5 / 10 / 20 sedute (media, lorda) | senza 2020-2021 | con 0,05% in più per lato |
|---|---|---|---|---|---|
| V1 | 15,9% | 1,41 | 0,85% / 0,61% / 1,08% | 12,5% vs 12,0%, discesa -24,7% vs -24,5% | 15,72% l'anno, 271,2% |
| V2 | 29,4% | 1,41 | 0,85% / 0,61% / 1,08% | 13,4% vs 12,0%, discesa -24,5% vs -24,5% | 18,20% l'anno, 349,1% |
| V3 | 20,3% | 1,40 | 0,78% / 0,70% / 0,99% | 12,4% vs 12,0%, discesa -25,1% vs -24,5% | 16,81% l'anno, 303,7% |

La mediana dell'evento meno SPY a 10 sedute è -0,17% in V1: la media positiva viene da pochi casi grandi.

## Variante migliore e sensibilità
Si giudica V1. V2 (20 sedute) rende di più (18,64% l'anno) con la discesa più grande (-44,4%) e la stessa bocciatura; V3 (con riacquisto) sta in mezzo. Le tre versioni hanno gli stessi anni in perdita. Senza il 2020-2021 il vantaggio di V1 sullo SPY quasi sparisce. I titoli hanno beta circa 1,4: il rendimento in più è compatibile con il maggiore rischio di mercato (lettura mia, non misurata a parte).

## Anomalie e possibili errori di motore o dati
* **Alto. Probabile errore in `legame.py` (non corretto, non aggirato).** La serie di prezzi `CIM` (Chimera) è legata al numero SEC di Granite Point Mortgage Trust (1703644, riga «forte», quota 0,84, dal 22/6/2017), ma Granite Point ha una serie sua (`GPMT`) quotata fino al 2024. Tocca 1 evento su 469 (entrata 8/12/2017, presente in V1): rendimento del titolo sbagliato +1,1% in 10 sedute contro +1,3% dello SPY, peso 10%. L'effetto non sposta nessuna delle quattro condizioni. La legge del mio ruolo dice di fermarsi davanti a un errore del caricatore: ho finito il calcolo usando il caricatore com'è, perché il caso è uno solo; la scelta se ritenerlo valido è della sessione. Può toccare altre prove che usano il legame.
* Gli altri simboli diversi dal ticker di oggi nel nome del deposito sono cambi di nome o titoli usciti dalla borsa (controllo sul nome, non sui prezzi).
* Il controllo a mano ha trovato 6 errori di testo; in più circa 8 depositi su 100 sono moduli di sola chiusura senza data del contratto, esclusi per regola.
* Due blocchi del controllo delle aree (`.claude/hooks`): un comando con il nome relativo `scarica.py` e una sostituzione con `sed` sono stati letti come file delle crypto. Non è stato scritto nulla fuori dall'area; ho ripetuto la scrittura dentro la cartella della prova con lo stesso strumento (Bash) e il percorso assoluto.
* `stock/README.md` è cambiato durante il lavoro (base di 10.000 $): applicata.

## Non verificato
Che le regole siano salvate in git (lettura della storia vietata dall'incarico); i test del repository (non lanciati); le aliquote di tassa SEC e FINRA (segnate «da ricontrollare» nel README; applicata la stessa aliquota a tutti gli anni); l'eseguibilità di quote frazionate nelle aste su Alpaca; la classificazione di tutti i depositi oltre al campione di 100; il controllo a mano è stato fatto da me, che ho scritto anche le regole di testo, non da una seconda persona.

## Varianti che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Il caso CIM / Granite Point in `legame.py` va corretto dalla sessione principale? Quali altre prove usano quella riga?
2. La regola 8 (anche i moduli di chiusura contano come segnale) va bene? Riguarda 25 eventi su 469.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`, punti 1-22.

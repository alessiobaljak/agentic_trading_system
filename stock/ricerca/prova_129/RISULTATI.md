# Prova 129: quando tanti dirigenti comprano insieme, più SPY (sviluppo 2016-2024, 2.264 giorni, non committata)

## Riepilogo
**Non passa.** Nessuna delle 6 varianti passa l'esame. La versione fissata, V1, **non passa neppure il criterio del proprietario**: rende il
16,1% l'anno contro il 14,4% dello SPY, ma con discesa -36,2% contro -33,7%. Il **periodo chiuso non è stato aperto**. V5 e V6 passano il
criterio del proprietario (non l'esame), ma per pochissimo e non sono la versione fissata.

**Cosa può sbagliare**
1. **Pochi eventi.** In 2016-2024 V1 ha 7 episodi (5 se si uniscono quelli separati da meno di 13 settimane): meno di 8, quindi «pochi
   eventi» secondo le regole. Lo stesso per V2 (2), V3 (7), V4 (6), V6 (7). Solo V5 arriva a 8 (6 unendoli).
2. **Il guadagno in più viene quasi tutto da marzo 2020.** In V1 marzo-luglio 2020 dà 15,4 dei 19,2 punti in più dello SPY (somma dei
   rendimenti, non composta); in V2 27 su 42. Il proprietario e le regole lo sapevano prima: a marzo 2020 comprarono in molti.
3. **Sul 2006-2015 (con il 2008) va al contrario**: tutte le varianti rendono meno dello SPY (dal 2,6% al 5,1% contro 6,6%) e scendono di più
   (da -63% a -74% contro -55%). Nel 2008 i dirigenti comprarono molto ben prima del fondo.
4. **V5 e V6 sul criterio sono al filo.** V5 ha la stessa discesa dello SPY (è al 100% durante tutto il crollo del 2020): vale «non peggiore»
   solo come uguaglianza. V6 senza gli interessi sulla parte non investita rende 14,48% contro 14,41%.
5. **I dati iniziano il 28 luglio 2003**, non il 1° luglio: prima OpenInsider non ha righe. Il segnale parte il 30 ottobre 2006.
6. **SEC non verificata** (risponde 403): le righe di OpenInsider non sono confrontate con la fonte. Completezza: 20 giorni su 20 identici a un
   secondo scarico. Società contate per simbolo di borsa: un cambio di simbolo dentro un trimestre conta due volte.
7. Il conto delle società che comprano dipende da quante società sono quotate e da come OpenInsider le riporta negli anni; il rango sui 756
   giorni prima attenua la cosa ma non la toglie.

## La prova come è scritta, e scala di tempo
Regole in `REGOLE.md`. In breve, con le parole delle regole: «**N** = numero di società con almeno un acquisto depositato negli ultimi 63 giorni
di borsa»; «**rango** = percentile di N fra i valori dei 756 giorni prima (solo passato)»; «V1: SPY 100%; 150% se rango almeno 80»; «V2: 200% se
rango almeno 90»; «V3: al suo posto SSO 100% se rango almeno 80»; «V4: come V1 con il rapporto società che comprano / (comprano + vendono)»;
«V5: come V1 ma la quota in più solo se lo SPY chiude sopra la media a 50 giorni»; «V6: 50% se rango al massimo 20; 150% se rango almeno 80;
100% altrimenti»; «Banda: la quota cambia solo se il rango supera la soglia di 3 punti»; «Costi: SPY 0,02% per lato, SSO 0,05%; debito 6,75%».
Scala: decisione ogni fine settimana, ordine all'apertura del giorno di borsa dopo; conto su giorni di borsa.

## Implementazione (non committata)
`scarica.py` (OpenInsider: acquisti 7/2003-2014 e vendite 7/2003-2024, 20 minuti; acquisti 2015-2024 dalla prova 128, non modificati),
`prova.py`, `verifiche_prova129.py`. SPY e SSO: file Yahoo già presenti in `../dati/`. Contanti: `contanti.py`. Seme 129. Dati in `dati/`
(ignorata da git). `VERIFICA.md` tiene i controlli sui conti.

## Varianti provate
6 varianti dichiarate, più i controlli previsti (al contrario, 1.000 serie spostate, lettura 2006-2015 per tutte e 6; V6 senza interessi sulla
cassa come informazione). `varianti.csv` ha **50 righe: due giri di 25, nessuna con errore**. Nel primo giro V5 risultava bocciata dal
criterio per un errore di arrotondamento (discesa uguale a quella dello SPY, differenza 0,0000000000000003). Ho aggiunto una tolleranza e
rifatto il giro: i rendimenti sono identici, cambiano solo il giudizio di V5 sul criterio e la quota delle serie spostate che lo passano. Le
righe del primo giro restano.

## Risultati 2016-2024
Sharpe oltre i contanti; costi e debito sono per anno. «Settimane» = settimane con quota in più su 470. «Criterio» = rendimento sopra lo SPY e
discesa non peggiore.

| V | Annuo conto | Discesa | Sharpe | t robusto | Prob. di battere lo SPY | Anni negativi | Episodi (uniti) | Settimane | Beta | Costi | Debito | Criterio | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V1** | **16,1%** | **-36,2%** | 0,72 | 2,47 | 0,47 | 2018, 2022 | 7 (5) | 97 | 1,17 | 0,02% | 0,71% | **no** | **no** |
| V2 | 19,0% | -38,7% | 0,81 | 2,85 | 0,60 | 2018, 2022 | 2 (2) | 23 | 1,18 | 0,01% | 0,33% | no | no |
| V3 | 18,1% | -39,7% | 0,70 | 2,47 | 0,46 | 2018, 2022 | 7 (5) | 97 | 1,35 | 0,10% | 0 | no | no |
| V4 | 16,7% | -36,2% | 0,75 | 2,54 | 0,51 | 2018, 2022 | 6 (5) | 102 | 1,16 | 0,02% | 0,75% | no | no |
| V5 | 16,0% | -33,7% | 0,78 | 2,61 | 0,56 | 2018, 2022 | 8 (6) | 58 | 1,05 | 0,02% | 0,43% | sì (al filo) | no |
| V6 | 15,0% | -31,0% | 0,70 | 2,46 | 0,45 | 2018, 2022 | 7 (5) in più; 12 (9) in meno | 97 in più; 165 in meno | 1,07 | 0,05% | 0,71% | sì | no |
| SPY | 14,4% | -33,7% | 0,73 | | | 2018, 2022 (oltre i contanti) | | | 1 | | | | |

Serve: t robusto almeno 3, ogni anno positivo, probabilità almeno 0,80. Margine mai violato. Quota massima: V1 1,62; V2 2,15 (200% alla
decisione, poi salita con il calo del giorno); V5 1,55.

Anni, rendimento sul conto:

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Media nei 82 giorni con SPY sotto -2% (SPY -3,12%) |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 12,0 | 21,7 | -7,2 | 40,4 | 33,9 | 29,1 | -22,1 | 28,1 | 24,9 | -3,64% |
| V2 | 12,0 | 21,7 | -0,5 | 45,5 | 45,2 | 28,7 | -18,2 | 26,2 | 24,9 | -3,57% |
| V3 | 13,1 | 21,7 | -9,6 | 52,1 | 49,7 | 29,3 | -24,8 | 30,0 | 24,9 | -4,19% |
| V4 | 10,9 | 21,7 | -10,3 | 41,0 | 36,9 | 28,7 | -16,8 | 28,5 | 24,9 | -3,62% |
| V5 | 14,3 | 21,7 | -4,6 | 35,0 | 24,7 | 29,1 | -17,8 | 28,1 | 24,9 | -3,25% |
| V6 | 9,9 | 14,8 | -6,0 | 39,6 | 42,2 | 22,3 | -22,1 | 33,1 | 17,1 | -3,31% |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 | -3,12% |

Correlazione (oltre i contanti) con le promosse:

| | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1 | -0,02 | 0,51 | 0,63 | 0,78 | 0,02 | 0,58 | 0,90 |
| V2 | -0,02 | 0,48 | 0,57 | 0,71 | 0,01 | 0,52 | 0,87 |
| V3 | -0,03 | 0,50 | 0,60 | 0,73 | 0,01 | 0,52 | 0,86 |
| V4 | -0,02 | 0,50 | 0,62 | 0,78 | 0,02 | 0,57 | 0,90 |
| V5 | -0,01 | 0,48 | 0,66 | 0,82 | 0,02 | 0,63 | 0,93 |
| V6 | -0,05 | 0,51 | 0,60 | 0,74 | 0,02 | 0,50 | 0,86 |

## Controlli

| V | 1.000 serie spostate: annuo mediano / 95° percentile | Percentile della variante (annuo / Sharpe) | Serie spostate che passano il criterio | Al contrario: annuo / discesa | 2006-2015 non ufficiale: annuo / discesa (SPY 6,6 / -55) |
|---|---|---|---|---|---|
| V1 | 14,9% / 17,2% | 83° / 56° | 3% | 14,4% / -39% | 5,1% / -65% |
| V2 | 14,8% / 16,3% | 100° / 96° | 3% | 14,6% / -45% | 3,6% / -67% |
| V3 | 15,7% / 20,6% | 81° / 54° | 2% | 15,3% / -44% | 3,1% / -74% |
| V4 | 14,9% / 17,2% | 92° / 76° | 3% | 15,4% / -39% | 3,1% / -72% |
| V5 | 14,7% / 16,3% | 90° / 89° | 3% | 14,0% / -37% | 4,2% / -63% |
| V6 | 12,4% / 16,1% | 90° / 65° | 12% | 11,8% / -37% | 2,6% / -65% |

* Le serie spostate hanno stesso numero e durata degli episodi ma date a caso. V1 sta sotto il 95° percentile: il suo vantaggio è in buona
  parte quello di avere più SPY in media. Solo V2 lo supera, con 2 episodi.
* La regola al contrario rende meno della regola in tutte le varianti, di 1-4 punti.
* 2008: V1 -39,6%, V2 -35,8%, V3 -45,0%, V4 -52,6%, V5 -38,5%, V6 -39,6%, SPY -36,8%.
* V6 senza interessi sulla parte non investita: 14,48% l'anno (criterio ancora superato di 0,07 punti).

## Variante migliore e varianti vicine
Per rendimento V2 (19,0%), ma con 2 soli episodi e discesa 5 punti peggiore dello SPY. Per il criterio V6 (15,0%, -31,0%) e V5 (16,0%, -33,7%).
V1, V3 e V4 sono vicine fra loro: cambiare strumento (SSO) o segnale (rapporto) non cambia il giudizio. La discesa peggiore di V1-V4 viene da
essere sopra il 100% durante i crolli; il filtro della media (V5) la toglie nel 2020.

## Esame, criterio del proprietario, periodo chiuso
Esame: nessuna passa (anni negativi 2018 e 2022 oltre i contanti, t robusto sotto 3, probabilità di battere lo SPY 0,45-0,60). Criterio del
proprietario: V5 e V6 sì, V1-V4 no. **Periodo chiuso non aperto**: V1, la versione fissata, non passa il criterio.

## Anomalie e possibili errori di motore o dati
* OpenInsider senza righe prima del 28 luglio 2003 (sopra). Dopo, il buco più lungo è di un giorno di borsa.
* Nessun errore trovato in motore o caricatori. SSO contro due volte lo SPY: scarto massimo 6,6% il 13 ottobre 2008, giorno di borsa
  eccezionale, non un frazionamento.

## Varianti non previste che proporrei (non eseguite)
Nessuna. Il segnale ha troppo pochi eventi perché un ritocco si possa giudicare, e sul 2006-2015 va dalla parte sbagliata.

## Domande aperte
Nessuna che cambi l'esito. Da sapere:
1. Come si contano gli «episodi distinti» non è scritto: V5 ha 8 episodi contandoli continui e 6 unendo quelli vicini.
2. Le regole dicono di aprire il periodo chiuso dopo esame (o criterio, se il proprietario lo chiede) e revisione; il brief diceva dopo il
   criterio. Qui non conta, perché V1 non passa nessuno dei due.

## Letture scelte
Tutte in `AMBIGUITA.md`, scritte prima del calcolo.

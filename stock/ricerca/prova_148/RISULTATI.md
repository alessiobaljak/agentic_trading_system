# Prova 148: risultati (sviluppo 4/1/2016 - 31/12/2024, 2264 giorni di borsa)

## Riepilogo
**Non passa. Nessuna delle 6 varianti passa l'esame né il criterio del proprietario.** La versione fissata (V1) rende 17,3% l'anno
contro 14,4% dello SPY, ma la discesa è -50,6% contro -33,7%, 2018 e 2022 sono negativi, t robusto 2,24
(serve 3), probabilità di battere lo SPY 0,51 (serve 0,80). **Il periodo chiuso non è stato aperto.**
Copertura dei simboli 95,2% sugli ammissibili; contando anche i fondi mai quotati sarebbe 79,5% («non misurabile»). In entrambe le letture
la prova non va avanti.

## La prova come è scritta, e scala di tempo
«Ingresso all'apertura del giorno dopo l'accettazione; una posizione per fondo ogni 252 giorni; si vende dopo 126 sedute o all'ultimo prezzo
se il fondo sparisce. Peso per evento min(5%, quota della parte / numero di eventi aperti). Costi 0,05% per lato e scarto 0,10%.»
Scala: giornaliera. Varianti e versione fissata in `REGOLE.md`; letture in `AMBIGUITA.md`; dati in `VERIFICA.md`.

## Implementazione
`scarica.py`, `scarica2.py`, `scarica3.py`, `sec.py`, `eventi.py`, `lega.py`, `prezzi.py`, `controllo.py`, `prova.py`,
`verifiche_prova148.py` (8 verifiche superate). Codice non salvato in git. Seme 148 (la prova non usa numeri a caso).

## Varianti provate
6 previste, tutte in `varianti.csv`; accanto 9 righe «info_» (sensibilità e scomposizione, fuori dall'esame). Nessuna variante nuova.

## Risultati
SPY negli stessi giorni: **14,4%** l'anno, discesa **-33,7%**, Sharpe oltre i contanti 0,73.

| Variante | Annuo sul conto | Discesa peggiore | Sharpe oltre contanti | t robusto | Prob. di battere SPY | Prob. non fortuna | Costi l'anno | Acquisti | Esame | Criterio |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 SSO 50% + eventi 50% (**fissata**) | 17,3% | -50,6% | 0,74 | 2,24 | 0,51 | 0,98 | 0,42% | 237 | no | no |
| V2 solo eventi, coperti con SPY e AGG | 1,4% | -17,6% | -0,07 | -0,19 | 0,01 | 0,42 | 2,21% | 237 | no | no |
| V3 solo eventi senza copertura | 8,7% | -23,1% | 0,90 | 2,26 | 0,64 | 0,98 | 0,47% | 237 | no | no |
| V4 come V1, 252 sedute | 18,1% | -48,3% | 0,77 | 2,33 | 0,54 | 0,99 | 0,33% | 237 | no | no |
| V5 SPY 100% + eventi 50% a debito | 16,3% | -51,8% | 0,68 | 2,17 | 0,44 | 0,98 | 3,11% | 237 | no | no |
| V6 controllo: ingresso 120 sedute prima | 15,0% | -48,5% | 0,65 | 1,95 | 0,41 | 0,97 | 0,41% | 225 | no | no |

### Anni: rendimento sul conto (composto)
| Anno | SPY | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|---|
| 2016 | 12,0% | 19,3% | 6,6% | 8,9% | 19,4% | 18,1% | 11,0% |
| 2017 | 21,7% | 31,7% | 0,4% | 16,3% | 32,1% | 29,3% | 32,8% |
| 2018 | -4,6% | -6,9% | -1,0% | 0,5% | -12,4% | -7,2% | -8,7% |
| 2019 | 31,2% | 40,3% | 5,1% | 11,4% | 44,5% | 37,8% | 46,4% |
| 2020 | 18,3% | 14,9% | -4,2% | 5,9% | 16,0% | 14,0% | 12,3% |
| 2021 | 28,7% | 35,5% | 2,9% | 7,4% | 40,9% | 34,4% | 34,4% |
| 2022 | -18,2% | -21,9% | 4,1% | -0,7% | -18,7% | -22,7% | -28,2% |
| 2023 | 26,2% | 30,0% | -2,5% | 12,0% | 30,2% | 29,7% | 26,8% |
| 2024 | 24,9% | 29,3% | 2,2% | 17,8% | 29,2% | 29,5% | 29,4% |

Anni non positivi per l'esame (somma dei giorni oltre i contanti): V1 2018,2022; V2 2017,2018,2020,2023,2024; V3 2018,2022; V4 2018,2022; V5 2018,2022; V6 2018,2022.
Composto oltre i contanti negli anni deboli: V1 2018 -8,7%, 2022 -23,5%; V3 2018 -1,5%, 2022 -2,7%.

### Accanto
| | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| beta sullo SPY | 1,22 | 0,03 | 0,26 | 1,23 | 1,26 | 1,22 |
| media nei 82 giorni con SPY sotto -2% (SPY -3,12%) | -3,91% | -0,19% | -0,86% | -3,91% | -4,01% | -3,86% |
| eventi aperti in media | 12,6 | 12,6 | 12,6 | 23,5 | 12,6 | 12,5 |
| peso medio degli eventi | 39,6% | 53,9% | 54,9% | 47,4% | 39,6% | 38,2% |
| somma massima di lunghi e corti | 1,05 | 2,01 | 1,00 | 1,05 | 1,88 | 1,04 |
| riduzioni al limite di 2 volte | 0 | 75 | 0 | 0 | 0 | 0 |
| chiusure per margine | 0 | 0 | 0 | 0 | 0 | 0 |
| eventi saltati | 0 | 0 | 0 | 0 | 0 | 12 |
| correlazione (oltre i contanti) con la 13 | -0,04 | -0,07 | -0,05 | -0,02 | -0,04 | -0,02 |
| correlazione (oltre i contanti) con la 20 | 0,46 | 0,01 | 0,27 | 0,47 | 0,45 | 0,47 |
| correlazione (oltre i contanti) con la 50 | 0,60 | -0,09 | 0,34 | 0,61 | 0,57 | 0,61 |
| correlazione (oltre i contanti) con la 56 | 0,76 | -0,08 | 0,44 | 0,78 | 0,74 | 0,78 |
| correlazione (oltre i contanti) con la 88 | 0,02 | -0,03 | 0,05 | 0,03 | 0,02 | 0,03 |
| correlazione (oltre i contanti) con la 96 | 0,59 | -0,09 | 0,38 | 0,61 | 0,58 | 0,61 |
| correlazione (oltre i contanti) con la 116 | 0,90 | 0,05 | 0,60 | 0,90 | 0,88 | 0,90 |

### Informazione (fuori dall'esame e dal criterio)
| Variante | Annuo sul conto | Discesa peggiore | Sharpe oltre contanti | t robusto | Prob. di battere SPY | Prob. non fortuna | Costi l'anno | Acquisti | Esame | Criterio |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 senza eventi | 13,3% | -32,7% | 0,70 | 2,27 | 0,45 | 0,99 | 0,01% | 0 | no | no |
| V5 senza eventi | 14,4% | -33,7% | 0,73 | 2,48 | 0,50 | 0,99 | 0,00% | 0 | no | no |
| V1 un giorno dopo | 17,0% | -50,1% | 0,73 | 2,22 | 0,49 | 0,98 | 0,42% | 236 | no | no |
| V1 scarto doppio | 17,0% | -50,6% | 0,73 | 2,21 | 0,49 | 0,98 | 0,68% | 237 | no | no |
| V3 un giorno dopo | 8,2% | -23,3% | 0,84 | 2,11 | 0,59 | 0,97 | 0,47% | 236 | no | no |
| V3 scarto doppio | 8,4% | -23,1% | 0,86 | 2,16 | 0,61 | 0,97 | 0,79% | 237 | no | no |
| V2 debito compensato | 1,5% | -17,6% | -0,07 | -0,19 | 0,01 | 0,42 | 2,21% | 237 | no | no |
| V1 prezzi yahoo | 17,3% | -50,6% | 0,74 | 2,25 | 0,51 | 0,98 | 0,42% | 237 | no | no |
| V3 prezzi yahoo | 8,7% | -23,1% | 0,91 | 2,27 | 0,65 | 0,98 | 0,47% | 237 | no | no |

### Cosa fa un singolo evento (informazione, calcolata sui file `risultati/operazioni_*.csv`)
| | Operazioni | Rendimento medio | Mediana | In guadagno | SPY negli stessi giorni | Differenza (t a trimestri) |
|---|---|---|---|---|---|---|
| V1 (126 sedute) | 237 | 8,1% | 9,0% | 79% | 9,6% | -1,5% (-0,8) |
| V4 (252 sedute) | 237 | 14,3% | 12,9% | 82% | 18,7% | -4,4% (-1,9) |
| V6 (120 sedute prima) | 225 | 4,7% | 4,7% | 70% | 7,8% | -3,2% (-0,8) |

Prezzi senza costi. Un fondo chiuso ha beta circa 0,48 sullo SPY e 0,41 su AGG (media degli eventi), quindi il confronto con il solo SPY è
severo; il confronto giusto per il rischio è la V2, che coperta rende 1,4% l'anno con Sharpe oltre i contanti -0,07.

## Variante migliore e vicine
Per rendimento la V4 (18,1%), per Sharpe la V3 (0,90); nessuna passa. La famiglia è piatta: tenuta 126 o 252 (V1, V4) e ingresso un giorno
dopo o scarto doppio cambiano poco. La V1 senza eventi (SSO 50% e contanti) fa 13,3% con discesa -32,7%: gli eventi aggiungono circa 4 punti
l'anno e 18 punti di discesa. La V6 (controllo) fa 15,0%: il momento del modulo vale circa 2 punti l'anno sul conto.

## Cosa regge e cosa no
* Regge: dopo il modulo la posizione guadagna 4 volte su 5 e più che nel controllo (8,1% contro 4,7% in 126 sedute; tolto lo SPY degli
  stessi giorni, -1,5% contro -3,2%: differenza piccola e incerta); il solo
  portafoglio di eventi (V3) ha Sharpe 0,90 contro 0,73 dello SPY con discesa -23,1%.
* Non regge: coperto con SPY e AGG non resta guadagno (V2), cioè il rendimento della V3 è in gran parte il rischio di azioni e obbligazioni
  dentro i fondi. Il t della V3 è 2,26, sotto 3.

## Anomalie e possibili errori
* Copertura: dipende dai fondi mai quotati (vedi `AMBIGUITA.md` punto 6).
* Alpaca manca di alcune distribuzioni straordinarie; con i prezzi Yahoo (123 eventi su 237) V1 e V3 non cambiano in modo utile.
* Yahoo non ha i fondi usciti: le loro distribuzioni non sono controllabili.
* Il CUSIP scritto in un 13D può essere di un altro fondo (caso MYN/KTF, corretto prima dei rendimenti).
* Nessun errore trovato nei caricatori o nell'esame.

## Correzioni fatte dopo aver visto i numeri
Nessuna: il calcolo è stato lanciato una volta.

## Varianti non previste che proporrei (non eseguite)
Nessuna che cambi il giudizio. Un filtro sui soli depositanti attivisti sarebbe scelto dopo aver visto l'esito: se lo si vuole, va scritto
come prova nuova, sapendo che questo periodo è ormai visto.

## Domande aperte
1. La copertura va contata con o senza i fondi mai quotati (95,2% contro 79,5%)? Con la seconda lettura l'esito è «non misurabile».
2. I 13D sulle azioni privilegiate (133, in gran parte banche) vanno esclusi, come fatto qui, o contano alla lettera? La lettura alla
   lettera non è stata calcolata.

## Letture delle regole scelte
Le 17 di `AMBIGUITA.md`.

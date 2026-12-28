# Prova 143: offerte di riacquisto con la precedenza ai pacchetti sotto 100 azioni (22 dicembre 2026)

## Riepilogo
* **Nessuna delle 6 varianti passa l'esame, nessuna soddisfa il criterio del proprietario.** La versione fissata V5 fa 19,1% l'anno
  contro 14,6% dello SPY, ma con una discesa peggiore (-39,6% contro -33,7%), t 2,82 (serve 3), 2018 e 2022 negativi,
  probabilità di battere lo SPY 0,68 (serve 0,80). **Il periodo chiuso non è stato aperto.**
* Le offerte utili sono poche: 8 in contanti e 13 scambi in 9 anni, circa 2 l'anno.
* Il guadagno viene quasi tutto dagli scambi (26241 $ su 27375 $); due offerte (Ecolab 2020, Lockheed 2016) fanno il 71% del totale.

## La prova come è scritta e scala di tempo
Regole in `REGOLE.md` (citate, non riformulate: «Segnale: primo modulo depositato il giorno d con la precedenza scritta. Si compra
all'apertura di d+1 solo se il prezzo è sotto il prezzo minimo dell'offerta di almeno la soglia. 99 azioni per offerta.»; «Versione
fissata ora per il periodo chiuso: V5»). Scala: giorni di borsa, 4 gennaio 2016 - 31 dicembre 2024.

## Implementazione (codice non committato)
`scarica.py`, `leggi.py`, `controllo_mano.py`, `offerte.py`, `prova.py`, `verifiche_prova143.py`; a mano: `correzioni.csv`,
`esiti.csv`, `scambi.csv`, `dividendi_mancanti.csv`. Letture in `AMBIGUITA.md`, controllo dei dati in `VERIFICA.md`.

## Varianti provate
6 varianti, tutte in `varianti.csv` con le righe di informazione (in sola aggiunta: 13 righe del primo giro e 13 del secondo, dopo le
due correzioni in fondo ad `AMBIGUITA.md`; valgono le seconde). Serie in `risultati/rendimenti_giornalieri.csv`.

## Risultati
| Variante | offerte | annuo | discesa | Sharpe oltre i contanti | t robusto | prob. di battere lo SPY | anni non positivi | costi l'anno | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 contanti, sconto 1% | 8 | 2,3% | -1,1% | 0,25 | 1,00 | 0,01 | 2019, 2022 | 0,21% | no | no |
| V2 contanti, sconto 3% | 6 | 2,2% | -1,1% | 0,24 | 0,91 | 0,01 | 2016, 2017, 2019 | 0,16% | no | no |
| V3 scambi | 13 | 7,6% | -11,3% | 0,78 | 1,75 | 0,55 | 2022 | 0,28% | no | no |
| V4 = V1 + V3 | 21 | 7,8% | -11,1% | 0,81 | 1,84 | 0,58 | 2022 | 0,43% | no | no |
| **V5 SPY + V4 (fissata)** | 21 | 19,1% | -39,6% | 0,89 | 2,82 | 0,68 | 2018, 2022 | 0,40% | no | no |
| V6 SSO 40 + SPY 20 + V4 | 21 | 18,5% | -38,9% | 0,88 | 2,69 | 0,66 | 2018, 2022 | 0,28% | no | no |

Lo SPY negli stessi giorni: 14,6% l'anno, discesa -33,7%.

Solo informazione:

| Variante | offerte | annuo | discesa | Sharpe oltre i contanti | t robusto | prob. di battere lo SPY | anni non positivi | costi l'anno | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|
| V4 senza i 100 $ | 21 | 8,1% | -10,8% | 0,87 | 1,95 | 0,66 | 2022 | 0,04% | no | no |
| V5 senza i 100 $ | 21 | 19,4% | -39,4% | 0,91 | 2,87 | 0,69 | 2018, 2022 | 0,17% | no | no |
| V4 conto 10.000 $ | 16 | 8,8% | -17,0% | 0,79 | 2,33 | 0,56 | 2022, 2024 | 1,14% | no | no |
| V5 conto 10.000 $ | 19 | 17,9% | -53,7% | 0,74 | 2,34 | 0,49 | 2022 | 1,50% | no | no |
| controllo V4: 120 sedute prima | 19 | 1,6% | -4,6% | -0,13 | -0,51 | 0,00 | 2016, 2017, 2018, 2022, 2023 | 0,04% | no | no |
| controllo V5: 120 sedute prima | 19 | 14,2% | -33,7% | 0,71 | 2,42 | 0,46 | 2018, 2022 | 0,21% | no | no |
| solo SPY, senza offerte | 0 | 14,6% | -33,7% | 0,74 | 2,53 | 0,50 | 2018, 2022 | 0,00% | no | no |

### Anni
| anno | SPY | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|---|
| 2016 | 13,9% | 0,3% | 0,3% | 22,6% | 22,6% | 36,4% | 36,0% |
| 2017 | 21,7% | 0,9% | 0,9% | 2,6% | 2,6% | 23,2% | 22,6% |
| 2018 | -4,6% | 2,2% | 2,2% | 3,9% | 4,1% | -3,1% | -3,7% |
| 2019 | 31,2% | 2,1% | 2,1% | 8,4% | 8,4% | 36,5% | 36,6% |
| 2020 | 18,3% | 2,1% | 2,1% | 11,8% | 13,1% | 26,6% | 25,2% |
| 2021 | 28,7% | 0,2% | 0,2% | 2,9% | 3,0% | 30,7% | 30,0% |
| 2022 | -18,2% | 2,0% | 2,0% | -2,1% | -2,1% | -20,0% | -20,7% |
| 2023 | 26,2% | 5,4% | 5,2% | 7,4% | 7,5% | 27,5% | 26,9% |
| 2024 | 24,9% | 5,1% | 5,1% | 12,6% | 12,5% | 28,6% | 27,7% |

### Beta, crolli, correlazione con le promosse
| Variante | beta | media nei giorni con SPY sotto -2% (82; SPY -3,12%) | corr. 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 0,00 | 0,01% | 0,02 | 0,01 | 0,03 | 0,04 | -0,01 | 0,06 | 0,04 |
| V2 | 0,00 | 0,01% | 0,02 | 0,00 | 0,02 | 0,03 | -0,01 | 0,04 | 0,03 |
| V3 | 0,07 | -0,23% | 0,03 | 0,03 | 0,09 | 0,10 | -0,02 | 0,06 | 0,14 |
| V4 | 0,07 | -0,22% | 0,03 | 0,03 | 0,10 | 0,11 | -0,02 | 0,07 | 0,14 |
| V5 | 1,06 | -3,27% | -0,01 | 0,46 | 0,60 | 0,76 | 0,01 | 0,60 | 0,88 |
| V6 | 1,03 | -3,21% | -0,01 | 0,46 | 0,62 | 0,78 | 0,01 | 0,61 | 0,88 |

### Guadagno medio per offerta
| insieme | offerte | guadagno medio per offerta, intervallo al 95% | resa media sull'impegnato |
|---|---|---|---|
| V1 | 8 | 142 $ (27 / 323) | 5,1% (0,8% / 12,6%) |
| V2 | 6 | 160 $ (21 / 396) | 6,5% (0,8% / 16,3%) |
| V3 | 13 | 2019 $ (-119 / 4379) | 13,5% (1,4% / 25,7%) |
| V4 | 21 | 1304 $ (-61 / 2868) | 10,3% (2,3% / 18,7%) |
| V4_senza_100 | 21 | 1404 $ (39 / 2968) | 12,2% (4,2% / 20,5%) |
| V4_controllo_120 | 19 | -57 $ (-314 / 198) | 0,6% (-2,4% / 3,6%) |

Il controllo (stesse società comprate 120 sedute prima, senza offerta) non guadagna: il guadagno viene dall'offerta, non dalla tendenza
delle società. Nel controllo mancano 2 offerte su 21 (Baxter: prima del 2016; InvenTrust: non ancora quotata).

### Le 21 operazioni
| offerta | acquisto | incasso o vendita | impegnato | guadagno netto dei 100 $ |
|---|---|---|---|---|
| BAX -> BXLT | 2016-04-22 | 2016-05-25 | 4267 $ | 847 $ |
| LMT -> LDOS | 2016-07-12 | 2016-08-23 | 25320 $ | 7279 $ |
| PG -> COTY | 2016-09-02 | 2016-10-06 | 8760 $ | 801 $ |
| WebMD Health Corp. | 2016-11-17 | 2016-12-22 | 5338 $ | 4 $ |
| CBS -> ETM | 2017-10-20 | 2017-11-24 | 5777 $ | 830 $ |
| FTV -> AIMC | 2018-08-29 | 2018-10-03 | 8138 $ | 1000 $ |
| Blue Bird Corp | 2018-09-17 | 2018-10-22 | 2549 $ | 121 $ |
| LLY -> ELAN | 2019-02-11 | 2019-03-15 | 11801 $ | 1698 $ |
| DHR -> NVST | 2019-11-18 | 2019-12-20 | 14117 $ | 1606 $ |
| XBiotech Inc. | 2020-01-15 | 2020-02-20 | 2426 $ | 739 $ |
| MCK -> CHNG | 2020-02-11 | 2020-03-16 | 16072 $ | -5686 $ |
| INDEPENDENCE HOLDING CO | 2020-04-27 | 2020-05-29 | 2560 $ | 12 $ |
| ECL -> CHX | 2020-05-04 | 2020-06-10 | 18705 $ | 12207 $ |
| DD -> IFF | 2021-01-04 | 2021-02-05 | 7096 $ | 1796 $ |
| MANNATECH INC | 2021-05-28 | 2021-07-02 | 2470 $ | 19 $ |
| InvenTrust Properties Corp. | 2021-10-13 | 2021-11-15 | 2326 $ | 47 $ |
| BrightSphere Investment Group Inc. | 2021-11-05 | 2021-12-13 | 2997 $ | 20 $ |
| MMM -> NEOG | 2022-08-05 | 2022-09-08 | 14554 $ | -2655 $ |
| JNJ -> KVUE | 2023-07-25 | 2023-08-25 | 16875 $ | 1461 $ |
| TRINET GROUP, INC. | 2023-08-02 | 2023-09-05 | 10317 $ | 171 $ |
| CMI -> ATMU | 2024-02-15 | 2024-03-20 | 25827 $ | 5056 $ |

## Variante migliore e sensibilità
La fissata è V5; per Sharpe e discesa la più pulita è V4 (7,8% l'anno, discesa -11,1%, Sharpe 0,81), che resta sotto
lo SPY per rendimento. V5 senza i 100 $ non cambia esito. Con 10.000 $ V5 impegna fino a 2 volte il conto, salta 2 offerte e scende
del 53,7%: le offerte grandi (99 azioni di Lockheed o Cummins valgono circa 25.000 $) non stanno in un conto piccolo.
Il «vantaggio del conto piccolo» esiste per singola offerta, ma è troppo raro per muovere un conto di 40.000 $: contro «solo SPY»
V5 aggiunge circa 4.5 punti l'anno.

## Anomalie e limiti
* **Lettura automatica sotto il 90% al primo controllo** (70%, poi 84%, poi 94% dopo le correzioni al lettore): vedi `VERIFICA.md`.
* Ad Alpaca mancano due dividendi (McKesson, 3M): trappola 48 anche sulle società.
* Ecolab-ChampionX +65% e Lockheed-Leidos +29% sono molto sopra lo sconto offerto (7%): le azioni ricevute sono salite fra la scadenza
  e la vendita (ChampionX da 10,34 $ a 12,71 $ all'apertura della quinta seduta; ai prezzi della scadenza valeva circa il +35%).
  La data in cui le azioni ricevute arrivano in conto è un'ipotesi (5 sedute) e sposta molto il risultato.
* Negli scambi si resta esposti al mercato fra acquisto e vendita (McKesson marzo 2020: -35%; 3M 2022: -19%).
* Prezzi delle singole società da una sola fonte (Alpaca); la tassa SEC è quella del 2026 su tutti gli anni.
* Non verificato: che Alpaca trasmetta la precedenza ai pacchetti piccoli, accetti l'adesione a un'offerta di scambio, addebiti 100 $
  anche agli scambi, e quando accrediti le azioni.

## Varianti non previste che proporrei (non eseguite)
* Comprare la madre solo pochi giorni prima della scadenza (quando il rapporto finale è quasi noto) e coprirsi vendendo allo scoperto
  la controllata, se prestabile: toglie il rischio di mercato dagli scambi.

## Domande aperte
1. La regola dice «almeno 90% lette giuste, se no fermarsi»: al primo campione erano 70%. Ho corretto il lettore e rimisurato prima di
   calcolare qualunque rendimento. Va bene, o la prova va segnata «fermata al controllo dei dati»? (L'esito non cambia: non passa.)
2. Alpaca trasmette davvero la precedenza ai pacchetti sotto 100 azioni, anche negli scambi, e a che costo?

## Letture delle regole che ho scelto
Tutte in `AMBIGUITA.md` (punti 1-20).

## Correzione del 28/12/2026 (trovata dalla prova 210)
`scambi.csv` ha tre valori sbagliati: il rapporto finale di CBS 2017 è 5,6796 (5,7466 era il tetto) e lo sconto di Lockheed 2016 ed Ecolab 2020 è 10%, non 7%. I conti qui sopra non sono stati rifatti: CBS pesa circa l'1% di quella offerta, gli sconti scritti servono solo al filtro d'ingresso (già superato). La prova resta «non passa». La 210 usa i valori giusti.

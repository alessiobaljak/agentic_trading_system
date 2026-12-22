# Prova 150: le società dell'elettricità e del gas come spia del rischio, risultati (22 dicembre 2026)

Periodo di sviluppo 2016-2024 (2.264 giorni di borsa). Il periodo chiuso (2025-2026) **non è stato aperto**. Non giudico la credibilità: scrivo i numeri, l'esame e il criterio.

## Riepilogo

**Nessuna delle 5 varianti passa, né l'esame né il criterio del proprietario.** La versione fissata V1 rende 6,1% l'anno contro 14,4% dello SPY, con discesa peggiore -40,6% contro -33,7%. Il controllo col segnale invertito (V6, non sceglibile) va meglio di tutte: 16,4% l'anno e discesa -29,0%, ma non passa l'esame. Nei nostri anni il segnale dello studio ha funzionato al contrario.

## La prova come è scritta e scala di tempo

Citata da `REGOLE.md`:

> # Prova 150: le società dell'elettricità e del gas come spia del rischio, regole scritte prima, 22 dicembre 2026
>
> ## Perché
> Quando nelle ultime 4 settimane i titoli difensivi (XLU) battono il mercato, chi compra sta riducendo il rischio: la settimana dopo la volatilità è più alta. Invece di uscire si passa a XLU (Bilello e Gayed 2014, «An Intermarket Approach to Beta Rotation», premio Dow 2014; blogs.cfainstitute.org/?p=9941). **Pubblicata nel 2014: tutto il 2016-2024 è fuori dal campione.** La 82 usava sei settori per la quota dello SPY, senza i servizi pubblici. Una replica di terzi (CXO Advisory) trova il vantaggio fragile: probabilità bassa.
>
> ## Dati
> XLU e SPY rettificati di Alpaca o Yahoo (già in `ricerca/dati`), SSO.
>
> ## Regole
> All'ultima seduta della settimana (prezzi di chiusura): R = (XLU/SPY oggi) / (XLU/SPY di 20 sedute prima) − 1. Ordine all'apertura della seduta dopo, per tutta la settimana. Costi 0,02% per lato su SPY, 0,05% su XLU e SSO.
>
> ## Varianti (6)
> | V | R > 0 | R ≤ 0 |
> |---|---|---|
> | V1 | XLU 100% | SPY 100% |
> | V2 | XLU 100% | SSO 75% |
> | V3 | XLU 150% (debito) | SPY 150% |
> | V4 | SPY 50% + XLU 50% | SPY 100% |
> | V5 | XLU 100% | SPY 100%, con R a 13 sedute |
> | V6 | controllo: V1 col segnale invertito | |
>
> Versione **fissata ora** per il periodo chiuso: **V1**.
>
> ## Periodo, esame, costi, consegne (come le prove 134-143)
> * Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
> * Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
> * Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
> * Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
> * Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.

Scala di tempo: giorni di borsa; segnale all'ultima seduta della settimana, ordine all'apertura dopo; conto su 252 giorni.

## Implementazione

In `stock/ricerca/prova_150/`: `scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova150.py` (7 verifiche, tutte passate), `scrivi.py`. Controllo dei dati in `VERIFICA.md`, letture in `AMBIGUITA.md` (scritte prima dei rendimenti). Numeri completi in `risultati/`. Non committato (lo fa la sessione principale). Seme 150 (nessun calcolo usa il caso).

## Varianti provate

6 varianti dichiarate (5 più il controllo V6) e 4 righe «accanto» di sola informazione: 10 righe in `stock/ricerca/prova_150/varianti.csv`, nessuna fallita.

## Risultati

Rendimento annuo composto sul conto (costi, contanti e debito dentro). Sharpe e t: oltre i contanti, 252 giorni. «Prob. SPY» = probabilità di battere lo SPY (serve 0,80); t robusto (serve 3).

| Variante | Rend. annuo | Discesa peggiore | Sharpe | t robusto | Prob. SPY | Anni non positivi (esame) | Esame | Criterio |
|---|---|---|---|---|---|---|---|---|
| V1 XLU / SPY (fissata) | 6,1% | -40,6% | 0,31 | 0,96 | 0,10 | 2016,2018,2022,2023 | no | no |
| V2 XLU / SSO 75% | 9,4% | -44,2% | 0,43 | 1,37 | 0,17 | 2018,2022,2023 | no | no |
| V3 XLU / SPY al 150% | 4,4% | -55,6% | 0,22 | 0,69 | 0,06 | 2016,2018,2022,2023 | no | no |
| V4 metà XLU / SPY | 10,4% | -37,0% | 0,56 | 1,79 | 0,29 | 2018,2022 | no | no |
| V5 XLU / SPY, 13 sedute | 9,3% | -31,3% | 0,49 | 1,63 | 0,21 | 2022,2023 | no | no |
| V6 controllo invertito | 16,4% | -29,0% | 0,78 | 2,74 | 0,56 | 2018 | no | sì |
| accanto: V1 su Alpaca | 6,1% | -40,6% | 0,31 | 0,94 | 0,10 | 2016,2020,2022,2023 | no | no |
| accanto: V1 ordine in chiusura | 6,5% | -41,3% | 0,33 | 1,01 | 0,11 | 2018,2022,2023 | no | no |
| accanto: V1 un giorno dopo | 7,3% | -40,0% | 0,37 | 1,15 | 0,13 | 2018,2022,2023 | no | no |
| accanto: V2 contanti a zero | 9,1% | -44,2% | 0,42 | 1,33 | 0,16 | 2018,2022,2023 | no | no |
| **SPY negli stessi giorni** | 14,4% | -33,7% | 0,73 |  |  |  |  |  |

Per confronto (non è una variante): XLU comprato e tenuto negli stessi giorni rende 9,9% l'anno con discesa -36,1%. SPY su Alpaca: 14,3% e -33,8%.

### Operazioni e costi

| Variante | Ordini l'anno | Cambi di lato l'anno | Settimane-giorni con R > 0 | Costi l'anno | Debito l'anno | Volte il conto scambiate l'anno | t a 65 ritardi | Prob. non fortuna |
|---|---|---|---|---|---|---|---|---|
| V1 | 24,7 | 12,4 | 47,3% | 0,89% | 0,00% | 24,7 | 1,05 | 0,83 |
| V2 | 46,2 | 12,4 | 47,3% | 1,11% | 0,00% | 21,7 | 1,53 | 0,91 |
| V3 | 64,7 | 12,4 | 47,3% | 1,35% | 3,43% | 37,6 | 0,76 | 0,75 |
| V4 | 61,7 | 12,4 | 47,3% | 0,45% | 0,00% | 12,5 | 2,06 | 0,96 |
| V5 | 31,8 | 15,9 | 49,2% | 1,15% | 0,00% | 31,8 | 1,95 | 0,95 |
| V6 | 24,7 | 12,4 | 47,3% | 0,89% | 0,00% | 24,7 | 3,90 | 1,00 |

V3: il conto non scende mai sotto il 61,2% delle posizioni (il margine chiede 25%): nessuna chiusura forzata.

### Anno per anno (rendimento composto sul conto)

| Anno | V1 | V2 | V3 | V4 | V5 | V6 | SPY |
|---|---|---|---|---|---|---|---|
| 2016 | -1,3% | 0,9% | -5,8% | 5,5% | 12,6% | 29,1% | 12,0% |
| 2017 | 19,0% | 24,6% | 25,2% | 20,4% | 16,1% | 12,8% | 21,7% |
| 2018 | -0,5% | -3,9% | -4,8% | -2,3% | 1,2% | -2,1% | -4,6% |
| 2019 | 25,8% | 31,4% | 35,9% | 28,6% | 24,6% | 29,6% | 31,2% |
| 2020 | -3,6% | 12,2% | -12,6% | 7,1% | 14,5% | 21,2% | 18,3% |
| 2021 | 22,4% | 25,2% | 30,1% | 25,6% | 23,8% | 21,8% | 28,7% |
| 2022 | -24,7% | -25,4% | -38,0% | -21,3% | -13,1% | 8,1% | -18,2% |
| 2023 | -1,0% | -0,9% | -5,8% | 12,0% | -3,6% | 15,5% | 26,2% |
| 2024 | 32,2% | 35,5% | 45,7% | 28,9% | 13,6% | 14,9% | 24,9% |

### Anno per anno oltre i contanti: somma dei giorni (quella dell'esame) e composto (trappola 50)

| Anno | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| 2016 | -0,7% / -1,6% | 1,7% / 0,5% | -4,3% / -6,1% | 5,6% / 5,1% | 12,4% / 12,2% | 26,5% / 28,7% |
| 2017 | 16,8% / 17,9% | 21,6% / 23,4% | 22,3% / 24,1% | 17,9% / 19,3% | 14,4% / 15,1% | 11,6% / 11,8% |
| 2018 | -1,3% / -2,4% | -4,2% / -5,7% | -4,4% / -6,7% | -3,3% / -4,2% | 0,2% / -0,8% | -2,7% / -4,0% |
| 2019 | 21,5% / 23,3% | 26,1% / 28,8% | 29,9% / 33,1% | 23,6% / 26,0% | 20,5% / 22,0% | 24,7% / 27,0% |
| 2020 | 2,6% / -3,9% | 20,7% / 11,8% | 1,3% / -12,9% | 12,2% / 6,7% | 18,2% / 14,1% | 25,3% / 20,8% |
| 2021 | 21,0% / 22,4% | 24,0% / 25,2% | 28,3% / 30,1% | 23,6% / 25,6% | 22,2% / 23,8% | 20,8% / 21,8% |
| 2022 | -28,3% / -26,2% | -28,2% / -26,9% | -44,8% / -39,2% | -23,8% / -22,8% | -13,8% / -14,9% | 8,8% / 5,9% |
| 2023 | -5,0% / -5,9% | -4,2% / -5,8% | -8,7% / -10,4% | 7,2% / 6,5% | -7,6% / -8,4% | 10,8% / 9,8% |
| 2024 | 23,8% / 25,8% | 26,8% / 29,0% | 34,7% / 38,6% | 21,1% / 22,6% | 8,7% / 8,1% | 10,0% / 9,3% |

Col composto, V1 e V3 avrebbero un anno negativo in più (2020). Non cambia nessun esito.

### Misure accanto

| Variante | Beta | Giorni con SPY sotto -2%: media variante / SPY | 2018 | 2020 | 2022 |
|---|---|---|---|---|---|
| V1 | 0,75 | -2,31% / -3,12% (82 giorni) | -0,5% | -3,6% | -24,7% |
| V2 | 0,95 | -2,87% / -3,12% (82 giorni) | -3,9% | 12,2% | -25,4% |
| V3 | 1,13 | -3,49% / -3,12% (82 giorni) | -4,8% | -12,6% | -38,0% |
| V4 | 0,87 | -2,71% / -3,12% (82 giorni) | -2,3% | 7,1% | -21,3% |
| V5 | 0,71 | -2,22% / -3,12% (82 giorni) | 1,2% | 14,5% | -13,1% |
| V6 | 0,87 | -2,66% / -3,12% (82 giorni) | -2,1% | 21,2% | 8,1% |

Correlazione con le promosse (rendimenti giornalieri oltre i contanti, giorni comuni):

| Prova | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| 13 | -0,02 | -0,01 | -0,03 | -0,02 | -0,01 | -0,04 |
| 20 | 0,34 | 0,37 | 0,34 | 0,44 | 0,38 | 0,39 |
| 50 | 0,43 | 0,49 | 0,43 | 0,57 | 0,47 | 0,44 |
| 56 | 0,53 | 0,57 | 0,53 | 0,72 | 0,57 | 0,61 |
| 88 | 0,04 | 0,03 | 0,04 | 0,03 | 0,04 | 0,05 |
| 96 | 0,44 | 0,48 | 0,44 | 0,58 | 0,44 | 0,43 |
| 116 | 0,68 | 0,72 | 0,67 | 0,85 | 0,69 | 0,70 |

## Variante migliore e sensibilità alle vicine

Fra le varianti sceglibili la migliore è **V4** (metà XLU): 10,4% l'anno, discesa -37,0%, Sharpe 0,56, probabilità di battere lo SPY 0,29. È la migliore perché tocca meno lo SPY: più si segue il segnale, peggio va (V1 sotto V4, V3 sotto V1).
Vicine: 13 sedute invece di 20 (V5) porta V1 da 6,1% a 9,3%; SSO al posto dello SPY (V2) a 9,4%. Nessuna si avvicina allo SPY.
Ora dell'ordine: V1 rende 6,1% in apertura, 6,5% in chiusura, 7,3% un giorno dopo. L'esito non cambia. Le 15:45 non servono (V1 non passa).
Fonte: con Alpaca V1 rende 6,1% (Yahoo 6,1%). L'esito non cambia; cambia quali anni vicini a zero risultano negativi (2018 contro 2020).

## Anomalie e possibili errori nei dati

1. Alpaca non ha la distribuzione del 18 marzo 2016 di XLU e SPY (più SPY 15/6/2018 e 20/12/2024 nell'elenco delle operazioni). È la trappola 48 già nota; la prova usa Yahoo.
2. A Yahoo manca la distribuzione di SSO del 23 marzo 2016 (0,23% del prezzo): sotto soglia, penalizza di poco V2.
3. Nessuna correzione a codice, letture o dati dopo aver visto i rendimenti.

## Varianti non previste che proporrei (non eseguite)

Nessuna da provare ora. Il risultato di V6 è stato visto sugli stessi anni: una prova «segnale invertito» (restare in XLU quando XLU va **peggio** dello SPY) sarebbe scelta dopo il risultato e potrebbe valere solo in avanti o su anni mai usati (2007-2015). Anche così com'è, V6 non passa: t 2,74, probabilità di battere lo SPY 0,56, 2018 negativo, e il segnale non ha lo studio dietro.

## Domande aperte

Nessuna che blocchi l'esito.

## Letture delle regole che ho scelto (dettaglio in `AMBIGUITA.md`)

1. **Settimana** = settimana di calendario (ISO); «ultima seduta» = l'ultima seduta di borsa di quella settimana (giovedì se venerdì è festa).
2. **R**: chiusure rettificate (dividendi compresi) di XLU e SPY; «20 sedute prima» = 20 sedute del calendario dello SPY (13 per V5).
   R > 0 da una parte, R ≤ 0 dall'altra.
3. **Ordine** all'apertura della prima seduta dopo. **Ogni settimana** il conto torna ai pesi della tabella (conta per V2, V3, V4; per V1 e
   V5 senza cambio di segnale non c'è niente da fare). Fra due ordini le quote restano ferme.
4. **Partenza**: il conto gira dal primo ordine del 2015 (già investito il 1° gennaio 2016); si giudica dal 4 gennaio 2016 al 31 dicembre
   2024. Così non si salta a mano il primo scarto di prezzo del 2016.
5. **Contanti** (il 25% di V2): rendono il buono del Tesoro a 3 mesi (`ricerca/contanti.py`, giorno di borsa), come nella 141. Accanto:
   V2 con contanti a zero (il demo non paga interessi, trappola 33).
6. **Debito** (V3): 6,75% l'anno, giorni di calendario / 360, sulla cassa negativa. Si controlla ogni giorno il conto contro il margine
   (25% sul lungo) e si scrive il minimo.
7. **Costi** per lato: SPY 0,02%, XLU e SSO 0,05% (le regole); tassa SEC 20,60 $ per milione sulle vendite; tassa FINRA trascurata.
8. **SPY di confronto**: SPY comprato e tenuto (chiusura su chiusura, dividendi compresi) sugli stessi giorni, senza costi.
9. **Criterio del proprietario**: rendimento annuo composto del conto (contanti e debito dentro) sopra quello dello SPY E discesa massima
   (sulle chiusure) non peggiore. **Esame**: `esame(x, spy, contanti=)`, anni contati come lì (somma dei giorni); accanto il composto di ogni
   anno, assoluto e oltre i contanti (trappola 50). Famiglie = 1.
10. **V6** è un controllo: non può diventare la versione scelta.
11. **Ora del'ordine** (trappola 45), solo informazione, registrata: V1 con ordine alla chiusura del giorno dopo il segnale e all'apertura di
    due giorni dopo. Le 15:45 si calcolano solo se V1 passa esame o criterio.
12. **Versione per il periodo chiuso**: V1, fissata dalle regole. «Passa» = esame e criterio tutti e due. Il periodo chiuso non si apre qui.
13. **Correlazione** con le promosse 13, 20, 50, 56, 88, 96, 116: rendimenti giornalieri oltre i contanti, giorni comuni, serie di
    `prova_120/serie.py`.
14. I «2018, 2020, 2022» e i giorni con SPY sotto −2% (chiusura su chiusura) si riportano per ogni variante.

Sui dati (parte A di `AMBIGUITA.md`): Yahoo fonte principale, Alpaca di controllo; si ferma solo per un errore di Yahoo o una differenza non spiegata.

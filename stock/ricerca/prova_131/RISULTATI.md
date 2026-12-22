# Prova 131: società veicolo comprate sotto il deposito (giudizio 2019-2024, 1.510 giorni, non committato)

**Esito: non passa.** La versione fissata V2 non passa né il criterio del proprietario né l'esame. Il periodo chiuso non è stato aperto.
V3 (V2 al 150%) passa il criterio, ma il margine dipende da un solo titolo con un dato mancante (HUNT, sotto).

## Cosa può sbagliare
1. **Un solo titolo fa gran parte del risultato.** HUNT comprato a 9,35 il 22/3/2019 e «venduto» a 95,00 il 26/3: +913%, **+36,5% sul conto**
   in due giorni in V2 (V3: circa +52% in somma). Il prezzo è di scambi veri, ma il cambio di simbolo manca in Alpaca: con il dato la regola
   «fuori 10 giorni prima» avrebbe vietato l'acquisto. Stima a mano (non è una variante calcolata): senza quei due giorni V2 farebbe circa il
   10% l'anno e V3 circa il 14%, sotto lo SPY (17,1%). **Il passaggio di V3 non va creduto.**
2. **La data del voto è un'ipotesi** (la SEC è bloccata): si usa la data effettiva del cambio di simbolo e si esce 10 giorni prima, cioè con
   una data conosciuta a posteriori. Pesa molto: V2 rende il 17,0% uscendo 20 giorni prima, il 15,6% con 10, il **10,8% uscendo il giorno
   del cambio** (discesa da -6% a -17% a -21%). Senza la data vera del voto non si sa quale numero sia ottenibile.
3. **Cambi di simbolo incompleti anche dal 2019** (HUNT, BRAC, LTN): quando mancano si esce all'ultimo prezzo del vecchio simbolo, nel bene
   (HUNT) e nel male (BRAC -56%). In V2, 77 uscite su 203 sono «ultimo prezzo» (ci sono anche le liquidazioni vere).
4. **Elenco incompleto**: manca il 25-30% delle SPAC del 2019-2021 (chiarimento 1). La lettura della copertura è stata scelta **vedendo tutte
   le letture**: con altre la prova si sarebbe fermata. I nomi vengono da elenchi di oggi (le SPAC fuse e rinominate possono mancare: distorsione
   di sopravvivenza di segno incerto).
5. **Valore del deposito stimato** (10 $ più interessi), non quello vero. 2020-2021 era il boom: si sa a posteriori.
6. **Titoli diventati altra società con lo stesso simbolo** restano (regola com'è scritta): HNRA -85%, e li compra per primi.
7. Ordini alla chiusura con 0,15% per lato su titoli che spesso non scambiano: il prezzo ottenibile può essere peggiore (con 0,40% V2 14,9%).
8. Dati puliti da me: tolti i tratti di 60+ giorni a volume zero (simboli riusati); fusioni con scambio di azioni contate come cambi di simbolo.

## Varianti (6), giudizio 2/1/2019 - 31/12/2024
| V | Annuo sul conto | Discesa | Sharpe oltre contanti | t robusto | Prob. di battere lo SPY | Anni non positivi | Criterio | Esame | Operazioni | Costi l'anno |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | +15,3% | -11,8% | 0,85 | 1,99 | 0,62 | 2023 | no | no | 245 | 0,5% |
| **V2 (fissata)** | **+15,6%** | **-16,5%** | 0,86 | 1,89 | 0,64 | 2023 | **no** | **no** | 203 | 0,4% |
| V3 | +22,2% | -15,2% | 0,89 | 1,99 | 0,70 | 2022, 2023 | sì | no | 200 | 0,6% |
| V4 | +12,9% | -20,2% | 0,83 | 2,15 | 0,56 | 2022 | no | no | 203 | 0,4% |
| V5 | +17,0% | -20,1% | 1,10 | 2,64 | 0,81 | 2022 | no (annuo 17,0 contro 17,1) | no | 203 | 0,4% |
| V6 | +14,6% | -10,9% | 0,92 | 2,15 | 0,72 | 2023 | no | no | 224 | 0,4% |
| SPY tenuto | +17,1% | -33,7% | | | | | | | | |
| Contanti | +2,4% | 0% | | | | | | | | |

**Quanti anni restano:** 6 (2019-2024). Per un t di 3 servirebbe uno Sharpe di **1,23** (con tutti i 1.510 giorni) o **1,37** (con i 1.215 giorni
efficaci di V2). Il 2018 non è giudicato.

| V | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Beta | Media nei 63 giorni con SPY sotto -2% (SPY -3,25%) | Investito | Titoli |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 39,1 | 32,7 | 5,7 | 4,0 | -2,6 | 18,7 | 0,05 | -0,14% | 92% | 24 |
| V2 | 41,1 | 36,0 | 5,7 | 2,6 | -6,8 | 23,0 | 0,04 | -0,13% | 85% | 23 |
| V3 | 60,0 | 49,1 | 7,4 | -1,0 | -0,1 | 31,2 | 0,06 | -0,19% | 126% | 23 |
| V4 | 19,8 | 12,7 | 28,7 | -15,9 | 13,4 | 24,9 | 0,42 | -1,22% | | |
| V5 | 37,1 | 28,3 | 16,9 | -7,8 | 8,9 | 24,3 | 0,52 | -1,67% | | |
| V6 | 31,1 | 28,6 | 3,6 | 3,1 | -0,4 | 25,9 | 0,04 | -0,13% | 86% | 23 |

Correlazione di V1, V2, V3, V6 con le promosse 13, 20, 50, 56, 88, 96, 116: fra -0,02 e 0,05. V4 e V5 (che contengono lo SPY) fino a 0,83
(`risultati/controlli.json`). Il debito compensato dal ricavato dei corti non si applica (nessun corto).

## Controlli
| V | Annuo / discesa con costi 0,40% | Uscita 20 giorni prima | Uscita il giorno del cambio |
|---|---|---|---|
| V1 | 14,4% / -12,3% | 16,6% / -6,1% | 8,6% / -24,9% |
| V2 | 14,9% / -16,8% | 17,0% / -6,2% (criterio no: 17,0 contro 17,1) | 10,8% / -20,7% |
| V3 | 21,0% / -15,4% (criterio sì) | 21,9% / -11,2% (criterio sì) | 12,7% / -27,0% |
| V4 | 12,1% / -22,5% | 12,7% / -21,9% | 13,1% / -18,7% |
| V5 | 16,6% / -20,2% | 17,7% / -20,2% (criterio sì) | 14,7% / -20,6% |
| V6 | 13,7% / -11,3% | 14,9% / -6,1% | 7,8% / -16,1% |

* **Contanti:** 2,4% l'anno; V2 sta sopra di circa 13 punti, di cui molti da HUNT e dal 2019-2020.
* **Senza i 10 guadagni più grandi** (quei 10 sono il 65-71% della somma dei guadagni dei titoli): V1 5,3%, V2 **4,8%** (discesa -15,7%),
  V3 6,5%, V6 5,2%. Il rendimento viene quasi tutto dalle code.
* **Pavimento tolto** (V2 che compra a caso fra i titoli ammessi, 200 volte, seme 131): annuo mediano 7,5%, 95° percentile 14,0%; Sharpe mediano
  0,72, 95° 1,02. V2 sta al 98° percentile per annuo ma solo all'82° per Sharpe. Attenzione: a caso compra anche sopra 12 $ e rivende la
  settimana dopo, quindi paga più costi; e anche HUNT pesa sul confronto.
* **Margine sui lunghi:** nessuna chiusura forzata.
* **Da dove vengono i guadagni di V2** (somma dei contributi giornalieri): soglia dei 12 $ +0,44, ultimo prezzo +0,42 (di cui HUNT 0,37),
  ancora aperte +0,07, uscita prima del voto -0,02.

## Esame e periodo chiuso
Nessuna variante passa l'esame (t sotto 3, almeno un anno non positivo oltre i contanti). V2 non passa il criterio: **2025-2026 non aperto**,
nessun dato dal 2025 scaricato nei prezzi.

## Varianti e controlli eseguiti
6 varianti per 4 casi (base, costi 0,40%, uscita 20, uscita il giorno del cambio), contanti, 4 «senza i 10 guadagni», 1 riga per le 200
estrazioni a caso, 1 riga di copertura: 31 righe in `varianti.csv`. Alla prima scrittura delle misure ho riscritto il file una volta per
aggiungere le colonne; la riga di copertura è rimasta con i suoi valori. Il controllo a mano è in `AMBIGUITA.md`, sezione 3.

## Varianti non previste che proporrei (non eseguite)
* La stessa prova con la data vera del voto (dai documenti della SEC, quando sarà raggiungibile): è il dato che decide l'esito.
* V2 senza HUNT, o in generale fuori i titoli la cui serie finisce senza evento entro pochi giorni da un salto: da decidere come controllo dei dati.
* I cambi di simbolo da una seconda fonte (DoltHub `last_seen`, avvisi della borsa) per il 2019.

## Letture scelte
Tutte in `AMBIGUITA.md` (sezioni 2 e 3) e nei chiarimenti di `REGOLE.md`. File: `scarica.py`, `copertura.py`, `controllo_a_mano.py`, `prova.py`,
`verifiche_prova131.py`, `risultati/`. Commit delle regole non letto (la storia di git dell'area è chiusa). Non giudico la credibilità.

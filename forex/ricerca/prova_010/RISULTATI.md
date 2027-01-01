# Prova 010: rottura dell'area di rumore in giornata — risultati (2016-2024)

Calcolata il 1° gennaio 2027. Il 2025-2026 non è stato letto.

## Riepilogo
| Lettura | Esito |
|---|---|
| 1. Gruppo delle 28 (decide), versione A | **esame intero: no** — netto non positivo; in perdita tutti gli anni 2016-2024; t robusto -24,53 (serve 3); probabilità 0,00 (serve 0,80) |
| 2. Gruppo delle altre 20, versione A | **esame intero: no** — netto non positivo; tutti gli anni in perdita; t -32,56; probabilità 0,00 |
| 3. Le 48 coppie da sole, versione A (contate 48 prove) | **esame intero: no per tutte le 48** |

Prima delle spese il guadagno medio per operazione è circa zero (28 coppie: -0,0029% del valore); un giro costa in media 0,044%.

## La prova come è scritta
`REGOLE.md` (congelata, salvata in git prima del calcolo). Ambiguità chiuse prima dei rendimenti in `AMBIGUITA.md`.

## Implementazione
`motore.py` (segnali e spese), `esegui.py` (2 processi), `riassumi.py` (serie, esami, tabelle), `controllo.py` (controllo a mano). Non salvati in git (nessun commit). Nessun seme entra nel calcolo; il seme 10 sceglie solo le operazioni del controllo.
Uscite: `serie_A/B/C.csv` (gruppo 28), `serie_A_altre20.csv`, `serie_coppie_A.csv.gz` e `operazioni_[versione].csv.gz` (guadagni in frazione della posizione, senza prezzi), `per_coppia.csv`, `varianti.csv`. Dati di passaggio in `../dati/p010/` (19 MB).

## Controllo a mano (prima del calcolo intero)
Tre coppie e tre operazioni a caso, rifatte dai minuti e dalla tabella delle differenze. Ore di Greenwich. Netto a mano e netto del programma coincidono in tutte. Nessuna passa la notte: interessi 0.

| Coppia, lato | Entrata e uscita | Prezzi | Differenza, scarto, per | Controllo del segnale e bande | Uscita | Lordo | Netto a mano = programma |
|---|---|---|---|---|---|---|---|
| EURDKK vendita | 14/9/2023 13:00-13:30 | 7,45841 / 7,45823 | 0,0142%, 0,01%, 1 | 7,45840 sotto 7,45883 | 7,45824 più differenza sopra 7,45884 | +0,0024% | -0,0318% |
| USDSGD vendita | 24/7/2020 07:00-07:30 | 1,38492 / 1,38618 | 0,0257%, 0,01%, 1 | 1,38492 sotto 1,38526 | 1,38618 sopra 1,38491 | -0,0910% | -0,1367% |
| USDCZK vendita | 21/6/2017 09:30-10:00 | 23,57050 / 23,57640 | 0,0442%, 0,01%, 1 | 23,56980 sotto 23,58154 | 23,57600 sopra 23,57388 | -0,0250% | -0,0898% |

Le tre a caso sono tutte vendite chiuse dalla protezione e fuori dalle finestre care. Controllo in più: AUDCHF acquisto del 19/11/2019, entrata 09:30 di Londra (per 3), chiusura di fine giornata 16:00 di New York: 0,67489 / 0,67621, differenza 0,0310%, netto +0,0944% a mano e nel programma.

## Versioni provate
Tre (A, B, C) sul gruppo delle 28; la A anche sulle altre 20 e su ogni coppia. Registro `varianti.csv`, nessuna fallita.

## Risultati per versione
| | A, 28 | B (k 1,5), 28 | C (rientri), 28 | A, altre 20 |
|---|---|---|---|---|
| Operazioni (l'anno) | 48.572 (5.406) | 34.838 (3.878) | 109.117 (12.145) | 34.239 (3.811) |
| Rendimento l'anno | -31,7% | -24,3% | -60,0% | -43,8% |
| Discesa più grande | -96,8% | -91,8% | -100,0% | -99,4% |
| Sharpe (260 giorni) | -9,07 | -7,99 | -12,84 | -14,56 |
| t robusto / probabilità | -24,53 / 0,00 | -21,93 / 0,00 | -31,24 / 0,00 | -32,56 / 0,00 |
| Guadagno medio lordo per operazione | -0,0029% | -0,0032% | -0,0041% | -0,0068% |
| Guadagno medio netto per operazione | -0,0469% | -0,0478% | -0,0501% | -0,1005% |
| Operazioni in guadagno, lordo / netto | 32% / 20% | 35% / 22% | 33% / 20% | 33% / 15% |
| Chiuse dalla protezione | 89% | 89% | 82% | 90% |
| Differenza fra i prezzi, % del conto l'anno | 31,6 | 23,0 | 74,5 | 41,6 |
| Scarto, % del conto l'anno | 4,1 | 3,0 | 9,3 | 11,9 |
| Interessi pagati / incassati, 9 anni, % del conto | -0,10 / +0,04 | -0,06 / +0,02 | -0,17 / +0,06 | -0,53 / +0,13 |
| Sharpe prima delle spese | -0,57 | -0,54 | -1,10 | -1,03 |
| Sharpe con differenza doppia | -16,14 | -14,02 | -20,99 | -22,54 |
| Posizioni aperte insieme (volte il conto) | 27 (4,05) | 24 (3,60) | 27 (4,05) | 19 (2,85) |

Con la versione A sulle 28, 10.000 $ finirebbero a circa 330 $.

## Risultati per anno (dopo le spese; fra parentesi prima delle spese)
| Anno | A, 28 | B | C | A, altre 20 | Operazioni A 28 | Lordo medio A 28 |
|---|---|---|---|---|---|---|
| 2016 | -37,8% (-14,0) | -27,2% (-7,8) | -61,8% (-18,9) | -42,0% (-6,3) | 5.327 | -0,0188% |
| 2017 | -32,1% (-4,6) | -25,8% (-4,8) | -59,8% (-10,6) | -40,5% (-4,6) | 5.641 | -0,0055% |
| 2018 | -33,1% (-4,5) | -24,5% (-1,7) | -62,0% (-11,1) | -52,4% (-9,0) | 5.832 | -0,0051% |
| 2019 | -27,0% (+2,9) | -22,3% (-0,1) | -56,4% (-2,9) | -39,0% (-2,6) | 5.531 | +0,0035% |
| 2020 | -36,8% (+0,3) | -29,4% (-1,6) | -69,6% (-6,1) | -55,2% (-2,1) | 5.505 | +0,0005% |
| 2021 | -26,6% (+4,4) | -20,6% (+2,7) | -55,9% (+1,7) | -40,7% (-3,8) | 5.735 | +0,0051% |
| 2022 | -35,2% (-0,7) | -28,6% (-2,3) | -65,7% (-6,8) | -46,6% (-2,4) | 5.680 | -0,0006% |
| 2023 | -25,1% (-3,0) | -16,8% (-0,4) | -44,8% (-4,0) | -35,1% (-3,0) | 3.926 | -0,0051% |
| 2024 | -30,1% (-1,4) | -22,4% (-0,6) | -59,0% (-6,5) | -38,7% (-0,8) | 5.395 | -0,0017% |

## Accanto, senza decidere
* **Giorni speciali** (A 28 / B / C / altre 20, % del conto): 7/10/2016 -0,05 / -0,46 / -0,14 / -0,38; 3/1/2019 -0,06 / +0,04 / -0,13 / -0,07; 5/8/2024 -0,83 / -0,57 / -1,23 / -0,46. Il 15/1/2015 è fuori dai dati.
* **Giorni estremi A 28**: migliore 18/3/2020 +1,8%, peggiore 22/9/2022 -3,3%; i dieci migliori sommano +12,6%.
* **Per valuta (A 28)**, somma del netto in % del conto, con la valuta / senza: USD -65 / -277, EUR -73 / -269, GBP -91 / -250, JPY -57 / -285, CHF -99 / -243, AUD -93 / -249, NZD -105 / -236, CAD -101 / -241. Nessuna valuta in guadagno; la quota di guadagno di una sola valuta non esiste. Esposizione netta massima per valuta: 1,05 volte.
* **Acquisti e vendite (A 28)**: acquisti 24.117, lordo -0,0023%, netto -0,0460%; vendite 24.455, lordo -0,0035%, netto -0,0478%.
* **Lira turca** (altre 20): con l'interesse più alto di 20 punti il conto peggiora di 0,18% in 9 anni; l'esito non cambia.
* **Spese**: costo medio di un giro 0,044% (mediana 0,032%); senza finestre care 0,030%. Entrate in finestra cara 11%, uscite 14%. Le regole nel conto a mente stimavano 0,028% e 23% del conto l'anno.

## Le 48 coppie da sole (versione A, posizione 1 volta il conto)
**In guadagno dopo le spese: 0 su 48.** Prima delle spese il guadagno medio è positivo in 9: USDJPY (+0,0156%), CADJPY (+0,0105), USDZAR (+0,0081), EURJPY (+0,0065), SGDJPY (+0,0046), GBPJPY (+0,0022), USDTRY (+0,0013), NZDUSD (+0,0012), USDSGD (+0,0001). Nessuna arriva alla spesa. Anni in perdita: 9 su 9 per 44 coppie, 8 per 3, 7 per 1.

| Coppia | Operazioni | Lordo medio | Netto medio | Rendimento l'anno | Discesa | Anni in perdita | t |
|---|---|---|---|---|---|---|---|
| USDJPY | 1.657 | +0,0156% | -0,0122% | -2,3% | -20% | 7 | -2,25 |
| EURJPY | 1.677 | +0,0065% | -0,0235% | -4,3% | -34% | 9 | -4,44 |
| CADJPY | 1.699 | +0,0105% | -0,0294% | -5,4% | -43% | 8 | -4,89 |
| EURUSD | 1.854 | -0,0029% | -0,0282% | -5,7% | -41% | 8 | -6,82 |
| AUDJPY | 1.555 | -0,0017% | -0,0375% | -6,3% | -46% | 8 | -5,92 |
| USDCZK | 1.817 | -0,0080% | -0,1233% | -22,1% | -89% | 9 | -19,37 |
| EURHUF | 1.814 | -0,0052% | -0,1266% | -22,6% | -90% | 9 | -21,88 |
| USDHUF | 1.814 | -0,0041% | -0,1269% | -22,7% | -90% | 9 | -17,22 |
| ZARJPY | 1.745 | -0,0041% | -0,1576% | -26,5% | -94% | 9 | -15,17 |
| EURTRY | 1.426 | -0,0155% | -0,1971% | -27,0% | -94% | 9 | -11,53 |

Sterlina-dollaro: 1.869 operazioni, lordo -0,00004%, netto -0,032%, -6,5% l'anno, 9 anni in perdita, t -5,59. Tutte le righe in `per_coppia.csv`.

## Sensibilità alle versioni vicine
Con k 1,5 le operazioni sono meno e il lordo resta circa zero; con i rientri le operazioni più che raddoppiano e la perdita cresce. Nessuna delle tre ha un lordo medio positivo sul gruppo delle 28.

## Anomalie e possibili errori
* **Protezione delle vendite** (lettura 7 di `AMBIGUITA.md`): «lo stop di chi ha venduto scatta sul prezzo d'acquisto» fa uscire le vendite prima degli acquisti, di una differenza; dove la differenza è più larga del movimento normale (per esempio EURDKK) la vendita può uscire al primo controllo senza che il prezzo sia tornato indietro. Gli acquisti, che non dipendono da questa lettura, hanno lordo e netto simili alle vendite. L'altra lettura non è stata calcolata.
* **Salti (A, 28 / 48)**: coppie-giorno senza apertura 134 / 387; senza chiusura di ieri 1.911 / 4.072; controlli senza prezzo 8.780 / 18.856; senza sigma 14.921 / 29.158; entrate mancate 47 / 111; uscite in ritardo di 5 minuti o più 167 / 555.
* La chiusura di ieri manca soprattutto nel 2023 (buchi noti: EURUSD 58 giorni su 62 mancanti) e, per le coppie poco scambiate, attorno alle 15:55-15:59 di New York (EURTRY 285 giorni, molti nel 2020-2021 e 2023-2024).
* Posizioni rimaste oltre le 17:00 di New York per buchi, con interessi diversi da zero: 113 sulle 28, 359 sulle 48 (versione A); il guadagno è segnato nel giorno di uscita.
* `dati.pulisci` usa anche i 5 minuti successivi per togliere i prezzi sbagliati isolati: è uno strumento comune, non toccato.
* La soglia per caso con 48 prove è uno Sharpe di 6,8 l'anno, alta perché le 48 coppie hanno spese molto diverse; qui non decide (tutte sono in perdita).
* Le cinque finestre per 3 non comprendono le ore della Banca centrale europea e della Banca d'Inghilterra: aggiungerle alzerebbe le spese.
* Rendimenti per anno composti; le somme per valuta sono somme semplici dei giorni.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito di questo calcolo. Per le prove future: scrivere una sola volta, nelle regole, se la protezione di chi ha venduto si guarda sul prezzo di vendita o su quello d'acquisto quando è un controllo a ore fisse e non un ordine.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (15 voci, con l'ora), insieme al posto di ogni spesa di `forex/README.md`.

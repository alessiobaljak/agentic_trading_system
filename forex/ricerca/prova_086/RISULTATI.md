# Prova 86: risultati sul 2016-2024 (2 gennaio 2027)

## Riepilogo
**Esame intero: no**, per la versione fissata A e anche per B e C. A perde il 3,5% l'anno dopo le spese, con sette anni su nove in perdita. Prima delle spese guadagna circa 1 punto l'anno; spese e interessi ne costano 3,8. Nessun dato del 2025-2026 è stato letto per il calcolo.

## La prova come è scritta
`REGOLE.md` (impronta dc325b6b). Letture chiuse, spese e controlli: `AMBIGUITA.md`.

## Implementazione
`scarica.py`, `prezzi.py`, `motore.py`, `controlli.py`, `calcola.py` (non ancora salvati in git: nessun commit da me). Nessun numero a caso nel calcolo; il seme 86 serve solo a scegliere i tre ordini controllati. Si rifà con `prezzi`, `controlli`, `calcola versioni coppie`.

## Versioni provate
Tre (A, B, C), più le 48 coppie da sole (accanto). Registro: `varianti.csv`. I conti con un motore spostato avanti di un giorno sono controlli (guardano avanti apposta) e il loro rendimento non è stato stampato.

## Risultati per versione
| | A (18 temi scelti) | B (72 sempre accesi) | C (canali scelti) |
|---|---|---|---|
| Rendimento l'anno composto | -3,46% | -1,79% | -8,97% |
| Sharpe (260 giorni) | -0,25 | -0,10 | -0,81 |
| t robusto (serve 3) | -0,74 | -0,30 | -2,43 |
| Probabilità che non sia fortuna (serve 0,80) | 0,04 | 0,10 | 0,00 |
| Netto positivo | no | no | no |
| Anni in perdita | 2016, 2017, 2018, 2021, 2022, 2023, 2024 | 2016, 2017, 2018, 2022, 2024 | tutti meno il 2020 |
| Discesa più grande | -37,7% | -27,8% | -60,3% |
| Mesi in guadagno su 100 | 48 | 47 | 42 |
| Ordini (l'anno) | 6.099 (679) | 6.865 (764) | 6.534 (727) |
| Ordini saltati per prezzo mancante | 8 | 10 | 11 |
| Prima delle spese, punti l'anno (media semplice) | +0,95 | +2,86 | -4,95 |
| Differenza fra i prezzi | -0,91 | -1,07 | -1,02 |
| Scarto | -0,23 | -0,27 | -0,26 |
| Interessi pagati / incassati | -3,76 / +1,10 | -3,79 / +1,12 | -3,59 / +1,01 |
| Dopo le spese, punti l'anno (media semplice) | -2,85 | -1,15 | -8,81 |
| Leva media / massima | 3,49 / 5,03 | 3,62 / 5,04 | 3,36 / 4,96 |
| Peggior giorno visto al minuto | -7,2% (9 marzo 2020) | -7,0% (19 marzo 2020) | -6,0% (9 marzo 2020) |
| Con la differenza doppia, l'anno (Sharpe) | -4,3% (-0,32) | -2,8% (-0,19) | -9,9% (-0,90) |

Giorni nominati (chiusura / punto peggiore dentro il giorno, in %):

| | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | -0,81 / -0,99 | -2,55 / -2,98 | -2,48 / -2,96 |
| 3 gennaio 2019 | -0,71 / -5,38 | -0,28 / -3,46 | -1,07 / -2,02 |
| 5 agosto 2024 | -0,73 / -3,90 | -0,68 / -4,71 | -0,55 / -4,38 |

15 gennaio 2015, conto di carta dei 72 temi: media +0,04%, peggiore -0,62%, migliore +0,40%.

## Per anno (netto composto, %)
| Anno | A | B | C | A con differenza doppia |
|---|---|---|---|---|
| 2016 | -0,6 | -1,7 | -4,5 | -1,3 |
| 2017 | -5,3 | -5,3 | -13,1 | -6,3 |
| 2018 | -6,6 | -11,5 | -10,8 | -7,4 |
| 2019 | +1,9 | +3,4 | -7,9 | +1,1 |
| 2020 | +4,9 | +11,8 | +6,0 | +3,8 |
| 2021 | -2,8 | +4,8 | -17,0 | -4,1 |
| 2022 | -17,2 | -19,6 | -14,0 | -17,8 |
| 2023 | -1,0 | +6,0 | -6,8 | -1,9 |
| 2024 | -2,7 | -0,2 | -10,6 | -3,5 |

Versione A, le parti di ogni anno (punti, somma dei giorni):

| Anno | Prima delle spese | Differenza e scarto | Interessi pagati / incassati | Leva media |
|---|---|---|---|---|
| 2016 | +1,9 | -0,8 | -1,5 / +0,4 | 2,2 |
| 2017 | -1,7 | -1,3 | -2,5 / +0,6 | 3,7 |
| 2018 | -2,3 | -1,1 | -4,1 / +1,4 | 3,7 |
| 2019 | +7,9 | -1,1 | -6,0 / +1,6 | 4,2 |
| 2020 | +8,8 | -1,2 | -2,5 / +0,6 | 3,4 |
| 2021 | +2,0 | -1,6 | -2,8 / +0,1 | 3,6 |
| 2022 | -15,0 | -0,9 | -3,0 / +1,3 | 3,5 |
| 2023 | +3,1 | -1,1 | -4,6 / +2,2 | 3,5 |
| 2024 | +3,8 | -1,0 | -6,6 / +1,7 | 3,5 |

## Coppie, valute, motori
Per coppia e valuta (somma del netto 2016-2024, %; `per_coppia.csv`):

| | EUR | GBP | JPY | CHF | AUD | NZD | CAD |
|---|---|---|---|---|---|---|---|
| A | -19,9 | -4,3 | -18,5 | +14,2 | +12,9 | -11,8 | +1,8 |
| B | -17,8 | +0,4 | -13,0 | +29,7 | +0,9 | -20,8 | +10,2 |
| C | -15,6 | -13,4 | -22,0 | -3,1 | -1,4 | -24,5 | +0,9 |

Esposizione media di A, in volte il conto (con il segno / in valore assoluto): USD -0,26 / 0,64; EUR +0,08 / 0,46; GBP +0,05 / 0,50; JPY +0,10 / 0,54; CHF -0,30 / 0,57; AUD +0,14 / 0,50; NZD +0,08 / 0,46; CAD +0,11 / 0,46. Nessuna scommessa sola sul dollaro.

Temi accesi in media: 18,0 (minimo 17). Mesi-tema accesi (su 72 possibili per motore e anno) e guadagno prima delle spese in punti, versione A:

| Motore | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|---|---|---|---|---|
| borsa americana | 19 / -1,5 | 9 / -1,9 | 1 / +0,4 | 7 / -1,2 | 2 / +0,4 | 5 / +1,0 | 2 / -1,0 | 0 / 0 | 7 / -0,1 | 52 / -3,9 |
| petrolio | 39 / -6,6 | 7 / -2,8 | 10 / -1,8 | 24 / +1,2 | 33 / +2,7 | 14 / -0,9 | 35 / -0,8 | 40 / +1,8 | 32 / +4,3 | 234 / -2,9 |
| oro | 8 / -0,3 | 0 / 0 | 4 / -0,4 | 23 / +0,3 | 42 / +4,4 | 17 / -2,4 | 2 / -0,6 | 4 / -0,3 | 17 / -1,9 | 117 / -1,3 |
| rame | 48 / +5,3 | 49 / +2,2 | 43 / +1,0 | 23 / -0,6 | 13 / -0,1 | 16 / -2,1 | 26 / +0,2 | 21 / -0,6 | 26 / +0,6 | 265 / +5,9 |
| ferro | 22 / +3,0 | 48 / +5,2 | 32 / -1,5 | 24 / +4,1 | 8 / -0,7 | 1 / -0,1 | 3 / +0,4 | 2 / +0,4 | 3 / -0,6 | 143 / +10,2 |
| tasso americano 10 anni | 11 / +3,3 | 12 / 0 | 11 / +1,7 | 12 / +0,3 | 28 / +1,9 | 47 / +6,6 | 48 / -7,6 | 21 / +0,8 | 11 / +1,7 | 201 / +8,5 |
| emergenti | 25 / -3,2 | 10 / -2,3 | 3 / -1,1 | 12 / -1,5 | 27 / +1,3 | 43 / -1,3 | 22 / +1,4 | 4 / +1,1 | 11 / -0,9 | 157 / -6,7 |
| borsa giapponese | 14 / -0,2 | 2 / -0,3 | 7 / +0,6 | 12 / +0,2 | 10 / +1,1 | 52 / +1,5 | 15 / -3,1 | 1 / -0,3 | 9 / -0,4 | 122 / -0,9 |
| Italia meno Germania | 25 / +3,4 | 24 / -2,0 | 8 / +0,5 | 25 / +0,2 | 13 / -1,3 | 4 / -0,7 | 11 / -0,4 | 34 / -0,9 | 14 / -0,1 | 158 / -1,4 |
| borse di casa | 0 / 0 | 21 / +0,8 | 40 / +1,1 | 16 / +0,9 | 5 / +0,3 | 1 / -0,1 | 2 / -0,4 | 16 / -0,3 | 36 / +4,2 | 137 / +6,5 |
| rendimenti a 2 anni | 0 / 0 | 16 / -1,6 | 22 / -1,1 | 28 / +2,4 | 27 / +0,4 | 4 / +0,5 | 46 / -3,6 | 61 / +1,5 | 18 / -2,7 | 222 / -4,3 |
| soldi dei fondi | 5 / -1,2 | 18 / +0,9 | 34 / -1,7 | 10 / +1,7 | 8 / -1,5 | 12 / +0,1 | 4 / +0,6 | 12 / -0,2 | 32 / 0 | 135 / -1,3 |

Conti di carta dei temi (2016-2024, dopo differenza e scarto, senza interessi): 34 su 72 in guadagno, Sharpe mediano -0,03, massimo 0,61.

## Le 48 coppie da sole (`coppie_da_sole.csv`)
In guadagno 15 su 48; passano l'esame 0; Sharpe mediano -0,11. La più alta è EURJPY (Sharpe 0,60, t 1,79, probabilità 0,42 contando 48, anni in perdita 2017-2019). Lira, con 20 punti di interesse in più quando si vende: EURTRY da -3,0% a -3,3% l'anno, USDTRY da -4,0% a -4,4%: l'esito non cambia.

## Sensibilità alle versioni vicine
B (senza scelta) va meglio di A, C (scelta più fine) molto peggio: qui la scelta mensile sul voto dei due anni prima non ha aggiunto niente. La differenza doppia non cambia l'esito.

## Anomalie e possibili errori
* I file di Yahoo già presenti in `dati/p086/tmp/` avevano le materie prime con la data spostata di un giorno d'estate (sguardo avanti): non usati. Il conteggio dei canali delle regole (sezione 9) era stato fatto con quei file.
* I soldi dei fondi hanno in media solo 2,6 canali vivi su 28: con la soglia di 3 i loro temi sono spesso a zero. Con la somma letta come rapporto unico per valuta (l'altra lettura) il numero potrebbe cambiare: non provato.
* La serie australiana a due anni comincia a settembre 2013, non a maggio.
* Nei tre giorni controllati a mano la posizione voluta era a 4,9-5,0 volte il conto: il tetto di 5 pesa.
* Nessun errore trovato negli strumenti comuni.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito scritto.

## Che cosa non è verificato
Yahoo e iShares non confrontati con una seconda fonte. Voto e scelta non riscritti a mano (solo prova del taglio e dell'orologio); versione C e coppie da sole senza ordini rifatti a mano. Rendimenti a due anni: sono quelli di oggi, non quelli pubblicati allora. La tabella delle differenze contiene mediane anche di anni successivi. Nessun revisore.

## Fatti per la scheda
* Yahoo, contratti a termine (`BZ=F`, `GC=F`, `HG=F`, `TIO=F`): la data va presa nel fuso della borsa (`exchangeTimezoneName`); con lo scarto di ore di oggi le candele d'estate slittano al giorno prima.
* Rendimenti a due anni: Regno Unito dall'archivio `glcnominalddata.zip` (contiene anche un libro dal 2025 da non aprire), 250-254 giorni l'anno 2013-2024; Australia (`f2-data.csv`) solo dal 2 settembre 2013. FRED da qui chiude la richiesta fatta da Python con intestazione «Mozilla/5.0» e risponde con quella di curl.
* Alle 8:05 di Londra, 2016-2024, il prezzo delle sette coppie col dollaro manca da 3 a 5 giorni su 2.336; nessuna riunione di banca centrale di `banche_centrali.csv` cade fra le 8:00 e le 8:15.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-20). Le più pesanti: motori ritardati allineati per data nel legame; flussi sommati fondo per fondo; versione C con il canale portato al 10% e 504 accesi; posizione «voluta» dei temi nella media; voto fino alla mattina di ieri.

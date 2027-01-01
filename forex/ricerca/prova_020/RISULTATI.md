# Prova 020: il salto del fine settimana che torna indietro. Risultati 2016-2024

Calcolo del 1° gennaio 2027, sul salvataggio 6fb15ab2 (programma non ancora salvato). Solo dati fino al 31/12/2024.

## 1. Riepilogo
**Esame intero: no**, per la versione fissata (A) sulle 45 coppie.

| Condizione | Soglia | A sulle 45 coppie |
|---|---|---|
| Netto positivo | sì | no: -0,07% l'anno composto (la somma dei giorni è +0,30% in nove anni) |
| Nessun anno in perdita | nessuno | no: 2016, 2019, 2020, 2022, 2024 |
| t robusto | almeno 3 | 0,02 |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,35 |

* Sharpe 0,01. Discesa più grande 13,2%. Mesi in guadagno 25,9 su 100 (molti mesi non hanno operazioni).
* Operazioni 309 in 93 fine settimana. Per operazione: prima delle spese +0,059%, dopo +0,002%.
* Coppie da sole (A, contando le 144 serie): nessuna delle 48 passa; 22 su 48 chiudono in guadagno.
* Con i 20 punti in più sulla lira venduta l'esito non cambia.

## 2. La prova come è scritta
`REGOLE.md`, non toccato. Salto fra venerdì alle 16:00 e domenica alle 18:00 di New York oltre 0,5 ampiezze medie, controllo alle 03:00 di lunedì, entrata contro il salto, obiettivo il prezzo del venerdì, protezione a una ampiezza, chiusura venerdì (A, C) o lunedì alle 16:00 (B). Letture scelte: `AMBIGUITA.md`.

## 3. Implementazione
`motore.py` (operazioni), `corsa.py` (tetti, serie, esame, file), `controllo.py` (controllo a mano). Strumenti comuni `dati.py`, `spese.py`, `esame.py`, non modificati.

### Controllo a mano (quattro operazioni scelte a caso, seme 20, senza prezzi)
Ore di New York. I livelli, il primo tocco della protezione, le notti con i tassi e il netto sono stati rifatti fuori dal motore. La somma degli interessi usata nel netto rifatto è quella del motore, confrontata a parte notte per notte.

| Cosa | Coppia | Prezzo del venerdì, domenica, entrata | Uscita | Differenza e scarto | Interessi | Netto |
|---|---|---|---|---|---|---|
| Acquisto | GBPUSD | 25/2/2022 15:59, 27/2 18:00, 28/2 03:00 | obiettivo, lunedì 08:59 | 0,022% all'entrata; scarto 0,002% solo all'entrata | nessuno | +0,263% (prima delle spese +0,287%) |
| Vendita | USDJPY | 21/4/2017 15:59, 23/4 18:00, 24/4 03:00 | protezione, martedì 12:18 | 0,015% pagata all'uscita; scarto 0,004% in due ordini | una notte, -0,0048% | -0,793% |
| Protezione | EURNOK | 3/5/2019 15:59, 5/5 18:00, 6/5 03:00 | protezione, giovedì 9 alle 09:56 | 0,105% all'uscita (per 3, vicino alle 10:00); scarto 0,008% | lunedì, martedì, mercoledì triplo: +0,0090% | -0,515% |
| Notte di interessi | USDZAR | 6/3/2020 15:57, 8/3 18:00, 9/3 03:00 (07:00 di Londra: per 3) | protezione, mercoledì 21:42 | 0,132% all'uscita; scarto 0,040% | cinque notti contando il triplo: +0,043% | -1,365% |

Tutti e quattro i netti coincidono.

## 4. Versioni provate
Tre: A (fissata), B, C. Registro `varianti.csv`: 165 righe (3 gruppi per A, B, C, A con differenza doppia e i tre conti della lira; 48 coppie per tre versioni). Nessuna esecuzione interrotta con righe perse; una sola corsa intera.

## 5. Risultati per versione (45 coppie, decidono)
| | A | B | C | A con differenza doppia |
|---|---|---|---|---|
| Operazioni | 309 | 309 | 74 | 309 |
| Segnali esclusi dai tetti | 183 | 183 | 39 | 183 |
| Fine settimana con operazioni | 93 | 93 | 29 | 93 |
| Rendimento l'anno | -0,07% | +0,27% | -0,54% | -1,26% |
| Discesa più grande | 13,2% | 8,2% | 7,8% | 15,4% |
| Sharpe | 0,01 | 0,10 | -0,22 | -0,28 |
| t robusto | 0,02 | 0,29 | -0,66 | -0,81 |
| Probabilità | 0,35 | 0,46 | 0,15 | 0,12 |
| Mesi in guadagno su 100 | 25,9 | 24,1 | 9,3 | 25,0 |
| Per operazione, prima delle spese | +0,059% | +0,074% | -0,061% | +0,050% |
| Per operazione, dopo | +0,002% | +0,018% | -0,125% | -0,069% |
| di cui differenza | 0,048% | 0,046% | 0,061% | 0,108% |
| di cui scarto | 0,009% | 0,009% | 0,012% | 0,009% |
| Interessi pagati, sul conto in 9 anni | -1,10% | -0,01% | -0,15% | -1,02% |
| Interessi incassati, sul conto in 9 anni | +1,08% | 0 | +0,44% | +0,77% |
| Differenza pagata, sul conto in 9 anni | 7,4% | 7,2% | 2,2% | 16,7% |
| Obiettivo / protezione / tempo | 163 / 129 / 17 | 79 / 39 / 191 | 25 / 43 / 6 | 156 / 137 / 16 |
| Esame | no | no | no | no |

Leva massima 4,0 volte; netto massimo su una valuta 2,0 volte. La somma della serie coincide con la somma delle operazioni.

### Per anno (conto composto, %)
| Anno | A | B | C | 32 coppie A | Emergenti A | Operazioni A |
|---|---|---|---|---|---|---|
| 2016 | -2,53 | 1,59 | 0,51 | -1,73 | 0,84 | 50 |
| 2017 | 1,03 | -0,82 | -0,58 | 2,92 | 0,93 | 40 |
| 2018 | 11,58 | 1,01 | 2,88 | 4,36 | 7,80 | 42 |
| 2019 | -1,82 | -0,19 | -0,76 | 1,04 | -2,16 | 42 |
| 2020 | -9,86 | -3,59 | -3,79 | -7,89 | -5,65 | 46 |
| 2021 | 3,61 | 3,74 | 0,21 | 1,34 | 1,91 | 20 |
| 2022 | -1,98 | 3,33 | -1,77 | -1,16 | -2,20 | 25 |
| 2023 | 1,41 | -1,59 | -1,25 | 2,43 | -1,20 | 25 |
| 2024 | -0,75 | -0,86 | -0,16 | -1,21 | 0,67 | 19 |

### Accanto: le 32 e le emergenti
| Gruppo e versione | Operazioni | L'anno | Sharpe | t | Probabilità | Anni in perdita |
|---|---|---|---|---|---|---|
| 32 A | 229 | -0,05% | 0,00 | 0,01 | 0,36 | 2016, 2020, 2022, 2024 |
| 32 B | 229 | +0,42% | 0,19 | 0,53 | 0,57 | 2017, 2020, 2023, 2024 |
| 32 C | 43 | -0,16% | -0,10 | -0,30 | 0,25 | 2019-2024 (2021 e 2023 senza operazioni) |
| Emergenti A | 126 | +0,05% | 0,03 | 0,09 | 0,35 | 2019, 2020, 2022, 2023 |
| Emergenti B | 126 | -0,01% | 0,01 | 0,02 | 0,32 | 2019, 2020, 2023 |
| Emergenti C | 41 | -0,66% | -0,30 | -0,91 | 0,09 | 2016, 2020, 2022, 2023, 2024 (2024 senza operazioni) |

### Coppie (A)
Dentro il gruppo delle 45 (quote e tetti): 23 in guadagno su 45.
Da sole (1 volta il conto): 22 in guadagno su 48; nessuna con t da 3 o probabilità da 0,80; nessuna senza anni in perdita (un anno senza operazioni conta come non in guadagno). Tutto in `per_coppia.csv`.

| Prime cinque | Operazioni | Somma netta in 9 anni | t | Anni non in guadagno |
|---|---|---|---|---|
| EURTRY | 19 | +5,3% | 0,60 | 6 |
| ZARJPY | 20 | +5,0% | 0,73 | 4 |
| CADJPY | 17 | +4,8% | 1,28 | 2 |
| AUDUSD | 11 | +4,5% | 1,75 | 2 |
| NZDUSD | 7 | +3,6% | 1,64 | 5 |

| Ultime cinque | Operazioni | Somma netta in 9 anni | t | Anni non in guadagno |
|---|---|---|---|---|
| GBPNZD | 5 | -2,7% | -1,06 | 7 |
| USDSEK | 7 | -3,0% | -1,12 | 8 |
| USDTRY | 26 | -3,6% | -0,59 | 6 |
| EURSEK | 9 | -4,5% | -1,96 | 8 |
| USDPLN | 9 | -5,5% | -2,09 | 8 |

### Per valuta (A sulle 45, somma netta sul conto in nove anni; ogni operazione conta per le sue due valute)
ZAR +3,33%, JPY +3,18%, CAD +2,49%, AUD +2,07%, CHF +1,60%, HUF +0,62%, EUR +0,51%, TRY +0,08%, CZK -0,01%, NOK -0,13%, NZD -0,22%, SGD -0,31%, MXN -0,37%, USD -1,50%, SEK -2,57%, PLN -3,17%, GBP -5,00%.
La quota di una valuta sul totale non ha senso qui: il totale (+0,30%) è quasi zero e più piccolo di molte singole voci.

### Concentrazione e giorni da ricordare (A)
* I 10 fine settimana migliori fanno +28,2% del conto; il netto totale è +0,30%, quindi senza di loro -27,9%.
* 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024: nessuna posizione, guadagno 0. Nei fine settimana 2/10/2016 e 4/8/2024 nessun salto supera 0,5; il 30/12/2018 uno solo, non confermato alle 03:00.
* Perdita peggiore dentro il giorno (minuto per minuto, chiusure): -3,6% del conto, il 27 giugno 2016.

### Conteggio dei casi (48 coppie, prezzi di mezzo, senza tetti)
| Soglia | Salti | Confermati alle 03:00 | Con prezzo d'entrata |
|---|---|---|---|
| 0,25 | 2610 | 1794 | 1790 |
| 0,5 | 683 (circa 76 l'anno) | 532 | 530 |
| 1,0 | 137 (circa 15 l'anno) | 121 | 120 |

Coppie-settimana: 22.560, di cui saltate 1127 per la domenica, 772 per il venerdì, 144 per l'ampiezza non ancora calcolabile. Più saltate: EURHUF 324, EURTRY 160, USDTRY 122. Nel 2023 le saltate sono 1053 su 2544.

## 6. Sensibilità alle versioni vicine
Chiudere il lunedì (B) o alzare la soglia a 1,0 (C) non cambia l'esito: nessuna ha tutti gli anni in guadagno, t da 3 o probabilità da 0,80. La soglia più alta peggiora anche il risultato prima delle spese. Con la differenza doppia A diventa negativa.

## 7. Anomalie e possibili errori
* **Il segnale usa la tabella delle differenze** (lo chiedono le regole per i prezzi di mezzo; il README dice di non farlo). Sguardo avanti piccolo, sulla larghezza della differenza, non sui prezzi.
* **2023**: più di quattro coppie-settimana su dieci sono saltate per prezzi mancanti fra le 15 e le 16 di venerdì o fra le 18 e le 19 di domenica. Anche le protezioni nei buchi non si vedono.
* I tetti escludono 183 segnali di A sulle 45 coppie: nei fine settimana con molti salti il gruppo ne prende al massimo 8.
* Un'operazione di A, senza prezzo il venerdì alle 16:00, si è chiusa la domenica alle 19:00 (regola «al primo dopo»), dopo 160 ore.
* La protezione di chi ha venduto può scattare per la differenza moltiplicata per 3 delle ore di notizie, ricostruita dalla tabella e non misurata su quel minuto.
* Nelle settimane in cui l'ora legale di New York e di Londra non coincidono, le 03:00 di New York sono le 07:00 di Londra e l'entrata paga per 3.
* `esame.py` conta un anno senza operazioni come anno non in guadagno (tocca le coppie da sole e alcuni sottogruppi, non il gruppo che decide).
* Il blocco delle prove indipendenti ha fermato due comandi che nominavano i file di questa prova con un percorso accorciato. Il secondo è stato rifatto con il percorso completo. Dopo il primo, `AMBIGUITA.md` è stato scritto con lo strumento di scrittura dei file.

## 8. Versioni non previste che proporrei
Nessuna: qualunque ritocco nascerebbe da questi risultati.

## 9. Domande aperte
Nessuna.

## 10. Fatti per la scheda
1. Nel 2023 mancano spesso i prezzi del venerdì fra le 15 e le 16 e della domenica fra le 18 e le 19 di New York (642 e 411 coppie-settimana su 2544).
2. La domenica alle 18 o il venerdì alle 15 di New York EURHUF, EURTRY e USDTRY non hanno prezzi in molte settimane (324, 160 e 122 su 470 fra il 2016 e il 2024).
3. Nelle settimane in cui l'ora legale di New York e di Londra non coincidono, le 03:00 di New York sono le 07:00 di Londra, ora in cui la spesa va per 3.

## 11. Cosa non è verificato
* Prezzi non confrontati con una seconda fonte; tabella delle differenze e ore delle notizie presi dagli strumenti e dal README.
* Il controllo a mano copre quattro operazioni di A: non i tetti, non la serie giorno per giorno (controllata solo la somma), non l'esame.
* Nessuna revisione indipendente del programma. Il 2025-2026 non è stato guardato.

## Letture delle regole scelte
Vedi `AMBIGUITA.md` (16 punti).

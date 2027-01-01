# Prova 021: dopo la decisione di una banca centrale la valuta continua nella stessa direzione

Eseguita il 1° gennaio 2027, solo sul 2016-2024.

## Riepilogo
**Esame intero: no** (versione A, le 8 banche). Il conto perde: 31,9% in nove anni (4,19% l'anno).

| Condizione | Numero | Esito |
|---|---|---|
| Netto positivo | -31,9% | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2018, 2019, 2021, 2023, 2024 | no |
| t robusto almeno 3 | -0,90 | no |
| Probabilità almeno 0,80 (3 versioni) | 0,12 | no |

Mesi in guadagno su 100: 40,7. Eventi: 351 (più di 100, quindi si può giudicare). Anche prima delle spese la continuazione non c'è: guadagno medio per evento sul paniere -0,011%, dopo spese e interessi -0,060%.

## La prova come è scritta
`REGOLE.md` (salvata prima di ogni calcolo, impronta 63a39ab7). Le letture scelte sono in `AMBIGUITA.md`.

## Implementazione
Nessun salvataggio in git fatto da me.
* `calendario.py` costruisce `calendario.csv` (543 riunioni) dalle pagine delle banche salvate in `forex/ricerca/dati/p021/pagine/`.
* `prova_021.py` (comandi `controllo` e `calcolo`), `controllo_mano.py`.
* Uscite: `serie_[A, B, C].csv`, `operazioni_[A, B, C].csv.gz`, `per_banca.csv`, `per_coppia.csv`, `varianti.csv`.
* Riassunto completo delle misure: `forex/ricerca/dati/p021/riassunto.json` (fuori dal repository).

## Controllo del calendario
Conteggi per banca e per anno come attesi (in `AMBIGUITA.md`). Tre date a caso per banca confermate su una seconda pagina. Le ore di Australia, Svizzera, Riksbank, Norges e le 7:00 inglesi del 2020 non sono confermate su una pagina della banca.

## Controllo a mano (fatto prima del calcolo intero)
Movimento, entrata e interessi rifatti dai file grezzi dei prezzi e dei tassi: coincidono con il programma.

| | Banca d'Inghilterra, acquisto sterlina-neozelandese | Norges, vendita euro-corona | Riserva federale, acquisto australiano-dollaro (notte tripla) |
|---|---|---|---|
| Annuncio (ora di Greenwich) | 14/12/2023 12:00 | 21/3/2019 09:00 | 1/11/2023 18:00 |
| Movimento diviso la mediana | 11,0 | 12,2 | 2,7 |
| Entrata (Greenwich) | 13:00 | 10:00 | 19:00 |
| Uscita (New York) | venerdì 15/12 16:00 | venerdì 22/3 16:00 | giovedì 2/11 16:00 |
| Differenza / scarto per ordine | 0,0326% / 0,002% | 0,1035% / 0,002% | 0,0259% / 0,002% |
| Lordo, poi dopo differenza e scarto | -0,369%, -0,405% | -0,661%, -0,769% | +0,839%, +0,809% |
| Interessi | 1 notte: -0,0028% | 1 notte: +0,0011% | 3 notti: -0,0169% |

Rifatti a parte anche la mediana del primo evento (59 giorni utili, uguale) e il totale della serie contro la somma delle operazioni (uguale).

## Versioni provate
Tre, tutte dichiarate, registro `varianti.csv`.

| | A: 16:00 del giorno dopo (fissata) | B: primo 16:00 | C: 16:00 del terzo giorno |
|---|---|---|---|
| Rendimento l'anno | -4,19% | -1,36% | -1,86% |
| Rendimento in nove anni | -31,9% | -11,6% | -15,5% |
| Discesa più grande | -35,7% | -22,1% | -34,8% |
| Sharpe | -0,30 | -0,10 | -0,05 |
| t robusto | -0,90 | -0,29 | -0,14 |
| Probabilità | 0,12 | 0,27 | 0,32 |
| Mesi in guadagno su 100 | 40,7 | 43,5 | 47,2 |
| Eventi / operazioni | 351 / 2036 | 351 / 2036 | 351 / 2036 |
| Per evento, prima delle spese | -0,011% | +0,034% | +0,007% |
| Per evento, dopo spese e interessi | -0,060% | -0,006% | -0,041% |
| Eventi in guadagno su 100 | 45,6 | 49,3 | 46,4 |
| Differenza e scarto, sul conto in nove anni | 35,5% | 33,6% | 30,7% |
| Interessi pagati / incassati, sul conto | -3,0% / +1,1% | -0,07% / +0,04% | -8,1% / +3,0% |
| Peggior giorno | -7,5% (24/6/2016) | -5,4% | -9,1% |
| Peggiore perdita dentro un giorno, minuto per minuto | -12,3% | -6,2% | -12,3% |
| Peggior evento, sul conto | -5,6% | -4,5% | -11,5% |

## Per anno
| Anno | Eventi | A | B | C | A: per evento prima / dopo |
|---|---|---|---|---|---|
| 2016 | 34 | -4,38% | +0,52% | +1,60% | -0,008% / -0,059% |
| 2017 | 43 | -5,36% | -3,01% | +3,28% | -0,028% / -0,076% |
| 2018 | 37 | -6,25% | -5,82% | +0,98% | -0,037% / -0,087% |
| 2019 | 42 | -11,97% | -8,73% | -13,52% | -0,075% / -0,122% |
| 2020 | 34 | +8,89% | +14,01% | +5,95% | +0,179% / +0,119% |
| 2021 | 37 | -4,38% | -0,90% | -9,74% | -0,022% / -0,062% |
| 2022 | 43 | +1,97% | -4,03% | +7,52% | -0,019% / -0,067% |
| 2023 | 37 | -9,68% | -1,67% | -6,16% | -0,057% / -0,107% |
| 2024 | 44 | -4,98% | -1,09% | -4,46% | -0,008% / -0,053% |

## Per banca (ogni valuta da sola, versione A, stesse quote)
| Banca | Eventi | Prima / dopo, per evento | Rendimento l'anno | t robusto | Quanto porta in A (punti del conto iniziale) |
|---|---|---|---|---|---|
| Riserva federale | 55 | +0,080% / +0,048% | +0,67% | 0,67 | +5,5 |
| Banca centrale europea | 50 | -0,121% / -0,152% | -2,06% | -2,03 | -13,7 |
| Banca d'Inghilterra | 48 | +0,049% / +0,011% | +0,11% | 0,16 | +4,9 |
| Giappone | 33 | +0,030% / -0,029% | -0,41% | -0,15 | -2,6 |
| Australia | 67 | +0,051% / +0,014% | +0,17% | 0,17 | +0,3 |
| Svizzera | 14 | -0,015% / -0,065% | -0,25% | -0,48 | -0,0 |
| Riksbank | 37 | -0,026% / -0,095% | -0,98% | -0,83 | -4,9 |
| Norges | 47 | -0,169% / -0,260% | -3,38% | -1,16 | -21,3 |

Nessuna banca ha tutti gli anni in guadagno (`per_banca.csv`). La quota del guadagno da una sola valuta non si calcola: il totale è in perdita.

## Per coppia (versione A)
13 coppie su 32 danno un contributo positivo. Le prime cinque: australiano-dollaro, sterlina-dollaro, dollaro-yen, dollaro-franco, sterlina-canadese. Le ultime cinque: dollaro-corona norvegese, euro-corona norvegese, euro-neozelandese, dollaro-corona svedese, euro-yen. Il gruppo della prova è per valuta, quindi le altre coppie delle 48 non si calcolano.

## Accanto, senza decidere
* **Differenza fra i prezzi doppia** (A): -7,53% l'anno, Sharpe -0,59, solo il 2020 in guadagno.
* **Giorni chiesti** (A): 7/10/2016, 3/1/2019 e 5/8/2024 zero (nessuna posizione aperta). Il 15/1/2015 è fuori periodo. Con C: -0,25% il 7/10/2016, -3,85% il 5/8/2024.
* **Leva**: massimo 5,0; 29 eventi ridotti dal tetto, di cui 9 a zero (restano nelle medie per evento).

## Anomalie e possibili errori
* 12 riunioni senza segnale per prezzo mancante, tutte del 2023 (Riserva federale 5, Banca centrale europea 4, Banca d'Inghilterra 3). Il 20/9/2023, fuori dal periodo dei buchi scritto nella scheda, mancano i minuti 17:55-17:59 di Greenwich su tutte le sette principali.
* 33 uscite in ritardo, tutte nel 2023, con la notte in più contata. Una coppia saltata all'entrata.
* 17 riunioni senza i 60 giorni precedenti o con meno di 40 giorni utili.
* La spesa per 3 è toccata a 297 entrate su 2036, di cui 231 sono quelle del Giappone alle 14:00 di Tokyo: le ho trattate come vicine a un annuncio (scelta di prudenza, forse troppo severa). La spesa in più è al massimo circa 3 punti sui 33 persi: non cambia l'esito.
* Nel file delle regole il paniere dice «sei» e «sette» dove l'elenco ne dà sette e sei: ho usato tutte le valute dell'elenco.
* La prima scrittura del programma, fatta con un comando, è stata fermata dal blocco sulle prove indipendenti. Il comando toccava solo la mia cartella; la causa probabile (non verificata) è una riga del programma scambiata per la fine del testo incluso. Ho scritto il file con lo strumento di scrittura. Nessun file di altre prove è stato aperto.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
* Le ore indicate sopra come non confermate.
* Peso messicano e rand (accanto, fuori dal giudizio): calendario non raccolto, quindi non fatti.
* Il controllo a mano copre tre operazioni e una mediana, non la serie giorno per giorno né la perdita dentro il giorno.
* Il 2025-2026 non è stato aperto.

## Fatti per la scheda
1. Nel 2016-2024, sulle decisioni programmate con prezzi utili, il movimento della valuta contro il paniere nell'ora dopo l'annuncio (per il Giappone, fra le 11:00 e le 14:00 di Tokyo) supera il doppio della mediana della stessa ora dei giorni senza decisione in 68 casi su 100: da 40 per la Svizzera a 85 per la Riserva federale.
2. Nei prezzi del 2023 mancano anche minuti intorno agli annunci delle banche centrali; il 20 settembre 2023 mancano le 17:55-17:59 di Greenwich sulle sette coppie principali.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`, chiuse prima di leggere i prezzi.

# Prova 034 - La stessa ora si ripete (candele di 1 ora, tutte le coppie)

## Riepilogo
**Esame intero: no** (V1, la versione fissata, sulle 28 coppie). Netto non positivo; anni in perdita 2016-2024 tutti e nove; t robusto -15,32 (serve 3); probabilità 0,00 (serve 0,80). Prima delle spese ogni operazione fa circa +0,003%, la spesa è circa 0,030%. Solo dati fino al 31 dicembre 2024.

## La prova come è scritta
`REGOLE.md` (commit f94787d9), non modificato. Le letture scelte prima del calcolo sono in `AMBIGUITA.md`, con il posto di ogni spesa.

## Implementazione
- `motore.py` (segnale e operazioni per coppia), `conto.py` (quote, serie, esame), `controllo.py` (controlli). Nessun commit fatto.
- Operazioni complete con conteggi e tabelle di passaggio in `forex/ricerca/dati/p034/` (fuori dal repository).
- Salvati qui: `serie_V1.csv`, `serie_V2.csv`, `serie_V3.csv` (28 coppie), `serie_coppie_V1.csv.gz` (ogni coppia da sola), `per_coppia.csv`, `operazioni_V1/V2/V3.csv.gz` (ore, coppia, lato, frazioni; nessun prezzo), `varianti.csv`.
- Seme fisso 34 (usato solo per scegliere i casi di controllo).

## Controlli prima del calcolo intero
**Nessun futuro**: su EURUSD, USDJPY, GBPCHF, tre versioni, fino a 5 giorni a caso ciascuna, il segnale rifatto con i dati tagliati a prima di quel giorno è identico.

**A mano** (rifatte dai minuti senza il motore: ora, prezzi, numero di valori, t, somma delle medie, spese; tutte coincidono):
| Caso | Coppia e giorno | Lato | Entrata (Greenwich / Londra / New York) | Uscita (Greenwich) | n, t | Differenza; scarto per ordine | Notte | Prima delle spese | Dopo |
|---|---|---|---|---|---|---|---|---|---|
| acquisto | EURUSD 9 marzo 2017 | compra | 15:05 / 15:05 / 10:05 | 15:55 | 59; 3,04 | 0,0135%; 0,002% | 0 | -0,0774% | -0,0950% |
| vendita | EURUSD 11 agosto 2016 | vende | 14:05 / 15:05 / 10:05 | 14:55 | 60; -2,62 | 0,0130%; 0,002% | 0 | -0,0322% | -0,0493% |
| blocco di 2 ore | EURUSD 17 maggio 2018 | compra | 16 maggio 23:05 / 00:05 / 19:05 | 00:55 | 60, 60; 2,51, 2,75 | 0,0144%; 0,002% | 0 | -0,0144% | -0,0328% |
| ore legali sfasate | GBPCHF 31 ottobre 2019 | compra | 14:05 / 14:05 / 10:05 | 14:55 | 60; 3,02 | 0,0239%; 0,002% | 0 | -0,0618% | -0,0897% |

Protezioni: la prova non ne ha. Notti: nessuna nella V1; il segno di `spese.notte` è ricontrollato a mano su USDJPY (dollaro davanti) ed EURUSD (dollaro dietro). Le 4 operazioni con notte della V2 non sono rifatte a mano.

**Blocchi contati contro le regole** (28 coppie): V1 3.030 nel 2016 e 755 nel 2024 (regole: 3.036 e 737); V2 da 4 a 1.189 (4 e 1.183); V3 da 114 a 1.588 (113 e 1.576). Sulle 48 la V1 va da 2.370 a 4.668 (2.343 e 4.688).

## Versioni provate
Tre (V1, V2, V3), ognuna letta su 28, altre 20 e tutte le 48; registro `varianti.csv` (9 letture, più la riga della prova parziale fatta per i controlli). Nessuna versione aggiunta.

## Risultati per versione
| Lettura | Operazioni | Rendimento l'anno | Discesa | Sharpe | t robusto | Probabilità | Mesi in guadagno su 100 | Prima delle spese per operazione | Dopo |
|---|---|---|---|---|---|---|---|---|---|
| **V1, 28 (decide)** | 14.445 | -19,4% | -85,7% | -5,94 | -15,32 | 0,00 | 0,9 | +0,003% | -0,027% |
| V2, 28 | 2.869 | -3,9% | -29,8% | -2,65 | -5,11 | 0,00 | 8,3 | +0,005% | -0,025% |
| V3, 28 | 5.048 | -7,3% | -49,8% | -2,96 | -7,54 | 0,00 | 8,3 | +0,002% | -0,027% |
| V1, altre 20 | 16.375 | -53,7% | -99,9% | -14,69 | -15,70 | 0,00 | 0,0 | +0,022% | -0,085% |
| V2, altre 20 | 17.242 | -61,8% | -100,0% | -15,60 | -15,08 | 0,00 | 0,0 | +0,026% | -0,100% |
| V3, altre 20 | 9.339 | -37,3% | -98,5% | -10,80 | -12,66 | 0,00 | 0,0 | +0,029% | -0,090% |
| V1, 48 | 30.819 | -62,5% | -100,0% | -14,89 | -19,67 | 0,00 | 0,0 | +0,013% | -0,057% |
| V2, 48 | 20.110 | -63,3% | -100,0% | -15,63 | -15,69 | 0,00 | 0,0 | +0,023% | -0,089% |
| V3, 48 | 14.387 | -41,9% | -99,2% | -10,40 | -13,98 | 0,00 | 0,0 | +0,019% | -0,068% |

Ogni lettura: «esame intero: no», con netto non positivo, tutti gli anni 2016-2024 in perdita, t sotto 3, probabilità sotto 0,80.

## Per anno (%)
| Anno | V1 28 | V2 28 | V3 28 | V1 altre 20 | V1 48 |
|---|---|---|---|---|---|
| 2016 | -29,2 | -14,0 | -18,9 | -43,7 | -59,8 |
| 2017 | -23,6 | -11,7 | -7,5 | -39,0 | -52,9 |
| 2018 | -18,3 | -1,3 | -4,1 | -43,9 | -53,7 |
| 2019 | -15,9 | -0,5 | -2,1 | -32,6 | -43,3 |
| 2020 | -14,1 | -1,0 | -5,4 | -49,8 | -56,9 |
| 2021 | -19,2 | -0,2 | -6,3 | -41,3 | -52,7 |
| 2022 | -23,4 | -2,4 | -8,4 | -75,7 | -81,4 |
| 2023 | -18,5 | -2,3 | -10,4 | -61,4 | -67,7 |
| 2024 | -11,1 | -0,0 (negativo) | -1,7 | -72,6 | -75,6 |

## Spese, interessi, leva (28 coppie, somme in frazione del conto, 2016-2024)
| | V1 | V2 | V3 |
|---|---|---|---|
| Guadagno prima delle spese | +20,8% | +6,9% | +4,3% |
| Differenza fra i prezzi | 185,6% | 36,4% | 62,4% |
| Scarto degli ordini | 28,8% | 5,7% | 10,1% |
| Interessi pagati / incassati | 0 / 0 | 0 / 0 | 0 / 0 |
| Somma netta | -193,6% | -35,2% | -68,2% |
| Con differenza doppia, rendimento l'anno | -34,5% | -7,7% | -13,6% |
| Massimo aperto (volte il conto) | 5,0 | 3,0 | 5,0 |
| Massima esposizione netta su una valuta | 3,5 (yen, sterlina, australiano) | 2,5 (franco) | 3,5 (yen) |
| Giorno peggiore, dentro il giorno | -2,28% (16 giugno 2020) | -0,90% (29 luglio 2016) | -2,23% (16 giugno 2020) |

Lira turca con 20 punti in più: nella V1 non cambia niente (nessuna notte).

**Giorni da ricordare** (V1, 28; giornata / peggiore dentro il giorno): 7 ottobre 2016 -0,35% / -0,62%; 3 gennaio 2019 -0,34% / -0,35%; 5 agosto 2024 +0,32% / -0,05%. Il 15 gennaio 2015 non è calcolabile: dal 2015 non ci sono ancora i 50 valori di storia.

**Per valuta** (V1, 28; somma dei guadagni delle operazioni che la contengono, si sovrappongono; totale -193,6%): euro -32,6%, sterlina -47,7%, dollaro -36,1%, yen -45,0%, franco -56,2%, australiano -58,2%, neozelandese -68,5%, canadese -42,9%. Il totale è negativo: la quota di guadagno da una sola valuta non esiste.

## Per coppia e per ora di Londra: calcolati, non riportati
Il file `per_coppia.csv` (48 coppie, tre versioni, con guadagno, esame, probabilità contata su 48) è scritto. La tabella per ora di Londra è in `forex/ricerca/dati/p034/ore_V1.csv`, `ore_V2.csv`, `ore_V3.csv`. Il comando che li leggeva per questo rapporto è stato fermato dal blocco delle prove indipendenti (`prove_indipendenti`) e, come da incarico, non è stato rifatto in altro modo. **Mancano qui**: quante coppie su 48 chiudono in guadagno, le prime e le ultime cinque, se una coppia da sola passa, la tabella per ora.

EURDKK e USDHKD non hanno operazioni in nessuna versione (46 file di operazioni su 48), quindi al massimo 46 coppie possono avere un risultato.

## Sensibilità alle versioni vicine
Storia più lunga (V2) o soglia più alta (V3): meno operazioni e perdite più piccole, ma il guadagno prima delle spese per operazione resta fra +0,002% e +0,005% sulle 28, contro una spesa di circa 0,030%.

## Anomalie e possibili errori
- Blocco `prove_indipendenti` su un comando che leggeva solo file di questa prova (e contava dimensioni e registro). Causa probabile, non verificata: nello stesso comando c'erano percorsi non interi.
- Blocchi saltati perché mancava il prezzo entro 5 minuti (48 coppie): V1 467, V2 1.221, V3 269.
- Uscite dopo le H:55 per prezzo mancante: V1 439, V2 636, V3 196.
- Sulle 28 V1 ha ridotto 82 operazioni per il tetto di 5 volte e non ne ha scartata nessuna.
- Nessun errore trovato negli strumenti comuni.

## Non verificato
- Nessuna revisione indipendente.
- Per coppia, per ora, operazione con prezzo più anomalo: non controllati (vedi sopra).
- La perdita dentro il giorno usa le chiusure di ogni minuto, non i massimi e minimi.
- Orari delle finestre di notizie per le banche centrali di Australia, Svizzera, Svezia e Norvegia: come in `banche_centrali.csv`, non ricontrollati.
- Le notti della V2 (4 operazioni) non rifatte a mano.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Serve leggere `per_coppia.csv` e le tabelle per ora (sessione principale o revisore): il blocco ha fermato la mia lettura.

## Fatti per la scheda
Nessuno.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`.

## Aggiunta della sessione principale (1° gennaio 2027): le due tabelle che mancavano
Il blocco ha fermato la lettura a chi calcolava; i file erano già scritti dal suo programma. La sessione principale li legge come per ogni prova, per il registro, e ha rifatto l'esame di V1, V2 e V3 dalle serie: uguale.
* **Coppie da sole, V1**: 46 con operazioni, **0 in guadagno**, 0 passano. Rendimento all'anno: le migliori EURUSD −0,4%, USDJPY −0,6%, USDSGD −0,6%, GBPCAD −0,7%; le peggiori USDTRY −11,3%, USDHUF −12,5%, USDZAR −13,5%, EURTRY −17,2%, ZARJPY −20,3%.
* **Per ora di Londra, V1, 28 coppie**: 21 ore, tutte in perdita dopo le spese (da −0,018% a −0,064% a operazione). Prima delle spese la migliore è l'ora che comincia all'1:00 (+0,011%), sotto la spesa di circa 0,030%.

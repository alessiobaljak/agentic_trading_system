# Forex 073: risultati (2016-2024)

Scritto il 2 gennaio 2027. Regole: `forex/ricerca/prova_073/REGOLE.md` (salvate, impronta `6661b304`). Letture scelte prima: `forex/ricerca/prova_073/AMBIGUITA.md`.

**In cima, come chiedono le regole**: il tetto di leva rifiuta **10,2 ordini di apertura su 100** nella versione fissata (oltre la soglia di 5): il programma provato non è più del tutto quello degli autori, che non ha tetto.

## 1. Riepilogo
**Esame intero: no.** Versione fissata (V1), 24 coppie: netto non positivo, anni in perdita 2020, 2022, 2023, 2024, t robusto -0,65, probabilità 0,16.
Rendimento -2,23% l'anno, discesa massima 33,0% (33,7% minuto per minuto), Sharpe -0,22, mesi in guadagno 47,2 su 100. Il 2025-2026 non è stato aperto né letto.

## 2. La prova come è scritta
Ordini in attesa contro i movimenti, dal programma degli autori: quattro soglie (0,25%, 0,5%, 1%, 1,5%), un operatore che compra e uno che vende per soglia, pezzi che si richiudono con l'ordine opposto, chiusura di tutta la posizione a un obiettivo (V1: soglia per grandezza del primo pezzo; V2: soglia per 1 unità; V3: nessuna). Candele di un minuto, 24 coppie giudicate, tetto 5 volte.

## 3. Implementazione (non salvata in git: impronta corrente al momento del calcolo `16d27c74`)
Tutto in `forex/ricerca/prova_073/`: `motore.cpp` (programma), `calcolo.py` (dati e spese), `prova_caso.py`, `riferimento.py` (seconda scrittura, semplice, per il controllo), `lancia.py`, `anno2015.py`, `analisi.py`.
Uscite: `serie_V1.csv`, `serie_V2.csv`, `serie_V3.csv`, `serie_coppie_V1.csv.gz`, `per_coppia.csv`, `operazioni_V1.csv.gz`, `prova_a_caso.csv`, `varianti.csv`. Dati di passaggio in `forex/ricerca/dati/p073/` (235 MB).
Le operazioni una per una supererebbero i 10 MB (stima da circa 1,2 milioni di righe): salvata solo V1 riassunta per coppia, mese, soglia, verso e modo di chiusura.
Per rifare: compilare `motore.cpp` con `g++ -O3 -ffp-contract=off -shared -fPIC` in `forex/ricerca/dati/p073/motore.so`, poi `prova_caso` (1-500, `esito`, `confronto`), `lancia`, `anno2015`, `analisi`. Sui dati veri non c'è nessun numero a caso.

## 4. Prova sul prezzo a caso (prima dei dati veri): superata
500 serie di un anno, semi 1-500, V1, senza spese: **M = -0,00744%** (soglia 0,01% in valore assoluto), **t = -0,96** (soglia 3). In media 2.865 pezzi per serie, 88 aperti alla fine, 78 ordini rifiutati.
Su 20 serie, candele contro prezzi ogni 5 secondi: M -0,0689% e -0,0723%, pezzi 2.781 e 2.776, legame fra i guadagni annui 0,999.

## 5. Controllo a mano (prima del calcolo intero)
`riferimento.py` riscrive le regole a parte, in modo lento. Su sterlina-yen (V1, fino al 29 febbraio 2016: 798 pezzi chiusi, 54 aperti, 646 chiusi per obiettivo) e dollaro-rand (V2 e V3, fino al 15 gennaio 2016: 247 e 182 chiusi, 2 rifiuti in V3) dà gli stessi pezzi, negli stessi minuti, e le stesse somme di guadagno e spese di `motore.cpp`.
Cinque casi su sterlina-yen, ore di Greenwich, soglia 0,25%:
1. **Acquisto** in attesa (7 gennaio 2016, 08:35): il minimo del minuto passa il livello di 0,040%, ne servivano 0,027%.
2. **Vendita** in attesa (22 gennaio, 12:09): il massimo passa il livello di 0,023%, ne serviva 0,017%.
3. **Richiusura** (la vendita del punto 2, 25 gennaio 08:16): il minimo passa il livello di 0,042%, ne servivano 0,028%; guadagno lordo 0,277% per il rapporto dei cambi = 0,279%. La richiusura dell'acquisto del punto 1: 0,330% per il cambio = 0,331%, commissione 0,0070%.
4. **Obiettivo** (4 gennaio 10:24, tre pezzi comprati): pezzi aperti 0,02593% contro obiettivo 0,02500% (0,25% per grandezza 0,1): chiusi tutti a mercato, con scarto 0,002%.
5. **Notte** (4 gennaio, pezzo venduto di grandezza 1): tassi 0,50% e 0,05%, chi vende la sterlina paga 0,45%/360 = 0,00125%, più il margine 0,75%/360 = 0,00208%.

## 6. Versioni provate: tre
V1 (fissata), V2, V3. Nessun'altra. Registro `forex/ricerca/prova_073/varianti.csv`, compresa una corsa interrotta da me per aggiungere una colonna (nessun risultato letto).

## 7. Risultati per versione (24 coppie)
| | V1 | V2 | V3 |
|---|---|---|---|
| Esame intero | no | no | no |
| Netto positivo | no | no | no |
| Anni in perdita | 2020, 2022, 2023, 2024 | gli stessi | gli stessi |
| t robusto (da 3) | -0,65 | -0,62 | 0,08 |
| Probabilità (da 0,80, tre versioni) | 0,16 | 0,17 | 0,39 |
| Rendimento l'anno | -2,23% | -2,15% | -0,16% |
| Discesa massima (minuto) | 33,0% (33,7%) | 32,9% (33,7%) | 28,1% (28,9%) |
| Sharpe | -0,22 | -0,21 | 0,02 |
| Mesi in guadagno su 100 | 47,2 | 48,1 | 50,0 |
| Aperture (all'anno) | 247.339 (27.529) | 247.180 (27.511) | 135.887 (15.124) |
| Rifiutati su 100 | 10,2 | 10,2 | 43,2 |
| Leva media e massima | 2,33 e 3,54 | 2,34 e 3,58 | 4,79 e 4,98 |
| Perdita peggiore dentro il giorno | -5,54% (18 marzo 2020) | -5,61% | -6,36% (24 giugno 2016) |

### Per anno (%)
| Anno | V1 | V2 | V3 |
|---|---|---|---|
| 2016 | 0,89 | 1,30 | 7,06 |
| 2017 | 2,92 | 3,03 | 0,06 |
| 2018 | 7,46 | 7,49 | 11,03 |
| 2019 | 0,59 | 0,49 | 5,13 |
| 2020 | -4,44 | -4,25 | -4,59 |
| 2021 | 0,81 | 0,88 | 4,63 |
| 2022 | -5,56 | -5,55 | -2,38 |
| 2023 | -12,43 | -12,32 | -14,81 |
| 2024 | -8,72 | -8,77 | -5,07 |

### Dove sta il guadagno (somma semplice dei nove anni, % del conto)
| | V1 | V2 | V3 |
|---|---|---|---|
| Lordo dei pezzi richiusi con l'ordine in attesa | 49,23 | 49,94 | 111,64 |
| Lordo delle chiusure per obiettivo | 10,57 | 10,84 | 0 |
| Lordo dei pezzi ancora aperti | -39,44 | -39,51 | -67,77 |
| Commissione | -2,83 | -2,83 | -1,07 |
| Differenza e scarto nelle chiusure a mercato (e nel valore dei pezzi aperti) | -4,81 | -4,79 | -0,08 |
| Interessi dei tassi incassati | 7,05 | 7,08 | 20,36 |
| Interessi dei tassi pagati | -20,71 | -20,83 | -28,31 |
| Margine dell'intermediario | -15,98 | -16,06 | -32,77 |
| **Netto** | **-16,92** | **-16,14** | **2,01** |

In V3 la somma semplice è positiva ma il conto composto no (-0,16% l'anno).

### Pezzi (V1)
| Chiusi da | Pezzi (all'anno) | Grandezza media | Lordo per pezzo | Dopo spese e interessi |
|---|---|---|---|---|
| ordine in attesa | 79.959 (8.900) | 0,54 | 0,566% | 0,524% |
| obiettivo | 164.800 (18.342) | 0,95 | 0,034% | -0,025% |
| ancora aperti | 2.580 (287) | 0,61 | -12,44% | -17,26% |

In V3 i richiusi sono 131.977 (14.689 l'anno): 0,758% lordo, 0,618% netto.

### Per valuta (V1, V2, V3: parte del guadagno in % del conto; somma semplice)
| Valuta | V1 | V2 | V3 | Esposizione netta V1 media assoluta e massima (volte il conto, fine giorno) |
|---|---|---|---|---|
| yen | -14,07 | -13,92 | -8,91 | 0,65 e 1,46 |
| australiano | -2,48 | -2,40 | 3,50 | 0,29 e 0,86 |
| franco | -0,91 | -0,90 | -2,55 | 0,16 e 0,50 |
| sterlina | -0,89 | -0,78 | -0,92 | 0,28 e 0,82 |
| neozelandese | -0,29 | -0,18 | 4,84 | 0,20 e 0,60 |
| dollaro | -0,24 | -0,12 | 2,35 | 0,26 e 0,77 |
| canadese | 0,17 | 0,25 | 0,62 | 0,21 e 0,66 |
| euro | 1,79 | 1,91 | 3,08 | 0,26 e 0,58 |

Lo yen è l'83% della perdita di V1. Il risultato di ogni coppia è diviso a metà fra le sue due valute.

### Accanto, senza decidere: ogni lettura con le sue condizioni
Netto positivo: **no in tutte**. Nessuna passa.
| Lettura | Anni in perdita | t | Probabilità | Rend. l'anno | Discesa | Mesi su 100 |
|---|---|---|---|---|---|---|
| 24 V1 | 2020, 22, 23, 24 | -0,65 | 0,16 | -2,23% | 33,0% | 47,2 |
| 23 V1 (senza AUDCAD) | 2020, 21, 22, 23, 24 | -0,70 | 0,15 | -2,45% | 34,7% | 48,1 |
| 23 V2 | 2020, 21, 22, 23, 24 | -0,67 | 0,15 | -2,36% | 34,6% | 48,1 |
| 23 V3 | 2017, 20, 22, 23, 24 | 0,03 | 0,37 | -0,31% | 29,3% | 48,1 |
| 48 V1 | 2016, 17, 20, 22, 23 | -0,50 | 0,28 | -1,34% | 18,6% | 48,1 |
| 48 V2 | 2016, 17, 20, 22, 23 | -0,47 | 0,29 | -1,27% | 18,5% | 49,1 |
| 48 V3 | 2017, 20, 22, 23, 24 | -0,32 | 0,34 | -1,00% | 18,4% | 44,4 |
| 48 V1 con lira a +20 punti | 2016, 17, 20, 22, 23 | -0,54 | 0,27 | -1,41% | 18,6% | 47,2 |
| 48 V2 con lira | 2016, 17, 20, 22, 23 | -0,51 | 0,28 | -1,34% | 18,5% | 49,1 |
| 48 V3 con lira | 2016, 17, 20, 22, 23, 24 | -0,37 | 0,33 | -1,12% | 18,4% | 44,4 |
| 24 V1 con differenza doppia | 2016, 20, 22, 23, 24 | -0,95 | 0,10 | -3,05% | 33,5% | 46,3 |

### Coppie da sole (unità 4,8%, tetto 5 volte; probabilità su 144 prove)
Nessuna passa, in nessuna versione. Le coppie lira incluse.
* V1: **25 su 48** con somma dei giorni positiva (19 con il conto composto); 14 su 24 nel gruppo. Prime, rendimento l'anno: EURTRY 5,71%, EURNZD 4,49%, EURGBP 4,40%, NZDCHF 4,20%, GBPCHF 3,43%. Ultime: SGDJPY -17,77%, ZARJPY -18,59%, USDJPY -18,75%, NZDJPY -19,23%, AUDJPY -23,36%.
* V2: 25 su 48 (18 composto). Prime: EURTRY 5,80, EURNZD 4,61, EURGBP 4,53, NZDCHF 4,29, GBPCHF 3,31. Ultime: SGDJPY -17,70, ZARJPY -18,12, USDJPY -18,62, NZDJPY -19,15, AUDJPY -23,25.
* V3: 24 su 48 (15 composto). Prime: EURTRY 8,41, USDMXN 8,40, NZDCAD 5,86, EURUSD 5,41, USDCHF 5,32. Ultime: USDSEK -15,69, USDJPY -16,89, SGDJPY -17,49, CHFJPY -18,20, ZARJPY -36,35.
* Lira con 20 punti in più (somma dei nove anni, coppia da sola, V1): USDTRY da 76,7% a 60,4%, EURTRY da 171,6% a 156,5%. Non cambia nessun esito.

### Giorni particolari (24 coppie, V1; chiusura e punto peggiore nel giorno)
* 15 gennaio 2015 (conto a parte, ordini dal 1° gennaio 2015, interessi a zero): -2,32% e -2,36%; gennaio 2015 intero -2,19%. Coppie col franco da sole: EURCHF -16,1%, USDCHF -14,9%, GBPCHF -13,2%, CHFJPY -6,7%.
* 7 ottobre 2016: -1,00% e -1,84%. 3 gennaio 2019: -0,21% e -2,01%. 5 agosto 2024: +1,57% e -0,69%.

## 8. Sensibilità alle versioni vicine
V2 è quasi uguale a V1. V3 (senza chiusura totale) perde meno ma sta quasi sempre al tetto (leva media 4,8, 43 rifiuti su 100) e ha anni in perdita uguali. La differenza doppia toglie circa 0,8 punti l'anno.

## 9. Anomalie e possibili errori
* Durante il lavoro un'altra sessione ha cambiato `forex/ricerca/banche_centrali.csv` (riunione inglese dal 15 al 22 settembre 2022). Il calcolo ha usato la data vecchia. Non cambia niente: le 12:00 di Londra sono già un'ora fissa con la spesa per 3 tutti i giorni.
* La prova a caso passa, ma M è a tre quarti della soglia.
* Dati: 59 coppie-giorni senza nessun prezzo in tutto (al massimo 11 per una coppia). Minuti mancanti nel 2023: sulle 24 del gruppo mediana 5.730 e massimo 7.293; sulle altre 24 mediana 55.306 e massimo 184.261.
* Il tetto di leva decide molto, soprattutto in V3: l'ordine fisso degli operatori nel minuto (prima chi compra, soglie piccole) decide chi resta fuori.
* **Non verificato**: la seconda scrittura è mia e condivide le mie letture, e il suo controllo copre tratti brevi; la discesa dentro il giorno è sulle chiusure di minuto, non su massimi e minimi; l'esposizione netta è a fine giorno; la prova a caso non controlla le spese; le ore delle notizie del 2015 sono solo quelle fisse; nessun revisore.

## 10. Versioni non previste che proporrei
Nessuna: qualunque proposta nascerebbe dopo aver visto i risultati.

## 11. Domande aperte
Nessuna che cambi l'esito per come sono scritte le regole.

## 12. Letture delle regole scelte
Le venti di `forex/ricerca/prova_073/AMBIGUITA.md`, scritte prima del calcolo, con la tabella di dove sta ogni spesa. In più: la serie giornaliera è la variazione del conto in unità fisse e `esame` la compone.

## Fatti per la scheda
* Nel 2023, anche con la seconda fonte, mancano molti più minuti fuori da principali e incroci: 24 coppie con le scandinave ed emergenti hanno in mediana 55.306 minuti mancanti (massimo 184.261), 24 fra principali e incroci 5.730.

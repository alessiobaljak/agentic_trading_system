# Prova 017: risultati (candela di rifiuto sul massimo o minimo della settimana prima, chiusa in giornata)

Calcolo del 1° gennaio 2027, periodo 2016-2024. Il 2025-2026 non è stato letto. I giudizi di credibilità spettano al revisore.

## Riepilogo
**Esame intero: no** in tutte e tre le letture. Versione fissata (4 ore) sulle 28 coppie: 1.145 operazioni, -3,94% l'anno, tutti i nove anni in perdita, t robusto -3,26, probabilità 0,00, discesa massima -31,8%. Il guadagno medio per operazione prima delle spese è circa zero (+0,004%), dopo le spese -0,034%.

| Lettura (versione fissata, 4 ore) | Netto positivo | Anni in perdita | t robusto (serve 3) | Probabilità (serve 0,80) | Esito |
|---|---|---|---|---|---|
| 28 coppie (decide) | no, -3,94% l'anno | 9 su 9 | -3,26 | 0,00 | esame intero: no |
| altre 20 insieme | no, -10,58% l'anno | 9 su 9 | -9,45 | 0,00 | esame intero: no |
| 48 coppie da sole | 7 in guadagno su 48 | nessuna con zero (il minimo è 3) | massimo 1,77 (EURUSD) | massimo 0,000000006 (EURUSD) | nessuna passa |

Casi: 1.145 operazioni nella versione fissata, sopra il minimo di 500.

## La prova come è scritta
`REGOLE.md` di questa cartella (salvato in git prima del calcolo). Letture scelte in `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
File in `forex/ricerca/prova_017/`: `motore.py` (candele, segnali, esecuzione, spese), `calcola.py` (tutte le coppie, anche con differenza doppia), `riassunto.py` (conti del gruppo, esame, file), `controllo.py` (controllo a mano), `controllo_dati_prova.py`. Operazioni intermedie in `forex/ricerca/dati/p017/` (3,3 MB). Nessun commit (file non ancora in git). Seme del controllo: 17 (le due aggiunte: 18). Il calcolo non usa numeri a caso.

Controllo dei dati: 48 coppie per 9 anni senza file mancanti, tabella delle differenze con 48 coppie e 9 anni, 2.336 giorni di calendario.

### Controllo a mano (prima del calcolo intero)
Ricalcolo con cicli dai prezzi al minuto: candela, massimo e minimo della settimana prima, ampiezza media, figura, ora di entrata e di uscita, prezzi, differenza, scarto, guadagno netto e quota. Tutti i confronti coincidono. Ore di Greenwich; nessun prezzo riportato.

| Coppia, durata | Lato | Entrata | Uscita | Guadagno lordo | Differenza | Scarto | Netto | Interessi |
|---|---|---|---|---|---|---|---|---|
| USDJPY 4 ore | comprato | 27/10/2021 17:00 | 20:00, alle 16 di New York | +0,0896% | 0,0150% | 0,004% | +0,0706% | zero |
| CADCHF 1 ora | comprato | 02/02/2023 23:00 | 03/02 21:00, alle 16 | +0,7779% | 0,0565% | 0,004% | +0,7174% | zero |
| USDCHF 2 ore | comprato | 18/03/2019 17:00 | 20:00, alle 16 | -0,0750% | 0,0212% | 0,004% | -0,1002% | zero |
| AUDNZD 4 ore (in più) | venduto | 21/03/2022 01:00 | 12:31, protezione | -0,0932% | 0,1042% | 0,014% | -0,2113% | zero |
| EURNOK 4 ore (in più) | venduto | 21/06/2021 09:00 | 15:42, obiettivo | +0,8830% | 0,0391% | 0,002% | +0,8419% | zero |

Una notte rifatta a mano da `tassi.csv` (EURCAD, 30-31 maggio 2023, comprata): -0,005556% in tutti e due i modi. La somma di quota per netto delle operazioni coincide con la somma della serie salvata per le tre versioni del gruppo.

## Versioni provate
Tre, le sole dichiarate: A 1 ora, B 2 ore, C 4 ore (fissata). Registro in `varianti.csv`. La differenza doppia e i due modi alternativi di contare le spese sono ricalcoli di controllo, non versioni.

## Risultati per versione

### Le tre durate sulle 28 coppie
| Misura | A 1 ora | B 2 ore | C 4 ore |
|---|---|---|---|
| Operazioni | 2.257 | 1.612 | 1.145 |
| Rendimento l'anno | -11,18% | -7,30% | -3,94% |
| Discesa massima | -66,3% | -49,4% | -31,8% |
| Sharpe (260 giorni) | -2,76 | -1,85 | -1,09 |
| t robusto | -8,26 | -5,54 | -3,26 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Anni in perdita | 9 | 9 | 9 |
| Guadagno medio per operazione, prima delle spese | -0,0050% | -0,0000% | +0,0044% |
| Guadagno medio per operazione, dopo le spese | -0,0517% | -0,0431% | -0,0337% |
| Lordo l'anno sul conto (somma semplice) | -0,13% | +0,10% | +0,68% |
| Differenza fra i prezzi l'anno | 10,06% | 6,58% | 4,04% |
| Scarto l'anno | 1,57% | 1,00% | 0,60% |
| Interessi pagati, 9 anni (del conto) | 0,109% | 0,128% | 0,056% |
| Interessi incassati, 9 anni | 0,001% | 0,008% | 0,049% |
| Uscite: protezione / 16:00 / obiettivo | 1310 / 625 / 322 | 718 / 717 / 177 | 305 / 785 / 55 |
| Operazioni da venduto | 1.039 | 738 | 503 |
| Quota piena (operazioni con valore = conto) | 96% | 92% | 83% |
| Leva massima raggiunta | 4,0 | 5,0 | 4,86 |
| Saltate: netto per valuta / somma | 32 / 0 | 32 / 2 | 33 / 0 |
| Differenza doppia, rendimento l'anno | -20,91% | -13,94% | -8,60% |
| Differenza metà e metà, rendimento l'anno | -10,16% | -6,73% | -3,66% |
| Un solo scarto sullo stop, rendimento l'anno | -10,85% | -7,11% | -3,86% |

Nessuno dei due modi di contare più leggeri cambia un esito.

### Le altre 20 insieme
| Misura | A 1 ora | B 2 ore | C 4 ore |
|---|---|---|---|
| Operazioni | 1.997 | 1.472 | 1.134 |
| Rendimento l'anno | -23,72% | -17,57% | -10,58% |
| Discesa massima | -91,3% | -82,7% | -63,5% |
| Sharpe | -5,77 | -4,56 | -3,15 |
| t robusto | -16,62 | -13,67 | -9,45 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Lordo medio per operazione | -0,013% | -0,022% | +0,007% |
| Netto medio per operazione | -0,135% | -0,139% | -0,100% |
| Differenza l'anno | 19,0% | 13,4% | 9,1% |
| Scarto l'anno | 5,65% | 3,84% | 2,56% |
| Interessi pagati / incassati, 9 anni | 0,62% / 0,053% | 0,42% / 0,073% | 0,28% / 0,040% |
| Differenza doppia, rendimento l'anno | -35,8% | -27,3% | -19,2% |

### Per anno (rendimento netto del conto)
| Anno | 28, A | 28, B | 28, C | 28, C operazioni | 28, C lordo | 20, A | 20, B | 20, C |
|---|---|---|---|---|---|---|---|---|
| 2016 | -14,06% | -7,32% | -6,51% | 123 | -3,03% | -20,30% | -15,39% | -10,77% |
| 2017 | -2,77% | -4,20% | -1,60% | 124 | +2,71% | -20,72% | -14,12% | -5,81% |
| 2018 | -12,94% | -9,11% | -1,11% | 128 | +3,08% | -27,33% | -15,87% | -9,44% |
| 2019 | -10,76% | -3,40% | -1,48% | 121 | +2,61% | -17,71% | -16,14% | -11,90% |
| 2020 | -16,44% | -3,53% | -6,81% | 133 | -0,59% | -31,81% | -21,68% | -12,34% |
| 2021 | -6,87% | -0,58% | -8,14% | 131 | -4,03% | -19,14% | -13,25% | -9,94% |
| 2022 | -11,95% | -14,48% | -1,54% | 106 | +2,93% | -29,42% | -27,68% | -13,61% |
| 2023 | -12,10% | -7,00% | -1,04% | 133 | +4,51% | -23,77% | -17,70% | -10,53% |
| 2024 | -11,83% | -14,86% | -6,81% | 146 | -2,05% | -21,64% | -15,00% | -10,54% |

### Per valuta (28 coppie, versione C, somma di 9 anni, frazione del conto)
Totale -35,6%. Ogni coppia conta per le sue due valute: NZD -14,8%, CHF -13,4%, GBP -12,4%, AUD -10,5%, JPY -7,5%, CAD -6,6%, EUR -4,5%, USD -1,2%. Non c'è guadagno da attribuire a una valuta: tutte in perdita. Il risultato di ogni coppia dentro il gruppo è in `misure.json` (`per_coppia_nel_gruppo`), quello da sola in `per_coppia.csv`.

### Coppie da sole (48)
| Durata | In guadagno | di cui fra le 28 | Lordo medio positivo | Prime cinque (rendimento l'anno) | Ultime cinque |
|---|---|---|---|---|---|
| 1 ora | 2 | 2 | 19 | CADJPY +0,18, GBPCAD +0,01, NZDJPY -0,03, EURAUD -0,03, GBPUSD -0,17 | EURHUF -2,13, USDTRY -2,21, ZARJPY -2,23, EURPLN -2,45, EURCZK -2,79 |
| 2 ore | 6 | 6 | 23 | GBPJPY +0,35, USDCAD +0,26, AUDJPY +0,25, NZDJPY +0,05, EURUSD +0,00 | EURHUF -1,42, ZARJPY -1,43, USDTRY -1,69, EURTRY -1,73, EURCZK -2,59 |
| 4 ore | 7 | 6 | 28 | EURUSD +0,30, USDDKK +0,18, AUDUSD +0,15, EURCAD +0,13, AUDJPY +0,09 | EURPLN -0,64, EURDKK -0,66, EURHUF -0,93, USDTRY -1,01, EURCZK -2,15 |

I rendimenti sono in percento l'anno. Le coppie in cima hanno circa 40-90 operazioni in nove anni e almeno due anni in perdita.

### Giorni particolari (28 coppie, netto del giorno)
| Giorno | A | B | C |
|---|---|---|---|
| 7/10/2016 | +0,35% | -0,17% | 0,00% |
| 3/1/2019 | +0,18% | +0,04% | +0,42% |
| 5/8/2024 | -0,14% | -0,25% | +0,65% |

Il 15/1/2015 è fuori dai dati.

## Sensibilità alle versioni vicine
Con candele più corte le operazioni aumentano, il lordo medio resta circa zero e le spese crescono in proporzione. Nessuna durata cambia segno al netto.

## Anomalie e possibili errori
* Uscite oltre le 17:00 per prezzi mancanti: 157 operazioni (tutte le durate, 48 coppie), di cui 81 nel 2023 (i buchi noti); la più lunga 3 giorni e 7 ore. Nella versione C del gruppo sono 12. Sono contate con la notte.
* Segnali non entrati per prezzo in ritardo oltre 30 minuti: A 78, B 56, C 26 (48 coppie). Una sola volta la protezione era già oltre (B). I giorni persi perché mancava la candela del segnale non sono contati.
* Lira: 4 operazioni vendute in lire hanno attraversato la notte (somma netta -1,9% del valore della posizione). I 20 punti in più non cambiano l'esito, già negativo in tutte le letture; non ricalcolati.
* L'uscita alle 16:00 di New York cade in un'ora più cara delle ore dei segnali: differenza mediana sulle 28 (un martedì del 2021) 0,026% contro circa 0,022%.
* Il lordo è misurato sul prezzo di vendita: per chi è venduto, alle uscite a un livello contiene la differenza, che poi è tolta nelle spese.
* Nessun errore trovato negli strumenti comuni. La colonna «notizia» in `misure.json` conta solo le entrate in una finestra di notizie (zero per le 4 ore); le spese per 3 sono applicate minuto per minuto anche alle uscite.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Cosa non è verificato
* La logica dei limiti fra coppie (somma e netto per valuta) non è stata rifatta in modo indipendente.
* Il controllo a mano copre cinque operazioni e una notte, non un'entrata in una finestra di notizie.
* La differenza fra i prezzi è una tabella a campione, non il valore vero del minuto; l'esecuzione degli ordini a limite e lo scarto sono ipotesi.
* Nessun test automatico lanciato; il 2025-2026 non è stato aperto.

## Letture delle regole scelte
Sono tutte in `AMBIGUITA.md` (23 punti). Quelle che pesano sui numeri: la differenza contata nel modo più caro (punto 15), lo scarto sullo stop contato due volte come scritto alla lettera (punto 8), il primo segnale della settimana che consuma il posto anche se non si entra (punto 5).

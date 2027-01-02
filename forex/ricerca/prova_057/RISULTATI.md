# Prova 057: la corsa dopo una cifra tonda attraversata. Risultati

2 gennaio 2027. Periodo 2016-2024; il 2025-2026 non è stato aperto.

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni: netto non positivo, tutti e nove gli anni in perdita, t robusto molto negativo, probabilità 0,00.
Il movimento medio prima delle spese è circa zero (leggermente negativo: -0,003% nella A) contro una spesa di 0,029% a operazione. Dei 10.000 $ iniziali restano 37 $ (A), 259 $ (B), 82 $ (C).
Nessuna delle 48 coppie da sola chiude in guadagno.

## La prova come è scritta
Alle 8:00 di Londra si fissano il massimo e il minimo dalle 17:00 di New York del giorno prima. Ordine a stop alla prima cifra tonda oltre il massimo (acquisto) e oltre il minimo (vendita), valido fino alle 16:00 di Londra. Protezione 0,15% contro il livello. Uscita dopo 60 minuti (A, B) o alle 16:00 di Londra (C). Gruppo di 28 coppie, 0,5 volte il conto a operazione, al massimo 10 aperte e 4 per valuta e direzione. Testo intero in `forex/ricerca/prova_057/REGOLE.md`.

## Implementazione
* Regole: salvate in git, impronta 22cf0f69. Il codice non è salvato (nessun commit fatto).
* `forex/ricerca/prova_057/motore.py` (operazioni), `calcola.py` (conto, esame, file), `controllo_mano.py`.
* Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`, `coppie.py`, `banche_centrali.csv`. Nessun caso nel calcolo; il seme 57 serve solo a scegliere le tre operazioni del controllo a mano.
* Letture chiuse prima dei rendimenti e posto di ogni spesa: `forex/ricerca/prova_057/AMBIGUITA.md`.
* File: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`, `riassunto.json` (tutte le letture), `varianti.csv`.

## Controllo a mano (fatto prima del calcolo intero)
Tre operazioni scelte a caso, rifatte dai file grezzi senza il motore. Ore di Londra.

| Caso | Coppia, giorno | Entrata e uscita | Spese usate | Netto a mano = motore |
|---|---|---|---|---|
| Acquisto a tempo | EURUSD, 19 settembre 2024 | 08:06 - 09:06 | differenza 0,0103% all'entrata, scarto 0,002% per ordine | -0,04406% |
| Vendita a tempo | USDJPY, 23 gennaio 2020 | 08:57 - 09:57 | differenza 0,0113% all'uscita, scarto 0,002% per ordine | -0,04291% |
| Protezione (acquisto) | EURCHF, 4 dicembre 2023 | 08:05 - 09:04 | differenza 0,0189% all'entrata, scarto 0,002% per ordine | -0,17489% |

Alla prima esecuzione due casi non coincidevano per errori del programma di controllo, non del motore (arrotondamento di un livello negativo; numeri a precisione ridotta nei file grezzi). Corretto il controllo, coincidono tutti e tre.
Nessuna delle tre aveva una notte. Gli interessi delle notti presenti (una in A e B, la stessa; tre in C) sono stati ricalcolati a mano dai tassi dopo il calcolo: coincidono.

## Versioni provate
Tre, come dichiarate: A (fissata), B, C. Registro `forex/ricerca/prova_057/varianti.csv`: 75 righe (27 fra versioni, letture per gruppo e controlli; 48 coppie da sole). Nessuna esecuzione interrotta.

## Risultati per versione (28 coppie)
| | A | B | C |
|---|---|---|---|
| Esame | no | no | no |
| Rendimento l'anno | -46,4% | -33,4% | -41,4% |
| Discesa più grande | -99,6% | -97,4% | -99,2% |
| Sharpe | -9,37 | -8,66 | -4,80 |
| t robusto (soglia 3) | -27,3 | -22,9 | -14,4 |
| Probabilità (soglia 0,80) | 0,00 | 0,00 | 0,00 |
| Anni in perdita | 9 su 9 | 9 su 9 | 9 su 9 |
| Mesi in guadagno su 100 | 0 | 0 | 6 |
| Operazioni (l'anno) | 34.464 (3.836) | 20.839 (2.319) | 31.255 (3.479) |
| Acquisti | 17.873 | 10.755 | 16.160 |
| Rifiutate per i limiti | 994 | 223 | 4.203 |
| Chiuse dalla protezione | 10.469 | 6.854 | 17.835 |
| Operazioni in guadagno su 100 | 36,1 | 35,4 | 30,8 |
| Medio prima delle spese | -0,0030% | -0,0054% | -0,0006% |
| Spesa media | 0,0293% | 0,0295% | 0,0297% |
| Medio dopo le spese | -0,0324% | -0,0349% | -0,0303% |
| Differenza fra i prezzi, sul conto l'anno | 47,0% | 28,6% | 43,3% |
| Scarti, sul conto l'anno | 9,2% | 5,6% | 8,4% |
| Interessi incassati l'anno | 0,000% | 0,000% | 0,000% |
| Interessi pagati l'anno | 0,000% | 0,000% | 0,001% |
| Giorno peggiore | -2,12% (6 settembre 2017) | -2,06% (6 settembre 2017) | -2,47% (21 ottobre 2022) |
| Perdita peggiore dentro il giorno | -2,12% | -2,06% | -3,02% (10 marzo 2016) |
| 7 ottobre 2016 | -1,19% | -1,03% | -1,48% |
| 3 gennaio 2019 | +0,08% | -0,11% | -0,09% |
| 5 agosto 2024 | -0,12% | -0,16% | -0,42% |

Al massimo 10 posizioni aperte insieme (5 volte il conto). La differenza e gli scarti "sul conto l'anno" sono somme semplici, non composte.
"Prima delle spese" parte dal prezzo a cui scatta lo stop (livello per 1,00002 o 0,99998, o apertura se ha saltato).

### Per anno: rendimento composto, e medio per operazione prima / dopo le spese
| Anno | A | B | C | A prima / dopo | B prima / dopo | C prima / dopo |
|---|---|---|---|---|---|---|
| 2016 | -52,9% | -41,6% | -45,6% | -0,0064 / -0,0345 | -0,0100 / -0,0384 | -0,0017 / -0,0298 |
| 2017 | -48,6% | -34,8% | -47,1% | -0,0055 / -0,0341 | -0,0068 / -0,0359 | -0,0059 / -0,0352 |
| 2018 | -44,8% | -35,0% | -43,4% | -0,0025 / -0,0309 | -0,0086 / -0,0371 | -0,0040 / -0,0327 |
| 2019 | -44,2% | -28,3% | -40,7% | -0,0062 / -0,0350 | -0,0055 / -0,0341 | -0,0046 / -0,0337 |
| 2020 | -37,7% | -25,9% | -27,1% | +0,0053 / -0,0232 | +0,0052 / -0,0236 | +0,0118 / -0,0171 |
| 2021 | -38,5% | -24,7% | -36,9% | +0,0004 / -0,0266 | -0,0006 / -0,0280 | -0,0011 / -0,0286 |
| 2022 | -53,4% | -43,5% | -45,5% | -0,0002 / -0,0343 | -0,0069 / -0,0410 | +0,0050 / -0,0300 |
| 2023 | -46,3% | -30,6% | -38,2% | -0,0026 / -0,0331 | -0,0021 / -0,0328 | +0,0019 / -0,0281 |
| 2024 | -48,5% | -33,4% | -44,9% | -0,0117 / -0,0409 | -0,0140 / -0,0434 | -0,0098 / -0,0396 |

Le medie per operazione sono in percento del valore della posizione.

### Per valuta (somma sul 2016-2024 in percento del conto, ogni operazione contata in tutte e due le sue valute)
| | AUD | CAD | CHF | EUR | GBP | JPY | NZD | USD |
|---|---|---|---|---|---|---|---|---|
| A | -132 | -179 | -154 | -116 | -195 | -85 | -163 | -93 |
| B | -85 | -115 | -92 | -76 | -140 | -57 | -103 | -59 |
| C | -123 | -161 | -145 | -111 | -157 | -42 | -139 | -70 |

Nessuna valuta in guadagno: la domanda sulla quota di guadagno da una sola valuta non si pone.

## Letture accanto (senza decidere)
Ogni lettura: netto positivo no, 9 anni in perdita su 9, probabilità 0,00.

| Gruppo | Versione | Operazioni | Medio prima / spesa / dopo (%) | Rendimento l'anno | Sharpe | t robusto | Discesa | Mesi in guadagno su 100 |
|---|---|---|---|---|---|---|---|---|
| 20 fuori | A | 29.882 | -0,0024 / 0,0720 / -0,0744 | -71,1% | -18,37 | -41,9 | -100% | 0 |
| 20 fuori | B | 21.422 | -0,0038 / 0,0747 / -0,0785 | -60,9% | -16,75 | -38,1 | -100% | 0 |
| 20 fuori | C | 28.681 | -0,0005 / 0,0745 / -0,0750 | -70,1% | -10,17 | -30,0 | -100% | 1 |
| tutte 48 | A | 61.404 | -0,0027 / 0,0490 / -0,0517 | -83,1% | -17,82 | -44,4 | -100% | 0 |
| tutte 48 | B | 41.449 | -0,0044 / 0,0523 / -0,0568 | -73,2% | -16,80 | -39,2 | -100% | 0 |
| tutte 48 | C | 48.255 | -0,0001 / 0,0512 / -0,0513 | -75,2% | -8,70 | -26,1 | -100% | 2 |

Lira venduta con 20 punti in più: nessuna operazione in lire è rimasta una notte dalla parte che vende lire, il conto non cambia.

### Le 48 coppie da sole (A, 1 volta il conto, probabilità contata su 48 coppie)
In guadagno: **0 su 48**. Passano l'esame: 0.

| Coppia | Rendimento l'anno | Prima / spesa / dopo (% a operazione) | t | Anni in perdita |
|---|---|---|---|---|
| USDHKD | -0,1% | +0,0006 / 0,0319 / -0,0313 | -2,9 | 8 |
| EURDKK | -0,1% | -0,0049 / 0,0361 / -0,0411 | -4,0 | 9 |
| USDJPY | -0,9% | +0,0108 / 0,0179 / -0,0071 | -1,3 | 6 |
| EURJPY | -0,9% | +0,0130 / 0,0191 / -0,0061 | -1,4 | 6 |
| AUDNZD | -2,0% | -0,0017 / 0,0316 / -0,0333 | -7,4 | 9 |
| ultime cinque | | | | |
| USDZAR | -17,9% | +0,0050 / 0,0812 / -0,0762 | -15,2 | 9 |
| USDHUF | -20,4% | +0,0103 / 0,0893 / -0,0790 | -20,8 | 9 |
| ZARJPY | -20,6% | -0,0198 / 0,1094 / -0,1292 | -23,8 | 9 |
| EURTRY | -21,3% | -0,0071 / 0,1076 / -0,1147 | -16,3 | 9 |
| USDCZK | -21,5% | -0,0067 / 0,0912 / -0,0980 | -28,4 | 9 |

USDHKD ed EURDKK perdono poco solo perché attraversano raramente. Coppie con movimento medio positivo prima delle spese: 15 su 48; con movimento sopra la spesa: 0 su 48.

## Sensibilità alle versioni vicine
* Solo le cifre «00» (B) e uscita alle 16:00 (C) non cambiano l'esito.
* **Livelli non tondi** (spostati di mezzo passo), movimento medio prima delle spese, 28 coppie: A -0,0059% contro -0,0030% dei tondi; B -0,0082% contro -0,0054%; C -0,0036% contro -0,0006%. Stesso verso nelle 20 fuori e nelle 48. I livelli tondi rendono un poco più dei non tondi (circa 0,003% a operazione), circa un decimo della spesa. Non ho misurato se la differenza è distinguibile dal caso. Rendimento l'anno dei non tondi: A -49,4%, B -35,5%, C -44,5%.
* **Differenza doppia** (28 coppie): A -67,8%, B -51,0%, C -64,9% l'anno.

## Cosa la fa fallire (dalle regole)
Si avverano le prime due: movimento medio prima delle spese non sopra la spesa; anni in perdita. La terza (non tondi che rendono quanto i tondi) non si avvera alla lettera, vedi sopra.

## Anomalie e possibili errori
1. **Il conteggio degli attraversamenti nelle regole è sbagliato** (circa 1.890 l'anno sulle 28, 3.876 sulle 48; B circa 1.000). Il programma che lo aveva fatto (`forex/ricerca/dati/p057/tmp/casi.py`, trovato nella cartella dati della prova) mette nella finestra "prima delle 8" anche le ore dalle 20:00 alle 22:00 di Londra dello **stesso** giorno, cioè dopo la finestra degli ordini: guarda avanti. Corretto solo quel punto (copia `casi_corretto.py`, sola conta) dà 3.941, 7.343 e B 2.341, come il motore (3.940 e 7.342 possibili). Il testo delle regole sulla finestra è chiaro e il motore segue quello; sbagliato è solo il «conto a mente».
2. **Buchi del 2023**: in A 702 uscite su circa 3.700 del 2023 arrivano più di un'ora dopo l'entrata (3 in tutti gli altri anni); lì anche la protezione non si vede. Il 2023 in perdita come gli altri anni.
3. **Venerdì tronchi nel 2024**: il 1°, 8 e 15 novembre alcune coppie (diverse ogni volta, per esempio EURCAD, USDCAD, EURJPY) finiscono alle 15:59 di Greenwich; le operazioni aperte escono la domenica sera. Sono le notti di A, B e C del 2024. Non era scritto fra i difetti noti.
4. EURHUF salta 816 giorni per meno di 60 minuti prima delle 8; EURTRY 187, EURDKK 86, USDTRY 75.

## Versioni non previste che proporrei (non eseguite)
Nessuna: prima delle spese non c'è un movimento su cui costruire.

## Domande aperte
Nessuna.

## Non verificato
* Nessuna revisione indipendente.
* La significatività della differenza fra livelli tondi e non tondi.
* La perdita dentro il giorno usa la chiusura di ogni minuto, non il massimo e il minimo.
* La spesa con scarto e notizie è una stima (vedi la scheda); anche azzerando tutta la spesa il movimento medio resta circa zero o negativo.
* Il 15 gennaio 2015 è fuori dal periodo.

## Fatti per la scheda
* Nel novembre 2024 i venerdì 1, 8 e 15 finiscono alle 15:59 di Greenwich per una parte delle coppie (diverse ogni volta).
* Errore di programma da non rifare: «la sera prima» scritta come «ora di Londra dalle 20», raggruppata per giorno di scambio di New York, prende la sera dello stesso giorno (futuro).

## Letture delle regole che ho dovuto scegliere
Le 19 di `forex/ricerca/prova_057/AMBIGUITA.md`. Le principali: finestre con spesa per 3 anche alle 9:30 (prima del 2020) e 7:00 (dal 2020) di Londra; riunioni delle banche centrali valide per tutte le coppie; ordine rifiutato per i limiti annullato per il giorno; mezzo passo di B = multipli di 0,5 passi dai «00» (cifre «25»).

Comandi fermati dal blocco: nessuno.

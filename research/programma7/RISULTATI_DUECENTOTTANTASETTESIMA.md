# Risultati della prova 287: F5 con la tendenza e il tetto, pesi riportati agli obiettivi a metà settimana

## Riepilogo
* **Cancello zero: passa.** Senza ribilancio il motore ridà la 278 (F5 con la tendenza T1_s) con differenza finale 0 (massima giornaliera 2,2e-16) e il capitale finale di `C_ora` della 282 con differenza 0; ridà anche, a tutte le cifre, la `simula` della 257.
* **Nessuna delle 3 varianti passa i cinque punti**, né su 2021-2024 né su 2022-2024 (la C li passa quasi tutti nel 2022-2024, ma non i giorni sotto −4,5%). Esito secondo l'esame scritto prima: **non promettente**. Esito da scrivere: «il ribilancio costa quanto risparmia», con una precisazione: i giorni sotto −4,5% scendono di poco (46, 44, 46 contro 47 su 2021-2024), non di un quarto.
* Numero di varianti provate: 3 (A, B, C), più il riferimento, il cancello zero e le 4 serie con lo scarto triplo (tutte registrate).

## La prova come è scritta (citata) e scala di tempo
Regole: `research/programma7/DUECENTOTTANTASETTESIMA.md` (commit 0a4f474, con «Chiuso prima del calcolo»). «Base: F5T della prova 278 (F5 al 300%, lunedì, filtro T1_s, stop del conto vero) con il tetto del 30% per moneta della 282 (variante C), motore orario copiato da `duecentosettantottesima.py`.» Varianti: **A giovedì**, **B ogni giorno**, **C soglia** (monete sopra 1,5 volte l'obiettivo o sopra il 30%). Riferimento: F5T 278 + tetto 282 C senza ribilancio. Stress: scarto triplo.
Scala di tempo: settimanale con candele a 1 ora; il ribilancio alla chiusura dell'ora 23 del giorno prima (cioè alle 00:00 UTC); stop del conto orario. Periodo di sviluppo, 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni, 208 settimane). Il periodo chiuso non è stato aperto.

## Implementazione (file, commit)
* `research/programma7/duecentottantasettesima.py`: copia di `periodi` (con la maschera delle candele orarie vere e il vettore dei costi passato) e `simula_r` (la `simula` della 257 con l'evento «ribilancio» che non chiude la posizione). Importa da 257, 275, 278, 282 solo funzioni che non si toccano. Commit di partenza del codice: 0a4f474 (il file della prova non è ancora committato: lo fa la sessione principale). Seme 287 (nessuna parte casuale).
* Risultati: `research/programma7/risultati_duecentottantasettesima/` (`tabella.json`, `cancello_zero.json`, `esame.json`, `log.txt`, le quattro serie giornaliere).
* Serie giornaliere (colonne giorno, rendimento, capitale_fine_giorno): `giorni_287_rif.csv.gz`, `giorni_287_A_giovedi.csv.gz`, `giorni_287_B_ogni_giorno.csv.gz`, `giorni_287_C_soglia.csv.gz`.
* Lancio: `python3 -m research.programma7.duecentottantasettesima` (circa 4 minuti).

## Varianti provate (numero totale, elenco, percorso del registro)
Registro: `research/trials/duecentottantasettesima.csv`. Righe: 2 di cancello zero, 4 serie (riferimento, A, B, C), 3 righe di sintesi dei cinque punti, 4 serie con lo scarto triplo. Varianti vere: 3 (`287_A_giovedi` 207 ribilanci, `287_B_ogni_giorno` 1242, `287_C_soglia` 1239 controlli giornalieri con 422 coppie moneta-giorno realmente riportate al peso).

## Risultati
Numeri dati come «2021-2024 / 2022-2024». Composto = rendimento composto (84,01 vuol dire +8401%). Costo e spese in punti l'anno su 1 di capitale.

| | riferimento | A giovedì | B ogni giorno | C soglia |
|---|---|---|---|---|
| composto | 84,01 / 25,50 | 78,48 / 23,99 | 74,35 / 22,41 | 73,01 / 29,10 |
| rapporto col riferimento | | 0,935 / 0,943 | 0,886 / 0,883 | 0,871 / 1,136 |
| rapporto con scarto triplo (anche il riferimento triplo) | | 0,917 / 0,928 | 0,826 / 0,839 | 0,868 / 1,134 |
| giorni sotto −4,5% | 47 / 26 | 46 / 25 | 44 / 22 | 46 / 24 |
| giorni sotto −3% | 125 / 78 | 129 / 81 | 129 / 84 | 121 / 74 |
| peggior giorno | −16,2% | −12,9% | −12,5% | −14,7% |
| Sharpe su 365 giorni | 2,29 / 2,43 | 2,26 / 2,39 | 2,27 / 2,37 | 2,26 / 2,56 |
| deviazione di un giorno | 0,0290 / – | 0,0290 / – | 0,0284 / – | 0,0285 / – |
| discesa più grande | −37,9% / −34,2% | −35,9% / −35,9% | −39,7% / −39,7% | −37,8% / −33,7% |
| anni (2021, 2022, 2023, 2024) | +2,21 +1,52 +2,21 +2,27 | +2,18 +1,38 +2,19 +2,28 | +2,22 +1,39 +2,11 +2,15 | +1,46 +1,58 +2,37 +2,45 |
| stop (giorno, ora) | 18671 h3; 18872 h21 | 19872 h13 | 19863 h21 | 18680 h2; 18872 h21 |
| costo annuo totale / di cui ribilancio | 0,072 / 0 | 0,082 / 0,010 | 0,105 / 0,033 | 0,074 / 0,002 |
| peso massimo alla chiusura dell'ora 23 | 0,52 (XRP, giorno 18658) | 0,57 (XRP, 18658) | 0,48 (XRP, 18657) | 0,45 (XRP, 18657) |
| giorni con una moneta sopra 1,5 volte l'obiettivo (coppie) | 202 (295) | 107 (155) | 34 (35) | 110 (148) |
| correlazione giornaliera col riferimento | | 0,967 | 0,956 | 0,970 |
| t robusto della differenza (settimanale) | | −0,51 / −0,35 | −0,51 / −0,43 | −0,69 / +2,01 |
| controllo t giornaliero, 28 ritardi | | −0,35 / −0,56 | −0,55 / −0,76 | −0,71 / +1,91 |

La deviazione e il giorno peggiore sono su 2021-2024 (la deviazione 2022-2024 è in `tabella.json`). La discesa 2022-2024 riparte dal 1° gennaio 2022.

I cinque punti (regole, sezione «Quando passa»), per 2021-2024 / 2022-2024 (1 composto 95%, 2 giorni sotto −4,5% al massimo 0,75 volte il riferimento e deviazione e discesa non peggiori, 3 ogni anno positivo, 4 scarto triplo 90%, 5 Sharpe non più basso):
* **A**: 1 no/no; 2 giorni no/no, deviazione sì/sì, discesa sì/no; 3 sì/sì; 4 sì/sì; 5 no/no. Non passa.
* **B**: 1 no/no; 2 giorni no/no, deviazione sì/sì, discesa no/no; 3 sì/sì; 4 no/no; 5 no/no. Non passa.
* **C**: 1 no/sì; 2 giorni no/no, deviazione sì/sì, discesa sì/sì; 3 sì/sì; 4 no/sì; 5 no/sì. Non passa (nel 2022-2024 manca solo il punto sui giorni brutti: 24 contro 26, servivano al massimo 19,5).

Esame di `asticella.esame` (in vigore), calcolato con le tre varianti e, non passando nessuna, con tutte e tre come candidate (numero in più, non fa parte dei cinque punti): A promettente (probabilità 0,848, t 3,79, 170 settimane efficaci), B 0,825 (t 3,70, 171), C 0,835 (t 3,73, 166). Sono numeri della strategia di base (la F5T con il tetto), non del ribilancio: il t robusto della differenza contro il riferimento è vicino a zero o negativo per tutte (solo C nel 2022-2024: +2,01, sotto 3).

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna passa; per ordine di costo la meno costosa (C) è anche quella che si avvicina di più, ma solo in un periodo. Sensibilità: la C ha 2021-2024 e 2022-2024 opposti (0,871 contro 1,136 di rapporto) perché il suo primo stop scatta in un giorno diverso (18680 ora 2 invece di 18671 ora 3): lo stop del conto cambia di mese e la ripartenza dopo cambia la sorte di tutto il 2021 (+1,46 contro +2,21). È una differenza di percorso dello stop, non un effetto del ribilancio. Non ho provato varianti vicine (non previste).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o di dati trovato; cancello zero a tutte le cifre.
* Limiti già scritti nelle regole, qui confermati: stop del conto orario (il bot lo ha al minuto); funding lineare sui pesi del lunedì (il funding in più pagato da una moneta venduta che sale non è misurato: si legge quindi un vantaggio del ribilancio a favore del riferimento che nella realtà sarebbe più piccolo, cioè il ribilancio avrebbe un vantaggio appena maggiore); il motore non ha liquidazione.
* Monete senza candela oraria vera nelle 24 ore prima: coppie moneta-giorno saltate 56 (A), 408 (B), 414 (C), in 45, 273 e 279 ribilanci.
* Le giornate misurate alla chiusura dell'ora 23 sono 1451, 1449, 1445 contro 1456: le mancanti sono i giorni fermi per lo stop.
* Il commento sul funding qui sopra va letto con prudenza: il segno dell'errore non è misurato; scritto solo come limite.
* `esame_conto` (N e famiglie) è risultato vuoto nel file dei risultati: `asticella.esame` non ha restituito quelle chiavi in questa chiamata; il numero di famiglie non è stato letto.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il guadagno sui giorni brutti è di 1-3 giorni su 47. Se si volesse capire dov'è nato il −4,5% di domenica 20 dicembre, serve il minuto, non il ribilancio giornaliero.

## Domande aperte
1. `giorni_con_peso_sopra_1_5` del riferimento (202 giorni, 295 coppie) dice che la deriva c'è, ma il ribilancio non riduce i giorni sotto −4,5%: va indagato con i minuti prima di dare la prova per chiusa su questo punto? (Non mi risulta che le regole lo chiedano.)
2. Il tetto del 30% nella C è letto come «peso di deriva sopra 0,30 del conto»: letto così ho scelto (regola 9 della sezione «Chiuso prima del calcolo»), nessuna ambiguità residua.

## Letture delle regole che ho dovuto scegliere
* Il peso di deriva del ribilancio è `peso del lunedì · prezzo relativo / (valore del conto meno il funding maturato)`; il funding maturato è quello lineare del motore. Dopo il ribilancio il conto è ridotto del costo (volume scambiato · costo della moneta) e le monete non toccate (C, o senza candela) tengono il loro peso di deriva rapportato al conto nuovo.
* Il costo del ribilancio è attribuito al giorno dopo (il rendimento del giorno prima è prima delle spese).
* Il conto dei «giorni sotto −4,5%» su 2022-2024 usa i 1094 giorni dal 1° gennaio 2022; il composto 2022-2024 parte dal fine 2021.
* Per l'esame con zero varianti promosse ho calcolato `asticella.esame` con le tre varianti come candidate, scritto come numero in più.
* Stesso ordine per le varianti che passano: C prima di A prima di B (nessuna è passata).

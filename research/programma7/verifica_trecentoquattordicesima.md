# Prova 314: verifica prima del calcolo (30 dicembre 2026)

Regole: `research/programma7/TRECENTOQUATTORDICESIMA.md`, commit `0a7198f`. Solo conteggi: nessun rendimento calcolato, salvato o guardato; i minuti di uscita servono solo al tetto dei 25 posti e il tipo di uscita non è stato registrato. Nessun dato dopo il 31 dicembre 2024. Nessun commit, nessuna variante registrata.

## Esito
Le regole si possono eseguire con le letture qui sotto, da scrivere in fondo al file di regole («Chiuso prima del calcolo») prima del calcolo. **Cancello passato**: l'anno con meno entrate è il 2022 (A 353, B 144, C 255), sempre sopra 30.

## Conteggi (con il tetto e le 24 ore, secondo le letture proposte)
| Conto | 2021 | 2022 | 2023 | 2024 | Totale | Massimo nello stesso minuto | Minuti con più di 25 (durante / a fine minuto) | Massimo insieme | Entrate in ore con più di 20 | Riempimenti persi per il tetto |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 982 | 353 | 684 | 935 | 2954 | 71 | 48 / 22 | 75 | 51% | 43 |
| B | 456 | 144 | 256 | 407 | 1263 | 57 | 13 / 6 | 59 | 56% | 4 |
| C | 988 | 255 | 470 | 836 | 2549 | 74 | 463 / 415 | 86 | 73% | 636 |
| A non agganciata | 2789 | 1099 | 1450 | 1762 | 7100 | 92 | 3164 / 3051 | 92 | 64% | 2311 |
| B e C non agganciate | 1389 | 390 | 720 | 1001 | 3500 | 83 | 1547 / 1484 | 89 | 76% | 1411 |
| A coda 0,10% | 955 | 339 | 664 | 908 | 2866 | 71 | 47 / 22 | 75 | 50% | 46 |
| B coda | 452 | 140 | 251 | 389 | 1232 | 57 | 11 / 6 | 59 | 54% | 18 |
| C coda | 977 | 249 | 465 | 824 | 2515 | 74 | 331 / 288 | 86 | 73% | 565 |
| A ritardo di 1 minuto | 1271 | 493 | 938 | 1218 | 3920 | 78 | 117 / 61 | 84 | 59% | 342 |
| B ritardo | 634 | 185 | 360 | 577 | 1756 | 70 | 53 / 30 | 76 | 61% | 125 |
| C ritardo | 1075 | 279 | 532 | 929 | 2815 | 76 | 653 / 598 | 87 | 75% | 888 |
| A ritardo, altra lettura | 1267 | 493 | 938 | 1186 | 3884 | 78 | 112 / 59 | 84 | 59% | 344 |
| B ritardo, altra lettura | 634 | 184 | 359 | 577 | 1754 | 70 | 53 / 30 | 76 | 61% | 125 |
| C ritardo, altra lettura | 1056 | 270 | 525 | 869 | 2720 | 76 | 558 / 506 | 87 | 74% | 743 |

* C e B hanno lo stesso controllo non agganciato (stesso k del 10%, senza indice).
* Le entrate di A sono circa il doppio della stima di partenza, che le regole dichiarano approssimata (candele orarie, altra definizione).
* Controllo a mano su 12 entrate a caso per variante, con un calcolo scritto a parte: 36 su 36 confermate (indice, media dei 60 minuti, chiusura prima sopra il livello, minimo sotto).

## Dati
* 310 monete, 5706 file mese-moneta, tutti con l'impronta di controllo verificata (senza impronta: 0).
* Coppie moneta-giorno per anno: {'2021': 34722, '2022': 35742, '2023': 36500, '2024': 36600}. Giorni con meno di 100 monete: 174 (minimo 76).
* File mensili mancanti: 1 (RNDRUSDT 2024-08). Giorni interi assenti nel mensile e presi dal giornaliero: 189 (272160 minuti). File giornalieri chiesti e inesistenti: 27 (compresi i giorni richiesti come contorno).
* Minuti mancanti nelle coppie moneta-giorno dell'universo, per anno: {'2021': 5051, '2022': 11795, '2023': 0, '2024': 4800}; coppie moneta-giorno senza nessun minuto: 9.
* Minuti con indice non valido: 0; minuti del Bitcoin mancanti: 0. Uscite oltre i giorni salvati: nessuna.
* **Funding**: 854 coppie moneta-giorno senza alcun regolamento nell'archivio in casa, quasi tutte in tre monete che scambiavano regolarmente: ICPUSDT 381 giorni (10 giugno 2021 - 25 giugno 2022), TLMUSDT 313 (15 agosto 2021 - 23 giugno 2022), BNXUSDT 157 (18 maggio 2022 - 31 gennaio 2023); altre tre monete 1 giorno. Entrate toccate: A 19, B 11, C 15. Le regole dicono zero e contato; il buco nei dati va segnalato alla sessione principale.
* Spazio: 1.17 GB in `research/data/p314/` (fuori da git): aperture, massimi, minimi e chiusure in float32 dei giorni nell'universo più il giorno prima e i due dopo. Il calcolo non riscarica. Le regole dicono «non si salvano»: la copia è stata autorizzata dall'incarico e va scritta nelle regole.

## Ambiguità e letture proposte
1. **Volume di 30 giorni.** «Mediana nei 30 giorni fino al giorno prima, con almeno 30 giorni di vita». Proposta (usata): servono tutti i 30 giorni di calendario precedenti con la candela. La lettura «30 candele di vita, mediana di quelle che ci sono» cambia 1730 coppie moneta-giorno su circa 144 mila.
2. **Bitcoin nell'universo.** Proposta: occupa uno dei 100 posti e sta nella mediana, ma non ha ordine (99 ordini).
3. **Chi sta nella mediana.** Proposta: l'universo del giorno del minuto; alle 00:00 il rendimento usa la chiusura delle 23:59 delle monete nuove. Il rendimento vale solo con la candela sia in m sia in m-1; le candele piatte a volume zero contano; con numero pari, media delle due centrali.
4. **Minuti non validi (meno di 50 monete).** Proposta: indice fermo, il minuto non entra in R, e se m-1 non è valido non c'è ordine in m. Nei dati non succede mai.
5. **Primo giorno.** Proposta: il 31 dicembre 2020 è la rincorsa, con il suo universo; l'indice parte da 1 ed è continuo per tutti i quattro anni.
6. **R di una moneta appena entrata.** Proposta: usa le sue chiusure anche se il giorno prima era fuori dall'universo.
7. **Apertura già sotto P** (salto tra m-1 e m). Proposta: come è scritto, riempito a P con spesa da ordine limite (peggio del vero).
8. **24 ore.** Proposta: nuovo ordine dal minuto t+1440.
9. **Tetto dei 25.** Proposta: si contano le posizioni aperte alla fine di m-1 (chi esce in m-1 libera il posto); vale anche per i controlli. «Minuti con più di 25» = posizioni tenute durante il minuto, comprese quelle che escono; si riporta anche il conto a fine minuto.
10. **Controllo della coda.** Proposta: riempito se minimo <= P x 0,999; obiettivo se massimo >= G x 1,001; stop e uscite all'apertura invariati.
11. **Ritardo di un minuto.** Proposta: livello e controllo «prezzo già sotto» con i dati fino a m-2. L'altra lettura (in più, niente ordine se la chiusura di m-1 è già sotto) è contata sopra e differisce poco.
12. **Moneta rilanciata.** Proposta: il contratto nuovo è una moneta nuova (30 giorni di vita, 24 ore proprie); il vecchio chiude all'ultima chiusura.
13. **31 dicembre 2024.** Proposta: le entrate di quel giorno valgono; alla chiusura delle 23:59 si chiude tutto a mercato con scarto.
14. **Funding.** Proposta: regolamenti con istante fra la fine del minuto d'entrata e l'inizio del minuto d'uscita, compresi; nozionale = quantità x apertura di quel minuto.
15. **Valore del conto alle 00:00.** Proposta: cassa più posizioni alla chiusura delle 23:59, al netto di spese e funding già pagati; la quota del 2% resta fissa per il giorno.
16. **Serie giornaliera.** Proposta: variazione di quel valore di giorno in giorno; settimane composte dal lunedì. Nota: l'esame toglie le settimane a zero prima della prima operata.
17. **Prezzi peggiori.** Proposta: a ogni minuto cassa più posizioni al minimo (chi esce al prezzo d'uscita; minuto mancante: ultima chiusura). Peggiore minuto = caduta più grande fra il valore a chiusura del minuto prima e il minimo del minuto; peggiore giorno = peggiore della serie giornaliera, con accanto il minimo dentro il giorno rispetto alle 00:00; discesa = massimo di 1 meno il minimo del minuto diviso il picco precedente dei valori a chiusura.
18. **«Netto medio per entrata».** Proposta: guadagno netto dell'operazione diviso il suo valore d'entrata, media semplice. «Non fa meglio» = minore o uguale sui quattro anni; si riporta ogni anno.
19. **Ore con più di 20 monete.** Proposta: ora piena UTC con più di 20 entrate.
20. **Sharpe del periodo chiuso.** Proposta: settimanale per radice di 52; discesa misurata allo stesso modo nei due periodi (ai minimi del minuto).

## Domande aperte
1. Il buco del funding di ICPUSDT, TLMUSDT e BNXUSDT si lascia a zero come dicono le regole, o la sessione principale vuole prima completare i dati? Proposta: si lascia a zero, si conta, e si riporta quante operazioni tocca.
2. Si approvano le letture 1-20? Proposta: sì, da copiare in fondo al file di regole e committare prima del calcolo.

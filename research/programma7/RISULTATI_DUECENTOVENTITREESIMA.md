# Risultati della prova 223 (F5 neutra al 300% con lo stop del conto vero)

### Riepilogo
**Esito: NO.** Valgono le condizioni 1, 2, 3, 4; non valgono la 5 (due lunedì con una moneta oltre il 60%), la 6 (probabilità 0,67 sotto 0,80) e la 7 (senza i due episodi, di poco: annuo 144,0% contro soglia 144,5%). Sul solo sviluppo (208 settimane, 2021-2024). Ripartenza e parità chiuse dalla sessione principale (1aa85c0).

### La prova come è scritta
`DUECENTOVENTITREESIMA.md` (d50497b + 1aa85c0). N3 = pesi F5N ×1,5 (esposizione 300%); R = F5 300% della 174; motore orario della 174; stop a -35% con pavimento 65%; ripartenza = primo lunedì dopo il giorno dello stop (sensibilità: regola 174). Scala: settimanale con candele a 1 ora.

### Implementazione
`research/programma7/duecentoventitreesima.py` (non committato, base 1aa85c0). Il motore della 174 non è toccato; la ripartenza si cambia sostituendo `lun_ok` per la durata del calcolo. Parità valida se il composto di R sta entro 1% dalla 174 (scritto da me come tolleranza dichiarata: osservato +0,1%).

### Varianti provate
4 (R e N3, ciascuna con ripartenza 12 dicembre e regola 174) più la riga di parità. `research/trials/duecentoventitreesima.csv` (la riga di parità fallita di prima resta).

### Risultati (R | N3, ripartenza 12 dicembre)
* Composto: +2.585% | +2.958%; annuo +128,3% | +135,8% (N3 = 106% di R).
* Per anno: R 2021 +374%, 2022 +57%, 2023 +51%, 2024 +139%; N3 +520%, +34%, +61%, +129%. Ogni anno positivo.
* Discesa fine settimana -40,5% | -26,5%; chiusure orarie -43,0% | -31,2%; caso peggiore dentro la settimana -51,8% | -51,2%.
* Stop 2 (8 febbraio 2021, 8 gennaio 2024) | 0. Liquidazioni all'1% e al 2,5%: 0 | 0. Settimane fuori 0 | 0.
* Sharpe 1,99 | 2,25. Esame in vigore: R p 0,50, t 3,27 (141 settimane efficaci); N3 p 0,67, t 3,45. Regola di prima (non ufficiale) R 0,19.
* Costo: spese 4,78% | 4,77% l'anno punti (senza stop), 0,044% per unità di giro entrambe.
* Peso massimo per moneta al lunedì: 65,6% | 71,7%; lunedì oltre il 60%: 1 | 2.
* Beta medio long 0,90, short 1,00; scalatura media a 1,05, b 0,95, mai ai limiti; correlazione N3-R 0,89.
* Sensibilità ripartenza 174: R composto +2.821%, 2 stop; N3 +2.958%, 0 stop (identico: non scatta).

### Condizioni
1 sì; 2 sì (tutte e tre le discese più piccole, il caso peggiore di poco: 51,2 contro 51,8); 3 sì; 4 sì; **5 no** (N3: 2 lunedì oltre il 60%, massimo 71,7%; R ne ha 1); **6 no** (p 0,67, t 3,45); **7 no**: senza l'8 febbraio 2021 a favore di N3; senza anche il 18 dicembre 2023 R ha 1 stop e N3 0, discese minori per N3, ma annuo N3 144,0% contro 90% di 160,6% = 144,5%: manca per 0,5 punti.

### Variante migliore e sensibilità
Una sola variante (N3). Con la regola 174 è identica perché non ha stop.

### Anomalie
* Differenze note con le tabelle vecchie (BNX/TLM, già in regole). Nel mazzo dell'esame esiste già un nome «223 A» (gruppo in `esame.json`): da guardare, non l'ho toccato.
* Il vantaggio di N3 poggia sui due stop che R subisce: senza di loro R fa meglio sul rendimento.
* Il caso peggiore dentro la settimana è quasi uguale (-51%): la neutralità non lo riduce.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. La condizione 5 fallisce per il peso per moneta (71,7% con N3, che sale rispetto a R per la scalatura a×1,5): è un limite del 60% della 174, il conto vero ha 90%; va letto così?
2. Condizione 7: manca per 0,5 punti di annuo con la lettura scelta; con altra lettura potrebbe cambiare. Non ho provato altre letture.

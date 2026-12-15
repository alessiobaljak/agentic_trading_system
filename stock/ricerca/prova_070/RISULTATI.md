# Prova 70: risultati (15 dicembre 2026) — NON MISURABILE, nessun rendimento calcolato
**Cosa può sbagliare**: (1) il 41,2% è sotto il 60% anche leggendo le regole nel modo più largo (47,3%); solo contando simboli di società sbagliate si arriverebbe al 67,9%. (2) Il rifiuto dei prefissi dei fornitori è una mia aggiunta (VERIFICA.md 4) scritta prima dei risultati; senza, la copertura sale solo con simboli sbagliati. (3) Il codice dei rendimenti (conto, pesi, uscite, esame) non è stato eseguito su dati veri: è provato solo con 16 test su serie inventate.
### Riepilogo
Eventi trovati 2016-2023: 2.260 (2.143 società); con simbolo valido: 931 = 41,2% (soglia 60%) → per la regola scritta «non misurabile». Sei righe «NON MISURABILE» in `risultati/varianti.csv`; nessuna misura di Sharpe, rendimento, esposizione o accordi.
### La prova come è scritta e scala di tempo
«se sono meno del 60% degli eventi trovati, la prova dice "non misurabile" e non calcola rendimenti» (REGOLE.md, Dato). Scala: eventi con decisione a D+5, ordine all'apertura di D+6, tenuta 180 giorni di borsa; conto sui giorni di borsa (252).
### Implementazione
`prova.py`, `scarica.py`, `test_prova070_regole.py` (16 test passati), `VERIFICA.md` (21 letture scelte + fatti), `risultati/copertura.md`, `eventi.csv`, `eventi_validita.csv`; non committati. Regole al commit 8ddff89 (dato dal brief: il log di git è bloccato dal controllo dell'area, non verificato da me).
Scarico condiviso con la 72: `dati/p70_sec/` (`LEGGIMI.md`: 36 frames, 11.991 file `moduli/`, moduli della 70 e della 72 fino al 31/12/2024 per accettazione, prezzi mancanti in `dati/alpaca_*`).
### Varianti provate
6 su 6 registrate come «NON MISURABILE» (nessuna calcolata). Registro: `risultati/varianti.csv`.
### Risultati
Perdita di simbolo: 604 eventi (27%) con prefisso di un fornitore di documenti (`F` 163, `A` 136, `FORM` 76...), 215 (10%) documento `d`+cifre o senza lettere, 131 simbolo riusato (d), 119 prezzo sotto 3 $, 112 senza prezzi Alpaca. Per anno validi/trovati: 2016 80/303, 2017 107/283, 2018 113/293, 2019 88/266, 2020 76/214, 2021 186/344, 2022 152/292, 2023 129/265. Con il simbolo dai bilanci più vecchi (diagnostica, non decide): 44,7%.
### Variante migliore e sensibilità
Non applicabile.
### Anomalie e possibili errori di motore o dati
(a) Il prefisso del documento funziona solo dal 2019 circa (bilanci con il nome della società); prima, documenti dei fornitori. (b) Molti eventi non sono acquisizioni (`PREM14A` di assemblee, società veicolo, acquirenti): il limite è scritto nelle regole. (c) **Con la regola del peso `min(tetto, L/n)` e il salto oltre `L/tetto` accordi, il peso è sempre il tetto** (VERIFICA.md 10): il capitale non si divide mai, esposizione = tetto × accordi aperti. Non è un errore del codice, ma contraddice il «perché» delle regole.
### Varianti non previste che proporrei (non eseguite)
1. Simbolo da un'altra fonte: nome della società contro `titoli_alpaca.csv` (con i non più attivi) e simbolo della copertina dei bilanci dal 2019; poi ricontare la copertura. 2. Simbolo dal bilancio più vecchio con prefisso valido (44,7%: non basta da solo). 3. Peso `L/n` senza tetto (capitale davvero diviso). 4. Eventi solo dal 2019 (copertura più alta, 7 anni in meno nell'esame: serve una regola scritta).
### Domande aperte
1. La soglia del 60% vale con la lettura stretta («tutti i controlli a-e») o larga? Per entrambe è sotto (41,2% e 47,3%). 2. Si accetta una nuova fonte di simboli (punto 1 sopra) con regole committate prima? 3. Il peso `min(tetto, L/n)` con il salto è voluto così (peso sempre uguale al tetto)? 4. Per la 72 lo stesso rischio: i simboli degli scorpori usciti vengono dallo stesso prefisso dei documenti.
### Letture delle regole che ho dovuto scegliere
Elenco completo in `VERIFICA.md`, punti 1-22 (evento e 180 giorni, giorno D, simbolo e prefissi dei fornitori, «simbolo valido», controlli a-e, frazionamento 1%, pesi, ribilanciamento, contanti, uscite, stop, controllo «stessi pesi», esame, falliti, confronto con la 66, fonte, scarico).

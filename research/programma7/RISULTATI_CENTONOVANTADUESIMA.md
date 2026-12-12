# Risultati della prova 192 (IV): l'inversione di una settimana condizionata al volume

### Riepilogo
Esito secondo l'esame scritto prima: **A non promettente, B non promettente.** Periodo di sviluppo 4 gennaio 2021 - 23 dicembre 2024 (208 settimane, con i 6 giorni dell'ultima fino al 29 dicembre).
A: composto -35,6%, annuo composto -10,4%, discesa -60,0%, Sharpe -0,13, t robusto -0,27, probabilita' 0,00. B: composto -68,0%, annuo -24,8%, discesa -86,3%, Sharpe -0,26, t robusto -0,57.
Nessun dato dopo il 31 dicembre 2024 letto o stampato. Commit di partenza del calcolo b95bc47 (codice non ancora committato).

### La prova come e' scritta e scala di tempo
Regole: `research/programma7/CENTONOVANTADUESIMA.md` (commit 0b19e49). Scala: settimanale, da lunedi' 00:00 a lunedi' 00:00, ordini limite con candele a 1 ora. «Ogni lunedi', universo diviso a meta' per il volume relativo della settimana (mediana); A: inversione dentro la meta' a volume basso; B: continuazione dentro la meta' a volume alto; entrata nel 20% e uscita sotto il 40%, pesi di F5, ogni lato 100%, esposizione 200%.»

### Implementazione
`research/programma7/centonovantaduesima.py` (non committato), motore `centosettantaquattresima.conta` e `ventiquattresima.pesi_banda`. Verifica e letture scelte: `risultati_centonovantaduesima/VERIFICA.md`. Seme 192 (nessuna parte casuale).

### Varianti provate
2 (A, B), nessuna fallita, nessuna extra. Registro: `research/trials/centonovantaduesima.csv` (intestazione e 2 righe: A e B).

### Risultati
| | settimane | composto | annuo | discesa | Sharpe 52 | spese annue | funding annuo | costo per unita' di giro |
|---|---|---|---|---|---|---|---|---|
| A | 208 | -35,6% | -10,4% | -60,0% | -0,13 | 6,1% | +0,7% | 0,038% |
| B | 208 | -68,0% | -24,8% | -86,3% | -0,26 | 7,1% | -2,7% | 0,046% |

Per anno (composto) A: 2021 -6,9%, 2022 -36,4%, 2023 +31,3%, 2024 -17,1%. B: 2021 -19,0%, 2022 -53,0%, 2023 -32,1%, 2024 +23,9%.
Esame in vigore: A non passa (netto non positivo, anni 2021, 2022, 2024 negativi, t robusto -0,27, probabilita' 0,00, settimane efficaci 207). B idem (anni 2021-2023 negativi, t -0,57, settimane efficaci 260).
Correlazione con F5: A +0,03, B +0,19; con G1: A +0,00, B +0,12. Sharpe dopo F5: A -0,19 (t -0,38), B -0,65 (t -1,31). Beta verso Bitcoin: A +0,06, B -0,02.
Senza la settimana migliore: A -42,7%, B -77,0%. Spese e funding: vedi tabella.
Cancello 0: monete medie per lato A 10,6 lungo / 9,9 corto; B 10,3 lungo. Quota in comune con F5: A 0,27, B 0,29 (sotto 0,60, si prosegue); con l'inversione a 7 giorni senza condizione: A 0,69. Correlazione per rango fra r7 e volume: +0,42 (media delle settimane). Monete dell'universo con volume valido: 91,2 in media.

### Variante migliore e sensibilita'
La migliore e' A (composto -35,6%), ma e' negativa: non c'e' una variante da sostenere. Nessuna variante vicina e' stata provata (le regole non le ammettono).

### Anomalie e possibili errori di motore o dati
* Le settimane con meno di 8 monete per lato sono 31 per A e 30 per B, con minimo 0 (10 settimane senza posizioni in A, concentrate dal 4 gennaio 2021 a maggio 2022: 28 settimane con meno di 16 monete in tutto). Probabile causa: nel 2021-2022 poche monete hanno 35 giorni di volume finito, oppure il minimo di monete di `te.MIN_MONETE` dentro mezza universo azzera le liste. Non verificato oltre; non cambia il verdetto ma vale per i numeri del 2021. Il cancello «almeno 8» e' stato letto come descrittivo e non ha fermato la prova.

### Varianti non previste che proporrei (non eseguite)
Nessuna: la direzione A e' negativa e il segno opposto e' vietato dalle regole (sarebbe una prova nuova).

### Domande aperte
1. Il cancello «monete per lato almeno 8»: ferma la prova o e' descrittivo? L'ho letto come descrittivo; con 31 settimane sotto, per il 2021 la regola non e' soddisfatta.
2. Con «metà con numero dispari di monete»: la moneta di mezzo e' andata nella meta' bassa (non cambia i numeri in modo apprezzabile).
3. La quota in comune con G1 e' stata letta solo come correlazione delle serie (G1 non ha liste settimanali comparabili).

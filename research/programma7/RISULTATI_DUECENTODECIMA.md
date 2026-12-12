# Risultati della prova 210 (monete forti senza la folla del funding, solo acquisto, a settimana)

Eseguita il 12 dicembre 2026 da strategy-researcher. Solo periodo di sviluppo (lunedì 4 gennaio 2021 - 23 dicembre 2024, 208 settimane, ultima fino al 29 dicembre). Nessun dato dopo il 31 dicembre 2024.

### Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente** (A e B). Condizioni fallite: A 1, 6, 8; B 1, 6, 7, 8.
* **Cancello 0: «è il lato lungo di F5»** (quota nel lungo di F5 0,54 in A e 0,56 in B, sopra 0,50; correlazione per rango 0,71, sopra 0,70). A contro 207 A: correlazione 0,851 (soglia 0,85, superata di un millesimo): «è la 207 con un altro nome» per A.
* **A mercato fermo** (condizione 6): A media annua +0,223 (settimanale +0,0043), t robusto 0,63; B media annua +0,128, t robusto 0,29. Soglia: t almeno 2. Non soddisfatta.
* Miscela 75/25 con F5: A Sharpe 2,17 contro 2,10 di F5 (serve +0,10: manca), discesa -13,5% contro -26,7%; B Sharpe 1,93 (sotto F5).
* 2 varianti provate (A, B), registro `research/trials/duecentodecima.csv`.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTODECIMA.md` (commit 18102d2, 12 dicembre 2026). «Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima [...] Forza: rendimento composto degli ultimi 28 giorni; i forti sono il 40% più alto dell'universo del lunedì. [...] Lista: fra i forti, la metà con il funding più basso (circa 20 monete). Se le monete della lista sono meno di 8, la parte resta in contanti [...] Interruttore R (solo A) [...] B non ha interruttore. Solo acquisto della lista, pesi inverso della volatilità a 30 giorni, esposizione totale 100%, tetto 25% a moneta». Scala di tempo: settimanale (lunedì a lunedì), ordini limite con candele a 1 ora, funding vero, costi confermati.

### Implementazione (file, commit)
`research/programma7/duecentodecima.py` (non committato; commit di base 18102d2). Usa segnali, misure e motore della 207 (`segnali_mf`, `misure`, `centosettantaquattresima.conta`). Letture scelte: `risultati_duecentodecima/VERIFICA.md` (nessuna ambiguità che cambi i numeri). Il controllo dei buchi dell'archivio (dal 1° settembre 2026) ha segnalato 3 monete con giorni mancanti: fuori dal periodo di sviluppo, nessun effetto.

### Varianti provate
2 (A con interruttore di Bitcoin, B senza). Registro: `research/trials/duecentodecima.csv` (A, B; la riga di intestazione più 2). Nessuna variante fallita. Sensibilità descrittiva della miscela 90/10 e 60/40 in `risultati.json`.

### Risultati
Fonte: `risultati_duecentodecima/risultati.json`, `esame.json`; serie `settimane_A.csv.gz`, `settimane_B.csv.gz` (colonna `netto`, indice = giorni dall'epoca del lunedì).

| | settimane in mercato | rendimento composto | annuo composto | discesa più grande | Sharpe 52 | spese annue | funding annuo | costo medio per unità di giro |
|---|---|---|---|---|---|---|---|---|
| F5 (riferimento) | 208 | | +81,7% | -26,7% | 2,10 | | | |
| TS A | 111 | +116,9% | +21,4% | -69,9% | 0,62 | 1,5% | 6,0% | 0,046% |
| TS B | 201 | +35,5% | +7,9% | -85,1% | 0,52 | 2,2% | 1,7% | 0,041% |

Per anno composto (2021, 2022, 2023, 2024): F5 +217%, +37%, +33%, +88%; TS A +266%, -42%, +26%, -19%; TS B +179%, -81%, +121%, +16%; miscela A +251%, +12%, +37%, +63%; miscela B +245%, -11%, +59%, +80%.

Miscela 75% F5 + 25% TS: A annuo +72,5%, Sharpe 2,17, discesa -13,5%; B annuo +72,3%, Sharpe 1,93, discesa -22,7%. Sensibilità: 90/10 A Sharpe 2,22 (annuo +78,7%), B 2,17; 60/40 A Sharpe 1,81, B 1,49.
Guadagno medio a settimana con Bitcoin sopra +5% (52 settimane) / sotto -5% (40): F5 +0,89% / +2,90%; TS A +5,71% / -6,22%; miscela A +2,09% / +0,62%; TS B +10,50% / -12,62%; miscela B +3,29%.

Cancello 0: lunedì con R = 1: 57%. Monete in lista: mediana 20, minimo 8 (A e B). Quota delle monete nel lungo di F5 0,54 (A) e 0,56 (B), nel venduto 0,01; correlazione per rango con F5 0,71. Correlazione delle serie: con 207 A: A +0,851, B +0,650; con 184 A: A +0,623, B +0,649; con F5: A -0,084, B -0,024; con G1: A -0,045, B +0,006 (208 settimane comuni); beta su Bitcoin: A 0,50, B 0,97. Sharpe dopo F5: A 0,79 (t dell'intercetta 1,59), B 0,57 (1,14).

Esame in vigore (`asticella.esame`): TS A NON PROMETTENTE (anni non positivi 2022 e 2024; t robusto 1,09; probabilità 0,01); TS B NON PROMETTENTE (2022 negativo; t robusto 0,96; probabilità 0,003); miscela A NON PROMETTENTE (probabilità 0,61; t robusto 1,09 per la sola TS, il t della miscela in `esame.json`); miscela B NON PROMETTENTE (2022 negativo; t robusto 2,96; probabilità 0,45).

Condizioni di «promettente» (A / B): 1 Sharpe miscela almeno +0,10 su F5: no (+0,07) / no (-0,16); 2 discesa non più profonda: sì / sì; 3 guadagno con Bitcoin sopra +5% sale: sì / sì; 4 composto almeno 80% di F5: sì / sì; 5 correlazione con F5 sotto 0,3: sì (-0,08, -0,02: quasi nulla, non negativa in modo marcato) / sì; 6 mercato fermo: no / no; 7 miscela sopra F5 senza la settimana migliore di TS: sì (2,105 contro 2,070) / no (1,872 contro 2,070); 8 contro 207 A senza il funding della moneta: no (0,698 contro 0,707) / no (0,530 contro 0,707).

### Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe della miscela: A 75/25 (2,17); con 90/10 sale a 2,22, con 60/40 scende a 1,81. B è sotto F5 a ogni peso eccetto 90/10 (2,17). Nessuna variante vicina oltre A e B è stata provata.

### Mercato fermo
m = rendimento medio settimanale del perpetuo di Bitcoin al netto del funding sulle 208 settimane = +0,6%. TS − pos·m: A media +0,43% a settimana (+22,3% annuo), t robusto 0,63 (166 settimane efficaci), t semplice 0,71, esposizione media 0,53; B media +0,25% (+12,8% annuo), t robusto 0,29 (179 settimane efficaci), esposizione media 0,97. Solo B, descrittivo, nelle 90 settimane con Bitcoin sotto la media dei 100 giorni: media -0,43% a settimana, t semplice -0,37 (per A, quasi sempre a contanti in quelle settimane, la media è -0,007%: le sole spese di uscita).

### Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. Un avviso di numpy «All-NaN slice» nel codice della 207 (segnale B della 207, non usato qui): innocuo.
* La prima settimana di A ha rendimento 0 (R = 0). Il costo per unità di giro stampato come 0,0 nel json è 0,046% (A) e 0,041% (B).
* La lista a metà esatta cambia di al più una moneta per settimana (lettura 3 di VERIFICA.md); le settimane con lista di 7 o 8 monete decidono se si entra: non misurato il numero.

### Varianti non previste che proporrei (non eseguite)
Nessuna oltre al lato lungo di F5 con interruttore (già coperto dalla 207 A per correlazione 0,85): la prova non aggiunge informazione sopra la 207 A (Sharpe senza funding 0,698 contro 0,707).

### Domande aperte
1. Il cancello 0 dice «è il lato lungo di F5» (quota 0,54/0,56 e correlazione 0,71) e A è la 207 con un altro nome (0,851): la sessione principale vuole contarla come famiglia a parte (conto +2) o unirla alla 207 e al lato lungo di F5?
2. La condizione 8 («tolto il funding della moneta») è stata letta come Sharpe di netto più funding, cioè lordo meno spese, per TS e 207 A: conferma?
3. Per la lista «metà con funding più basso» ho usato «funding minore o uguale alla mediana dei forti» (include i pari merito): conferma o preferisce un taglio esatto?

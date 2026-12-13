# Risultati della prova 221 (le vendite per le tasse di fine anno e il rimbalzo di gennaio)

Regole `DUECENTOVENTUNESIMA.md` (commit 116bf4e). Codice `duecentoventunesima.py` (calcolo fatto sopra il commit 116bf4e, file non ancora committati). Solo periodo di sviluppo (fino al 31 dicembre 2024). Seme 221 (nessun caso: calcolo senza sorteggi).

### Riepilogo
Verdetto secondo l'esame scritto prima: **NO** (la condizione per «da misurare in avanti» non e' passata: falliscono la 1, la 2 e la 4; passano la 3 e il cancello 0). Con 4 eventi e' solo descrittivo. A (7 giorni, neutra): media netta -0,55%, positiva in 2 eventi su 4. B (14 giorni, neutra): media +7,96%, positiva in 2 su 4 (trainata dal 2023, +28%). C (solo perdenti, 14 giorni): media +23,2%, ma e' soprattutto mercato: meno il Bitcoin e' positiva in 3 eventi su 4.

### La prova come e' scritta (citata) e scala di tempo
«Ingresso all'apertura delle 05:00 UTC del 1 gennaio; si esce alle 05:00 UTC dell'8 gennaio (A) o del 15 gennaio (B, C). A: neutra, long il 20% con YTD piu' basso, short il 20% piu' alto, pesi inverso di sigma30, esposizione 100% per lato, 7 giorni, ordini a mercato. B: come A, 14 giorni. C: solo il lato long di B.» Condizione: «(1) A e B positivi in almeno 3 eventi su 4, (2) media netta degli eventi >= +2% per A e >= +3% per B sull'esposizione, (3) a mercato fermo la media di C meno il Bitcoin a pari esposizione e' positiva in 3 eventi su 4, (4) l'ordine dei lati non si inverte guardando metà dell'universo (le 50 piu' grandi), (5) cancello 0 passato». Scala di tempo: a eventi (4 eventi, uno all'anno), tenuta 7 o 14 giorni.

### Implementazione (file, commit)
`research/programma7/duecentoventunesima.py` (comandi `universo`, `prova`; `avanti` spento fino al 1 febbraio 2027); risultati in `research/programma7/risultati_duecentoventunesima/` (eventi_*.csv, operazioni_*.csv con indice il giorno dall'epoca e colonna `netto`, cancello0.json, risultati.json, VERIFICA.md con le letture). Commit di base 116bf4e; nulla committato. `python -m pytest tests/test_vault.py -q`: 4 passati.

### Varianti provate (numero totale, elenco, percorso del registro)
7 righe di varianti piu' il cancello 0 (8 righe): A, B, C, opposto_di_A (riferimento non giudicato), A50 e B50 (controllo 4, meta' universo), BTC_14g (riferimento condizione 3). Le giudicate sono 3 come da regole. Registro: `research/trials/duecentoventunesima.csv`.

### Risultati
Universo: 2021 = 60 monete (12 per lato; sopra il minimo 25), 2022 = 100, 2023 = 100, 2024 = 100 (20 per lato). Netto sul capitale con 100% per lato (spese e funding veri inclusi):

| evento | A (7g) | B (14g) | C (14g) | Bitcoin 14g | C - BTC | A50 | B50 |
|---|---|---|---|---|---|---|---|
| gen 2021 | -8,08% | -0,10% | +32,89% | +27,61% | +5,29% | -8,13% | +1,52% |
| gen 2022 | +2,52% | -1,23% | -8,65% | -8,54% | -0,11% | +5,10% | +1,12% |
| gen 2023 | +7,02% | +28,09% | +65,04% | +24,98% | +40,06% | +15,29% | +54,10% |
| gen 2024 | -3,67% | +5,10% | +3,63% | -0,34% | +3,98% | +1,89% | +15,15% |
| media | -0,55% | +7,96% | +23,23% | | | +3,54% | +17,97% |

Costo: spese 0,27-0,28% del capitale per A e B, 0,14% per C (andata e ritorno). Funding netto fra -0,4% e +0,3% per A e B; per C +2,9% (pagato) nel 2021 e +0,6% nel 2024. Valore orario peggiore durante la tenuta: A fino a -11,3% (2021), C fino a -18,1% (2022): lontano da una liquidazione a 100% per lato (il motore a ore non ha una liquidazione propria: non modellata, la scrivo).
Condizioni: 1 NO (A positivo 2 su 4, B 2 su 4); 2 NO (A -0,55% contro +2%; B +7,96% passerebbe i +3%); 3 SI (3 su 4); 4 NO (con le 50 piu' grandi A passa da -0,55% a +3,5%: il segno si inverte, sia sul netto sia su lungo-meno-corto); 5 SI.
Cancello 0: quota di monete di A dallo stesso lato di F5 = 25%, 15%, 22,5%, 20% (media 20,6%, a caso circa 25%); correlazione di rango YTD con -S7 di F5: -0,09, -0,01, +0,07, +0,10 (media +0,02); correlazione con il rendimento a 28 giorni: 0,58, 0,35, 0,46, 0,39 (media 0,447; nessun evento sopra 0,6): passa, non e' «momento gia' provato» per la soglia scritta (il 2021 si avvicina).
Riferimento non giudicato (opposto di A, momento fino a gennaio): +7,54%, -3,08%, -7,57%, +3,11% (media 0,0%; `eventi_opposto_di_A.csv`).
Sharpe su 365 giorni e discesa piu' grande: non calcolati, non hanno senso con 4 eventi indipendenti.

### Variante migliore e sua sensibilita' alle varianti vicine
Nessuna variante supera l'esame. La media piu' alta e' C (+23,2%), ma e' esposizione al mercato (C - BTC positiva ma dominata dal 2023, +40%; senza il 2023 la media C - BTC e' +3,0%). B ha media +8,0% di cui +28% in un solo evento (senza il 2023 la media e' +1,3%). Il passaggio da 100 a 50 monete cambia il segno di A: la sensibilita' e' alta.

### Anomalie e possibili errori di motore o dati
* Funding mancante (conta zero, come il pannello): ICPUSDT (lungo, 2022: l'archivio dei regolamenti parte il giorno 19236, cioe' dopo gennaio 2022), TLMUSDT_prima_del_2023-03-29 (lungo, 2022: regolamenti dal giorno 19417), BNXUSDT_prima_del_2023-02-22 (corto, 2023). Peso 5% ciascuno circa: effetto sul netto stimato sotto 0,05%. Sembra un buco dell'archivio dei regolamenti per le monete nuove, non verificato.
* IMXUSDT, BLZUSDT, TRBUSDT nel 2024: 84 regolamenti in 14 giorni (ogni 4 ore): contati cosi'.
* Nel 2021 l'universo ha solo 60 monete, ma ha 24 posizioni; i 4 eventi hanno il Bitcoin fra i corti nel 2021 (peso 15%).
* Nessun errore di motore trovato; il motore settimanale non e' usabile per un evento orario: codice nuovo (vedi VERIFICA.md).

### Varianti non previste che proporrei (non eseguite)
Nessuna da eseguire adesso. Solo se si volesse capire il 2023: sostituire il rango YTD con il rango dopo aver tolto il beta sul Bitcoin; non e' una variante prevista.

### Domande aperte
1. Le regole non dicono a quale F5 confrontare il 1 gennaio (che non e' lunedi'): ho usato la settimana che lo contiene; il risultato del cancello non cambia verdetto.
2. Ordine dei lati (condizione 4) e «sull'esposizione» (condizione 2): scelte due letture ciascuna, il verdetto e' lo stesso (NO).
3. Il funding dei 3 casi senza regolamenti e' zero per scelta del pannello: va bene?
4. Misura in avanti di gennaio 2027: il codice c'e' (`avanti`) ma non e' stato provato sul pannello intero (non si legge il periodo chiuso).

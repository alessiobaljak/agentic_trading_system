# Risultati prova 208 (HR): la capitolazione dei minatori e la ripresa, Bitcoin solo in acquisto

### Riepilogo
Promettente: **NO** (A e B). Cancello 0 superato (7 segnali; A 90 settimane e 5 operazioni, B 86 settimane e 4). Delle 7 condizioni, passano la 2, la 3 e la 5; falliscono 1, 4, 6 e 7. A mercato fermo la parte nuova ha media +0,000001 a settimana (A) e +0,00031 (B), t robusto 0,00 e 0,09 (soglia 2). Varianti provate: 2 (A, B), piu' F5 di riferimento e le due miscele registrate. Nessun dato dopo il 31 dicembre 2024 letto.

### La prova come e' scritta e scala di tempo
`research/programma7/DUECENTOTTESIMA.md` (commit 18102d2): M30 contro M60 della potenza di calcolo della rete (blockchain.com); ripresa dopo almeno 7 giorni di capitolazione; A compra Bitcoin il primo lunedi' dopo il segnale, B con conferma del prezzo (chiusura sopra la media a 10 giorni, fino a 4 lunedi'); uscita al primo lunedi' con M30 sotto M60 o dopo 26 settimane; miscela 75% F5 e 25% HR ribilanciata ogni lunedi'. Scala: settimanale (lunedi' - domenica), 208 settimane dal 2021-01-04 al 2024-12-23. Letture scelte: `risultati_duecentottesima/VERIFICA.md`.

### Implementazione
`research/programma7/duecentottesima.py` (commit di partenza 18102d2, non committato). Dati: `research/data/hash_rate/hash_rate_2026-12-12.json` (non in git), SHA-256 `01f5fb2875f189049015959bf4a3053fef11d0018d3bdff548d297ba1ed2e5a5`. Giorni mancanti dal 1 novembre 2020: 0. Seme 208.

### Varianti provate
2 (A, B) piu' 3 righe di misura (F5, miscela A, miscela B) e le due serie sole: 5 righe in `research/trials/duecentottesima.csv`.

### Risultati (208 settimane; rendimento composto, annuo composto, discesa, Sharpe su 52 settimane)
| serie | composto | annuo | discesa | Sharpe | rialzo oltre +5% | ribasso oltre -5% |
|---|---|---|---|---|---|---|
| F5 | +982% | +81,4% | -26,7% | 2,10 | +0,89% | +2,90% |
| miscela A | +596% | +62,4% | -20,4% | 2,11 | +1,77% | +1,03% |
| miscela B | +603% | +62,8% | -20,4% | 2,12 | +1,77% | +1,09% |
| HR A sola | +29% | +6,5% | -52,5% | 0,35 | | |
| HR B sola | +35% | +7,8% | -48,9% | 0,39 | | |
Sensibilita' (annuo, Sharpe, discesa): quota 10%: A 74%, 2,14, -24,2%; B 74%, 2,14, -24,2%. Quota 40%: A 51%, 1,90, -18,9%; B 52%, 1,92, -18,9%.
Anni (composto) F5: 2021 +217%, 2022 +37%, 2023 +33%, 2024 +88%. Miscela A: +146%, +17%, +38%, +75%. Miscela B: +145%, +19%, +38%, +75%. HR A: +3%, -32%, +40%, +33%. HR B: +0,4%, -27%, +40%, +33% (2022 negativo in HR da sola).
Costo medio: 0,12% per operazione (apertura e chiusura, 0,06% ciascuna); 5 operazioni in A, 4 in B.
Esame in vigore, HR da sola: A NON PROMETTENTE (anno 2022 negativo, t robusto 0,74, probabilita' 0,00); B NON PROMETTENTE (t 0,80, probabilita' 0,00). Miscela: A t 3,41 probabilita' 0,57; B t 3,43 probabilita' 0,57; entrambe NON PROMETTENTI (probabilita' sotto 0,80).
Correlazione di HR con F5: A -0,04, B -0,04; con G1: -0,08 e -0,08; con la 184 A: 0,27 e 0,27. Beta verso Bitcoin: A 0,39, B 0,38. Quota delle settimane in posizione che sono anche della 205 B: A 64%, B 67% (sotto il 90%: il test completo e' fatto).
Condizioni (A e B uguali): 1 no (Sharpe +0,01 e +0,02 sopra F5, serve 0,10); 2 si (discesa -20,4% contro -26,7%); 3 si; 4 no (annuo al 77% di F5, serve 80%); 5 si; 6 no; 7 no (senza la settimana migliore la miscela ha Sharpe 2,06 e 2,07 contro 2,09 di F5).
Mercato fermo (condizione 6): m medio di Bitcoin netto di funding = +0,584% a settimana su 208 settimane; HR meno pos*m: media A +0,0001%, B +0,031%; t robusto A 0,00, B 0,09; settimane efficaci 227 e 226.

### Variante migliore e sensibilita'
Nessuna passa. B e A differiscono di poco (B: 4 operazioni contro 5, Sharpe +0,03). Il risultato non dipende dalla variante ma dalla quota: con il 10% la miscela perde meno annuo (74%) e ha Sharpe 2,14.

### Anomalie e possibili errori
Nessun errore di motore o dati. Nota: la media a mercato fermo di A e' quasi esattamente zero (+0,000001): il guadagno medio nelle settimane in posizione (0,584%) coincide con m (0,584%) a meno di tre cifre; ho controllato l'aritmetica (media HR 0,2527% = 0,584% x 90/208), e' una coincidenza. Il segnale e' sbilanciato: il guadagno viene dalle due posizioni da 26 settimane (agosto 2021, gennaio 2023) e da quella del 2024, mentre quella del 2022 perde.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Lettura 3 (VERIFICA.md): se M30 e' gia' sotto M60 al lunedi' d'ingresso il segnale decade (A: 2022-07-04 e 2024-06-17 senza ingresso). La lettura alternativa (entrare comunque per una settimana) aggiungerebbe 2 operazioni brevi. Non cambia l'esito (nessuna condizione e' vicina), ma e' una scelta mia.
2. Costi: ho usato 0,05% + 0,01% (a mercato) come la 205, non lo 0,02% a limite; con il limite il costo medio scenderebbe, senza cambiare l'esito.

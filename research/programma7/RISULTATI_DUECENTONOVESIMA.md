# Risultati della prova 209 (VG: Bitcoin ed Ether in acquisto con la quantita' dalla volatilita'), 12 dicembre 2026

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente** (A e B). Falliscono la condizione 1 (Sharpe +0,07 sopra F5, serve +0,10) e la 6 (a mercato fermo: media quasi zero, t 0,03 per A e -0,10 per B). Passano 2, 3, 4, 5, 7. Esame in vigore sulla miscela: probabilita 0,61 (soglia 0,80); su VG da sola: anno 2022 non positivo e t robusto 1,23 (A) e 1,10 (B). Solo sviluppo (2021-01-04 .. 2024-12-23, 208 settimane).

### La prova come e' scritta e scala di tempo
Regole `research/programma7/DUECENTONOVESIMA.md` (commit 18102d2): paniere 50% BTC 50% ETH; e = min(1, S/sigma), minimo 0,25; A finestra 30 giorni, B 7; S = mediana storica di sigma; nessuna leva; tocco solo se e cambia di 0,10 o piu; miscela 75% F5 + 25% VG. Scala: settimanale (lunedi-domenica).

### Implementazione
`research/programma7/duecentonovesima.py` (commit di base al lancio: vedi colonna commit del registro; file non committati). Verifica e letture: `risultati_duecentonovesima/VERIFICA.md`.

### Varianti provate
3 voci per lancio (F5 riferimento, A, B); 2 varianti vere (A, B). Il file `research/trials/duecentonovesima.csv` ha **6 righe di dati perche il programma e stato lanciato due volte**: il primo lancio aveva un errore solo nel conto descrittivo del cancello 0 (quota in comune con la 205 B, 0,0 per aver usato la miscela al posto della quota); le misure registrate sono identiche. Valgono le ultime tre righe. Registro: `research/trials/duecentonovesima.csv`.

### Risultati (sviluppo, 208 settimane; annuo composto, Sharpe su 52 settimane, discesa piu grande)
| serie | annuo | Sharpe | discesa | guad. medio sett. BTC > +5% | esame (probabilita, t) |
|---|---|---|---|---|---|
| F5 | +81,4% | 2,10 | -26,7% | +0,89% | |
| miscela A (75/25) | +71,1% | 2,17 | -15,2% | +3,20% | 0,61, t 3,51 |
| miscela B | +69,6% | 2,17 | -14,6% | +3,17% | 0,61, t 3,47 |
| VG A da sola | +20,9% | 0,62 | | | t robusto 1,23, 2022 non positivo |
| VG B da sola | +16,3% | 0,55 | | | t robusto 1,10, 2022 non positivo |
| VG con quantita fissa = media di A | +19,1% | 0,60 | | | |
Sensibilita miscela 90/10: A Sharpe 2,21, annuo 77,8%; B 2,21, 77,2%. Miscela 60/40: A 1,85, 63,0%; B 1,83, 60,7%.
A mercato fermo (VG - e*m, m = media settimanale del paniere, tutte le settimane): A media +0,015% a settimana, t robusto 0,03; B media -0,054%, t -0,10 (condizione 6 non soddisfatta). Il guadagno vero della quantita variabile (A contro fissa): Sharpe 0,62 contro 0,60. Costi: spese 0,06% sul valore scambiato; A tocca la quantita 18 volte, B 74.
Cancello 0: (1) e media 0,95 (A) e 0,91 (B); e = 1 nel 46%, 54%, 100%, 81% delle settimane (A, 2021-2024), e minima 0,25 mai raggiunta: la regola nel 2023 non fa nulla (e sempre 1). (2) correlazione per rango fra e e la tendenza di Bitcoin 0,21 (A), 0,04 (B); settimane in comune con la 205 B 43% (sotto 90%). (3) correlazione di VG con F5: -0,06 (A), -0,10 (B). Altre: con G1 0,30, con la 184 A 0,64/0,63, beta verso Bitcoin 0,88/0,87. Conto senza la settimana migliore di VG: Sharpe miscela 2,13 contro F5 2,11 (condizione 7 passata di poco).
Per anno composto della miscela A: 2021 +187%, 2022 +2,7%, 2023 +52%, 2024 +91% (F5: 217%, 36,5%, 33,5%, 87,6%).

### Variante migliore e sensibilita
A e B sono praticamente uguali (differenza di Sharpe < 0,01 sulle miscele); A leggermente meglio da sola. La miscela abbassa la discesa (da -26,7% a -15%) ma perde 10 punti di annuo; il guadagno di Sharpe sale con meno quota (90/10: +0,11). Il guadagno nei rialzi viene dal rialzo di Bitcoin (beta 0,88): a mercato fermo non c'e nulla.

### Anomalie e possibili errori
Nessun errore di motore o dati. Primo lancio con errore solo nel conto descrittivo (vedi sopra). Dati: nessuno dopo il 31 dicembre 2024 usato; `controlla_serie` passata.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte e letture scelte
1. Costo: 0,05% a mercato + scarto 0,01% come la 205 (le regole citano anche il limite a 0,02% «come la 56»); con il limite il costo sarebbe piu basso, il risultato resta lontano dalle soglie.
2. Costo di ribilancio 50/50 fra due lunedi senza tocco: non contato (trascurabile).
3. «Quota in comune con la 205 B»: letta come coincidenza fra «e sopra la sua mediana» e «205 B lunga».
4. Mercato fermo: m e una media unica su tutte le 208 settimane (non scorrevole); t con Newey e West a 4 ritardi.
5. Condizione 7: settimana migliore di VG tolta sia da miscela sia da F5, confronto con Sharpe strettamente maggiore.
6. Altre letture in VERIFICA.md.
File: `risultati_duecentonovesima/settimane_A.csv.gz`, `settimane_B.csv.gz` (miscele, colonna `netto`, indice giorni dall'epoca), `settimane_VG_A/B.csv.gz`, `risultati.json`, `esame.json`.

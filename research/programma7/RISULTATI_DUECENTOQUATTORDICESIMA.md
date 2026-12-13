# Risultati prova 214 (FM): il momento dei fattori

### Riepilogo
NON PROMETTENTE per A, B e C. Nessuna delle tre passa le condizioni (1), (2) e (4) (per C anche la condizione «a mercato fermo»). Solo periodo di sviluppo, 180 settimane uguali per tutte (lunedì 5 luglio 2021 [giorno 18827] fino all'ultima settimana finita entro il 31 dicembre 2024). Sono state provate 3 varianti previste, più 3 riferimenti (F5 ricalcolata, 24 fattori sempre col segno +, sempre col segno −) e i 200 giri con segni a caso. La credibilità non la giudico io.

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOQUATTORDICESIMA.md` (commit 0894470; periodo giudicato chiuso prima del calcolo dalla sessione principale, opzione b). 24 fattori fissi senza funding, portafoglio per fattore: 20% alto contro 20% basso, pesi inverso di σ30; segno di ogni fattore = segno della media delle ultime L settimane; A L=8, B L=26, C = parte lunga di A a somma 1. Scala di tempo: settimanale (lunedì a lunedì), ordini limite con candele a 1 ora; costi 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre (`b.conta` come la 213).

### Implementazione
`research/programma7/duecentoquattordicesima.py` (non committato; commit di base letto dal motore: vedi colonna commit di `research/trials/duecentoquattordicesima.csv`). Seme 214 (giri 214+i). Un processore. `python -m pytest tests/test_vault.py -q`: 4 passati.

### Varianti provate
3 previste (A, B, C) + riferimenti F5, sempre_piu, sempre_meno + controlli_segni_a_caso: 7 righe in `research/trials/duecentoquattordicesima.csv`. Nessuna variante non prevista. Nessuna fallita.

### Risultati (180 settimane; anni 2021 parziale da luglio)
| | composto | annuo | discesa | Sharpe 52 | spese/anno | funding/anno | giro | senza sett. migliore |
|---|---|---|---|---|---|---|---|---|
| F5 | +300,9% | +49,6% | -26,7% | 1,70 | 3,1% | -17,9% (incassato) | 1,39 | +256% |
| A | -2,5% | -0,7% | -48,9% | 0,15 | 3,7% | 1,2% | 1,69 | -15% |
| B | -54,1% | -20,2% | -70,8% | -0,59 | 3,4% | 2,3% | 1,60 | -59% |
| C | -8,8% | -2,6% | -82,0% | 0,36 | 1,9% | 5,7% | 0,87 | -32% |
| sempre + | -48,9% | -17,7% | -61,9% | -0,44 | | | | |
| sempre − | +7,5% | +2,1% | -43,5% | 0,23 | | | | |
Costo medio per unità di giro: 0,04% in tutte. Per anno (2021, 2022, 2023, 2024): F5 +17,3 / +36,5 / +33,5 / +87,6; A -5,4 / +19,9 / +24,4 / -30,9; B +11,2 / +31,9 / -38,0 / -49,6; C +86,7 / -77,0 / +136,8 / -10,4.
Esame in vigore (t robusto, probabilità): A t 0,32, B t -1,04, C t 0,62, tutti non promettenti, probabilità 0,00; F5 t 2,73 e probabilità 0,32 (non promettente su queste 180 settimane).
Cancello 0 (passato da tutte e tre): stesso lato di F5: A 24,8%, B 23,9%, C 25,6% (fra le monete in comune 47-48%); correlazione di rango col segnale di F5: A -0,05, B -0,08, C -0,04 (dentro -0,3..+0,5); monete per lato A 49,8 / 48,8, B 51,4 / 47,2, C 49,8 solo lungo; giro medio peso F5 1,39 contro A 1,66, B 1,58, C 0,86 (conto vero sopra); cambi di segno a settimana su 24: A 3,5, B 2,2 (non portafoglio fisso). Lordo medio A 1,95, B 1,92.
Miscela 75% F5 + 25% variante: A Sharpe 1,59, discesa -19,4%; B 1,41, -18,1%; C 1,61, -17,2% (F5 sola 1,70, -26,7%): nessuna arriva a F5+0,10, (2) = no per tutte.
Correlazione settimanale con F5: A 0,03, B -0,10, C -0,19. Con 184 (A, B): A 0,08, 0,08; B 0,07, -0,10; C 0,75, 0,07. Con 207 (A, B): A 0,06, 0,10; B 0,33, 0,24; C 0,70, 0,73 (C è una posizione lunga, segue il mercato). Riferimenti sempre+/sempre−: correlazione con F5 0,14 / -0,14.
Controlli contro il caso (200 giri, segni a caso): corpo intero (A e B stesso insieme): media -0,15, mediana -0,14, 95° percentile 0,72, massimo 1,05; percentile di A 71, di B 22 (21,5). Solo lungo (C): media 0,28, 95° percentile 0,46, massimo 0,55; percentile di C 78.
C a mercato fermo: C meno Bitcoin media -0,34% a settimana, t robusto -0,67; termine costante -0,46% a settimana, t robusto -0,95, beta su Bitcoin 1,14.

### Variante migliore e sensibilità
Per Sharpe fra le tre: C (0,36), ma sotto il 95° percentile dei suoi controlli e con -82% di discesa; per rendimento A (-2,5%). Nessuna è promettente. A e B (stessa regola, L diverso) hanno segno e anni diversi: nessuna stabilità fra L=8 e L=26 (A -0,7%, B -20% l'anno).

### Condizioni (sì/no)
A: (1) no (Sharpe 0,15, esame no) (2) no (3) sì (0,03) (4) no (5) sì. B: (1) no (2) no (3) sì (4) no (5) sì. C: (1) no (2) no (4) no (5) sì; mercato fermo media no, termine costante no.

### Anomalie e possibili errori di motore o dati
Nessun errore di motore o dati visto. Il 4 e l'11 gennaio 2021 hanno 27 e 29 monete (saltati, scritti). In B la prima settimana giudicata non ha i segni della settimana prima: i cambi di segno di B si contano su 179 settimane. F5 sulle 180 settimane ha Sharpe 1,70, non 2,1 come sulle 208 della 213 (periodo più corto, parte da luglio 2021).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna sul calcolo. Nota per il revisore: la scelta (b) del periodo è stata fatta prima del calcolo.

### Letture delle regole scelte (oltre a quelle di VERIFICA.md)
- Finestra di apprendimento: le L settimane subito prima, tutte con almeno 30 monete; qualunque fattore senza portafoglio in una settimana è escluso da quella media.
- Il «massimo/minimo dei 90 giorni» usa massimi e minimi giornalieri; asimmetria non corretta per il campione; finestre con meno dell'80% dei dati: fattore mancante; beta, correlazione e volatilità propria con almeno 72 coppie su 90; volatilità propria con residuo del beta (con costante).
- Fattore 15: media del volume a 7 giorni diviso media a 30. Fattore 21: minimo del rapporto chiusura su massimo corrente degli ultimi 30 giorni. Fattore 24: log dei giorni dalla prima candela con tetto 1.095.
- Fattori «in gioco» = quelli con segno diverso da 0; moneta fuori da un fattore vale 0 in quel fattore.
- Tutte le serie (anche F5) partono piatte alla prima settimana giudicata (pesi zero prima), così i costi di apertura sono uguali.
- Condizione (1) come in VERIFICA.md (Sharpe ≥ 0,80 e esito in vigore promettente).
- Correlazione con 184 e 207: sulle sole settimane in comune (settimane_A/B di quelle prove).
Risultati completi: `research/programma7/risultati_duecentoquattordicesima/` (risultati.json, cancello0.json, controlli.json, esame.json, settimane_riferimento/A/B/C/sempre_piu/sempre_meno, segni_fattori_A_B.npz).

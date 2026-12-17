# Risultati prova 238 (F5 decisa ogni 2 o ogni 4 lunedì)

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente** (A, B, C: nessuna passa le condizioni 1, 3, 4, 5, 6; solo C passa la 2 sulle spese). Solo sviluppo: 208 settimane, 4 gen 2021 - settimane finite entro il 31 dic 2024. Tenere più a lungo risparmia spese ma perde più guadagno di quanto risparmia. Il lordo per settimana di tenuta si spegne già dalla 2ª settimana: **«segnale veloce: il lunedì conta»** (scritto come previsto dalle regole); la voce si chiude.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOTRENTOTTESIMA.md` (commit 44ef758). A: decisione ogni 2 lunedì, segnale funding a 7 giorni; B: ogni 2 lunedì, segnale a 14 giorni; C: ogni 4 lunedì, segnale a 28 giorni; stessa banda 20/40, inverso della volatilità a 30 giorni, banda aggiornata solo nei lunedì di decisione, pesi tenuti negli altri; fasi a pesi uguali (A, B due fasi; C quattro). Scala settimanale (lunedì a lunedì), ordini limite con candele a 1 ora, esposizione 200% (ogni lato 100%), costi del motore ufficiale.

## Implementazione (file, commit)
`research/programma7/duecentotrentottesima.py` (motore `centosettantaquattresima.conta`, come 186/206/212; contesto da `duecentododicesima.prepara()`). Non committato; commit di base = HEAD al calcolo (colonna commit del registro). Nessun elemento casuale; seme 238 solo nel registro. Controllo: `pesi_banda` su tutte le righe con il segnale a 7 giorni dà esattamente i pesi di F5. Dati controllati con `buchi_archivio` (3 monete con giorni mancanti, non riempiti: dal 2026-09-01, fuori dal periodo di sviluppo).

## Varianti provate
4 righe nel registro (F5 ricalcolata, A, B, C), nessuna fallita; le fasi sono nelle misure, non varianti. Registro: `research/trials/duecentotrentottesima.csv`. Nessun rimescolamento (non previsto). Serie: `research/programma7/risultati_duecentotrentottesima/settimane_{F5,A,B,C}.csv.gz` e `settimane_<X>_fase<n>.csv.gz` (indice in giorni dall'epoca, colonna `netto`, `vault.controlla_serie` passato).

## Risultati (208 settimane)
| | F5 | A | B | C |
|---|---|---|---|---|
| composto totale | +982% | +486% | +306% | +74% |
| annuo composto | 81,7% | 55,9% | 42,1% | 14,9% |
| discesa a fine settimana | -26,7% | -31,2% | -38,8% | -37,0% |
| Sharpe 52 sett. | 2,10 | 1,78 | 1,34 | 0,63 |
| volatilità annua | 30,8% | 27,0% | 29,3% | 28,3% |
| spese annue (200%) | 3,14% | 2,20% | 2,16% | 1,52% |
| funding incassato annuo | 20,4% | 18,1% | 17,3% | 14,0% |
| giro medio sett. (conto) | 1,39 | 0,99 | 0,90 | 0,64 |
Composto per anno 2021/22/23/24: F5 +217/+37/+34/+88%; A +141/+15/+36/+56%; B +104/+8/+35/+38%; C +18/+14/+28/+1%.
Differenza con F5 settimana per settimana: A media -0,32 punti, t robusto -1,57; B -0,48, t -2,37; C -0,90, t -3,22. Per anno (composto, punti): A -75/-22/+2/-32; B -113/-29/+1/-50; C -198/-23/-5/-87.
Fasi (Sharpe; composto): A 1,84 (+841%) e 1,05 (+217%); B 1,60 (+532%) e 0,88 (+147%); C 0,23, 0,64, 1,05, 0,20 (composto +9%, +85%, +224%, -1%). La fase conta molto: la fortuna della fase è grande.
Esame in vigore (probabilità che non sia fortuna, soglia 0,80): A 0,38 (t 2,90); B 0,12 (t 2,46); C 0,00 (t 1,37); F5 da sola 0,58.
Cancello 0: giro dei pesi su F5 A 0,63, B 0,56, C 0,32 (sotto 0,9: passa); giro del conto 0,71/0,65/0,46; correlazione dei rendimenti con F5 0,79/0,68/0,49 (sotto 0,99: passa). Nei lunedì senza decisione, quota delle monete sullo stesso lato di F5 e correlazione per rango del segnale tenuto con quello di F5: A a 7 giorni 0,70 e 0,58; B a 7 giorni 0,64 e 0,56; C a 7/14/21 giorni 0,58/0,50/0,46 e 0,50/0,41/0,36 (nei lunedì di decisione: A 0,94/1,00; B 0,81/0,85; C 0,69/0,70).
Lordo per settimana di tenuta (punti % a settimana; prezzo + funding incassato; F5 sulle stesse settimane): A 1ª 0,82+0,40 (F5 0,91+0,39), 2ª 0,42+0,30 (F5 0,85+0,39); B 1ª 0,67+0,38, 2ª 0,27+0,29; C 1ª 0,57+0,35, 2ª -0,12+0,28, 3ª -0,12+0,24, 4ª 0,08+0,21 (F5 0,82-0,91+0,39). Il prezzo si spegne dopo la 1ª settimana; il funding scende ma resta positivo.
Condizioni «promettente»: (1) Sharpe e composto non sotto F5: no, tutte; (2) spese meno 1,5 punti: A -0,94 no, B -0,98 no, C -1,62 sì; (3) discesa entro 2 punti: no, tutte; (4) differenza non negativa 3 anni su 4: no (1 su 4 per A e B, solo il 2023; 0 su 4 per C); (5) tutte le fasi sopra il 90% dello Sharpe di F5: no; (6) esame come F5 da sola: no (alternativa compagne 80/20 con la variante: no, tutte).

## Variante migliore e sensibilità
Nessuna migliore di F5. Fra le varianti la migliore è A (Sharpe 1,78), poi B, poi C: più si allunga la tenuta, peggio va, in modo regolare (Sharpe 2,10 → 1,78 → 1,34 → 0,63), non per una scelta fortunata di parametri. Una sola fase di A (1,84) è vicina a F5, l'altra (1,05) no: la differenza fra fasi supera quella fra A e F5.

## Anomalie e possibili errori di motore o dati
1. Il file di controllo `risultati_controllo_parita/settimane_F5.csv.gz` (a mercato) coincide con il motore su 192 settimane su 208; in **16 settimane consecutive (27 feb - 12 giu 2023)** lordo e funding differiscono (lordo fino a 0,63 punti, funding fino a 0,018 punti): si vede un cambio di monete in quel periodo. Non indagato né corretto. La F5 usata qui è quella del motore (uguale cifra per cifra a quella della prova 212), come dicono le regole.
2. Le varianti pagano l'ingresso da zero a gennaio 2021; F5 (stato avviato prima del 2021) no: effetto sulle spese di poche centesimi di punto sul periodo, trascurabile rispetto alle differenze trovate.
Nessun errore di motore trovato.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte. Il risultato dice che il segnale è veloce; l'idea opposta (decisione più frequente, a metà settimana) è già coperta dalla prova 188 (giorni diversi) e dalla 57 (ogni giorno), quindi non la propongo come nuova.

## Domande aperte e letture delle regole scelte
Chiuso prima del calcolo (nessuna cambia l'esito, distanze grandi dalle soglie):
1. Fasi: «dal primo lunedì» letto come il lunedì 4 gen 2021 per la fase 0; la fase p decide la prima volta p lunedì dopo; **prima della sua prima decisione la fase non ha posizioni** (fino a 3 settimane a zero per C, 1 per A e B, perché il conto resta diviso in parti uguali). Alternativa (tutte le fasi decidono a gennaio con una prima tenuta più corta) non provata.
2. Stato della banda delle varianti: parte vuoto alla prima decisione (F5 di confronto ha lo stato avviato prima del 2021).
3. «Il segnale a 14/28 giorni»: `funding_n` identica a `funding_7` (cumulato, differenza, arrotondata a 12 decimali) con 14 e 28 giornate.
4. Cancello 0 (1): giro misurato sui pesi (somma |Δpeso| medio a settimana, media delle fasi) e anche dal conto; (2) quota stesso lato = fra le monete tenute, quota con lo stesso segno nei pesi di F5 quel lunedì; correlazione di rango fra il segnale della decisione (a 7, 14 o 28 giorni) e il segnale a 7 giorni di F5 nel lunedì, sulle monete dell'universo con segnale finito; media su settimane e fasi.
5. Condizione 1 «non sotto»: >=; condizione 2: spese di F5 meno spese della variante >= 1,5 punti a 200%; condizione 3: discesa >= discesa F5 - 2 punti; condizione 4: differenza composta dell'anno >= 0; condizione 5: Sharpe di ogni fase > 90% di F5.
6. Condizione 6 letta come: esito dell'esame in vigore uguale a quello di F5 da sola oppure probabilità non inferiore; in alternativa (descrittivo) miscela 80% F5 + 20% variante contro F5 e contro 80% F5 + 20% Bitcoin (senza costi di ribilancio) con le regole della prova 224 (Sharpe sopra entrambe, discesa non oltre 5 punti): in entrambi i modi «no» per tutte. La lettura della regola delle compagne per una variante di F5 resta ambigua: se ne vuole un'altra, la riprendo.
7. Lordo per settimana di tenuta: «prezzo» = colonna `lordo` del motore (senza funding); il funding incassato è riportato a parte. Nelle settimane con meno decisioni passate si usa solo ciò che c'è (n nel file `lordo_per_settimana_di_tenuta.json`).
Domande aperte: nessuna che cambi l'esito.

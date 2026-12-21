# Risultati della prova 286 (funding e tendenza in un solo punteggio) — 21 dicembre 2026

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente per entrambe le strategie**. Il cancello 0 lascia passare tutte e 4 le varianti (la più vicina alla soglia: F5 w 0,75, comprati 84,7%). Nessuna variante batte la base senza filtro nei punti 1, 2 e 3; solo F5 w 0,75 rispetta il punto 4 (discesa). L'esame in vigore dà non promettente (G1 w 0,75: probabilità 0,44, t 2,22, 2023 negativo; F5 w 0,75: probabilità 0,30, t 2,11). Contro T1_s (la versione nel paper) tutte e 4 perdono su rendimento, Sharpe e discesa. Periodo di sviluppo, fino al 29 dicembre 2024 (ultimo giorno intero); il periodo chiuso non è stato aperto.

## La prova come è scritta e scala di tempo
Regole `research/programma7/DUECENTOTTANTASEIESIMA.md`, sezione «Chiuso prima del calcolo» (commit f10a114), verifica `verifica_duecentottantaseiesima.md`. «P = w · (1 − rango_funding) + (1 − w) · rango_D», w 0,5 o 0,75, G1 e F5 al 300% con stop, quinto con entrata al 20% e uscita al 40%. Scala: G1 giornaliera con candele a 1 ora; F5 settimanale con candele a 1 ora. Costi del motore ufficiale (0,05% a mercato, 0,02% a limite, scarto 0,01% o 0,02%, funding vero). Seme 0 (nessuna parte casuale).

## Implementazione (file, commit)
`research/programma7/duecentottantaseiesima.py` (motore e misure importati da 257, 275, 278 senza toccarli). Commit del repo al momento del calcolo: 131a1d4 (il file della prova non era ancora committato: lo committa la sessione principale). Risultati in `research/programma7/risultati_duecentottantaseiesima/` (log.txt, controlli.json, cancello0.json, scelta_2021.json, tabella_varianti.json, esame.json, esame_con_2_per_strategia_non_ufficiale.json, base_*_286.csv.gz). Serie giornaliere (giorno, rendimento, capitale_fine_giorno): `giorni_G1_w0_5.csv.gz`, `giorni_G1_w0_75.csv.gz`, `giorni_F5_w0_5.csv.gz`, `giorni_F5_w0_75.csv.gz` (il punto nel nome è sostituito da «_» perché l'identificativo del registro non ammette il punto).
Controlli di partenza, tutti passati: w = 1 ridà G1 e F5 esatti (uguaglianza esatta); basi contro la 257 (differenza finale 0 per entrambe, stop di F5 uguali); T1_s ricalcolato contro i file salvati (differenza massima 7e-15 per G1, 1,4e-14 per F5); il segno di D coincide con quello di T1 sul 99,9% delle letture.

## Varianti provate
4 (G1 w 0,5; G1 w 0,75; F5 w 0,5; F5 w 0,75), nessuna fermata dal cancello, nessuna in errore. Registro: `research/trials/duecentottantaseiesima.csv`. Il file ha righe doppie perché il programma è stato lanciato tre volte (la prima volta si è fermato per un nome di variante con il punto, la seconda è scaduto il tempo durante l'esame, la terza è completa e vale); i risultati sono identici e deterministici, le righe non sono state toccate.

## Risultati
Cancello 0 (quota sullo stesso lato della base, comprati / venduti; correlazione per rango; monete medie per lato):
G1 w0,5 61,5% / 64,3%, 0,715, 27,2/25,4; G1 w0,75 83,3% / 84,6%, 0,951, 26,7/26,5; F5 w0,5 63,3% / 62,2%, 0,716, 25,2/24,4; F5 w0,75 84,7% / 82,5%, 0,951, 25,5/25,0. Tutte passano (soglia 85%).
Scelta sul 2021: G1 w 0,75 (2021 +279% contro +186%); F5 w 0,75 (+147% contro +14%). Base 2021: G1 +336%, F5 +415%.

Rendimento = composto 2021-2024 (all'anno tra parentesi); Sharpe e perdite sul 2022-2024; discesa oraria 2021-2024; costo in punti l'anno.
| | rend. 2021-24 | 2022-24 | Sharpe 22-24 | discesa | anni 2021/22/23/24 | perdite | costo | stop | senza 5 migliori sett. |
|---|---|---|---|---|---|---|---|---|---|
| G1 base | +1.610% (103%) | +292% | 1,46 | -45,9% | +336/+50/+7/+144 | -6,47 | 0,096 | 1 | +86% |
| G1 T1_s | +6.197% (182%) | +954% | 1,91 | -36,2% | +498/+90/+62/+242 | -8,09 | 0,242 | 1 | +246% |
| G1 w0,5 | +532% (59%) | +121% | 0,90 | -54,2% | +186/+27/-36/+171 | -6,92 | 0,120 | 2 | -14% |
| G1 w0,75 (scelta) | +985% (82%) | +186% | 1,17 | -51,4% | +279/+48/-31/+179 | -6,51 | 0,100 | 1 | +27% |
| F5 base | +2.821% (134%) | +467% | 1,83 | -43,0% | +415/+58/+50/+139 | -6,38 | 0,049 | 2 | +198% |
| F5 T1_s | +9.056% (209%) | +2.441% | 2,43 | -37,8% | +260/+141/+191/+262 | -8,12 | 0,072 | 2 | +722% |
| F5 w0,5 | +72% (28%) | +51% | 0,53 | -59,1% | +14/-11/-13/+93 | -7,60 | 0,060 | 4 | -25% |
| F5 w0,75 (scelta) | +675% (72%) | +213% | 1,25 | -43,0% | +147/+16/+17/+131 | -6,53 | 0,050 | 3 | +45% |
Anni positivi su 4: G1 base 4, T1_s 4, w0,5 3, w0,75 3; F5 base 4, T1_s 4, w0,5 2, w0,75 4.

Cinque punti della scelta contro la base (1 rendimento e 2 anni su 3; 2 Sharpe; 3 perdite; 4 discesa entro 3 punti; 5 esame):
G1 w0,75: NO, NO, NO (-6,51 contro -6,47; 528 contro 514 giorni), NO (-51,4% contro -45,9%), NO (non promettente: «anni non positivi 2023; t robusto 2,22; probabilità 0,44»). Esito: non promettente.
F5 w0,75: NO, NO, NO (-6,53 contro -6,38), SÌ (-43,0% contro -43,0%), NO (t robusto 2,11, probabilità 0,30, settimane efficaci 144). Esito: non promettente.
Le varianti non scelte (w 0,5) non passano nessuno dei punti 1-4 (la sola F5 w0,5: nessuno).
Confronto con T1_s (senza peso, stessi punti 1-4): le 4 varianti falliscono 1, 2 e 4; riescono solo nel 3 (perdite meno negative, ma perché T1_s ha perdite più grandi per guadagnare molto di più). L'esame di T1_s non si rifà (già in vigore).
Esame con le sole 2 serie per strategia (non ufficiale): stessa risposta, non promettente (G1 0,44; F5 0,30).

## Variante migliore e sua sensibilità alle varianti vicine
La scelta sul 2021 è w 0,75 per entrambe. Le due w danno risultati molto diversi (G1 +985% contro +532%; F5 +675% contro +72%): più peso al funding e meno alla tendenza è sempre meglio, e a w = 1 si torna alla base che resta migliore. Il punteggio unico peggiora monotonicamente dalla base verso w 0,5: nessuna variante vicina rende più della base.

## Anomalie e possibili errori di motore o dati
Nessuna sul motore o sui dati: tutti i controlli di partenza passano. Nota: i nomi delle varianti con il punto («w0.5») non sono ammessi dal registro (`prove._id`): scritti «w0_5»; la serie dell'esame si chiama comunque «286 G1_w0.5» come da regole.

## Varianti non previste che propongo (non eseguite)
Nessuna.

## Domande aperte
Nessuna sul risultato. (Nota di lettura: nel rapporto dei costi ho scritto il costo in punti l'anno, come nelle prove 275 e 278.)

## Letture delle regole che ho dovuto scegliere
1. «Rendimento l'anno» = composto 2021-2024 portato a 4 anni, scritto tra parentesi.
2. «Settimane migliori tolte»: ho tolto le 5 e le 10 settimane migliori del 2022-2024 (calcolate sulle serie settimanali lunedì-lunedì, come l'esame); nel file JSON anche 10 settimane. Il numero 5 è mia scelta, le regole non lo fissano.
3. Parità sulla scelta di w: «entro 0,1 punti» letto come 0,001 di rendimento composto del 2021 (come la 275/278); non ha mai agito.
4. Discesa: oraria su tutto il 2021-2024 (come la 278).
5. Il confronto con T1_s usa i punti 1-4 con T1_s al posto della base; il punto 5 non si rifà.
6. Nomi dei file e identificativi con «_» invece del punto (vedi sopra).

# Risultati della prova 239: F5 e G11 insieme, metà e metà

## Riepilogo
Esito secondo l'esame scritto prima: **NON PROMETTENTE** (la 50/50 passa 3 criteri su 5 sul 2021-2024: falliscono il riferimento con Bitcoin e il controllo contro il caso).
Conferma 2025-2026 (vale poco, serie già viste): sì per tutte e tre le miscele. Variante provata: 1 (50/50) più 2 sensibilità, nessun giro di ritocchi.

## La prova come è scritta e scala di tempo
Regole: `DUECENTOTRENTANOVESIMA.md` (commit 1cb27ca). «50% F5 + 50% G11, ribilanciata ogni lunedì, senza spese aggiuntive»; passa se, sul 2021-2024, tutte: (1) Sharpe almeno 0,10 sopra F5; (2) discesa non più profonda di F5; (3) anni negativi non più di F5; (4) Sharpe sopra il riferimento 80% F5 + 20% Bitcoin e discesa non più profonda; (5) guadagno di Sharpe sopra il 95° percentile di 200 giri con le settimane di G11 mescolate (seme 239).
Scala: settimanale (lunedì-domenica), 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024; conferma dal 6 gennaio 2025.

## Implementazione
`research/programma7/duecentotrentanovesima.py` (usa funzioni di 224 e 205; non committato, come chiesto). Serie: F5 `programma6/risultati_controllo_parita/settimane_F5.csv.gz` colonna `netto`; G11 `risultati_tredicesima/settimane_G11.csv.gz`. Commit di base nel registro: vedi `trials/duecentotrentanovesima.csv`.

## Varianti provate
3 righe (50/50 = la prova; 70/30 e 30/70 = sensibilità, non per scegliere). Registro: `research/trials/duecentotrentanovesima.csv`. Serie: `risultati_duecentotrentanovesima/miscela_*.csv.gz`; tabella `tabella_criteri.csv`; tutto in `risultati.json`.

## Risultati (2021-2024, 208 settimane)
| serie | composto | discesa | Sharpe 52 | anni neg. |
|---|---|---|---|---|
| F5 | 9,11 | -26,9% | 2,03 | 0 |
| G11 | 9,31 | -28,5% | 2,00 | 0 |
| riferimento Bitcoin (80% F5 + 20% BTC) | 7,28 | -16,6% | 2,19 | 0 |
| **miscela 50/50** | 9,47 | -26,4% | 2,16 | 0 |
| 70/30 | 9,39 | -26,5% | 2,15 | 0 |
| 30/70 | 9,47 | -26,4% | 2,13 | 0 |
Correlazione F5-G11 settimanale: 0,74. Costo: nessuna spesa aggiuntiva (come scritto).

Criteri della 50/50: 1 sì (+0,13 contro 0,10); 2 sì (-26,4% contro -26,9%); 3 sì (0 e 0); 4 NO (Sharpe 2,16 contro 2,19 e discesa -26,4% contro -16,6%); 5 NO (guadagno +0,13; 95° percentile del caso +1,00; il vero sta sotto tutti i 200 giri). 70/30: stessi esiti. 30/70: anche il criterio 1 fallisce (+0,09).
Esame accanto (solo da mostrare), serie 50/50: in vigore PROMETTENTE, probabilità che non sia fortuna 0,84, t robusto 3,29, 121 settimane efficaci, ogni anno positivo; regola di prima 0,76 (non promettente).

Conferma 2025-2026 (91 settimane, dal 6 gennaio 2025 al lunedì 28 settembre 2026 (ultima settimana in comune)): composto miscela 50/50 1,16 contro F5 0,85 (G11 sola 1,47); discesa -20,4% contro -23,0%; Sharpe 2,07 contro 1,49: **sì**. 70/30: 1,03, sì. 30/70: 1,28, sì. Riferimento con Bitcoin 2025-2026 (dai file della 205): Sharpe 1,32, composto 0,62, discesa -19,5%; Bitcoin solo -18,3%. Lettura: la conferma vale poco (2025-2026 già visto); la miscela batte il riferimento con Bitcoin nel 2025-2026 ma non nel 2021-2024.

## Variante migliore e sensibilità
La 50/50 è la prova; le vicine danno gli stessi esiti sui criteri (tranne il criterio 1 a 30/70). Il guadagno di Sharpe è piccolo ovunque (+0,09 / +0,13).

## Anomalie e possibili errori
- Il criterio 5 è molto severo per questa miscela: mescolare le settimane di G11 le toglie la correlazione con F5 (0,74 nel vero, circa 0 nel caso), e la diversificazione sola dà guadagni di Sharpe più grandi del vero in tutti i 200 giri. Non è un errore del codice (è la regola come scritta), ma il controllo qui misura «meglio di una G11 scorrelata», non «meglio del caso». Segnalato, non cambiato.
- Nessun errore di motore o dati trovato; controllo delle serie con `vault.controlla_serie`.

## Varianti non previste che proporrei (non eseguite)
Un controllo contro il caso che mescola le settimane di entrambe in blocco insieme (conserva la correlazione) o che mescola solo l'allineamento per anno; non eseguito.

## Domande aperte
1. Il controllo 5 con settimane mescolate fa perdere la correlazione: lo si tiene come scritto (esito NON PROMETTENTE) o se ne scrive un altro (nuova regola, nuova prova)?
2. Il paper misura già la miscela dal 15 dicembre: serve comunque, dato l'esito?

## Letture delle regole che ho dovuto scegliere (non cambiano l'esito)
- Riferimento 2021-2024: F5 della regola (file controllo_parita) + Bitcoin tenuto da `quota` con 0,05% sullo spostamento (funzione di 224), non il file A della 205 (che ha una F5 diversa e nessun costo di ribilancio).
- Conferma: fine all'ultima settimana in comune di F5 e G11 (lunedì 20724; F5 arriva a 20738, G11 a 20724).
- Bitcoin 2025-2026 = (A − 0,8 × netto di `vault_F5`)/0,2; il riferimento applica lo 0,05% come nello sviluppo.
- Sharpe e discesa: stesse funzioni della 224 (Sharpe su 52 settimane, `ast.sharpe`); «anni negativi» sul composto per anno.

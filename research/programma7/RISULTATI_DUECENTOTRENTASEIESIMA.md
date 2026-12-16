# Risultati della prova 236 (BL): l'uso del prestito in dollari di Bitfinex come misura della leva, su Bitcoin ed Ether

Stato del 16 dicembre 2026. Solo periodo di sviluppo (4 gennaio 2021 - 23 dicembre 2024, 208 settimane). Nessun dato dopo il 31 dicembre 2024 letto o stampato.

### Riepilogo
* **Esito secondo l'esame scritto prima: nessuna delle tre varianti è promettente.** Cancello 0 passato da tutte e tre (correlazione con F5 da -0,02 a 0,09).
* A: Sharpe 0,21, rendimento +7,0% l'anno, 2022 a -40,7%; B: Sharpe -0,28, -6,0% l'anno; C: Sharpe 0,27, +5,8% l'anno, 2023 e 2024 negativi. Esame in vigore: t robusto 0,44 / -0,55 / 0,53 (serve 3), probabilità che non sia fortuna 0,00 per tutte.
* Controllo mescolato: nessuna sopra il 95° percentile (A al 49° percentile, B al 16°, C all'84°). Regola delle compagne: non passa (nessuna quota 10%, 20%, 30%).
* Il tasso FRR e l'utilizzo dicono cose diverse (correlazione di Z 0,13; segno opposto nel 40% delle settimane).

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTRENTASEIESIMA.md` (commit 6a5ba18). Scala di tempo: settimana (decisione ogni lunedì 00:00 UTC).
«**Z = (u7 − mu) / sd**»; A: «se `Z < −1`, comprare 50% BTC + 50% ETH»; B: «se `Z > +1`, comprare 50% BTC + 50% ETH»; C: «se `Z > +1`, **vendere** 50% BTC + 50% ETH». Condizione promettente: sei punti (esame con ogni anno positivo, a mercato fermo, settimane in posizione fra 12% e 80% e almeno 25, discesa minore dei tenuti, controllo mescolato, compagne).

### Implementazione (file, commit)
* `research/programma7/duecentotrentaseiesima.py` (usa lo scarico `scarico_bitfinex.py`, il motore e le funzioni della 231 e 232, importati). Nessun commit (richiesto così); il codice gira sul commit di base c65e575 con le modifiche non committate.
* Risultati: `research/programma7/risultati_duecentotrentaseiesima/` (`risultati.json`, `z_settimane.csv` con Z, u7, mu, sd e Z calcolata con il tasso; `settimane_A/B/C.csv.gz`, `settimane_F5.csv.gz`, `settimane_G1.csv.gz`, `settimane_tenuti_BTC_ETH.csv.gz`; indice in giorni dall'epoca, colonna `netto`; tutte passate da `vault.controlla_serie`).
* Seme: controllo mescolato 501+i (1.000 giri).

### Varianti provate (numero totale, elenco, percorso del registro)
3 varianti (A, B, C), nessuna altra. Più i controlli (mescolato, tasso FRR). Registro: `research/trials/duecentotrentaseiesima.csv`: **55 righe**, perché il programma è stato eseguito 3 volte: la prima si è interrotta (errore di codice nel registro del controllo mescolato, dopo le righe A, B, C e il cancello 0); la seconda ha avuto il tasso FRR tutto vuoto (la soglia 0,001 sulla deviazione standard non vale per un tasso dell'ordine di 1e-6: corretta solo per quel controllo descrittivo); la terza è quella dei numeri qui sotto. I numeri di A, B, C sono identici nelle tre esecuzioni; le righe non si cancellano.

### Risultati
Controlli dei dati (passati): 52.589 righe, ore con u fra 0 e 1,0001: 100%; ore senza dato per anno 0,1% (2019 e 2020) e 0,0% (2021-2024): nessun anno non misurabile. Nessun giorno senza dati dal 28 settembre 2020. Tutte le righe sono a minuto :05, sono state assegnate all'ora piena. Z valida in tutte le 208 settimane (nessuna fuori); la deviazione standard minima è 0,0019 (sopra 0,001). Z sotto -1: 21% delle settimane; sopra +1: 14%.

Riferimenti sulle stesse 208 settimane (netto, con costi): F5 al 300% Sharpe 2,03, +91,6% l'anno, discesa -38,5%; G1 Sharpe 1,84; 50% BTC + 50% ETH tenuti Sharpe 0,60, +38,6%, discesa -75,6% (anni: 2021 +94,5%, 2022 -86,8%, 2023 +82,2%, 2024 +64,4%).

| | A (Z<-1, compra) | B (Z>+1, compra) | C (Z>+1, vende) |
|---|---|---|---|
| settimane in posizione | 44 (21,2%) | 29 (13,9%) | 29 (13,9%) |
| per anno 2021/22/23/24 | 14/10/7/13 | 7/8/13/1 | 7/8/13/1 |
| rendimento annuo (somma) | +7,0% | -6,0% | +5,8% |
| composto annuo | +1,1% | -8,0% | +3,5% |
| per anno (somma) 2021/22/23/24 | +33,2 / -40,7 / +27,0 / +8,6 | -7,8 / -44,6 / +20,9 / +7,5 | +7,4 / +44,2 / -21,0 / -7,6 |
| discesa più grande | -54,7% | -48,6% | -31,4% |
| Sharpe su 52 settimane | 0,21 | -0,28 | 0,27 |
| costo medio per giro | 0,020% | 0,020% | 0,020% |
| spese annue / funding annuo | 0,16% / 4,4% | 0,12% / 0,95% | 0,13% / -0,95% |
| correlazione con F5 / G1 | 0,09 / 0,11 | 0,02 / 0,02 | -0,02 / -0,02 |
| correlazione con 50/50 tenuti | 0,53 | 0,34 | -0,34 |
| correlazione Z con Z della 235 (stime mie, 0 settimane vedi sotto) | 0,06 | 0,06 | 0,06 |
| esame: t robusto / probabilità / settimane efficaci | 0,44 / 0,00 / 234 | -0,55 / 0,00 / 171 | 0,53 / 0,00 / 172 |
| a mercato fermo (annuo, t robusto) | -1,1%, t -0,07 | -11,4%, t -1,05 | rendimento +5,8%, correlazione -0,34 |
| mescolato: annuo 95° percentile / percentile della variante | 28,4% / 49° | 25,1% / 16° | 12,6% / 84° |
| compagne (F5 + 20% variante) Sharpe, discesa | 2,00, -30,6% | 1,98, -31,5% | 2,05, -31,5% |

Cancello 0: nessuna fermata (corr. con F5 e G1 sotto 0,30; C non è «il contrario di F5»: -0,02). Nessuna sopra 0,85 con i tenuti. Z della 235 e Z della 236: correlazione 0,06, quindi non è la stessa informazione.
Compagne (F5 300% Sharpe 2,03, discesa -38,5%; F5 + 20% Bitcoin Sharpe 2,27, discesa -23,7%): nessuna delle tre batte F5 + 20% Bitcoin in nessuna quota (10%, 20%, 30%); C con 20% batte F5 da sola in Sharpe (2,05 contro 2,03) ma non F5 + Bitcoin.

**Punti dell'esame:**
| punto | A | B | C |
|---|---|---|---|
| 1 netto positivo, ogni anno positivo (almeno 8 settimane), t robusto 3, Sharpe corretto 0,80 | no (2022 negativo, 2023 solo 7 settimane in posizione, t 0,44) | no (netto negativo) | no (2023 e 2024 negativi, t 0,53) |
| 2 a mercato fermo | no | no | sì (+5,8%, correlazione -0,34) |
| 3 settimane in posizione 12-80% e almeno 25 | sì | sì | sì |
| 4 discesa minore dei tenuti | sì | sì | sì |
| 5 sopra il 95° percentile mescolato | no | no | no |
| 6 compagne | no | no | no |
Promettente: nessuna.

Controllo aggiunto (tasso FRR, descrittivo, non è una variante): correlazione di Z con Z calcolata con il tasso 0,13; segni opposti in 40% delle settimane; con le stesse regole il tasso darebbe Sharpe -0,15 (A), -0,01 (B), 0,00 (C). Si scrive: **l'utilizzo e il tasso non dicono la stessa cosa**.

### Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe: C (0,27), poi A (0,21), B (-0,28). C è il contrario di B (stesso segnale, verso opposto): B perde 6,0% e C guadagna 5,8%, quindi i risultati non sono indipendenti; sia C sia A restano a livello della fortuna (A al 49° percentile del mescolato, C all'84°). Nessuna delle due supera l'esame; non si sono provate varianti vicine (non previste).

### Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. Controlli del codice: spese veloci contro `cinquantaseiesima.spese_a_limite` differenza 0; conto a 2 colonne (BTC, ETH) contro conto intero, differenza 0.
* Il tasso FRR è dell'ordine di 1e-6 (valori da 2,1e-7 a 5,7e-6): la soglia 0,001 della deviazione standard scritta per l'utilizzo non si applica al tasso (vedi lettura 5).
* La serie di u ha deviazione standard molto piccola in certi periodi (minima 0,0019, mediana 0,022): Z può essere grande per variazioni minime di un valore vicino al massimo, come scritto nel dubbio delle regole.
* La 235 non ha ancora un codice: la correlazione fra Z della 236 e Z della 235 è calcolata da me con le sue regole (corti/(lunghi+corti), BTC ed ETH, stesse finestre), 0,06 su tutte le settimane in cui entrambe esistono; da rifare quando la 235 avrà il suo codice se differisce.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna che cambi i numeri. Letture da confermare nella sezione sotto.

### Chiuso prima del calcolo / letture delle regole che ho dovuto scegliere (nessuna cambia i numeri se non indicato)
1. Utilizzo orario: ogni riga (sempre al minuto :05) assegnata all'ora piena; m(g) = media delle ore con dato del giorno; u7 = media dei 7 valori m(g). Non ci sono giorni senza dati, quindi la scelta non ha effetto.
2. Giorni mancanti: Z fuori se meno di 5 giorni su 7 o meno di 80 su 90 (mai successo).
3. Il «cancello 0» fermerebbe una variante se la correlazione con F5 o con G1 supera 0,30; la regola scrive F5 e G1, ho usato entrambe (nessuna sopra 0,09).
4. F5 al 300% e G1: dal motore (F5 con pesi ×1,5 e tetto 90%, spese a limite, come nelle prove vicine), non dal file di controllo parità (200%) né dal file della ventiquattresima. Settimane dal 4 gennaio 2021.
5. Controllo FRR: stessa Z con il tasso, senza la soglia di deviazione standard (altrimenti tutte le settimane erano fuori).
6. «50% BTC + 50% ETH tenuti»: dal motore con pesi 50/50 ogni lunedì (con il rimbilanciamento del lunedì, costi e funding), usato per discesa, correlazione e «a mercato fermo» (quota di settimane in posizione × media settimanale del netto dei tenuti).
7. Nella posizione continua si riporta il peso a 50/50 ogni lunedì (piccolo costo di rimbilanciamento incluso).
8. Punto 1: oltre all'esito dell'esame ho richiesto «ogni anno con almeno 8 settimane in posizione» (la A ha 7 nel 2023, la B 1 nel 2024).
9. Punto 4: «discesa minore» = discesa meno profonda dei tenuti (tutte e tre sì).
10. Punto 5: confronto sul rendimento annuo (somma), con 95° percentile dei 1.000 mescolamenti; in più scritto il percentile dello Sharpe.
11. Punto 6: la quota del 20% decide; 10% e 30% scritte accanto.
12. Il cancello «vale solo condizione 2 sopra 0,85» non è scattato.

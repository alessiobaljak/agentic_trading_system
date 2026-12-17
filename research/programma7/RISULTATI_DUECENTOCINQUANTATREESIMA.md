# Risultati della prova 253 (correlazione media fra le monete, F5 e G1)

Solo periodo di sviluppo (fino al 31 dicembre 2024). Commit di partenza 15a204f (regole 9cf56e9); codice non ancora committato.

### Riepilogo
Cancello 0 passato. Nessuna delle 4 varianti è promettente. In tutte e 4 lo Sharpe è sotto la base e il composto è sotto la base in ogni anno (sempre differenza negativa, t robusto da −1,8 a −3,2). Il freno dimezza il rendimento più di quanto riduce il rischio: come le prove 42, 92, 155, 173.

### La prova come è scritta e scala di tempo
Regole in `research/programma7/DUECENTOCINQUANTATREESIMA.md` (sezione 3): rho = media delle correlazioni fra le monete sui 30 giorni prima; m = 0,5 se rho sopra (A) o sotto (B) la mediana delle 52 settimane (F5) o 365 giorni (G1) precedenti, altrimenti 1. F5: settimanale (208 settimane, 4 gennaio 2021 – 29 dicembre 2024). G1: giornaliera (1.456 giorni, stesso periodo, conti riuniti per settimana).

### Implementazione
`research/programma7/duecentocinquantatreesima.py` (modi `cancello` e `prova`). F5: motori importati dalle prove 174, 186, 187, 237 senza cambiarli. G1: conto giornaliero e simulazione dello stop del conto vero portati da `prima.py` e `novantaseiesima.py` sul pannello di sviluppo. Risultati in `research/programma7/risultati_duecentocinquantatreesima/` (serie `settimane_<variante>.csv.gz`, anche `_300_con_stop`; `rho_*.csv`, `m_*.csv`, `cancello0.json`, `risultati.json`, `esame.json`, `controllo_caso.json`, `parita.json`).

### Varianti provate
4 (F5_A, F5_B, G1_A, G1_B) più le due basi sugli stessi periodi. Registro: `research/trials/duecentocinquantatreesima.csv` (8 righe; «cancello0» compare due volte: la prima esecuzione è stata interrotta dal sistema durante il controllo contro il caso, le righe non si cancellano; il controllo contro il caso F5_A, F5_B, G1_A è stato salvato e ripreso con gli stessi semi).

### Risultati (200%: composto, discesa a fine settimana, Sharpe a 52 settimane; spese annue; 300% con stop)
| | composto | discesa | Sharpe | spese/anno | 300%: composto, stop |
|---|---|---|---|---|---|
| F5 base | +982% | −26,7% | 2,10 | 3,1% | +2821%, 2 stop, discesa −40,5% |
| F5 A | +557% | −28,2% | 1,86 | 2,5% | +1325%, 2 stop, −42,3% |
| F5 B | +507% | −17,8% | 2,03 | 2,6% | +1243%, 1 stop, −27,4% |
| G1 base | +640% | −28,8% | 1,84 (365 giorni 1,89) | 6,3% | +1709%, 1 stop, −42,2% (a fine giorno) |
| G1 A | +396% | −28,7% | 1,74 (1,76) | 5,3% | +916%, 1 stop, −42,0% |
| G1 B | +340% | −16,9% | 1,71 (1,67) | 5,2% | +745%, 0 stop, −24,6% |
Costo per unità di giro invariato (0,043–0,046%). Per anno (2021, 2022, 2023, 2024): F5 base 217/37/33/88%; A 187/21/27/49%; B 116/32/22/75%. G1 base 178/34/5/90%; A 165/23/3/48%; B 91/25/4/78%.
Cancello 0: Spearman di rho con F6 0,28 (F5), con VB 25% 0,12 e VB 20% 0,08 (G1); quote m=0,5: 49%, 48%, 49%, 47%; cambi di m all'anno 6,8–7,0 (F5) e 11,3–11,5 (G1), nessuna «spese dei cambi alte»; descrittivo: rho con la volatilità 0,25–0,26, con il rendimento di Bitcoin dei 30 giorni prima −0,55.
Condizioni di «promettente» (1 Sharpe +0,10, 2 discesa, 3 differenza positiva, 4 sopra il 95° del caso, 5 cancello, 6 stop, 7 esame): F5_A 0000110, F5_B 0100110, G1_A 0101110, G1_B 0101110. Esame in vigore: tutte non promettenti; base F5 p 0,58 (t 3,42), A 0,43, B 0,54; base G1 p 0,42, A 0,36, B 0,32. Caso (percentile dello Sharpe vero): F5_A 22, F5_B 67, G1_A 99, G1_B 97 (le versioni mescolate dimezzano a caso e perdono ancora di più, ma il vero resta sotto la base).

### Variante migliore e sensibilità
Nessuna batte la base. La meno peggio per rischio è B (discesa e stop migliori: F5 −17,8% contro −26,7%, G1 −16,9% contro −28,8%) ma a costo di quasi metà del composto. A e B sono vicine fra loro: il risultato non dipende dalla soglia scelta.

### Anomalie e possibili errori di motore o dati
* Parità G1: confrontando il conto G1 ricalcolato con `risultati_prima/giorni_G1.csv.gz` negli stessi 1.456 giorni, differenze in 104 giorni di lordo (massimo 0,41%, 10 marzo – 16 maggio 2023 circa), 49 di numero di monete (massimo 2), 123 di giro (massimo 0,127), 1.284 di spese (massimo 0,53%). Il file vecchio è di prima delle correzioni del motore (27 novembre): non ho corretto né aggirato; la base e le varianti usano lo stesso motore nuovo.
* Parità F5 con `settimane_F5.csv.gz` (controllo di parità): scarto massimo del netto 0,0076 in una settimana (come nelle prove 237 e simili).
* Il processo è stato interrotto dal sistema una volta (nessun errore del codice).

### Varianti non previste che proporrei (non eseguite)
Nessuna: le due direzioni sono già provate e peggiorano entrambe.

### Domande aperte e letture delle regole che ho scelto
1. La mediana usa anche i valori di rho prima del 4 gennaio 2021 (da metà 2020, quando l'universo ha almeno 20 monete): lettura di «52 settimane precedenti, solo valori già noti». Le prime settimane/giorni con meno di 26/180 valori noti hanno m = 1.
2. G1 finisce il 29 dicembre 2024 (ultima settimana intera): il caricatore non ha l'universo per il 30 e 31 dicembre (manca il lunedì 30). Perdita di 2 giorni su 1.458.
3. «Stop al 300% per G1 con lo stesso motore della 187»: la 187 è solo di F5; per G1 ho portato lo stop giornaliero della prova 158 (−35% dal massimo, ripartenza il primo lunedì dopo 3 giorni) sul pannello di sviluppo.
4. G1 di confronto: ricalcolato con il motore attuale con m = 1 (non la serie «57 G1» di `serie_nuove`), per avere base e varianti dallo stesso motore.
5. VB nel cancello: calcolate A (25%) e B (20%) della prova 173; vale il peggiore, entrambe lontane da 0,70. F6 con σ a 13 settimane ×√52 come nella 42.
6. Sharpe confrontato su 52 settimane (settimane intere) anche per G1; lo Sharpe a 365 giorni di G1 è scritto accanto.
7. Controllo contro il caso: si mescolano tutti i valori di m del periodo (compresi quelli a 1 dell'avvio), semi 253 + i.
8. Condizione 7 con base non promettente: variante non peggiore della base su probabilità, t, settimane efficaci e anni positivi.

# Verifica della prova 223 (15 dicembre 2026, strategy-researcher)

Regole committate: d50497b (titolo) su d44fa50. Dati: `python3 -m research.programma6.buchi_archivio` eseguito: 3 monete con giorni mancanti dal 1 settembre 2026, nessuna nel periodo di sviluppo (il comando riscrive `research/programma6/buchi_archivio.json`: effetto collaterale del controllo, non l'ho annullato).

## Letture minori che ho scelto (non cambiano i numeri della prova)
1. «Prova 86» = la F5N di `programma7/VENTIQUATTRESIMA.md` (serie `risultati_ventiquattresima/settimane_F5N.csv.gz`, colonna `netto` = a mercato).
2. Periodo: 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024 (ultima settimana intera entro il 31 dicembre 2024: lunedì + 6 <= 20088, come nella 214); pannello e ore con `vault.pannello_sviluppo` e `vault.ore_sviluppo`.
3. Regola di ripartenza del 12 dicembre: primo lunedì con data > giorno dello stop D (D = lunedì + ore//24) = `lun_ok(D+1)`. Il motore della 174 chiede `lun_ok(D+3)`: lo cambio senza toccare il motore sostituendo per la durata del calcolo la funzione `lun_ok` con `lun_ok(x-2)`. Vale per N3 e per R (R "stesso stop"). La regola della 174 resta come sensibilità per tutte e due.
4. Parità di R: il +6.298% della 174 è sul 2021-2026, non verificabile senza leggere il periodo chiuso. Lo sostituisco con il confronto settimana per settimana (<= 5e-7) con le righe della 174 fino al 30 dicembre 2024 (`ore_A_con_stop.csv.gz`, `settimane_A_senza_stop.csv.gz`), con la regola 174 di ripartenza (che è quella con cui sono state scritte).
5. Condizione 2: «caso peggiore dentro la settimana (chiusure orarie)»: richiedo più piccole di R tutte e tre le misure (fine settimana, chiusure orarie, caso peggiore con i prezzi peggiori).
6. Condizione 5: peso per moneta oltre il 60% contato al lunedì (come la 174: `lunedi_peso_moneta_oltre_60`), liquidazioni con lo stop.
7. Condizione 6: probabilità >= 0,80 e t robusto >= 3 dall'esame in vigore (`ast.esame`, mazzo di oggi fino al 23 dicembre 2024); gli anni positivi sono la condizione 4.
8. Condizione 7: settimane tolte dalle serie con stop (e dalla catena delle ore, concatenate sulla crescita settimanale), una volta senza l'8 febbraio 2021 e una volta senza entrambe (8 febbraio 2021 e 18 dicembre 2023); «a favore» = N3 con meno stop di R (e al massimo 1), discese più piccole, annuo >= 90% di R. Nessuna nuova simulazione.

## Ambiguità che cambia i numeri: nessuna nelle regole. Il problema è nei dati (vedi RISULTATI).

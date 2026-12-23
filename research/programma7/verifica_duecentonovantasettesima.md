# Prova 297: verifica prima del calcolo

Scritta il 2026-12-23 12:33 UTC, **dopo il cancello di partenza e prima di ogni numero della griglia**. Regole: `DUECENTONOVANTASETTESIMA.md` (commit 1c4bb20).
Programma: `duecentonovantasettesima.py` (non ancora committato).

## Esito
Le regole sono eseguibili; nessuna scelta qui sotto cambia il loro senso.

## Cancello di partenza: passato
* Pesi della regola usata con tendenza e tetto: identici a quelli della 282 B.
* Contro il motore con lo stop orario della 282 (ricalcolato): differenza zero in ogni giorno. Composto 2021-2024 uguale a quello salvato (+8.623%), stessi 3 stop.
* La serie giornaliera salvata della 282 B è quella con lo stop **al minuto**: contro quella la differenza è di -1,1% sul capitale finale (mio 87,231, salvato 88,217; differenza massima di un giorno 1,1%; capitale diverso in 1215 giorni su 1456). La serie oraria non era stata salvata, solo i suoi numeri.

## Punti ambigui e scelta fatta
1. **«Con» la tendenza.** Tendenza T1_s e tetto del 50% insieme, come la 282 B; «senza» = né l'una né l'altro (riletta dalla 296). Il contributo dei due pezzi non si separa.
2. **Le cinque medie.** Con il tetto del 50% anche loro: cambia solo il numero di giorni rispetto alla candidata. Il confronto è contro F5 senza tendenza e senza tetto.
3. **La media a n giorni.** Segno di (chiusura di ieri meno media delle n chiusure fino a ieri), come T1 della 278; non calcolabile = d'accordo. Con 20 giorni è identica.
4. **Filtro e banda.** Il filtro cambia solo i pesi del giorno di decisione: la banda resta quella senza filtro; almeno 5 monete d'accordo per lato, se no quel lato non si filtra. Si applica a tutte le righe dal 2020.
5. **Pesi uguali.** Le monete rimaste nel lato pesano tutte uguale.
6. **Tetto.** La funzione della 282: l'eccesso si ridivide sulle altre monete dello stesso lato; se non bastano resta in contanti (si scrive quanto).
7. **«Alza Sharpe e composto».** Strettamente più alto; la parità non conta. «Tutti e due» = nella stessa regola.
8. **Lettura.** «Generale» = tutti e due in almeno 24 regole su 32 e differenza mediana di Sharpe sopra zero in tutti e due i bienni; «dipende dal picco» = meno di 16; il resto «incerta».
9. **Differenza mediana.** Mediana sulle 32 regole di (Sharpe con meno Sharpe senza); per i bienni lo Sharpe dei giorni del biennio, base 365, sulla stessa corsa continua.
10. **Discesa.** Con le chiusure orarie, 2021-2024; si scrivono le due mediane sulle 32 regole.
11. **Posizione della candidata.** Per Sharpe 2021-2024 fra le 32 regole con la tendenza e il tetto.
12. **Stop.** Orario per tutte, come nella 296; lo stop al minuto della 282 non si usa (non si scarica niente).

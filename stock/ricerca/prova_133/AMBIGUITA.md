# Prova 133: modalità verifica (scritta prima di ogni calcolo di rendimento, 22 dicembre 2026)

Nessuna ambiguità ferma il calcolo: le regole dicono dati, segnale, pesi, costi ed esame. Letture scelte (dove possibile la più prudente):

1. **Debito**: i lunghi oltre il 100% del conto pagano il 6,75% (su 360 giorni, giorni di calendario); il ricavato dei corti non riduce il debito (testo: «debito oltre il 100% del conto», «nessun interesse sul ricavato»). Se invece il ricavato riducesse il debito, le varianti sopra SPY avrebbero un costo più basso di circa 6,75% per il lato (circa 2 punti l'anno con il 30%): **è la lettura che può pesare di più**, scelta quella letterale e prudente.
2. **Liquido libero** (succede solo nella V5, per la deriva fra un mese e l'altro): nessun interesse.
3. **SPY**: costo 0,02% per lato (`stock/README.md`; le regole danno solo i quattro fondi).
4. **Ribilancio**: una volta al mese, alla chiusura del primo giorno di borsa, ai pesi bersaglio (anche V1 e V6); fra un ordine e l'altro le posizioni derivano.
5. **Pendenza**: rendimento a 63 giorni di borsa sulle chiusure aggiustate di Yahoo, fino alla chiusura dell'ultimo giorno del mese; pendenza zero = nessuna posizione. Alpaca (dal 2016) serve per i prezzi nominali (corti a quote intere e margine) e come controllo.
6. **Serie**: primo ordine alla chiusura del 4/1/2016 (decisione di fine dicembre 2015); la serie comincia il 5/1/2016, con il costo d'entrata dentro, lo SPY sugli stessi giorni.
7. **Quote intere sui corti**: conto iniziale 25.000 $; corti arrotondati per difetto a quote intere con il prezzo nominale; lunghi anche a frazioni.
8. **Chiusura forzata**: sotto il margine minimo si chiudono tutte le posizioni alla chiusura del giorno, fino alla decisione dopo.
9. **Non eseguibile**: ogni ordine su UNL (anche il ribilancio), in dollari = variazione di peso per 25.000 $, contro il 5% del controvalore medio dei 20 giorni di borsa precedenti; basta un ordine oltre il limite per scrivere «non eseguibile».
10. **Segno spostato a caso**: la serie mensile dei segni ruotata di k mesi (k uniforme fra 1 e 107, lo stesso per le due coppie di V4 e V5), 1.000 estrazioni, seme 133; per V1 e V6 il segno è costante e il controllo non si applica. **Coppia al contrario**: tutti i segni delle coppie invertiti, per le sei varianti.
11. **Prestito**: base 3% su tutti i corti; controllo 10% solo sul corto di UNG. Controllo 0,60% su UNL e USL.
12. **Periodo chiuso**: le regole dicono «esame (o criterio, se il proprietario lo chiede) e revisione»; il mandato della sessione chiede di aprirlo se V2 passa il criterio del proprietario. Se V2 passa il criterio si segue il mandato (e lo si scrive nel rapporto); altrimenti resta chiuso.

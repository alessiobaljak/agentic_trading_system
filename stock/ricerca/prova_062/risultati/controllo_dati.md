# Prova 62: controllo dei dati (15 dicembre 2026)

Fonte: `https://cdn.finra.org/equity/otcmarket/biweekly/shrtAAAAMMGG.csv`, una richiesta per data (pausa 1 s), da `scarica.py`; stato di ogni data in `dati/p62_finra/stato.csv`.

* Date candidate: 169 (29/12/2017 + il 15 e l'ultimo giorno lavorativo di ogni mese da gennaio 2018 a dicembre 2024). **Risposta 200 per tutte e 169, nessuna manca.**
* 7 date nominali cadevano in una festa (403 sulla data nominale) e il file esiste il giorno lavorativo prima: 15/1/2018 -> 12/1/2018, 30/3/2018 -> 29/3/2018, 15/2/2021 -> 12/2/2021,
  31/5/2021 -> 28/5/2021, 15/4/2022 -> 14/4/2022, 15/1/2024 -> 12/1/2024, 29/3/2024 -> 28/3/2024. Il campo `settlementDate` di ogni file coincide con la data del file.
* Simboli: elenco fisso di 500 titoli (universo del mese di gennaio 2019); in ogni file ne compaiono 447-472. Difetto della sopravvivenza: l'elenco è quello di fine 2018, titoli usciti dopo restano
  nelle somme finché hanno una riga nel file, titoli nati dopo non ci sono mai.
* Rapporto posizione corta / volume medio giornaliero sui 500: da 1,45 a 4,0 (mediana 2,6).
* Nessun file e nessuna riga dopo il 31/12/2024 (`vault.controlla_serie` su ogni file). Il file del 31/12/2024 è scaricato ma non si usa (pubblico a gennaio 2025).
* Prima data con `z`: 31/12/2018 (24 date prima: 29/12/2017 e 23 del 2018). `z` disponibile per 145 date; 72 sono sopra zero (50%).
* Primo ordine il 14/1/2019 (9° giorno di borsa dopo il 31/12/2018); ultimo cambio possibile il 27/12/2024 (file del 13/12/2024).
* Tassi FRED: DFF 2.922 righe senza vuoti; DTB3 2.086 righe con 86 vuoti festivi (si riporta l'ultimo valore).

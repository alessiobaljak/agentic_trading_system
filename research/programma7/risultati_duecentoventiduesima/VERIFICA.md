# Verifica della prova 222 (13 dicembre 2026, prima del calcolo)
Regole: `DUECENTOVENTIDUESIMA.md`, commit 116bf4e. Nessuna ambiguità che cambi i numeri in modo da fermarsi; letture minori scelte:
1. Moltiplicatore: prefisso del nome 1000000, 10000, 1000 o «1M» (1INCH resta 1). Trovate 16 monete con moltiplicatore.
2. «P cambia più di 10 volte in un giorno»: chiusura della domenica contro quella del sabato, sopra 10 o sotto 0,1: la moneta salta quel lunedì. Risultato: zero casi nel periodo.
3. Universo: le 100 monete del lunedì con P valido e sigma 30 giorni positiva (come il rango di F5); meno di 40 → lunedì saltato (nessuno saltato).
4. Periodo: dal 3 gennaio 2022 (156 settimane giudicate); il 2021 non è aggiunto (facoltativo nelle regole).
5. B: terzi per ln della media a 30 giorni del volume in dollari (almeno 24 giorni su 30), terzi = divisione in tre dell'ordine di volume; banda 20/40 sul rango dentro il terzo; pesi inverso di sigma normalizzati su tutto il lato (non per terzo).
6. C: ribilanciamento sulla 1a, 5a, 9a... settimana giudicata; la banda ricorda solo i ribilanciamenti; pesi uguali nelle settimane in mezzo (nessun giro, nessuna deriva).
7. Cancello 0: «stesso lato» come nella 218 (quota delle monete della variante che F5 tiene dallo stesso lato); MAX = massimo dei 7 rendimenti giornalieri fino alla domenica; soglia 0,6 applicata anche a MAX; correlazioni in valore assoluto (le firmate stanno in cancello0.json e non cambiano l'esito); correlazione con F5 = rango contro -S7, media delle settimane.
8. Controllo contro il caso: ln(P) mescolato fra le monete dello stesso lunedì (per C solo sui lunedì di ribilanciamento), semi 222+i; B con gli stessi terzi veri di volume.
9. «Promettente»: A o B soddisfa tutte le cinque condizioni (condizione 1: Sharpe >= 0,80, t robusto >= 3, ogni anno positivo, e anche esito «promettente» dell'esame in vigore); C è solo informativa.

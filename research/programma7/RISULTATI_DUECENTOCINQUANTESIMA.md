# Risultati prova 250 (TK, valore da teoria del prospetto)

### Riepilogo
Il cancello 0 ferma la prova per tutte e due le varianti, prima di ogni rendimento. Motivo: la classifica di `ct` (meno TK) è quasi la classifica del rendimento a 30 giorni
(correlazione per rango −0,82 per A, −0,80 per B; soglia 0,70 in valore assoluto). Quindi il valore TK è «il rendimento a 30 giorni con un altro nome» (long chi ha perso, short chi ha guadagnato).
Nessun rendimento calcolato. Varianti calcolate: 0 su 2.

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOCINQUANTESIMA.md` (commit e913c2a). Scala: settimanale, lunedì-lunedì, come F5; 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024. Solo sviluppo.

### Implementazione
`research/programma7/duecentocinquantesima.py` (fase `cancello` eseguita; fase `calcolo` scritta ma non eseguita, non serve). Motore di F5 e conto: `duecentotrentunesima`, `duecentoquarantunesima.costruisci`. Non committato.

### Varianti provate
2 (A, B), entrambe fermate al cancello 0. Registro: `research/trials/duecentocinquantesima.csv` (4 righe: cancello e «non_calcolata» per variante). Dettagli: `risultati_duecentocinquantesima/cancello0.json`.

### Risultati del cancello 0 (media sui lunedì)
- Quota sullo stesso lato con F5: A long 0,249 short 0,234; B long 0,265 short 0,227. Con G1: A 0,251 / 0,255; B 0,268 / 0,245. Tutte sotto 0,35: passa.
- Correlazione per rango con il punteggio di F5: A −0,07, B −0,06; con G1: −0,07 e −0,06. Passa.
- Già provata: rendimento a 30 giorni A −0,82 e B −0,80 (STOP); −MAX 0,25 / 0,02; −asimmetria 0,38 / 0,09; −volatilità 0,06 / −0,11; ln volume −0,21 / −0,14. Solo il rendimento a 30 giorni supera 0,70.
- Monete per lato: A 25,9 long / 24,5 short; B 25,3 / 24,8. Settimane saltate (meno di 20 monete): 0. Correlazione per rango fra A e B: 0,85.

### Variante migliore e sensibilità
Non applicabile.

### Anomalie e possibili errori
Nessun errore trovato. Il solo avviso è un `RuntimeWarning` di media su insieme vuoto (giorni senza volume), senza effetto sui numeri. Il segno −0,82 è coerente: ct = −TK, quindi TK alto = rendimento alto.

### Varianti non previste che proporrei (non eseguite)
Il valore TK calcolato sull'eccesso contro il resto del mercato è già nel segnale e resta quasi il rendimento. Una versione «ripulita» (TK dopo aver tolto il rendimento a 30 giorni, cioè il residuo per rango) sarebbe un'idea nuova da scrivere prima, non una variante di questa.

### Domande aperte
1. Il cancello dice «si ferma» sopra 0,70 sul rendimento a 30 giorni: accettato com'è scritto. Si vuole una prova nuova sul residuo di TK dopo il rendimento (il paper dice che vale anche dopo il momento)?

### Chiuso prima del calcolo (letture scelte, nessuna cambia l'esito dello stop)
- Rendimento del mercato m(t): media dei rendimenti delle monete di `ps["U"]` del lunedì, pesata con il volume in dollari medio dei 30 giorni prima del lunedì (stessi pesi per tutti i giorni della finestra), solo monete con rendimento valido quel giorno.
- n = giorni validi della moneta (zeri compresi nel conto di n, ma ignorati nelle somme); minimo 25.
- Correlazioni del punto 3: rendimento semplice a 30 giorni (chiusura k−1 su k−31), MAX e asimmetria e volatilità sui rendimenti giornalieri semplici, ln del volume medio a 30 giorni; soglia in valore assoluto.
- Punto 2 del cancello: stop in valore assoluto sopra 0,30 sia per F5 sia per G1 (G1 al lunedì, `fb7_g` del giorno del lunedì).
- Cancello e conti con gli stessi strumenti di 241 (F5 dal motore di 231; G1 giornaliero).

# Risultati prova 249 (CP): coppie cointegrate, tenute una settimana

### Riepilogo
Il cancello 0 ferma la prova per tutte e due le varianti, prima di ogni rendimento. Nessun rendimento calcolato. Esito: non promettente / inconcludente (troppo poche coppie).
Motivi (stesso per A e B): coppie attive in media a settimana 0,41 (A) e 0,37 (B), sotto il minimo di 3 ("troppo poche"); correlazione per rango del segno con il rendimento dei 7 giorni prima -0,78 (A) e -0,88 (B), oltre 0,6 in valore assoluto ("è l'inversione a una settimana", prove 192 e 67/85).

### La prova come è scritta e scala di tempo
`DUECENTOQUARANTANOVESIMA.md` (e913c2a, chiusure c6d81be). Settimanale, lunedì 4 gennaio 2021 - 23 dicembre 2024 (208 lunedì), solo sviluppo.

### Implementazione
`research/programma7/duecentoquarantanovesima.py` (fase `cancello` e fase `prova` già scritta, non eseguita oltre il cancello). Dati in `risultati_duecentoquarantanovesima/cancello0.json`.

### Varianti provate
2 (A, B): fermate dal cancello 0. Registro: `research/trials/duecentoquarantanovesima.csv`.

### Risultati
Coppie che passano il controllo a settimana (media): A 45,7, B 175,1. Scelte (fino a 10): 9,3 e 9,6. Attive con |z| >= 2: 0,41 e 0,37 (settimane con almeno una coppia: 67 e 66 su 208).
Quota stesso lato di F5 (G1 uguale sul lunedì): A long 33,7% short 19,8%; B long 27,5% short 17,7% (sotto il 35%). Correlazione per rango con F5 e G1: A 0,09; B 0,30 (al limite, sotto 0,30 solo per un soffio). Beta del paniere verso Bitcoin: 0,004 e 0,002. Settore più frequente: reti principali (51% in A, 39% in B).

### Variante migliore e sensibilità
Nessuna.

### Anomalie
Le coppie con t più negativo hanno quasi sempre z già rientrato, quindi poche si aprono; e quelle che si aprono sono anti-momento a 7 giorni (inversione a una settimana).

### Varianti non previste che proporrei (non eseguite)
Soglia |z| più bassa (1,0-1,5) o scelta delle coppie ordinate per |z| invece che per t: cambierebbe la prova, non eseguita.

### Domande aperte
Si vuole riaprire la prova con una regola di ingresso diversa (soglia di z), pur sapendo che il cancello 0 sull'inversione a una settimana resterebbe da verificare?

### Letture delle regole scelte
Correlazioni per rango calcolate sulle settimane con almeno 6 monete scambiate; G1 sul lunedì = stesso punteggio e stessa banda di F5 (quota identica); "coppie attive" per il cancello 4 = coppie con |z| >= 2; rendimento a 7 giorni = chiusura k-1 su k-8.

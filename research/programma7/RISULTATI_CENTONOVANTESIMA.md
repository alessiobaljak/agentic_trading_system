### Riepilogo
Prova 190 FERMATA al cancello 0, come scritto nelle regole. La lista di A ha in comune in media il 90% delle monete con il momento grezzo a 90 giorni (tutti i 182 lunedi' sopra il 60%; minimo mai sotto, massimo 100%); non diviso per la volatilita': 85%. B contro grezzo a 30 giorni: 89%. Le varianti A e B non sono state calcolate (nessun rendimento guardato). Non promettente: la prova non e' stata giudicata.
### La prova come è scritta e scala di tempo
«se sopra 60% con il momento grezzo, è il momento già bocciato con un altro nome: si ferma e si scrive.» Scala: settimanale, lunedi' 2021-07-05 .. 2024-12-23 (182), sviluppo fino al 31 dicembre 2024.
### Implementazione
`research/programma7/centonovantesima.py` (cancello e, pronta ma non eseguita, la prova; riusa funzioni della 189 senza modificarla). Commit dei dati: vedi cancello0.json (non committato per richiesta).
### Varianti provate
Solo la riga «cancello0» (esito FERMATA) in `research/trials/centonovantesima.csv`. A e B non eseguite.
### Risultati
Cancello 0 (media sui lunedi', qualunque lato / stesso lato), file `risultati_centonovantesima/cancello0.json`:
- Monete con segnale A e B: minimo 70, mediana 100, massimo 100.
- A con grezzo 90: 90% / 90%; B con grezzo 30: 89% / 89%; A con grezzo 90 non diviso: 85%.
- A con F5: 54% / 28%; A con G1: 57% / 29%; B con F5: 54% / 29%; B con G1: 56% / 30%; A con B: 60% / 48%.
Rendimento, discesa, Sharpe: non calcolati.
### Variante migliore e sensibilita'
Non applicabile.
### Anomalie e possibili errori di motore o dati
Nessuna. Il «qualunque lato» con F5 e G1 (54-57%) e' in parte caso (liste di 40 monete su 100); il «stesso lato» e' sotto il 31%.
### Varianti non previste che proporrei (non eseguite)
Se si vuole il valore dello studio: tenere solo la parte del residuo che il grezzo non spiega (per esempio residuo meno grezzo, o momento sul residuo con beta dei soli ultimi 30 giorni). Sarebbe una prova nuova.
### Domande aperte
- Il confronto con il momento grezzo per B (30 giorni) e' una mia lettura: la regola nomina solo 90 giorni. Per A la regola e' chiara e basta da sola a fermare.
- Il momento grezzo (M, X1) e' gia' bocciato: la sessione principale conferma il conto delle prove (fermata al cancello 0).
Letture scelte: ddof=1 per la deviazione standard; universo del giorno per il mercato; grezzo diviso la sua deviazione standard (controllo non diviso: 85%).

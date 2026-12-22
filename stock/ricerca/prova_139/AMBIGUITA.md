# Prova 139: ambiguità chiuse prima del calcolo

## Parte A: controllo dell'archivio (scritte il 22 dicembre 2026, prima di calcolare coperture o date; nessun prezzo dopo una notizia)
1. **Le 500 più scambiate dell'anno**: somma sull'anno solare di volume × prezzo medio delle barre mensili non rettificate di Alpaca,
   società anche uscite (entità e barre già scaricate dalla prova 134, `prova_134/dati/`, con i simboli «di allora»); fuori fondi e non azioni.
2. **Coppie (titolo, mese)**: solo i mesi in cui il titolo ha scambi. Coperta = almeno una notizia del mese, in uno dei due file, con uno
   dei simboli dell'entità.
3. **Uscita**: entità la cui ultima barra mensile è prima di dicembre 2024. Contate a parte (e restano anche nel totale).
4. **Data della notizia**: se ha un'ora vera (non 00:00:00) si porta all'ora di New York e si prende il giorno; se è 00:00:00 si tiene il giorno.
5. **100 risultati trimestrali a caso**: presi fra i comunicati dei risultati alla SEC (modulo 8-K, voce 2.02, scaricati dalla prova 22,
   `dati/p22_sec/`) delle società fra le 500 del loro anno, negli anni con copertura almeno 60%; seme 139. La fonte è indipendente dalle notizie.
6. **Data del salto di volume**: il giorno di borsa con più volume da 2 giorni di borsa prima a 2 dopo la data di deposito del comunicato.
7. **La prima notizia**: la prima, da 10 giorni prima a 10 giorni dopo il salto, il cui titolo dice un risultato uscito (parole di risultato e
   di annuncio insieme) e non è un'anteprima (espressioni regolari in `controllo.py`, fissate prima di guardare).
8. **Entro un giorno**: un giorno di borsa (una notizia di venerdì sera o del fine settimana con salto il lunedì conta). Un risultato senza
   nessuna notizia di risultato nella finestra **conta come mancato** (lettura letterale); accanto si scrive la quota fra i soli con notizia.
9. **Soglia**: serve almeno 90 su 100 e almeno 3 anni buoni; altrimenti la prova si ferma, «non misurabile», senza calcolare varianti.

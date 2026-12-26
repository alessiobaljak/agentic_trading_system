# Prova 303 (VG): un lato venduto meno esplosivo per F5, monete grandi o metà Bitcoin

Regole della sessione principale del 26 dicembre 2026, **scritte prima di ogni calcolo**. Idee 321 e 322 (strategy-scout, 26 dicembre, giro delle 08:17), messe insieme perché rispondono alla stessa domanda.

**Da dichiarare**
* Lo scout le stima basse (circa 3 e 2 USDT l'anno su 1.000) e non le proporrebbe. Si provano lo stesso: il principio del proprietario è che decidono i dati, e i dati e il motore ci sono già.
* Sul lato venduto di F5 sono già state provate molte cose, quasi tutte no (97, 184, 187, 204, 206, 223, 274, 288, 293, 298, 299, 302). Una variante che passa di poco va letta con questo peso.
* Lo spunto è il dubbio del proprietario del 25 dicembre («quando il mercato sale questa strategia perde») e la prova 302: sulle vendute il filtro della tendenza vale quanto il caso.

## 1. Il perché
* **Chi vende una moneta piccola** rischia un salto del 50-100% in un giorno; con una moneta grande o con il Bitcoin il salto è molto più piccolo. Nei rialzi le piccole sono quelle che schizzano. Lo studio di riferimento è sulle strategie di tendenza (Grobys e altri 2025,
  crolli per il salto di una moneta sola; letto solo il riassunto): qui è solo uno spunto.
* **Contro**: il funding alto, che è quello che F5 incassa e la ragione per cui vende, sta soprattutto sulle monete piccole. Togliendole si toglie rischio e insieme guadagno.

## 2. Dati, periodo, motore
Solo sviluppo: dal 4 gennaio 2021 al 29 dicembre 2024 (`research/src/vault.py`). Motore orario della prova 302, 300%, stop di conto, ordini, spese e funding senza cambiarli. Riferimento: **F5** ricalcolata nello stesso programma.

## 3. Varianti (2, fissate)
Il lato comprato non cambia in nessuna delle due.
* **VG-A, vendute solo grandi**: il lato venduto si sceglie con la stessa regola di F5 (quinto con il funding più alto, banda 20/40, pesi secondo l'inverso della volatilità), ma fra le **50** monete più scambiate della settimana invece che fra le 100. Classifica degli scambi:
  quella che F5 usa già per le 100. Con meno di 5 vendute in un lunedì vale il lato venduto di F5.
* **VG-B, metà Bitcoin**: ogni peso venduto di F5 si dimezza e l'altra metà del lato (75% del conto) è una vendita del perpetuo del Bitcoin; se F5 ha già il Bitcoin in un lato, i pesi si sommano.

## 4. Controlli (scritti prima)
* **Parità**: con 100 monete e quota zero di Bitcoin le due varianti devono ridare F5 (stessi pesi, scarto massimo 1e-12).
* **Cancello 0** (prima dei rendimenti): VG-A deve cambiare almeno 60 monete-settimana vendute in almeno 40 settimane diverse, almeno 8 settimane in ogni anno. Una variante che non passa si ferma.

## 5. Esame
Contro **F5**, passa se: (1) composto più alto, e in almeno 3 anni su 4; (2) Sharpe non più basso; (3) discesa oraria non più profonda di oltre 3 punti; (4) nessun anno negativo; (5) la differenza in logaritmo supera il suo errore (blocchi di 4 settimane, 1.000 giri, seme 303): sotto si
scrive «pari»; (6) l'esame in vigore (`asticella.esame`) con le 2 varianti nel conto. Chi passa va dal revisore.
**Domanda a parte, non decide**: nelle settimane con il Bitcoin sopra +5% la variante fa meglio di F5? Media, mediana e quota in guadagno nelle quattro classi della prova 302, e guadagno separato dei due lati.

## 6. Tabelle descrittive
Per anno; funding incassato e pagato per lato; spese; giri; giorno peggiore e giorni sotto −4,5%; la perdita più grande fatta da una sola moneta venduta in una settimana; le 10 settimane che fanno più differenza.

## 7. Consegna
`trecentotreesima.py`, `RISULTATI_TRECENTOTREESIMA.md`, `risultati_trecentotreesima/`, `research/trials/trecentotreesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (26 dicembre 2026; verifica in `verifica_trecentotreesima.md`, nessun rendimento guardato)
* **VG-A**: la regola di F5 rifatta dentro le 50, banda compresa, con memoria propria; classifica = mediana degli scambi dei 30 giorni fino a domenica, letta il lunedì; sotto 5 vendute vale il lato venduto di F5 (succede 3 volte).
* **VG-B**: quando F5 compra il Bitcoin (60 settimane) i pesi si sommano e l'esposizione scende da sola (in media 293%, al minimo 238%): non si riporta al 300%. Funding e spese della gamba in Bitcoin come nel motore.
* **Differenza**: in logaritmo, blocchi fissi di 4 settimane a coppie, 1.000 giri, seme 303. Entro un errore «pari», sotto «peggio».
* **La perdita più grande di una sola moneta**: la peggiore moneta-settimana venduta (prezzo più funding, in % del conto, fermata all'ora dello stop); per VG-B con e senza il Bitcoin. Stop invariato, nessun tetto. F5 deve coincidere con quella della prova 302, altrimenti ci si ferma.
* **Cancello 0 passato**: 3.496 vendite cambiate in 191 settimane (38, 52, 52, 49 per anno); parità esatta.
* **Da sapere prima del risultato**: VG-A ha 13 vendute in mediana contro 26 e la più grande sale dal 9,5% al 17,7% del conto: meno monete piccole, ma più concentrazione. Con 1.000 USDT molte variazioni piccole del Bitcoin starebbero sotto il minimo di 100 USDT di
  Binance (97 su 117): il motore non lo simula, il risultato lo deve dire.

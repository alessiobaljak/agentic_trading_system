# Risultati della prova 231 (GX: il funding di Gate.io contro quello di Binance, al contrario)

## Riepilogo
**La prova si è fermata al cancello 0, prima di ogni rendimento** (come scritto nelle regole). Le tre varianti A, B, C non sono state calcolate.
Il segnale (Gate meno Binance, sui 7 o 28 giorni) è in gran parte F5 con un altro nome: correlazione per rango con il punteggio di F5 +0,61 (A, B) e +0,44 (C), contro il limite +0,30;
quota sullo stesso lato di G1 e F5 fino a 72% dei long (limite 35%). Nessun dato dopo il 31 dicembre 2024 letto o stampato.

## La prova come è scritta e scala di tempo
`research/programma7/DUECENTOTRENTUNESIMA.md` (commit cd137f3). Segnale: x = funding di Gate − funding di Binance sui N giorni prima (N 7 per A e B, 28 per C), long il quinto più alto, short il più basso.
A ogni giorno, B e C ogni lunedì. Periodo di sviluppo, gennaio 2023 - 29 dicembre 2024 (ultima settimana finita).

## Implementazione
`research/programma7/duecentotrentunesima.py` (non committato). Lettura Gate solo dai mesi 202301-202412 (mai gli altri), con `vault.pannello_sviluppo` e `vault.ore_sviluppo`.
Il codice di calcolo dei rendimenti (motore a limite veloce, controlli) è scritto ma non eseguito: la parte dopo il cancello non è stata lanciata.

## Varianti provate
Nessuna calcolata (A, B, C registrate come «non_calcolata»). Registro: `research/trials/duecentotrentunesima.csv` (8 righe: unità, abbinamento, tre cancelli, tre varianti).

## Risultati
* Controllo di unità (2024, mediana del valore assoluto per regolamento): BTC 0,0001, ETH 0,0001, SOL 0,0001 (1.098 regolamenti ciascuno): passato (fra 0,00001 e 0,001).
* Abbinamento: 715 contratti Gate nei 24 mesi, 416 tolti perché non monete (azioni, indici, ecc.), 15 senza perpetuo Binance, **284 abbinati**, nessun conflitto. Per mese da 142 (gennaio 2023) a 284 (dicembre 2024) in `risultati_duecentotrentunesima/abbinamento.json`.
  Primo mese con almeno 40 monete: **gennaio 2023**. Prima data con almeno 40 monete con 28 giorni di funding di Gate: **29 gennaio 2023**. Monete con il segnale nell'universo di 100, mediana 81; nessun giorno saltato.
* Cancello 0 (`cancello0.json`), media dei giorni (A: 701 giorni; B e C: 100 lunedì):

| | A | B | C |
|---|---|---|---|
| quota long sullo stesso lato di G1 / F5 | 72,5% / 64,7% | 72,2% / 70,9% | 60,4% / 61,2% |
| quota short sullo stesso lato di G1 / F5 | 44,1% / 36,9% | 44,4% / 41,1% | 35,9% / 34,1% |
| correlazione per rango con il punteggio di F5 | +0,61 | +0,61 | +0,44 |
| con rendimento 7 giorni / 28 giorni / ln volume 30 giorni | −0,04 / −0,01 / −0,09 | −0,03 / −0,01 / −0,10 | −0,02 / 0,00 / −0,10 |
| esito | si ferma | si ferma | si ferma |

Controllo del dato: la correlazione fra funding a 7 giorni di Gate e di Binance fra le monete è +0,65 con le date allineate (massimo a spostamento zero; ±1 giorno 0,60-0,62), le deviazioni standard sono quasi uguali (0,0074 e 0,0076): non è un errore di data o di unità, il segnale contiene −funding di Binance per costruzione e Gate lo segue solo in parte.

## Variante migliore e sensibilità
Non applicabile.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Nota: la correlazione con F5 (+0,61) è molto sopra l'attesa scritta nelle regole (circa +0,2).

## Varianti non previste che proporrei (non eseguite)
Il solo pezzo di x che non è F5 è la parte «Gate − Binance» ripulita dal funding di Binance (residuo di x su −funding di Binance, per giorno). È una variante nuova con una regola nuova, da scrivere e committare prima; non eseguita.

## Domande aperte
Vedi il rapporto alla sessione principale.

## Chiuso prima del calcolo (letture scelte, nessuna cambia l'esito del cancello)
1. Dati Gate: solo i mesi 202301-202412; il giorno di tenuta del 31 dicembre 2022 (mezzo giorno, un regolamento) non si usa. Giorno con funding = almeno un regolamento.
2. Abbinamenti doppi (due contratti Gate sullo stesso simbolo Binance): ce ne sono 0, quindi la regola «vale il primo» non è servita.
3. Prima data D0 = 29 gennaio 2023: conto delle monete abbinate (non solo dell'universo di 100) con 28 giorni pieni di funding Gate.
4. Settimane: B e C dal primo lunedì dal D0 (30 gennaio 2023); A dal D0.
5. Quota sullo stesso lato: media dei giorni della quota dei long (short) di GX che sono anche long (short) nella lista di G1 o di F5 del giorno (G1 e F5 ricalcolati dal D0 senza storia prima); si ferma se uno dei quattro numeri supera il 35%.
6. Correlazioni con rendimento 7 e 28 giorni: in valore assoluto sopra 0,6 si ferma; volume: logaritmo della media del volume in dollari dei 30 giorni prima.
7. Controllo di unità: mediana per ciascuna delle tre monete (non mescolata).

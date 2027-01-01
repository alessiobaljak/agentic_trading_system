# Prova 013: il ritorno dopo il cambio di riferimento di Londra delle 16:00 (regole scritte il 1° gennaio 2027, prima di ogni calcolo)

## Perché dovrebbe funzionare
* Martin D. D. Evans, «Forex trading and the WMR Fix», Journal of Banking & Finance 87 (2018), pagine 233-247: movimenti fuori dal normale prima delle 16:00 che dopo tendono a tornare, di più a fine mese. La finestra del riferimento è stata allargata nel 2015 e i dati dello studio sono in gran parte precedenti: è il punto debole.
* Chi paga: i fondi che devono scambiare proprio al prezzo delle 16:00 (indici, coperture di fine mese) e spingono il prezzo.
* Parenti: forex 3 (verso fisso del dollaro attorno ai riferimenti) e forex 1. Domanda diversa: si va contro il movimento dell'ora prima, solo quando è grande, in qualunque verso.

## Dati
Prezzi a un minuto di HistData 2016-2024.

## Gruppo di coppie (deciso prima)
Le 28 di `PRINCIPALI + INCROCI`. Accanto: le altre 20, tutte le 48, ognuna da sola (contando nella probabilità tutte le 48 per ogni versione).

## Segnale
* Candela di un'ora, **15:00-16:00 di Londra** (con l'ora legale di Londra), almeno 40 minuti presenti.
* corpo = |chiusura - apertura|; forte se ≥ k volte la mediana del corpo della stessa ora nei 60 giorni precedenti (almeno 40).
* Verso dell'operazione: contrario alla candela.

## Entrata e uscita
* Entrata all'apertura del minuto delle 16:05 di Londra (il primo entro le 16:10, altrimenti niente).
* Protezione: lontana dall'entrata quanto il corpo della candela, contro. Se si è comprato si guarda il prezzo di vendita; se si è venduto, quello di acquisto. Riempimento con lo scarto contro, o all'apertura del minuto se è saltato.
* Uscita alle 17:00 di Londra; se manca il prezzo, il primo dopo (con gli interessi se passa le 17:00 di New York).

## Quote e leva
0,5 volte il conto per posizione, totale al massimo 4 volte; se non ci stanno, parti uguali. Scrivere l'esposizione su ogni valuta.

## Spese
`spese.differenza`, `spese.scarto` per ogni ordine, per 3 entro 5 minuti da un dato o riunione (8:30, 10:00, 14:00 di New York; 13:45 o 14:15 di Francoforte). L'entrata alle 16:05 è fuori dalla finestra del riferimento. `spese.notte` se serve.

## Versioni (al massimo tre)
* **A, fissata**: tutti i giorni, k = 3.
* B: tutti i giorni, k = 2.
* C: solo l'ultimo giorno di scambio del mese, k = 1.

La soglia di A è scelta dal conto a mente (spazio sopra le spese), non da un rendimento.

## Conto a mente
Casi contati (senza rendimenti), 28 coppie: A circa 560 l'anno, B circa 1.420, C circa 220. Con un corpo tipico attorno a 0,3% e un ritorno del 15% (ipotesi nostra): 0,045% lordo, meno circa 0,025% di spese, 0,02% × 0,5 × 560 = circa 6% l'anno se è vero.
Come può chiudere ogni anno in guadagno: il riferimento c'è tutti i giorni; il rischio è che il margine dopo le spese sia troppo sottile.

## Esame
`esame.esame(serie, sharpe_versioni)` sul 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto almeno 3, probabilità almeno 0,80 contando le tre versioni. Accanto: 7/10/2016, 3/1/2019, 5/8/2024; quota per valuta; conto con differenza doppia.

## Secondo periodo (2025-2026)
Solo dopo esame e revisione: guadagno netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Ritorno medio più piccolo della spesa; effetto in un anno solo; tutto il guadagno da pochi fine mese.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita): chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Protezioni: di chi ha comprato sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto; se il minuto apre già oltre, si esce all'apertura.
* **Le letture, decise adesso**: (1) il gruppo delle 28 con le tre versioni **decide**; (2) le altre 20 insieme, versione A, stesse quote, esame suo; (3) ognuna delle 48 da sola, versione A, posizione pari a 1 volta il conto, esame intero con `sharpe_versioni` = gli Sharpe delle 48 coppie. Tutte le 48 insieme si riportano soltanto. Una coppia senza operazioni si scrive lo stesso.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
* La differenza intera fra prezzo d'acquisto e di vendita vale anche per misurare la distanza della protezione: si parte dal prezzo d'entrata davvero pagato o ricevuto.

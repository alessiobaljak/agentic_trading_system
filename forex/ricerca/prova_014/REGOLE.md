# Prova 014: giornata stretta e poi rottura, con ordini in attesa (regole scritte il 1° gennaio 2027, prima di ogni calcolo)

## Perché dovrebbe funzionare
* Toby Crabel, «Day Trading with Short Term Price Patterns and Opening Range Breakout», 1990: dopo il giorno più stretto degli ultimi sette l'ampiezza si allarga e la prima rottura tende a proseguire. Dati vecchi e non di valute: è il punto debole.
* Chi paga: chi fa da banco nei giorni calmi e deve inseguire il prezzo quando esce; gli ordini di protezione accumulati ai bordi del giorno stretto.
* Parenti: forex 5 e forex 10 (continuazione), crypto 310 e 327. Domanda diversa: nelle valute, la condizione è il giorno precedente insolitamente stretto.

## Dati
Prezzi a un minuto di HistData 2016-2024 e `dati.giorni` (giorno dalle 17:00 alle 17:00 di New York).

## Gruppo di coppie (deciso prima)
Le 28 di `PRINCIPALI + INCROCI`. Accanto: le altre 20, tutte le 48, ognuna da sola (contando nella probabilità tutte le 48 per ogni versione).

## Segnale
Ieri (ultimo giorno di scambio presente) ha massimo meno minimo più piccolo di ognuno dei 6 giorni prima. Noto alle 17:00 di New York.

## Entrata e uscita
* Dalle **7:00 di Londra** alle **12:00 di New York** (ore legali di ciascuna): ordine a stop di acquisto sul massimo di ieri (livello sul prezzo di acquisto: massimo × (1 + differenza); scatta quando il prezzo di acquisto lo raggiunge) e ordine a stop di vendita sul minimo di ieri (prezzo di vendita). Il primo riempito cancella l'altro.
* Se al primo prezzo dalle 7:00 di Londra il cambio è già fuori da un bordo, o quel prezzo manca per più di 5 minuti, quel giorno niente.
* Riempimento al livello con lo scarto contro, o all'apertura del minuto se è saltato.
* Protezione: l'altro bordo di ieri (se si è comprato si guarda il prezzo di vendita; se si è venduto, quello di acquisto). Si controlla già nel minuto dell'entrata (prudente).
* Uscita alle 16:00 di New York; se manca il prezzo, il primo dopo.

## Quote e leva
0,5 volte il conto per posizione, totale al massimo 4 volte: gli ordini si riempiono in ordine di tempo e quelli oltre il limite si saltano (a pari minuto, parti uguali dello spazio). Scrivere l'esposizione su ogni valuta.

## Spese
`spese.differenza`, `spese.scarto` per ogni ordine, per 3 entro 5 minuti da un dato o riunione (8:30, 10:00, 14:00 di New York; 7:00 o 9:30 di Londra; 13:45 o 14:15 di Francoforte). Niente interessi se si chiude entro le 17:00.

## Versioni (al massimo tre)
* **A, fissata**: giorno più stretto di 7, protezione sull'altro bordo.
* B: giorno più stretto di 7, protezione a metà del giorno di ieri.
* C: giorno più stretto di 4, protezione sull'altro bordo.

## Conto a mente
Casi contati (senza rendimenti), 28 coppie: circa 1.020 ordini riempiti l'anno con 7 giorni (limite alto: conta anche i giorni già fuori alle 7:00), circa 1.700 con 4. Ampiezza tipica del giorno stretto 0,47%. Ipotesi nostra: 0,05% lordo, meno 0,033% di spese, 0,017% × 0,5 × 1.020 = circa 9% l'anno se è vero.
Come può chiudere ogni anno in guadagno: i giorni stretti ci sono ogni anno e su molte coppie; serve che la rottura prosegua anche nei mesi calmi.

## Esame
`esame.esame(serie, sharpe_versioni)` sul 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto almeno 3, probabilità almeno 0,80 contando le tre versioni. Accanto: 7/10/2016, 3/1/2019, 5/8/2024; quota per valuta; conto con differenza doppia.

## Secondo periodo (2025-2026)
Solo dopo esame e revisione: guadagno netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
False rotture più frequenti delle vere dopo le spese; un anno in perdita; guadagno da una sola valuta o da pochi giorni.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita): chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Protezioni: di chi ha comprato sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto; se il minuto apre già oltre, si esce all'apertura.
* **Le letture, decise adesso**: (1) il gruppo delle 28 con le tre versioni **decide**; (2) le altre 20 insieme, versione A, stesse quote, esame suo; (3) ognuna delle 48 da sola, versione A, posizione pari a 1 volta il conto, esame intero con `sharpe_versioni` = gli Sharpe delle 48 coppie. Tutte le 48 insieme si riportano soltanto. Una coppia senza operazioni si scrive lo stesso.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
* Chi compra a stop paga il livello (già sul prezzo d'acquisto) più lo scarto; chi vende a stop riceve il livello meno lo scarto.

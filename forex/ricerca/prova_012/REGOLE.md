# Prova 012: candela forte all'ora dei dati economici, seguita fino a sera (regole scritte il 1° gennaio 2027, prima di ogni calcolo)

## Perché dovrebbe funzionare
* Evans e Lyons, «Do currency markets absorb news quickly?», Journal of International Money and Finance 24 (2005), pagine 197-217: dopo un dato economico gli ordini indotti dalla notizia restano più alti per giorni e continuano a muovere il prezzo.
* Chi paga: chi riequilibra in ritardo (imprese, fondi che si coprono, chi aspetta di capire il dato).
* Contro, detto subito: Andersen, Bollerslev, Diebold e Vega (American Economic Review, 2003) trovano che il livello medio del cambio si aggiusta in pochi minuti. La prova decide fra i due.
* Parenti: forex 5 e forex 10 (altri segnali di continuazione). Domanda diversa: conta solo la candela che cade nell'ora di una pubblicazione.

## Dati
Prezzi a un minuto di HistData 2016-2024 (già presenti). Nessun calendario dei dati: si guardano ore fisse e la forza della candela.

## Gruppo di coppie (deciso prima)
Le 28 coppie fra le otto valute più scambiate (`PRINCIPALI + INCROCI`). Accanto: le altre 20 insieme, tutte le 48 insieme, ognuna da sola (una coppia sola passa solo contando nella probabilità tutte le 48 per ogni versione).

## Segnale
* Tre finestre di 15 minuti, ognuna nella sua ora locale con l'ora legale: **New York 8:30-8:45**; **Londra 9:30-9:45 fino al 31 marzo 2020, 7:00-7:15 dal 1° aprile 2020**; **Sydney 11:30-11:45**. Servono almeno 10 minuti su 15.
* corpo = |chiusura - apertura|. Forte se corpo ≥ k volte la mediana del corpo della stessa finestra nei 60 giorni precedenti con la finestra (almeno 40) **e** corpo diviso apertura ≥ 4 volte `spese.differenza` di quell'ora.
* Verso: quello della candela. Si conosce solo alla fine della finestra.

## Entrata e uscita
* Entrata all'apertura del primo minuto dopo la finestra; se manca per più di 5 minuti, niente operazione.
* Protezione: all'apertura della candela del segnale. Se si è comprato si guarda il prezzo di vendita; se si è venduto, quello di acquisto. Riempimento al livello con lo scarto contro, o all'apertura del minuto se è saltato.
* Uscita alle 16:00 di New York dello stesso giorno di scambio (per Sydney è il giorno di scambio già cominciato). Se manca il prezzo, il primo dopo; se si passano le 17:00 si contano gli interessi.
* Per coppia una sola operazione al giorno (il primo segnale).

## Quote e leva
Ogni posizione vale 0,5 volte il conto all'apertura; totale aperto al massimo 4 volte. Se i segnali di una finestra non ci stanno, lo spazio libero si divide in parti uguali fra loro. Scrivere l'esposizione massima su ogni valuta.

## Spese
`spese.differenza` (metà all'entrata, metà all'uscita), `spese.scarto` per ogni ordine, differenza e scarto per 3 se l'ordine cade entro 5 minuti da: 8:30, 10:00 e 14:00 di New York, 7:00 o 9:30 di Londra, 13:45 o 14:15 di Francoforte. `spese.notte` se serve.

## Versioni (al massimo tre)
* **A, fissata**: k = 3, con la protezione.
* B: k = 5, con la protezione.
* C: k = 3, senza protezione.

## Conto a mente
Casi contati (senza rendimenti): versione A circa 1.530 l'anno sulle 28 coppie, B circa 610. Lo studio non dà un guadagno per operazione di questa regola: ipotesi nostra 0,05% lordo. Spesa di un giro 0,02-0,04%, presa 0,03%. Netto 0,02% × 0,5 × 1.530 = circa 15% l'anno **se l'ipotesi è vera**.
Come può chiudere ogni anno in guadagno: i dati escono tutti i mesi e i casi sono centinaia ogni anno.

## Esame
`esame.esame(serie, sharpe_versioni)` sulla serie giornaliera netta 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto almeno 3, probabilità che non sia fortuna almeno 0,80 contando le tre versioni. Accanto, senza decidere: 7/10/2016, 3/1/2019, 5/8/2024 (il 15/1/2015 è prima del periodo); quota di guadagno per valuta; conto con differenza doppia.

## Secondo periodo (2025-2026)
Si apre solo con esame passato e revisione favorevole. Passa se guadagno netto positivo, Sharpe almeno metà di quello 2016-2024 e discesa non oltre 1,5 volte.

## Cosa la fa fallire
Guadagno lordo per operazione sotto la spesa; un anno in perdita; guadagno tutto da pochi giorni o da una valuta.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita): chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Protezioni: di chi ha comprato sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto; se il minuto apre già oltre, si esce all'apertura.
* **Le letture, decise adesso**: (1) il gruppo delle 28 con le tre versioni **decide**; (2) le altre 20 insieme, versione A, stesse quote, esame suo; (3) ognuna delle 48 da sola, versione A, posizione pari a 1 volta il conto, esame intero con `sharpe_versioni` = gli Sharpe delle 48 coppie. Tutte le 48 insieme si riportano soltanto. Una coppia senza operazioni si scrive lo stesso.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
* Il giorno di scambio comincia alle 17:00 di New York: il primo segnale possibile è Sydney, poi Londra, poi New York.
* Il cambio d'orario dei dati britannici del 1° aprile 2020 non è stato verificato su un calendario: si esegue com'è scritto e si riporta quanto del risultato viene da quella finestra.

# Prova 036: la valuta che si è mossa con pochi scambi torna indietro (volumi dei contratti a termine di Chicago)

Scritte il 1° gennaio 2027, prima di ogni calcolo di rendimenti. Fatti solo conteggi di casi e controlli del dato, fino al 31/12/2024.

## Perché dovrebbe funzionare, e la fonte
* Giovanni Cespa, Antonio Gargano, Steven Riddiough, Lucio Sarno, «Foreign Exchange Volume», Review of Financial Studies 35(5), 2022, pagine 2386-2427 (anche SSRN 3019870). Il movimento di un giorno fatto con scambi insolitamente bassi torna indietro il giorno dopo molto più degli altri; l'effetto dura un giorno solo.
* I numeri letti (17,6% l'anno, rapporto fra guadagno e oscillazione 1,7) vengono da un riassunto di ricerca, **non dal testo dello studio** (il sito ha rifiutato la richiesta): sono un'indicazione, non un controllo. Lo studio usa i volumi del mercato fra banche, che noi non abbiamo.
* Chi paga: chi deve convertire in un giorno in cui pochi scambiano muove il prezzo più del dovuto; chi prende l'altro lato si fa pagare e il prezzo rientra. Con molti scambi il movimento porta più spesso un'informazione e non rientra.
* Dato mai usato: il volume giornaliero dei contratti a termine sulle valute.
* Domanda diversa dalle parenti «il pezzo di movimento che le altre non spiegano torna indietro» e «candele di 1 e 4 ore: la candela estrema in un'ora senza notizie»: qui a dire se il movimento torna è il **volume**, non il prezzo né il calendario.

## Dati
* Volumi: `https://query1.finance.yahoo.com/v8/finance/chart/<S>=F?period1=..&period2=1735689599&interval=1d` con S = 6E, 6B, 6J, 6A, 6C, 6S, 6N (euro, sterlina, yen, dollaro australiano, canadese, franco, neozelandese). Gratuito, senza chiave; provato il 1° gennaio 2027. Si scarica **dal 1° gennaio 2015** (serve storia), una volta sola, si salva in `forex/ricerca/dati/p036/` con la data dello scarico. Mai oltre il 31/12/2024.
* **Difetto del dato (visto nei conteggi):** la serie è quella del contratto più vicino e, dopo le scadenze trimestrali, per alcune sterline, dollari canadesi, australiani e yen mostra per settimane il contratto quasi morto (volumi di poche decine). Perciò il filtro di validità qui sotto.
* Prezzi: `dati.minuti`, coppie EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF, NZDUSD. Interessi e spese: `spese.py`.
* **Controllo prima del calcolo** (senza rendimenti): il volume relativo del 24 giugno 2016 e del 9 novembre 2016 deve essere sopra 1 per tutte le sette (visto: da 1,4 a 5,1) e quello del 23 giugno 2016 vicino a 1. Se la data di Yahoo risulta spostata di un giorno, ci si ferma.

## Volume valido e «pochi scambi»
Per ogni valuta, per ogni giorno di scambio t dal lunedì al venerdì:
1. si scarta t se cade fra 9 giorni di calendario prima e 2 dopo il terzo mercoledì di marzo, giugno, settembre o dicembre (passaggio di contratto);
2. si scarta t se il volume manca, è zero, o è sotto 0,25 volte la mediana dei 250 volumi disponibili prima (almeno 15);
3. volume relativo = volume di t diviso la mediana dei 20 volumi **validi** precedenti (almeno 10);
4. «pochi scambi» se è **sotto 1**.
Casi contati nel 2016-2024: in media 5 valute valide al giorno su 7; giorni con almeno due valute «con pochi scambi»: fra 110 e 163 l'anno (145-163 esclusi il 2017); valute-giorno in quei giorni: circa 600 l'anno (409 nel 2017).

## Segnale e operazioni (versione A, la fissata)
* Movimento di t: prezzo di mezzo della **valuta contro dollaro** (per yen, canadese e franco la coppia si rovescia) dalle 16:00 di New York del giorno di scambio prima alle 16:00 di New York di t (ultimo prezzo prima delle 16:00, non più vecchio di 30 minuti; prezzo di mezzo = `prezzo × (1 + differenza/2)`).
* Si guarda solo il gruppo delle valute valide e «con pochi scambi» in t. Servono almeno due. Al movimento di ognuna si toglie la media del gruppo; il peso è **meno** quel resto, scalato perché la somma dei valori assoluti dei pesi faccia **3** (volte il conto). Quindi si compra chi è andata peggio e si vende chi è andata meglio; sul dollaro l'esposizione netta è zero, salvo arrotondamenti.
* Ora del segnale: volume e prezzo di t sono noti la sera di t (volume provvisorio della borsa). **Entrata alle 3:10 di New York** del giorno di scambio dopo (ora legale di New York; prezzo entro 5 minuti). **Uscita alle 3:10 di New York** del giorno di scambio successivo. Ogni posizione si chiude e si riapre ogni giorno: una differenza intera a giro, senza compensare.
* Nessuna protezione né obiettivo. Nessun ordine in attesa.
* Prezzo mancante all'entrata: quella valuta non si fa quel giorno e gli altri pesi **non** si ricalcolano. Mancante all'uscita: primo prezzo dopo, contando le notti. Se il giorno dopo è quasi vuoto o festivo (fuori da `calendario()`), il giorno di scambio «dopo» è il successivo del calendario.
* Notti: `spese.notte` per ogni passaggio delle 17:00.

## Versioni (tre in tutto)
* **A (fissata)**: come sopra.
* **B, in giornata**: stessa entrata, uscita alle 15:50 di New York dello stesso giorno (nessun interesse).
* **C, volume sicuramente definitivo**: come A, ma entrata e uscita alle 12:10 di New York (il volume definitivo della borsa esce la mattina dopo, verso le 11 di New York).

## Gruppo di coppie
Deciso prima: le **sette principali contro dollaro**. Non si sceglie la coppia.
Letture in più, informative: le 28 coppie fra le otto valute (per un incrocio il volume relativo è la media dei due, e tutte e due devono essere valide); ogni coppia da sola fra le 28 (posizione contro il proprio movimento di t quando ha pochi scambi, 1 volta il conto), con la probabilità contata su tutte le 28. Le altre 20 coppie non hanno il volume: la regola non si può scrivere.

## Spese e leva
Differenza fra acquisto e vendita all'ora in cui si compra (mediana alle 8:10 di New York: da 0,013% a 0,026% sulle sette), scarto 0,002% a ordine, interessi di ogni notte con margine 0,75%. Leva 3 (al massimo 5). Su 10.000 $. Riportare il 15 gennaio 2015 solo se dentro i dati (non lo è), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024.

## Il conto a mente
* Circa 150 giorni l'anno con operazioni, 3 volte il conto per giorno.
* Se lo studio vale circa 3,5 punti base al giorno per ogni dollaro di esposizione (17,6% l'anno diviso 252 giorni e 2 di esposizione): 150 × 3 × 3,5 = **+15,8%** l'anno.
* Spese: differenza circa 1,9 punti base e scarto 0,4, cioè 150 × 3 × 2,3 = −10,3%; margine sugli interessi circa −1,3% (solo A e C).
* Resta circa **+4%** l'anno. Con metà dell'effetto si perde circa 4% l'anno.
* Come può chiudere in guadagno ogni anno: solo se l'effetto è forte quasi quanto nello studio anche con il volume dei contratti a termine, perché i giorni sono tanti (circa 150) e le due gambe tolgono la direzione del dollaro. Probabilità di passare l'esame stimata: circa 5%.

## L'esame (2016-2024)
`ricerca/esame.py` sulla serie di A: guadagno netto positivo dopo tutte le spese; **nessun anno 2016-2024 in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo le versioni A, B, C. Accanto: mesi in guadagno, guadagno per anno, operazione media prima e dopo le spese, conto con la differenza doppia, quota per valuta, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice, versione A: guadagno netto positivo, rapporto fra guadagno e oscillazione almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Il volume dei contratti a termine non dice quello del mercato fra banche; l'effetto c'è solo nella chiusura vera (le prime ore dopo, che saltiamo entrando alle 3:10); le spese mangiano il guadagno; il buco del dato dopo le scadenze lascia troppo pochi giorni; l'effetto dopo il 2019 è sparito.

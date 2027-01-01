# Prova 351: ambiguità chiuse

Scritte il 1° gennaio 2027 alle 15:55 UTC, prima di ogni rendimento. Per ognuna è stata presa la lettura più ovvia.

## Universo e giorni
1. Ogni mese: le serie con più dollari scambiati (media delle 60 sedute fino alla vigilia del primo giorno, almeno 40), chiusura di quella vigilia almeno 5 $, con legame a una società, una sola serie per società (la più scambiata). Prime 300 (versioni A e B), prime 1.000 (C).
2. Società estere: si tolgono DOPO aver preso le 300 (o 1.000), non si rimpiazzano (le regole dicono «i casi veri saranno un poco meno»). Estera = almeno un 6-K depositato nei 365 giorni prima della vigilia (indici trimestrali della SEC).
3. Titoli di prova della borsa tolti prima di ordinare. Fondi: restano fuori perché senza legame a una società; controllato sui nomi (gli unici tre con nome da fondo sono simboli riusati di società vere).
4. La «media giornaliera dei 60 giorni» del limite del 5% è la stessa dell'universo (calcolata al primo del mese).
5. Il primo mese con 40 sedute di storia è aprile 2016: il conto va dal 1° aprile 2016 al 31 dicembre 2024, lo SPY sugli stessi giorni (rendimento totale da `dati/SPY.csv`). Il 2016 è un anno parziale.
6. Sedute corte (chiusura alle 13:00): la finestra resta 16:05-19:59, alla lettera; la «chiusura ufficiale» è quella delle 13:00.

## Segnale
7. Dollari dalle 16:05 = somma di volume per prezzo medio delle barre al minuto fino al minuto t compreso. Mossa dello SPY = ultimo prezzo al minuto fino a t diviso la chiusura giornaliera grezza di Alpaca.
8. Il segnale di un titolo è il PRIMO minuto che rispetta le condizioni 1-3. Se poi è scartato (conti, comunicato, posti pieni) o non è eseguito, quella sera il titolo non si riprova.
9. «9:30 del giorno dopo» = 9:30 del giorno di calendario seguente. È l'unico punto in cui si usa un fatto successivo all'ordine (la data dei conti, annunciata prima).
10. Comunicati: solo il modulo «8-K» (non le correzioni «8-K/A») e 424B2, 424B4, 424B5, accettati dopo le 9:30 e non oltre l'ora dell'ordine (t+16). Alla lettera: le banche che depositano 424B2 ogni giorno restano quasi sempre fuori.

## Ordini e conto
11. Ordine al minuto t+16 (saltato se t+16 è dopo le 19:58), limite = chiusura del minuto t. Eseguito se nelle barre da t+16 con minimo almeno 0,01 $ sotto il limite passano in tutto almeno tre volte i dollari dell'ordine.
12. Quote intere: 40% del valore del conto (contanti, le posizioni della sera prima sono chiuse al mattino). Quota zero: niente ordine.
13. I 5 posti: un ordine in attesa occupa un posto (impegna il potere d'acquisto): i primi 5 ordini della sera, eseguiti o no. Nello stesso minuto viene prima chi è sceso di più rispetto allo SPY.
14. Uscita: prezzo d'asta d'apertura della seduta dopo (`/v2/stocks/auctions`, condizione Q, altrimenti O); se manca, la prima asta dei giorni seguenti; se non c'è mai, l'apertura della barra giornaliera. I casi si contano.
15. Contanti: ogni giorno il conto incassa il tasso dei buoni del Tesoro (`ricerca/contanti.py`) sulla parte non usata la notte prima (1 meno l'esposizione, mai sotto zero). L'esame poi toglie il tasso su tutto il conto.
16. Dividendi, frazionamenti e scorpori fra l'entrata e l'uscita: dall'elenco delle operazioni societarie di Alpaca.

## Dove sta ogni costo di `stock/README.md` (file `conto.py`)
17. Commissione 0. Entrata fuori seduta 0,10% sul controvalore. Asta: scarto 0. 0,0043 $ per azione per lato, entrata e uscita. Tassa SEC 20,60 $ per milione venduto e tassa FINRA 0,000166 $ per azione venduta (al massimo 8,30 $ per ordine), sulle vendite. Debito oltre il 100%: 6,75% l'anno su 360 giorni per ogni notte di calendario; il ricavato dei corti non lo riduce. Prestito dei corti 3% l'anno su 360 giorni sul valore, per ogni notte. Dividendi incassati da lunghi, pagati dai corti. Margine: lunghi 25%, corti il più alto fra 5 $ a quota e 30% (sotto 5 $: il più alto fra 2,50 $ e 100%), controllato sul conto all'entrata e all'uscita. Adesioni volontarie (100 $): non possono capitare in una notte di tenuta. Tetto di notte 200%.

## Versioni
18. B: corti solo sui titoli che oggi Alpaca segna facili da prestare (le uscite dalla borsa restano quindi senza corti). Si salta la vendita se il titolo è sceso del 10% sulla chiusura precedente nella seduta del giorno o in quella prima (regola SEC 201). Condizioni rovesciate: almeno +3%, anche tolto lo SPY; eseguita se il massimo supera il limite di 0,01 $ con tre volte i dollari. «Senza i titoli non facili» coincide con B per costruzione. Accanto: prestito 0% e 15%.
19. C: come A con le prime 1.000.

## Lettura
20. Rimescolato: per ogni operazione eseguita di A si compra un titolo a caso fra quelli dell'universo di A di quel mese, senza conti quella sera e con almeno uno scambio fra le 16:05 e il minuto del segnale, al suo ultimo prezzo fino a quel minuto, senza condizione di esecuzione; stesse quote, spese e uscita. 100 giri, seme 351.
21. Esame con `contanti=`, `n_versioni=3`, gli Sharpe di A, B, C. Le due probabilità: Sharpe sopra quello dello SPY (`confronto_spy`) e serie differenza dal SPY con lo sconto per 3 versioni. Accanto, con i giorni efficaci mai sopra quelli veri.
22. Mesi in guadagno: guadagno composto del conto, interessi compresi (accanto: oltre gli interessi).

Aggiunte alle 16:15 UTC, sempre prima di ogni rendimento:
26. «Il guadagno viene da meno di 10 casi»: vero se, tolte le 9 operazioni migliori, la somma dei guadagni (ognuno in quota del conto) non è più positiva.
27. «Il rientro mediano è sotto le spese»: mediana di (asta d'uscita / prezzo d'entrata − 1), col segno del lato, contro le spese medie di un'operazione in percento del controvalore.
28. B usa le stesse 5 posizioni per comprati e venduti, nell'ordine di arrivo.
29. I 100 giri del rimescolato: «il criterio passa» se il giro rende l'anno più dello SPY e ha una discesa non peggiore.

Aggiunta alle 20:26 UTC, prima di ogni rendimento, ma DOPO aver visto di quale caso si tratta (va detto):
30. Titolo comprato e poi sospeso, senza nessuna asta né barra su Alpaca (un solo caso: Silicon Valley Bank, comprata il 9 marzo 2023 a 102,50 $; ripresa solo fuori borsa, dati che l'abbonamento non dà). La «prima asta disponibile» non c'è: l'uscita vale zero. È la lettura prudente; il prezzo vero fuori borsa non è verificato.

Risultati dei controlli (prima dei rendimenti): esecuzioni confermate sugli scambi singoli 20 su 20; segnali persi dal filtro sulle barre di un'ora 0 su 20 in 12 sere.

## Controlli dei dati, con la soglia scritta prima
23. Barre al minuto senza `asof`; dove la barra giornaliera non torna con `barre_tutte` (oltre 0,5%) si richiede con `asof` al primo del mese; i giorni che non tornano neanche così si tolgono e si contano.
24. Le barre al minuto si scaricano solo per chi nella barra di un'ora 16:00-19:59 si è mosso di almeno il 3%; si controlla su alcune sere con lo scarico intero che non si perda nessun segnale.
25. Venti esecuzioni di A a caso (seme 351) ricontrollate sugli scambi singoli prima dei rendimenti: valgono solo gli scambi sotto il limite senza condizioni di ritardo o fuori sequenza (Z, U, L, P, 4, 7, 9, B, W, C, N, R). Il controllo fallisce se più di 2 casi su 20 non arrivano a tre volte l'ordine.

# Prova 371 — Una rete che impara sui residui: quando un titolo si è staccato dai suoi simili, e se torna
Scritta da strategy-scout-azioni il 2 gennaio 2027, prima di ogni calcolo. Di dati si sono fatti solo conteggi (universo e prezzi), nessun rendimento.

## Perché dovrebbe funzionare, e la fonte
* Chi compra o vende in fretta un titolo solo (un fondo con riscatti, un ordine grosso) lo allontana dai titoli che si muovono come lui. Chi fornisce liquidità viene pagato quando il pezzo «suo» (il residuo) torna.
  Il ritorno non ha sempre la stessa forma: a volte lo scarto continua, a volte torna piano, a volte di scatto. Una rete piccola che legge la strada degli ultimi 30 giorni lo può distinguere, una soglia fissa no.
* Guijarro-Ordonez, Pelger, Zanotti, «Deep Learning Statistical Arbitrage», Management Science (https://arxiv.org/abs/2106.04028): residui da fattori, rete (filtri nel tempo più attenzione) sugli ultimi 30 giorni,
  pesi scelti per massimizzare il guadagno diviso il rischio, 2002-2016 mai visti in stima; netto di spese ancora positivo.
* Epstein, Wang, Choi, Pelger, «Attention Factors for Statistical Arbitrage», 2025 (https://arxiv.org/html/2510.11616v1): 500 titoli grandi, 1998-2021 fuori stima. La versione a due passi (fattori presi dai soli
  prezzi, poi la rete) dà, netta, circa l'8% l'anno con lordo 100% (comprato 50, venduto 50) e circa 1,5 di guadagno diviso rischio; spese dello studio: 0,05% sugli scambi e 0,01% sul venduto.
* Contro: il 2016-2024 non è riportato a parte; lo studio scambia alla chiusura, noi all'apertura dopo; copie pubbliche su GitHub con dati gratuiti trovano molto meno.

## Parenti (solo il nome) e la domanda diversa
Prove 4, 33, 93, 97, 368, 370. Qui: la rete legge solo la strada del residuo, sceglie i pesi ogni giorno e impara il guadagno netto diviso il rischio (non una soglia fissa, non 480 misure per ordinare a 5 sedute, non il
disegno del grafico). La ricerca dei doppioni per Pelger, Guijarro, Zanotti ed Epstein non trova niente.

## Dati e disponibilità
Già in casa, gratuiti (Alpaca): `dati/barre_tutte.parquet` (`o_a`, `c_a` passati da `rettifiche.correggi()`, `c_r`, `dollari`), `dati/legame_tutte.parquet` con `attacca_serie()` (`serie_complete.py`), SPY per la
copertura (Alpaca o `SPY.csv`). Niente dati nuovi. Solo fino al 31/12/2024. Calcolo: torch e sklearn presenti; la rete è piccola e gira sui processori, una colonna alla volta, sotto 1,5 GB.

## Universo
A fine mese, per il mese dopo: le 500 serie con la mediana dei dollari scambiati (21 sedute) più alta fra quelle con legame a una società (così i fondi restano fuori), prezzo grezzo da 5 $, almeno 126 sedute di
storia; fuori le barre a volume zero e le serie di prova CBX, IGZ, ZBZX e IBO fino al 2018. Doppie classi e doppi nomi della stessa società: una sola, la più scambiata.
Conteggio fatto (con 252 sedute di storia): 500 titoli al mese in tutti i mesi dal 2017 al 2024; il 500° scambia circa 116 milioni di dollari al giorno. Con 126 sedute l'universo parte prima (da contare).
Controllo a mano, 10 presi a caso a giugno 2019: KEY, VIAB, PEP, CELG, SE, EPD, S, ORCL, OMC, ISRG: tutte società quotate, nessun fondo.

## Segnale e ora in cui è noto
1. Dopo la chiusura del giorno t: rendimenti giornalieri chiusura-chiusura dei 500 titoli. Fattori: le prime 8 componenti principali della matrice di correlazione delle ultime 126 sedute (lo studio usa 252: si
   accorcia perché le barre partono dal 2016). Per ogni titolo, legame con i fattori sulle ultime 60 sedute; residuo = rendimento meno la parte dei fattori, stimata senza il giorno stesso.
2. Ingresso della rete: la somma progressiva degli ultimi 30 residui (i legami del giorno applicati a quei 30), una serie per titolo.
3. Rete come nello studio: due strati di filtri nel tempo (8 filtri, larghezza 2), un blocco di attenzione con 4 teste, uno strato finale; un numero per titolo. I numeri sono i pesi sui residui, si trasformano in pesi
   sui titoli (residuo = titolo meno il suo paniere di fattori), la somma dei valori assoluti fa 1.
4. Stima: si massimizza il guadagno diviso il rischio dei rendimenti netti (spese sotto), dall'apertura di t+1 all'apertura di t+2. Finestra che si allarga dal primo residuo fino a 1.000 sedute e poi scorre; si
   ristima ogni 125 sedute; la prima stima usa fino al 31/12/2017, si decide dal 2018. Adam, passo 0,001, 100 giri, gruppi di 125 giorni, pesi di partenza di torch con semi 1, 2, 3, 4, 5: si usa la media delle 5 reti.
   Nessuna scelta di misure della rete guardando i risultati. Il bersaglio della stima non passa mai il giorno della decisione (si tolgono gli ultimi 2 giorni).

## Entrata, uscita, quote, spese
* Decisione la sera di t, ordini nell'asta d'apertura di t+1, quote intere, ogni giorno si porta il conto ai pesi nuovi (la tenuta è quindi di almeno un giorno).
* Versione A (fissata): i 25 pesi positivi più grandi comprati e i 25 negativi più grandi venduti allo scoperto, dentro ogni lato in proporzione al peso, comprato 100% e venduto 100% del conto meno la copertura:
  la differenza di legame con lo SPY (60 sedute) si chiude comprando o vendendo SPY, e tutto insieme resta entro il 200%. Un titolo il cui prezzo supera la sua quota si salta e si passa al successivo. Parità: il più scambiato.
* Vendite allo scoperto: se in t il titolo ha toccato -10% (regola SEC 201, minimo dalle barre grezze di Alpaca o, se mancano, la chiusura) la vendita nuova si salta. Prestito 3% l'anno sul valore vero; dividendi dentro
  i prezzi corretti; tasse di vendita SEC e FINRA.
* Scarto: 0,02% per lato sulle 100 più scambiate, 0,05% sulle altre, **anche in asta** (più prudente della tabella); accanto, solo come informazione, scarto zero in asta. In più le righe della regola dei corti di
  `INCARICHI.md` (prestito zero, prestito cinque volte, senza i titoli oggi non facili da prestare).
* Riportare sempre quanto è davvero investita ogni gamba, le posizioni saltate e quante non si aprono con 10.000 $.

## Le versioni (tre)
* A, fissata: sopra.
* B: gli stessi pesi su tutti i 500 titoli (fedele allo studio). Con 10.000 $ non si può fare: quasi tutte le posizioni corte valgono meno di una quota; si dice quante.
* C: come A, ma con i fattori «ad attenzione» del secondo studio, stimati insieme alla rete, con misure dei soli prezzi e volumi (rendimenti di 1, 5, 21, 126 sedute, variabilità di 21, dollari scambiati), 8 fattori.

## Lettura scritta prima (versione A)
1. Rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri in cui i numeri della rete sono scambiati fra i titoli (stesso scambio per tutto un mese, stesse spese e quote): il criterio 1 passa al massimo 5 volte.
4. Esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80. **Anni 2016 e 2017: non si decide (servono per la prima stima) e non contano né a favore né contro**; i
   giorni giudicati sono 2018-2024 e lo si scrive in cima. Con 7 anni il t da 3 chiede un guadagno diviso rischio di circa 1,15.

## Come può guadagnare in un anno di borsa in calo
È comprata e venduta per la stessa somma e senza legame con lo SPY: il guadagno viene dai residui che tornano, non dalla direzione della borsa.

## Conto a mente
Circa 250 giorni l'anno, 50 posizioni. Studio, due passi: circa 8% netto con lordo 100%; a lordo 200% circa 16%, meno il prestito già in buona parte contato, contro uno SPY di circa 14% l'anno. Quindi **ci arriva solo se
il risultato dello studio regge per intero**. Nostra stima onesta: con scambio all'apertura, 25 titoli per lato e anni dopo la pubblicazione, 0-10% l'anno; probabilità di passare l'esame circa 1 su 20. Se regge, vale
10-17 punti l'anno quasi slegati dalla borsa.

## Secondo periodo (2025-2026)
Si apre solo dopo lettura, esame e PASS del revisore, con lo stesso codice e la stessa ristima ogni 125 sedute: la A deve rendere più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
Lordo che se ne va in spese (il portafoglio si rigira quasi ogni giorno); il ritorno del residuo che avviene di notte, prima della nostra asta; una perdita in un anno di rotazioni violente (2020, 2021); B che
funziona e A no (il guadagno sta nella dispersione, che 10.000 $ non comprano); le cinque reti che non si somigliano (allora è rumore).

## Aggiunta del 2 gennaio 2027, 16:08 UTC: la base del proprietario (prima del giudizio)
Il proprietario: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso [...] questa è la base di partenza». Quindi nell'esame gli anni che bocciano sono quelli **dal 2021**; un anno in perdita fra il 2016 e il 2020 si scrive accanto e non boccia (a parità di tutto il resto è meglio chi non perde dal 2018). Il resto dell'esame non cambia. Lo applica `stock/ricerca/giudizio.py`.

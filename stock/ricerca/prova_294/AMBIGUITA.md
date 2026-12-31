# Prova 294: letture scelte prima di ogni rendimento (31 dicembre 2026, ore 12:30 UTC)

## Universo e segnale
1. Ordine dei filtri: prima società nota (`attacca_serie`), chiusura grezza almeno 5 $ con una barra nell'ultima seduta di t, fuori i fondi, una sola classe per società (la più scambiata nel mese); poi le 1.500 con più dollari nel mese.
2. Fondi quotati (elenco proprio): nome del titolo da ETF, fondo, ProShares, iShares, SPDR, indice e simili, oppure codice SIC 6221 o 6726. Chi non ha il codice SIC resta nell'universo ma non si collega a nessuno (così escono anche i fondi chiusi senza codice).
3. SIC: campo `sic` dei depositi SEC di oggi, preso dal file unico `submissions.zip` già in casa (stessa fonte delle pagine CIK….json); le società che mancano si chiedono alla SEC.
4. Consigliere: modulo depositato dopo l'ultima seduta di t meno 24 mesi e fino all'ultima seduta di t compresa. «Più di 10 società» si conta su tutte le società dei moduli nella finestra, non solo sull'universo.
5. Rendimento del mese: chiusura corretta dell'ultima seduta di t sull'ultima di t-1, classe più scambiata, con `correggi()`. Chi non ha la chiusura di t-1 non entra nella media delle collegate ma può avere un punteggio. SPY: chiusura corretta di `SPY.csv`, stessi giorni.
6. Quinti: un quinto = numero delle società con punteggio diviso 5, arrotondato per difetto; parità risolta per numero della società.

## Pesi
7. Valore di borsa all'ultima seduta di t: chiusura grezza per numero di azioni del frontespizio depositato prima di quel giorno (dati di non più di 540 giorni), dove manca dalle voci di `conti/`. Meno di 1 milione di azioni non vale.
8. Il numero di azioni si aggiorna per i frazionamenti fra la sua data e il giorno del prezzo (elenco di Alpaca, confermati dal salto del prezzo, come il codice della prova 291). Se differisce più di 20 volte dalla media ponderata delle azioni dei bilanci (errore di unità), vale la media.
9. Chi non ha il valore di borsa resta nel segnale ma non si compra né si vende (si dice quante sono).
10. Tetto del 10%: per lato, l'eccesso si ridistribuisce in proporzione; con meno di 10 società ciascuna pesa 10% e il resto resta in contanti.
11. V3: «consigliere comune» = consigliere della società che lo è anche di almeno una collegata. La compravendita (P per il lato lungo, S per il corto) è sua, sulle azioni di quella società, in un modulo depositato negli ultimi 6 mesi. Il filtro si applica dentro il quinto già formato.

## Esecuzione
12. Prezzo: asta di chiusura della prima seduta di t+1 (asta vera di Alpaca; se manca o dista oltre il 10% dalla chiusura della barra, la barra: si conta quante). Primo acquisto 1 febbraio 2016; ultimo cambio inizio dicembre 2024; al 31/12/2024 si valuta senza chiudere.
13. A ogni cambio ogni posizione torna al peso nuovo (si scambia solo la differenza); fra un cambio e l'altro non si tocca niente. Corti a quote intere per difetto, lunghi a frazioni. Titolo senza barra quel giorno: non si scambia.
14. Titolo che finisce le barre: chiuso all'ultimo prezzo; chi cambia serie (stessa società, stessa chiusura) continua.

## Dove sta ogni costo di `stock/README.md` (file `conto.py`)
* Commissione Alpaca 0: nessuna riga. 0,0043 $ per azione per lato nelle aste: `spese()`.
* Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (massimo 8,30) sulle vendite: `spese()`.
* Scarto 0 perché tutto in asta (accanto, solo informazione, 0,05% per lato).
* Prestito 3% l'anno sui corti, giorni di calendario su 360: `gira()`. «Difficili da prestare»: sul passato non c'è il segno, non si scarta niente; accanto, solo informazione, prestito zero e prestito contato a lotti di 100.
* Dividendi: i prezzi corretti li comprendono (il corto li paga).
* Adesione a operazioni volontarie 100 $: il conto non aderisce a nessuna, costo zero.
* Debito 6,75% sui lunghi oltre il 100% del conto, ricavato dei corti non compensato: `gira()`.
* Margine dei corti e dei lunghi, controllo ogni giorno e chiusura forzata, conto mai sotto zero: `gira()`.
* Contanti: interessi (`contanti.py`) solo sulla parte del conto non investita nei lunghi; il ricavato dei corti non rende.

## Lettura
15. Segnale rimescolato: seme 294, 200 giri, i punteggi si mescolano fra le società collegate con punteggio di quel mese, poi V1 intera con le stesse spese. Passa al massimo in 10 giri.
16. Le due probabilità: Sharpe oltre i contanti sopra quello dello SPY, e serie «strategia meno SPY» con lo sconto per le 3 versioni. Giorni efficaci mai sopra i giorni veri nella colonna accanto.

## Aggiunte delle 12:56 UTC, sempre prima di ogni rendimento (controllo dei soli valori di borsa e dei conteggi)
17. Numeri di azioni con errore di unità (visti YUM, AJG, CCL, PKG a mille o un milione di volte): un numero oltre 100 volte lontano dalla mediana di tutti i numeri già noti della società non vale; si passa alla fonte dopo (frontespizio, bilancio, media ponderata). Resta il controllo delle 20 volte del punto 8.
18. Frazionamenti (cambia il punto 8): si applicano solo quelli dopo la data di **deposito** del numero, non dopo la data di riferimento (un numero depositato dopo il frazionamento è già aggiornato: GOOGL 2022 e SHW 2021 risultavano moltiplicati due volte).
19. Conteggi contro quelli delle regole: collegate 1.205 contro 1.206 (dicembre 2016) e 1.134 contro 1.169 (novembre 2024), mediana 5 contro 5 e 4 contro 5, coppie 3.466 contro 3.878 e 2.998 contro 3.431 (circa 12% in meno). La soglia delle 10 società non spiega la differenza; il conteggio delle regole non ha il suo codice. Si va avanti con la lettura scritta sopra.

## Limiti noti
Codice SIC di oggi; società con più classi di azioni col numero di una sola classe; dopo fusioni o scorpori il numero di azioni resta vecchio per qualche mese; il rendimento di chi esce dalla borsa dopo l'ultima barra non c'è.

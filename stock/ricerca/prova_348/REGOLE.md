# Prova 348: la notte con il modello, con lo SPY al posto dei 25 titoli venduti (regole scritte prima del calcolo, 1° gennaio 2027)

Variante della strategia del paper «la notte con il modello» (prova 176, versione V2: l'**originale**). Entra, se mai, **accanto**: l'originale resta com'è.

## 1. Cosa cambia e perché
L'originale compra 25 titoli e ne vende 25 allo scoperto, dalla chiusura all'apertura. La variante compra **gli stessi 25** e, al posto dei 25 venduti, vende allo scoperto **lo SPY** per lo stesso valore. Modello, punteggi, titoli comprati, orari: tutto invariato.

* La commissione d'asta è **per azione** (0,0043 $ per lato). Per vendere 5.000 $ di titoli da poche decine di dollari si pagano alcune centinaia di azioni; per 5.000 $ di SPY una ventina. La spesa della gamba venduta quasi sparisce.
* Il modello impara il rendimento della notte **meno quello dello SPY**: comprare i titoli alti in classifica e vendere lo SPY è esattamente la scommessa che ha imparato.
* Lo SPY a quote intere si copre quasi per intero (nell'originale una parte della gamba venduta non si apre) e non dipende dall'elenco dei titoli vendibili di oggi, che nel 2018-2024 non si conosceva.

**Perché potrebbe non funzionare**: la gamba venduta dell'originale può guadagnare più di quanto costa (il modello sceglie anche i titoli che di notte scendono); con 25 titoli contro un indice le notti sono più mosse e la discesa può peggiorare.

**Doppioni controllati per nome** (`python3 -m research.src.registro --doppioni`): la 178 ha provato lo SPY **in aggiunta** alle due gambe (copertura del mercato rimasto), la 208 ha misurato i soli comprati **senza** copertura; 194 e 197 toccano prezzo e numero dei titoli. La sostituzione dei venduti con lo SPY non risulta calcolata.

## 2. Cosa ho già visto (da leggere prima di credere al risultato)
Chi scrive migliora una strategia in corso: dell'originale ha visto tutto, anno per anno, compreso il 2025-2026, e di due varianti parenti il riassunto. Non ha visto nessun rendimento dei 25 comprati meno lo SPY, né della gamba venduta da sola. I dettagli, con i numeri, sono in `../../miglioramenti/VISTO_348.md`.
L'idea nasce per togliere spese. Nessun parametro è scelto guardando un anno. Il 2018-2024 è già stato visto con l'originale: la conferma vera sono le notti in avanti.

## 3. Le versioni (tre, nessun'altra)
| Versione | Gamba venduta | |
|---|---|---|
| **V0** | solo SPY, per il valore della gamba comprata effettivamente aperta | **fissata** |
| V1 | i 12 titoli col punteggio più basso fra i 25 venduti dell'originale (stesso peso di oggi, 1/50 del conto), SPY per il resto fino al valore della gamba comprata | accanto |
| V2 | solo SPY, per il valore comprato moltiplicato per la sensibilità dei comprati allo SPY di notte | accanto |

Solo V0 decide; le altre non la sostituiscono.

* **V2, sensibilità**: pendenza del rendimento notturno della gamba comprata (pesata per valore) sul rendimento notturno dello SPY nelle 60 notti già concluse prima della decisione, fra 0 e 1,5; nelle prime 60 notti vale 1. Lordo mai oltre 1,25 volte il conto.
* **Quote dello SPY**: valore voluto diviso la chiusura dello SPY del giorno prima, arrotondato all'intero più vicino; valore aperto = quote × chiusura del giorno.
* **Notte dello SPY venduto**: (apertura del giorno dopo + eventuale dividendo) / chiusura del giorno − 1, da `dati/SPY.csv` (il dividendo si ricava dal rapporto fra chiusura aggiustata e non; chi è venduto lo paga). Prima del conto si confronta con `nspy` della tavola: differenze solo nei giorni di stacco, oppure ci si ferma.
* **Vendita vietata dopo un calo del 10% (regola SEC 201)**: se il minimo dello SPY del giorno o del giorno prima è almeno 10% sotto la chiusura precedente, quella notte la copertura con lo SPY si salta (si tengono i comprati scoperti). Si dice quante notti sono.

## 4. Il conto
10.000 $, **quote intere**, leva 1, `dati/p176d/tavola.parquet` con la pulizia `prova_176/conto_finale.pulita`, notti con giorno prima del 31/12/2024. Codice del conto nuovo in questa cartella, sullo stampo di `prova_258/conto.mio`.
Spese di `stock/README.md`, uguali per originale e varianti, SPY compreso: 0 scarto nelle aste; commissione d'asta **0,0043 $ per azione per lato**; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta (al massimo 8,30 $ a ordine); prestito 3% l'anno su tutto il venduto; contanti al rendimento del buono del Tesoro su metà del conto (come l'originale). A leva 1 non c'è debito.
**Accanto**, per tutte le righe: lo stesso conto con 0,01% di scarto per lato in più (informazione, non decide).
Detto a parte: il piano di Alpaca che usa le aste chiede 30.000 $ di deposito; 10.000 $ è la base di tutte le strategie e non dice che il conto si possa aprire.

## 5. Parità, prima di ogni rendimento delle varianti
1. Il codice nuovo, con 0,01% di scarto, deve rifare la colonna `originale_G1` di `prova_258/risultati/serie.csv.gz`: stessi giorni, differenza massima 1e-8.
2. I titoli comprati di V0, V1 e V2 sono gli stessi dell'originale, notte per notte, con le stesse quote.
3. Poi lo stesso codice, senza scarto in più, dà l'originale con cui si confronta: stessa tavola, stesse quote intere, stesse spese.
Se uno fallisce ci si ferma e si cerca il perché.

## 6. La lettura, scritta prima (tutte, sulla V0, 2018-2024, senza scarto in più)
1. **Contro lo SPY**: rende l'anno (composto) più dello SPY degli stessi giorni, con la discesa più grande non peggiore.
2. **Meglio dell'originale**: rende l'anno più dell'originale, con la discesa al massimo 1 punto peggiore della sua.
3. **Meglio dell'originale non per caso**: tutte e due le probabilità almeno 0,80 (il suo Sharpe, oltre i contanti, sopra quello dell'originale; la serie differenza V0 − originale con lo sconto per 3 versioni).
4. **Battere lo SPY**: le due probabilità almeno 0,80, come in `stock/README.md` (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=` delle tre, `n_versioni=3`).
5. **Non solo due anni**: tolti il 2020 e il 2021, la V0 rende ancora più dell'originale.
6. **Segnale rimescolato**: 100 giri (seme 348) con punteggi a caso al posto del modello per scegliere i 25 comprati, stessa copertura; al massimo 5 su 100 rendono quanto la V0 o di più.
7. **Esame intero** con `ricerca/giudizio.py`: **nessun anno in perdita** oltre gli interessi (guardato anche col guadagno composto), t robusto almeno 3, probabilità almeno 0,80.

Si riportano accanto, senza decidere: anno per anno, **mesi in guadagno su cento** (mesi con almeno 10 sedute; anche originale e SPY), discesa, notte peggiore, commissione in dollari l'anno di ogni gamba, sensibilità allo SPY, la riga con 0,01% in più, i giorni efficaci contro i veri, la V1 e la V2.

## 7. Il periodo chiuso
Si apre solo se passano **tutte** le sette condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice, il 2025-2026. Cosa deve succedere: la V0 rende più dello SPY degli stessi giorni con discesa non peggiore **e** più dell'originale. Solo allora va nel paper, accanto all'originale. Il 2025-2026 di questa famiglia è già stato guardato molte volte: non è una conferma pulita.

## 8. Quando è fallita
Manca una sola condizione. Niente ritocchi a numero di titoli, quota della copertura, soglie o finestre dopo il risultato.

## Nota della sessione (1° gennaio 2027, 14:31 UTC, nessun rendimento delle varianti visto)
* **Fonte dei prezzi dello SPY** (cambia solo il punto «Notte dello SPY venduto» della sezione 3): la gamba venduta usa i prezzi ufficiali d'asta dello SPY di `dati/aste1500` (chiusura del giorno, apertura del giorno dopo), la stessa fonte dei titoli comprati, più il dividendo ricavato da `dati/SPY.csv`.
  È il prezzo a cui l'ordine si eseguirebbe davvero. Le chiusure di Yahoo e la colonna `nspy` della tavola (barre giornaliere) se ne discostano di oltre 0,10% in 10 e 29 notti su 1.760.
* Il controllo prima del conto diventa: il prezzo d'asta c'è in tutte le notti del periodo, e nessuna notte d'asta dista oltre 1% da Yahoo senza una spiegazione scritta. Il confronto con Yahoo e con `nspy` resta come informazione.
* Versioni, lettura ed esame non cambiano. Il modello e i titoli comprati restano quelli dell'originale.

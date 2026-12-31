# Prova 296: la notte dello stacco della cedola

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento è stato guardato (`conta_casi.py` conta solo i casi).

## Perché dovrebbe funzionare
Il giorno dello stacco chi compra non ha più diritto alla cedola, e il prezzo d'apertura dovrebbe scendere di quanto vale la cedola. Gli studi trovano che in media scende di meno: chi tiene l'azione per una notte incassa la cedola e perde meno di quella.
Chi paga: chi vende prima dello stacco per non incassare la cedola (tasse) e chi lascia ordini che non si aggiustano allo stesso modo sui due lati.

Fonti:
* Elton e Gruber, «Marginal Stockholder Tax Rates and the Clientele Effect», 1970 (tasse).
* Dubofsky, 1992: gli ordini limite in attesa vengono ridotti sul lato d'acquisto e non su quello di vendita.
* Frank e Jagannathan, «Why do stock prices drop by less than the value of the dividend?», 1998 (mercato senza tasse sulle cedole).
* Paudel e altri, «Nasdaq ex-day behavior: an out-of-sample test», https://onlinelibrary.wiley.com/doi/abs/10.1002/rfe.1083
* Cedole straordinarie: https://link.springer.com/article/10.1007/s12197-015-9317-7

Parenti (solo nomi): azioni 15 (premio del mese del dividendo), 159 (giorno del pagamento), 185 (giorni di molti pagamenti). Domanda diversa: la sola notte fra l'ultimo giorno con diritto e l'apertura dello stacco, titolo per titolo.

Guadagno atteso (stima di chi scrive, non misurata): al lordo alcuni punti sopra lo SPY l'anno; al netto della ritenuta poco o niente. Probabilità di passare tutto l'esame: bassa, circa una su dieci. L'idea si prova perché il dato decide.

## Dati
* Cedole: Alpaca, `https://data.alpaca.markets/v1/corporate-actions?types=cash_dividend` (controllato: risponde dal 2016, comprese società uscite dalla borsa; campi `ex_date`, `rate`, `special`, `foreign`). Il filtro di date della richiesta guarda la data di lavorazione: si scarica dal 1/1/2016 al 31/12/2024 con margine e si filtra su `ex_date`, mai oltre il 31/12/2024. Doppioni per (simbolo, data) sommati se importi diversi, contati una volta se uguali.
* Prezzi di entrata e uscita: le aste, `v2/stocks/auctions` (controllata: risponde dal 2016). Si prende l'asta con più quote (chiusura: condizione 6; apertura: condizione O). Senza asta il caso si salta e si conta.
* Universo e volumi: `serie_complete.barre()` e `attacca_serie()`; `correggi()` di `rettifiche.py`; barre a volume zero buttate.
* SPY: rendimento totale da Yahoo (`ricerca/dati/SPY.csv`), diviso in notte e giorno con le aste di SPY; la cedola di SPY va alla notte del suo stacco.
* Casi contati in tre mesi campione (marzo 2016, giugno 2020, settembre 2024, con date di stacco anche attorno al mese): cedola almeno 0,5% del prezzo, 340-380 casi per mese, quasi in ogni seduta; almeno 1%, circa 140-150.

## Universo (noto la sera prima)
* Società americane legate a una società della SEC da `attacca_serie()`; fuori i fondi (elenco proprio per nome e modulo) e le cedole segnate `foreign`.
* Chiusura grezza del giorno t-2 almeno 5 $; mediana dei dollari scambiati nelle 20 sedute fino a t-2 almeno 5 milioni.
* Fuori i casi con un frazionamento o uno scorporo lo stesso giorno (elenco delle operazioni societarie di Alpaca).

## Segnale, entrata, uscita
* t = giorno dello stacco. La data è pubblica da almeno 10 giorni (regola 10b-17 della SEC). Importo e data si considerano noti alle 15:45 di t-1; nessun altro dato del giorno t-1 entra nella scelta (rendimento della cedola = importo / chiusura grezza di t-2).
* Ordini in asta di chiusura di t-1 (limite di Alpaca: 15:50), vendita in asta di apertura di t (ordine prima delle 9:28).
* Peso: il più piccolo fra 5% del conto e 100% diviso il numero di casi della notte. La parte non usata resta nello SPY.
* Di giorno il conto è tutto in SPY (comprato all'asta d'apertura). La sera si vende lo SPY che serve e si comprano i titoli. Nessun debito, nessun corto.
* Rendimento del giorno: (1 + (1 - w) x notte SPY + somma peso_i x notte_i) x (1 + giorno SPY) - 1, dove w = somma dei pesi e notte_i = (apertura grezza di t + cedola netta) / chiusura grezza di t-1 - 1.
* Spese: nelle aste nessuno scarto; tassa SEC e tassa FINRA sulle vendite; 0,0043 $ per azione per lato. Quote intere nelle aste, conto da 10.000 $: dire quanti casi non si possono comprare (500 $ a titolo in V1).
* Regola dei trader giornalieri: lo SPY comprato all'apertura e venduto alla chiusura è un'operazione nella giornata. Secondo le fonti pubbliche il minimo di 25.000 $ è stato abolito e sostituito da un margine calcolato in giornata (https://www.finra.org/rules-guidance/notices/26-10); prima del paper si verifica cosa applica Alpaca.

## La ritenuta sulle cedole (decisa prima)
Il proprietario è in Svizzera: sulle cedole americane trattiene il 15% il fisco americano (con il modulo del trattato). La cedola incassata qui è tutto il guadagno, quindi **la lettura e l'esame usano la cedola netta (85% dell'importo)**. Accanto, solo come informazione: la cedola lorda (il modo dell'area). Lo SPY di confronto resta lordo, come nel resto dell'area.
Fuori dalla prova, da dire al proprietario se passa: in Svizzera per un privato le cedole sono reddito tassato e le perdite di prezzo non si deducono.

## Versioni (tre; fissata V1)
* **V1 (fissata)**: cedole ordinarie, rendimento della cedola almeno 0,5%.
* V2: come V1, almeno 1%.
* V3: V1 più le cedole straordinarie (`special`) di almeno il 2% del prezzo.

## Lettura scritta prima (sul 2016-2024, V1)
1. Più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=` la quota in contanti, che qui è zero; `sharpe_versioni=` e `n_versioni=` = le tre versioni di questa prova).
3. Segnale rimescolato, 100 giri: stesse notti, stesso numero di titoli e stessi pesi, ma titoli presi a caso fra quelli dell'universo che pagano cedole e quella notte non staccano (senza cedola). Il criterio del punto 1 passa al massimo in 5 giri su 100.
4. **Esame intero, obbligatorio** (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

Si riporta accanto: la discesa del prezzo in rapporto alla cedola (media e mediana), il risultato per fascia di volume e gli stessi titoli tenuti in notti senza stacco.

## Per passare nel 2025-2026
Si apre una volta sola, dopo lettura, esame e revisione, con lo stesso codice: V1 deve rendere più dello SPY degli stessi giorni, con la cedola netta, e con una discesa non peggiore.

## Cosa la fa fallire
* Il prezzo scende quanto la cedola netta o di più.
* Meno di 5.000 casi in V1, oppure aste mancanti in più di un caso su venti.
* Controllo dei dati: su 50 titoli presi a caso le date e gli importi di Alpaca si confrontano con Yahoo; se più di un caso su venti non torna, ci si ferma prima di ogni rendimento.
* Il guadagno sta solo in titoli che con 10.000 $ non si possono comprare o in un solo anno.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Ritenuta**: resta come scritto, la lettura e l'esame usano la cedola netta (85%) dei titoli e lo SPY lordo. Accanto, come informazione, due conti in più: tutto lordo, e tutto netto (15% tolto anche alle cedole dello SPY, nel conto e nel
  confronto), così si vede quanto pesa la differenza di trattamento.
* **Quote**: il numero che conta è quello del conto da 10.000 $ con i titoli a quote intere (arrotondate per difetto); quello che avanza resta nello SPY. La parte in SPY si conta con le frazioni. Accanto, come informazione, i titoli con le frazioni.
* **Scambi di SPY**: la sera si vende solo la parte che serve ai titoli e la mattina si ricompra solo quella; la commissione e le tasse si contano su quella parte, non su tutto il conto.
* **Prime sedute del 2016**: i prezzi cominciano il 4 gennaio; la mediana degli scambi usa le sedute che ci sono fra le 20 prima, almeno 10.
* **Segnale rimescolato**: i titoli a caso si prendono anche loro a quote intere, con lo stesso numero e lo stesso peso.

## Seconda nota della sessione (31 dicembre 2026, 15:10 UTC, dopo il controllo dei dati e prima di ogni rendimento)
Il controllo dei dati è **fallito** come era scritto (62 cedole su 1.129, 5,49%, limite 5%) e resta scritto così nel rapporto. Nessun rendimento è stato calcolato né guardato. Le differenze vengono dal metro usato (Yahoo sbaglia International Paper,
lo dicono i bilanci della SEC) e da società che non dovevano stare nell'universo. Togliere i casi che hanno fatto fallire il controllo e rifare il conto sugli stessi 50 titoli non prova niente: si corregge l'universo e si ripete il controllo **su
titoli nuovi, una volta sola**.
1. **Universo corretto**: fuori anche chi ha depositato almeno un modulo 20-F, 40-F o 6-K nei 24 mesi prima del giorno dello stacco (indici trimestrali della SEC) e le società in accomandita (nella ragione sociale della SEC «L.P.», «LP», «Limited
   Partnership» o «Partners» con un modulo 10-K che dichiara quote di accomandanti): per chi non è americano la ritenuta del 15% di queste regole non vale per loro.
2. **Controllo nuovo**: 50 titoli dell'universo corretto, seme 2961, nessuno dei 50 di prima (chi manca su Yahoo si sostituisce col successivo e si conta). Una differenza con Yahoo non conta come errore **solo** se i documenti della SEC della società (bilancio o
   comunicato della cedola) danno ragione ad Alpaca; una differenza non verificata conta come errore. Si riportano tutti e due i numeri, col solo Yahoo e con la SEC. Limite: 5% degli errori così contati.
3. Se passa, si calcola come scritto. **Se non passa, la prova si chiude come non misurabile**: non c'è un terzo tentativo.
4. Le cedole che ad Alpaca mancano in parte (caso Expand Energy) restano come sono: si riporta quante sono nel campione.

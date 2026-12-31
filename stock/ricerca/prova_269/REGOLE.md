# Prova 269: le azioni legate dagli stessi analisti (regole scritte prima di ogni rendimento, 31 dicembre 2026)

## Perché dovrebbe funzionare e la fonte
Chi segue due società è la stessa persona: le notizie di una passano all'altra, ma i prezzi ci arrivano in ritardo, perché gli analisti e
chi li legge aggiornano una società alla volta. Perde dall'altra parte chi scambia un titolo senza guardare quelli legati.
Fonte: Usman Ali e David Hirshleifer, «Shared analyst coverage: Unifying momentum spillover effects», Journal of Financial Economics 136
(2020), pagine 649-675 (https://www.nber.org/papers/w25201). Lo studio dichiara per il fattore lungo-corto un guadagno oltre i fattori di
1,68% al mese sul suo campione; è un campione più vecchio del nostro e su tutte le azioni. Dopo la pubblicazione il vantaggio va atteso
molto più piccolo, soprattutto sulle grandi. Verifiche indipendenti successive non ne ho trovate.

## Dato e disponibilità
* Giudizi degli analisti con società di analisi e data. Fonti, per ogni simbolo nell'ordine:
  1. il file dei giudizi FMP già usato dalle prove sui giudizi, se c'è (lo si trova dal loro codice; non verificato da chi scrive);
  2. `https://financialmodelingprep.com/stable/grades?symbol=X` (il 31/12/2026 da questo ambiente risponde senza chiave nel comando per i
     titoli più noti, dal 2012, anche per TWTR e ATVI; per gli altri dà «402 a pagamento»);
  3. `yfinance` `Ticker.upgrades_downgrades` (gratis, dal 2012; mancano le società uscite; a qualche titolo molto seguito arrivano al massimo
     circa 1.000 righe e mancano anni, per esempio AAPL e NVDA).
  Nessuna credenziale da leggere o stampare. Prezzi: Alpaca giornaliero dal 2016, con `rettifiche.correggi()`, barre a volume zero tolte.
* **Controllo prima di ogni rendimento**: per ogni anno 2016-2024, quanti dei 500 titoli hanno almeno 3 giudizi nei 12 mesi prima. Se in un
  anno sono meno di 350, ci si ferma: «dato non sufficiente», con quanto manca e quanto costerebbe la fonte a pagamento. I giudizi successivi
  al 31/12/2024 si buttano alla lettura.

## Universo
A fine di ogni mese: le 500 azioni ordinarie americane con il maggiore controvalore scambiato nei 3 mesi prima (nel primo, quello
disponibile), prezzo di almeno 5 $, niente fondi quotati. Elenco da `simboli.simboli_noti()` con le barre di quei giorni; nome vecchio e
nuovo della stessa società contano una volta. Due classi della stessa società: si tiene la più scambiata.

## Segnale (noto alla chiusura dell'ultimo giorno del mese)
Si usano i giudizi con data fino al penultimo giorno di borsa del mese, di tutti i tipi (cambi e conferme).
* **Legame fissato (come «stesso analista»)**: due titoli sono legati se la stessa società di analisi ha scritto di tutti e due **lo stesso
  giorno**, in almeno 2 giorni diversi negli ultimi 12 mesi. Il peso è la somma, sui giorni in comune, di 1/(m−1), dove m è il numero di titoli
  dell'universo di cui quella società ha scritto quel giorno (un giorno affollato vale poco). È un sostituto: i nomi degli analisti non ci sono.
* **Controllo del sostituto, prima di ogni rendimento**: la quota del peso dei legami fra società con le stesse prime due cifre del codice SIC
  (EDGAR; si prende il codice di oggi) deve essere almeno il 40% (un analista segue di solito un settore). Sotto il 40% il sostituto non
  riconosce gli analisti: la versione fissata non si calcola, lo si scrive e la prova finisce (non si ripiega su un'altra).
* Segnale del titolo i = media pesata dei rendimenti totali del mese appena chiuso dei titoli legati a i (i escluso). Serve avere almeno 3
  titoli legati; chi non li ha non entra in classifica.

## Entrata, uscita, quote, spese
* Si compra e si vende all'**asta di apertura** del primo giorno del mese seguente; si tiene un mese; chi resta in lista non si rivende (si
  riporta al peso uguale). Titolo sparito nel mese: ultimo prezzo, o prezzo dell'operazione se noto.
* Conto di 10.000 $. Spese di `stock/README.md`: commissione 0, tassa SEC e FINRA sulle vendite, 0,0043 $ per azione per lato nelle aste,
  dividendi, debito oltre il 100% al 6,75%, corti con prestito 3% l'anno (accanto, solo informazione, prestito zero), margine dei corti,
  ricavato dei corti che non riduce il debito; quote intere allo scoperto (si dice quante non si aprono).
* Prima decisione: 31 marzo 2016; prima di allora il conto sta nello SPY (dividendi da Yahoo).

## Le versioni (tre, scritte prima)
* **V1, fissata**: le 50 azioni col segnale più alto, a pesi uguali, 100% del conto, solo comprate.
* **V2**: SPY 100% più le 25 col segnale più alto comprate (25% del conto) e le 25 col segnale più basso vendute allo scoperto (25%).
* **V3**: come V1 ma col legame largo dello studio per società di analisi: peso = numero di società di analisi che hanno scritto di tutti e
  due negli ultimi 12 mesi, meno il numero atteso a caso (n_i × n_j / N, con n = società di analisi che seguono il titolo e N = quelle
  attive), contato solo se positivo.

## La lettura scritta prima (V1; le altre si riportano)
1. Rende più dello SPY degli stessi giorni con una discesa peggiore non superiore (2016-2024).
2. Sharpe sopra lo SPY con probabilità almeno 0,80 **e** serie differenza con lo sconto per 3 versioni con probabilità almeno 0,80
   (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Rende anche più di **tutti i titoli dell'universo che hanno giudizi, a pesi uguali**, con le stesse spese (controllo contro il vantaggio
   di avere dati soprattutto su società sopravvissute). Se batte lo SPY ma non questo, non passa.
4. Segnale rimescolato: 200 giri in cui ogni mese i segnali sono scambiati a caso fra i titoli che ne hanno uno; il criterio del punto 1
   deve passare al massimo in 10 giri (5 su 100).
5. Esame intero (`giudizio.py`): al massimo un anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto almeno 3,
   probabilità almeno 0,80.
Si riporta anche, solo come informazione, la stessa regola fatta sul rendimento proprio del titolo (per dire se è solo tendenza o rimbalzo).

## Il 2025-2026
Si apre solo se passa 1-5 e il revisore scrive PASS. Stesso codice. Passa se rende più dello SPY degli stessi giorni con discesa non
superiore.

## Cosa la farebbe fallire
Vantaggio sparito dopo la pubblicazione o assente sulle grandi; il sostituto non riconosce gli analisti; copertura dei dati insufficiente;
il guadagno è solo il settore che ha corso (si vede contro il controllo dell'universo) o viene tutto dal 2016-2019.

## Stima prima del calcolo (un giudizio, non un numero misurato)
Se riesce: da 3 a 8 punti l'anno sopra lo SPY. Probabilità che passi tutto: circa 5 su 100.

## Parenti (solo nomi)
«Il fornitore segue in ritardo il suo grande cliente» (246), «chi segue in ritardo i vicini» (214), «azioni scese con gli stessi grandi
proprietari» (230), «deriva dopo i cambi di giudizio degli analisti» (107), «revisioni delle stime» (130). Domanda diversa: il legame è chi
ne scrive, e il segnale è il prezzo del mese delle società legate, non il giudizio sul titolo stesso. Nessuna idea del registro risulta per
i cognomi Ali e Hirshleifer né per «stessi analisti» e «analisti in comune».

## Cosa si consegna
`AMBIGUITA.md` prima dei rendimenti, i due controlli sui dati con i loro numeri, `varianti.csv` (3 righe), la tabella contro SPY e universo,
ogni punto della lettura con il suo numero, l'esame intero.

# Prova 341: seguire in giornata i comunicati alla SEC arrivati a borsa aperta

Scritta il 1° gennaio 2027 dallo scout delle azioni, prima di ogni calcolo. Nessun rendimento guardato: solo contati i depositi.
**In fila dopo la 339 e la 340** per probabilità; è quella che, se vera, rende di più.

## Perché dovrebbe funzionare
Un comunicato che esce mentre la borsa è aperta (contratto, notizia importante) va letto mentre si scambia: chi ha ordini fermi o non legge vende o
compra al prezzo vecchio, e il prezzo finisce di muoversi nelle ore dopo. Il dato mai usato è l'ora al secondo in cui la SEC accetta il deposito,
messa accanto alle barre al minuto.
Fonte (debole, letta solo nel riassunto): «Information Leakage Prior to SEC Form Filings», bozza per il convegno AEA 2020
(aeaweb.org/conference/2020/preliminary/paper/ysbrKYQS): i moduli col rialzo più forte prima dell'ora di accettazione continuano a salire dopo.
Contro: la società spesso dà la notizia minuti o ore prima del deposito.

## Doppioni
Parenti per nome: 90 (balzi con e senza comunicato, a giorni), 100 (conti usciti prima dell'apertura), 124 e 127 (rottura dei primi minuti).
Domanda diversa: comunicati a metà seduta, entrata un quarto d'ora dopo, uscita la sera.

## Dati
* Depositi: `data.sec.gov/submissions/CIK*.json` o `submissions.zip` (gratuiti; `scarica_depositi.py` per il modo di leggerli). Togliere i comunicati
  finti della SEC (società 1068125-1068128).
* Conteggio di prova (30 società, dati/p339/tmp/sedute.py): 8-K con voci 1.01, 7.01 o 8.01 (senza 2.02) accettati fra le 9:30 e le 15:00: 81 su 892,
  circa 0,5 per società l'anno. Su 1.500 società: circa 800 l'anno; con reazione forte forse 100-250.
* Barre al minuto di Alpaca dal 2016 (`stock/README.md`; non riprovate oggi), senza `asof`, controllando che tornino con la serie giornaliera; circa
  una richiesta per caso, 7.000 in tutto, al massimo 15 al minuto.
* **Controllo sull'ora prima di tutto**: 20 depositi a caso confrontati con la pagina indice della SEC. Se non coincidono e non c'è una correzione unica,
  la prova si ferma.

## Regola del caso
1. 8-K con voce 1.01, 7.01 o 8.01, senza 2.02, accettato fra le 9:30 e le 15:00 di New York in una seduta intera.
2. Società fra le 1.500 più scambiate nelle 20 sedute prima, prezzo almeno 5 $.
3. P0 = chiusura dell'ultimo minuto finito prima dell'accettazione; P15 = prezzo 15 minuti dopo l'accettazione. Reazione = P15/P0 - 1 meno lo stesso
   per lo SPY. Vale se almeno +3% o al massimo -3%.
4. Si scarta se nei 60 minuti prima di P0 (o dall'apertura) il titolo, meno lo SPY, si era già mosso di 1% o più: la notizia era fuori prima.
5. Un solo caso per società al giorno. Meno di 600 casi in tutto = non misurabile.

## Entrata, uscita, quote
* Segnale noto al minuto 15 dopo l'accettazione; entrata all'apertura del minuto 16, nel verso della reazione (compra se su, vende se giù).
* Uscita nell'asta di chiusura dello stesso giorno.
* 25% del conto per caso, al massimo 4 insieme (100%); quelli in più si saltano, in ordine di ora.
* Venduto allo scoperto: si salta se il titolo perde 10% o più sulla chiusura di ieri (regola 201) o se oggi non è facile da prestare (solo
  informazione, nel conto accanto); quote intere.
* Spese: 0,05% per lato all'entrata (0,02% sulle 100 più scambiate), asta senza scarto più 0,0043 $ per azione; tasse SEC e FINRA; prestito 3% l'anno.
  Accanto, solo come informazione: entrata con 0,10%.

## Versioni (3)
* **V1 (fissata)**: comprati e venduti, uscita la sera.
* V2: solo comprati.
* V3: come V1, uscita nell'asta di chiusura della seduta dopo.

## Anno di borsa che scende
I soldi stanno fermi la notte e la V1 compra e vende: non ha borsa sotto.

## Il conto a mente
Circa 200 casi l'anno x 25% del conto x (0,5% di mossa dopo l'entrata - 0,1% di spese) = circa 20% più gli interessi. Lo 0,5% è un'ipotesi, nessuno
studio letto lo misura: sotto lo 0,35% non batte lo SPY. Probabilità di passare: circa 7%.

## Lettura, scritta prima (2016-2024, V1)
1. Rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: stessi casi, stesse ore, stesse spese, verso tirato a sorte (stessa quota di comprati e venduti); 100 giri, il criterio 1 passa
   al massimo in 5. Accanto, solo informazione: la stessa regola alla stessa ora in un giorno a caso della stessa società senza depositi.

**Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi), t robusto almeno 3,
probabilità almeno 0,80.

## 2025-2026
Stesso codice, una volta, solo dopo esame e revisione: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
La notizia esce sempre prima del deposito (restano pochi casi); dopo un quarto d'ora il prezzo è già a posto; i titoli che si muovono hanno uno
scarto più largo dell'ipotesi.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
I depositi 8-K di quasi tutte le società, con le voci e l'ora di accettazione (`utc`), sono già in casa in `dati/p184/depositi.parquet` (2004 - 31/12/2024): si parte da lì e si chiede alla SEC solo il controllo dell'ora su 20 casi. Le società di `legame_tutte.parquet` che lì mancano si scrivono fra i limiti.

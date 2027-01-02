# Prova 068: la finta rottura della prima candela di 4 ore di New York

Scritta il 2 gennaio 2027 dal cercatore di idee del forex, prima di ogni calcolo. Guardati solo i conteggi (segnali, distanza della protezione, differenza fra i prezzi), fino al 31/12/2024. Nessun esito di operazioni.

## Perché dovrebbe funzionare, e la fonte
* Il massimo e il minimo della prima candela di 4 ore del giorno sono livelli che molti guardano. Se il prezzo chiude fuori, entra chi segue la rottura; se poi richiude dentro, chi è entrato resta dal lato sbagliato e deve chiudere, spingendo verso l'interno. Chi paga: chi resta dal lato sbagliato.
* **Versione seguita**: il «4 hour range» attribuito al canale video **Data Trader**, nelle regole scritte da PyneSys, «Myth Busting E01 - First 4-Hour Range False Breakout» ([pagina](https://www.tradingview.com/script/6AWDwmgT-Myth-Busting-E01-First-4-Hour-Range-False-Breakout-PyneSys/), letta il 2 gennaio 2027): candela 00:00-04:00 di New York, candele di 5 minuti, chiusura fuori e poi chiusura dentro, protezione sull'estremo dell'uscita, obiettivo a 2 volte il rischio, più occasioni nello stesso giorno, una posizione alla volta. **Il video originale non è stato visto** (titolo e data non verificati).
* Video trovati sullo stesso metodo (regole non leggibili da qui): [«The 4H New York Candle Strategy That Works on Forex, Crypto & Gold»](https://www.youtube.com/watch?v=vTvEs_OEJoA), [«Mastering the 4-Hour Range Scalping Strategy»](https://www.youtube.com/watch?v=P2zCxHko5j8). Altra scrittura pubblica, con l'annullamento dopo 75 minuti fuori: Peter Mueller, [MQL5 68082](https://www.mql5.com/en/code/68082).
* I guadagni dichiarati nei video non contano come prova.

## Parenti e domanda diversa
forex 9 (finta rottura all'apertura di Londra), forex 40 (finta rottura del massimo o minimo di ieri), forex 47 e 50 (rottura seguita). Qui il livello è la prima candela di 4 ore di New York, il segnale è la doppia chiusura su 5 minuti e l'obiettivo è 2 volte il rischio.

## Dati e universo
* Prezzi a un minuto di HistData 2016-2024 (`ricerca/dati.py`), convertiti in ora di New York con la sua ora legale. `ricerca/coppie.py` per i nomi.
* **Gruppo giudicato, deciso prima: le 28 fra `PRINCIPALI` e `INCROCI`.** Calcolate e scritte a parte: le altre 20 (dove la differenza è molto più larga), le 48 insieme e **ognuna delle 48 da sola**.

## La regola (versione A)
1. **Giorno**: ogni data di New York da lunedì a venerdì. **Campo**: massimo H e minimo L dei prezzi dalle 00:00 alle 03:59 di New York. Vale solo con almeno 15 minuti presenti in ognuna delle 4 ore; altrimenti quel giorno niente.
2. **Candele di 5 minuti** dalle 04:00 di New York (valgono con almeno un minuto presente); si conoscono alla loro fine.
3. **Uscita dal campo**: una candela chiude strettamente sopra H (o sotto L). Si segna l'estremo E: il massimo (minimo) raggiunto da quella candela in poi, fino al rientro compreso. Una chiusura oltre il lato opposto sostituisce l'uscita precedente. Una chiusura esattamente sul bordo non è rientro.
4. **Segnale**: una candela successiva, dello stesso giorno, chiude strettamente fra L e H. Uscita da sopra: si vende; da sotto: si compra. Dopo il segnale si riparte da capo.
5. **Ultimo segnale**: candela che finisce alle 16:00 di New York.
6. **Entrata**: a mercato al primo minuto dopo la fine della candela (entro 5 minuti). Niente entrata se il prezzo di apertura è già oltre la protezione o oltre l'obiettivo.
7. **Protezione** (ordine a stop): E, senza margine in più. **Obiettivo** (ordine a limite): con C la chiusura della candela del segnale e R = |E − C|, vale C − 2R per chi vende e C + 2R per chi compra.
8. **Chiusura**: alle **16:50 di New York** a mercato, se non è scattato altro. Nessuna notte.
9. **Una posizione alla volta per coppia**: un segnale che arriva mentre si è dentro si butta.
10. Esecuzioni come nel README: protezione e obiettivo di chi ha comprato sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto; l'obiettivo vale solo se superato di almeno lo scarto; nel minuto dell'entrata vale la protezione e non l'obiettivo; se nello stesso minuto si toccano tutti e due vale la protezione; se il minuto apre oltre la protezione si esce all'apertura.

## Tre versioni
| Nome | Cambia |
|---|---|
| **A (fissata)** | campo 00:00-04:00 di New York, come la fonte |
| B | campo **17:00-21:00** di New York (la prima candela del giorno di scambio delle valute); segnali dalle 21:00 alle 16:00 dello stesso giorno di scambio; il resto uguale |
| C | come A, ma il segnale è annullato se fra la prima chiusura fuori e la chiusura del rientro passano più di 75 minuti |

## Se manca un prezzo
Niente campo completo: giorno saltato. Niente prezzo entro 5 minuti dal segnale: niente operazione. Chiusura delle 16:50 mancante: primo prezzo dopo e, se passano le 17:00, si conta la notte (`spese.notte`).

## Quote, leva, spese
* Conto 10.000 $. Rischio per operazione **0,005% del conto**: valore della posizione = il minore fra 0,005% del conto diviso (R/C) e **0,10 volte il conto**. Sulle 28 coppie la leva massima è 2,8 volte, su tutte le 48 è 4,8; nessuna valuta supera 1 volta nel gruppo. **Coppia da sola**: valore fisso 1 volta il conto.
* `spese.differenza` all'ora in cui si compra; `spese.scarto` su entrata, protezione e chiusura a mercato (non sull'obiettivo); differenza del mercato e scarto per 3 nei 5 minuti delle ore fisse del README e delle riunioni in `ricerca/banche_centrali.csv`.
* Accanto, senza decidere: risultato **prima delle spese** e dopo; guadagno medio per operazione in multipli di R; differenza doppia; i quattro giorni da ricordare.

## I conteggi e il conto a mente
| | segnali l'anno | distanza mediana E−C | differenza mediana | spesa di un giro in multipli di R (mediana) | protezione più stretta di 2 differenze |
|---|---|---|---|---|---|
| A, 28 coppie | circa 28.300 | 0,075% | 0,019% | **0,33** | 20 su 100 |
| A, altre 20 | circa 17.400 | 0,085% | 0,034% | 0,71 | 48 su 100 |
| B, 28 coppie | circa 40.000 | 0,068% | 0,020% | 0,37 | 26 su 100 |

Le operazioni sono meno dei segnali (una alla volta). Con obiettivo a 2R, senza alcun vantaggio si vince circa 33 volte su 100; per andare in pari con le spese serve **circa 44 su 100**. La fonte non dà un guadagno medio affidabile. Con 28.000 operazioni, rischio 0,005% e spesa 0,33 R, le sole spese valgono fino a circa **45% del conto l'anno**. Se il vantaggio lordo fosse 0,05 R (ipotesi già generosa) il netto sarebbe circa -35% l'anno.
**Come può chiudere in guadagno ogni anno**: solo con un vantaggio lordo sopra 0,33 R a operazione, ripetuto ogni anno: con tante operazioni la fortuna conta poco, quindi o c'è davvero o non c'è.
**Stima nostra**: probabilità di passare l'esame 2 su 100; se passasse, il rendimento sarebbe di decine di punti.

## Esame (2016-2024)
Serie della versione A sulle 28 coppie, tutti i giorni di `dati.calendario()`: guadagno netto positivo, **nessun anno in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni (`ricerca/esame.py`). Una coppia da sola passa solo se supera l'esame contando nella probabilità tutte le coppie provate (le 48).

## Il 2025-2026
Solo se passa e con il PASS del revisore, stesso codice: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Vincite lorde vicine a 33 su 100; vantaggio lordo sotto la spesa; guadagno che vive solo nelle operazioni con protezione strettissima (si riporta il conto senza quelle sotto 2 differenze, solo per informazione); guadagno solo in un anno o in poche coppie; un anno in perdita.

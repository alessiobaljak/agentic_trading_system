# Prova 195: comprare prima dei conti le società che in quel trimestre guadagnano di solito di più (4 versioni)
Regole scritte il 26/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento né segnale guardato: controllata solo la risposta dei dati.

## Idea e fonti
Molte società hanno un trimestre forte che torna ogni anno (giocattoli a Natale, scuole a settembre). Chi guarda agli ultimi conti, appena più deboli, si aspetta troppo poco dal trimestre forte e viene sorpreso in positivo.
* Chang, Hartzmark, Solomon e Soltes, «Being Surprised by the Unsurprising: Earnings Seasonality and Stock Returns», *Review of Financial Studies* 30, 2017, https://papers.ssrn.com/abstract=2460166 (letti i riassunti della ricerca web: quinto più stagionale 0,65% al mese di rendimento in eccesso contro 0,31% del più basso, concentrato attorno all'annuncio).
* Contro: «The Disappearing Earnings Announcement Premium», https://www.iimb.ac.in/ARC2020/Papers/The_Disappearing_Earnings_Announcement_Premium.pdf (riassunto: il premio generale dell'annuncio in America si è molto ridotto dopo il 2004). Studi sul 2017-2024 di questo effetto preciso: non trovati.

**Chi paga**: chi (analisti e investitori) estrapola gli ultimi trimestri e vende o sta fuori prima del trimestre forte.
**Ripetizioni**: la 5 comprava **tutti** quelli in settimana dei conti, con data indovinata dai volumi, coperta con lo SPY (non passa: lordo 3,9%, spese 3,6%). La 3, 91, 98 e 100 agiscono dopo i conti. La scelta per stagionalità degli utili non è mai stata provata (cercato «stagionalit» nel registro; non è fra i segnali della 46).

## Dati
* Utili trimestrali **al loro giorno**: «Financial Statement Data Sets» della SEC, https://www.sec.gov/files/dera/data/financial-statement-data-sets/AAAAqN.zip, dal 2009q2 al 2024q4 (rispondono; 4-125 MB l'uno; `sub.txt` ha l'ora di accettazione, ci sono anche le società uscite). Si scarica un file alla volta, si tengono le righe utili (anche quelle per la 196) e si cancella lo zip. Nome del programma «ricerca-azioni contatto@example.com», al massimo 2 richieste al secondo.
* Voce: `NetIncomeLoss` (se manca, `ProfitLoss`), solo consolidato (senza segmenti né co-registranti). Trimestre singolo `qtrs=1`; il quarto = anno meno i primi tre. Per ogni periodo vale l'ultimo valore accettato **prima** del giorno della decisione.
* Date degli annunci: moduli 8-K con la voce 2.02 e la loro ora, già in casa (`dati/p184/depositi.parquet`, 312.814, dal 2004 al 2024).
* Universo: i 1.500 titoli più scambiati di ogni giorno (tavole `p176_500_sviluppo` e `p176_sviluppo`, uscite comprese), prezzo almeno 5 $. Simbolo e codice SEC come nella 184 (modulo 3/4/5 di allora). Prezzi Alpaca giornalieri corretti con `rettifiche.correggi()`. Niente dopo il 31/12/2024 (`ricerca/vault.py`).
* Copertura: per anno (2016-2024) almeno il 50% degli annunci attesi dell'universo ha il punteggio, e almeno 100 eventi scelti l'anno. Sotto: «senza dati», ci si ferma.

## Segnale
Data attesa: l'8-K 2.02 dello stesso trimestre di un anno prima, più 364 giorni. Punteggio (come nello studio): i 20 utili trimestrali da t−23 a t−4 (t = trimestre che sta per uscire) si mettono in ordine dentro la società (20 = il più alto); il punteggio è la media del posto dei 5 che sono lo stesso trimestre di t. Servono tutti i 20. «Alto» = sopra l'80° centile dei punteggi degli annunci attesi nei 12 mesi **prima**.
Differenza dichiarata dallo studio: utile netto invece dell'utile per azione (evita le correzioni per i frazionamenti).

## Versioni: 4
| Versione | Soglia | Entrata | Uscita |
|---|---|---|---|
| **V0 fissata** | 80° centile | chiusura 5 sedute prima della data attesa | chiusura della prima seduta dopo l'8-K 2.02 vero (noto a tutti); senza annuncio, 10 sedute dopo la data attesa |
| V1 | 80° | chiusura 1 seduta prima | chiusura 1 seduta dopo la data attesa |
| V2 | 80° | chiusura 10 sedute prima | chiusura 10 sedute dopo |
| V3 | 90° | come V0 | come V0 |

Se i conti sono già usciti al momento dell'entrata, il segnale si salta.

## Conto e spese
Niente debito, niente corti. Ogni titolo 5% del conto, al massimo 20 insieme (posti pieni: si salta; nello stesso giorno prima il punteggio più alto). Il resto in SPY. Frazioni di quota (su Alpaca ordine normale vicino alla chiusura, non d'asta). Partenza 10.000 $.
Spese per lato: 0,05% sui titoli, 0,02% sullo SPY, tassa SEC 0,00206% sulle vendite. Accanto: 0,15% sui titoli.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 30 società a caso: i 20 trimestri rifatti a mano dai documenti (o da `companyconcept` della SEC); almeno 27 senza errori nell'ordine.
2. Data attesa: almeno l'80% degli annunci veri cade entro 5 sedute dalla data attesa.
3. Nessun dato con accettazione dopo la decisione; nessuna riga dal 2025. Conteggi per anno e per mese.

## Esame e lettura, scritti prima (2016-2024)
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`ricerca/prova_001/esame.py`). La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. rendimento in più sullo SPY positivo in almeno 6 anni su 9;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza);
4. con 0,15% per lato batte ancora lo SPY;
5. senza il 2020 il rendimento in più resta almeno la metà.

**Segnale rimescolato** (200 giri, seme 195): stesse date di entrata e uscita, ma al posto di ogni titolo uno preso a caso fra gli annunci attesi della stessa settimana (di qualunque punteggio). La lettura 1-5 deve passare al massimo 10 volte e il rendimento della V0 deve superare il 95° centile. È il controllo che separa la stagionalità dal semplice «tenere chi sta per pubblicare».
Esame intero (anni, t robusto) accanto. V1-V3 si riportano e non sostituiscono la V0.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor. **Non è del tutto pulito**: la famiglia della settimana dei conti (5) ha già visto il 2025-2026; la scelta per stagionalità no.

## Stima (non misura)
+3 punti l'anno sopra lo SPY se l'effetto c'è ancora; probabilità di passare **0,12**.

## Precisazioni della sessione principale (26/12/2026, prima di ogni conteggio e di ogni rendimento)
* **Periodo di giudizio: 2017-2024** (8 anni), non 2016-2024: la tavola dei 1.000 titoli medi comincia il 3/1/2017 e quella dei 500 grandi il 1/4/2016. La condizione 2 diventa «in almeno 6 anni su 8».
* I numeri dei bilanci sono già estratti in `ricerca/dati/conti/AAAAqN.parquet` da `ricerca/scarica_conti.py` (solo consolidato, ora di accettazione di New York): si usano quelli, non si riscarica.
* **Se il 50% di copertura manca solo nel primo o nei primi due anni** (le società piccole danno i numeri in forma leggibile solo dal 2011, e servono 20 trimestri), quegli anni si tolgono dal giudizio, che comincia dal primo anno coperto; servono almeno 6 anni e la condizione 2 chiede tre quarti degli anni, arrotondati per eccesso. Se manca in un anno successivo ci si ferma.
* «Stesso trimestre»: la fine del periodo cade a 1, 2, 3, 4 e 5 anni da quella di t, con 20 giorni di tolleranza. La fine di t è quella dello stesso trimestre dell'anno prima più 364 giorni.
* Il punteggio si calcola alla chiusura della seduta prima dell'entrata, con i soli valori accettati fino a quel momento. A pari posto, media dei posti.
* L'uscita della V0 usa un fatto già pubblico (l'8-K è uscito): si vende alla chiusura della prima seduta che comincia dopo la sua ora di accettazione. Un 8-K accettato prima dell'apertura conta per la seduta di quel giorno.
* I due numeri della condizione 3 si calcolano come in `prova_190/prova.py`.

# Prova 190: comprare dopo che un grande socio ha venduto un blocco di azioni con un collocamento
Regole scritte il 26/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento guardato: controllata solo la risposta dei dati.

## Idea e fonti
Quando un socio grande (fondo di investimento privato, fondatore, società madre) colloca un blocco, l'offerta di azioni arriva tutta insieme: per piazzarla si fa uno sconto, poi il prezzo tende a recuperare. La società non emette niente.
* Hudson, Jensen e Pugh, «Informational versus price-pressure effects: evidence from secondary offerings», *Journal of Financial Research*, 1993, https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1475-6803.1993.tb00140.x (letto solo il riassunto della ricerca web: recupero dopo il collocamento, proporzionale alla dimensione; la pagina risponde 403).
* Corwin, *Journal of Finance*, 2003 (sconto dei collocamenti successivi; citato a memoria, non riletto).
**Chi paga**: il venditore che ha fretta di uscire con un blocco grande e accetta lo sconto. **Perché dovrebbe continuare**: è il compenso per assorbire molta offerta in un giorno; i collocamenti continuano.
**Dubbi dichiarati**: studi su dati vecchi; il prospetto finale arriva fino a 2 giorni dopo il prezzo, quindi parte del recupero può essere già passata.
**Ripetizioni**: mai provata da sola (cercato «424B», «collocamento», «emissione»: la 184 usa le emissioni solo come colonna del modello della notte).

## Dati
* Elenco dei documenti: ricerca a testo pieno della SEC (`https://efts.sec.gov/LATEST/search-index`, `forms=424B7,424B4,424B5,424B3`, frasi «will not receive any of the proceeds» e «underwriter»), 2016-2024, scorrendo tutte le pagine (a mesi, per restare sotto il tetto di 10.000). Ora di accettazione: `submissions.zip` della SEC (già usato nella 184, `prova_184/scarica.py`). User-Agent «ricerca-azioni contatto@example.com», al massimo 2 richieste al secondo.
* Prezzi: Alpaca giornalieri in `ricerca/dati/` dal 2016 (anche uscite dalla borsa), passati da `rettifiche.correggi()`; SPY. Niente dopo il 31/12/2024 (`ricerca/vault.py`).
* Copertura minima: almeno 60 eventi l'anno e 500 in tutto nell'universo; almeno 85% degli eventi con simbolo e prezzo. Sotto: «senza dati», ci si ferma.

## Evento
Un documento vale se nelle prime pagine dice tutte e tre le cose: (a) le azioni sono vendute da soci e la società non riceve i soldi; (b) c'è un sottoscrittore; (c) c'è un prezzo di vendita fisso. Esclusi: registrazioni per rivendite future («from time to time», senza prezzo), vendite al mercato a poco a poco, collocamenti misti in cui anche la società emette, obbligazioni e privilegiate, fondi.
Un solo evento per società ogni 5 sedute (il primo documento).
Universo: azioni comuni, prezzo almeno 5 $, mediana del controvalore a 20 sedute almeno 10 milioni di $ (misurata prima del documento).
Entrata: chiusura del giorno di accettazione se accettato entro le 15:30 di New York, altrimenti chiusura della seduta dopo. Uscita: chiusura dopo H sedute.

## Conto (niente debito, niente corti)
Ogni titolo pesa il 5% del conto, al massimo 20 insieme (posti pieni: il segnale si salta; nello stesso giorno prima il collocamento più grande rispetto agli scambi). Tutto il resto in SPY. Frazioni di quota.
Spese per lato: 0,05% sui titoli, 0,02% su SPY, tassa SEC 0,00206% sulle vendite. Accanto: 0,15% per lato sui titoli.

## Versioni: 4
| Versione | Quali eventi | H |
|---|---|---|
| **V0 fissata** | tutti | 10 sedute |
| V1 | tutti | 5 |
| V2 | tutti | 21 |
| V3 | solo blocchi grandi: valore venduto almeno 5 volte la mediana degli scambi di un giorno | 10 |

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 50 documenti presi a caso letti per intero: almeno 45 sono davvero collocamenti di soli soci con sottoscrittore e prezzo; 30 scartati a caso: al massimo 3 erano buoni.
2. Conteggi per anno, quota con prezzo, distanza fra data del prezzo di vendita e accettazione.
3. Nessun prezzo di entrata precede l'ora di accettazione; nessuna riga dal 2025.

## Esame e lettura, scritti prima
Sviluppo 2016-2024. `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` di `ricerca/prova_001/esame.py`.
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. il rendimento in più sullo SPY è positivo in almeno 6 anni su 9;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza);
4. con 0,15% per lato batte ancora lo SPY;
5. senza il 2020 il rendimento in più resta almeno la metà.
Si riporta accanto l'esame intero (ogni anno positivo, t robusto da 3). V1-V3 si riportano e non sostituiscono la V0.
**Rimescolati** (20 giri): stesse date e durate, ma al posto di ogni titolo uno preso a caso fra quelli dello stesso quinto di scambi quel giorno. La lettura 1-5 deve passare al massimo 1 volta su 20.

## Da riportare
Rendimento per operazione meno SPY, prima e dopo le spese (media, mediana, quota vinta), per anno; posizioni aperte in media; beta; 2018, 2020, 2022.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor. Il 2025-2026 di questa famiglia non è mai stato guardato.

## Stima (non misura)
+4 punti l'anno sopra lo SPY se l'effetto c'è; probabilità di passare **0,15**.

## Precisazioni della sessione principale (26/12/2026, prima di ogni calcolo)
* La famiglia è nuova: la 184 ha usato le emissioni come colonna del modello della notte (una notte, comprati e venduti), qui si tengono le azioni 5-21 sedute dopo un collocamento di soli soci. Il 2025-2026 di questa famiglia non è mai stato guardato.
* I titoli prendono il posto di una parte dello SPY, senza debito e senza corti: è la forma che si esegue sul conto demo con ordini normali vicino alla chiusura.

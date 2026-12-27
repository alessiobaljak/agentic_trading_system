# Prova 201: privilegiati e obbligazioni da 25 $ caduti mentre la loro società non si muove (4 versioni)
Regole scritte il 27/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento né segnale guardato.

## Idea e fonti
Se una privilegiata cade del 3% in un giorno mentre le azioni ordinarie della stessa società e il fondo delle privilegiate (PFF) restano fermi, non è una notizia: è qualcuno che aveva fretta in un mercato sottile. Il prezzo dovrebbe rientrare in pochi giorni. Le ordinarie fanno da testimone, cosa che fra azioni non c'è.
**Chi paga**: chi vende a mercato un titolo sottile (privati, fondi con riscatti).
* Da, Liu e Schaumburg, «A Closer Look at the Short-Term Return Reversal», *Management Science* 60, 2014: il rimbalzo viene dalle vendite di chi ha bisogno di liquidità (azioni), https://academicweb.nd.edu/~zda/Reversal.pdf (letto solo il riassunto della ricerca).
* Studi su privilegiate e obbligazioni quotate da 25 $: non trovati. Contro: lo scarto è largo e può mangiare tutto; il testimone non vede le notizie che toccano solo la privilegiata (cedola sospesa, richiamo).
**Ripetizioni**: 151 e 168 (crolli d'apertura e ordini limite fra azioni), 156 (sconto dei fondi obbligazionari, rientrava prima di poter comprare: qui si controlla con l'entrata al giorno dopo). Mai provato su singoli privilegiati. Stessa famiglia della 200.

## Dati
Come la 200 (stesso elenco, barre, aste, cedole, contanti, niente dopo il 31/12/2024). Legame privilegiata → azioni ordinarie: radice del simbolo (`XYZ.PRA` → `XYZ`) e, per le altre, le prime parole del nome nello stesso elenco; mai a mano dopo aver visto i rendimenti.

## Segnale (chiusura del giorno t)
Ammessi: chiusura di t−1 fra 18 e 30 $, almeno 60 sedute, controvalore mediano a 60 sedute almeno 50.000 $, società ordinaria trovata, nessuna cedola staccata in t se nota.
Evento: rendimento di t meno quello di PFF ≤ −3 punti; ordinaria meno SPY in t ≥ −3%; ordinaria meno SPY nelle 5 sedute fino a t ≥ −8%; controvalore di t almeno 20.000 $; chiusura di t almeno 15 $.

## Esecuzione
Ordine in chiusura (`cls`, a mercato) la seduta **t+1**: prezzo dell'asta vera (codice 6) se c'è, altrimenti chiusura giornaliera più il mezzo scarto misurato. L'entrata al giorno dopo toglie il rimbalzo finto fra denaro e lettera. Uscita allo stesso modo 10 sedute dopo l'entrata.

## Versioni: 4
| Versione | Soglia | Tenuta | Testimone |
|---|---|---|---|
| **V0 fissata** | −3 punti | 10 | sì |
| V1 | −5 punti | 10 | sì |
| V2 | −3 punti | 20 | sì |
| V3 | −3 punti | 10 | no (senza le condizioni sull'ordinaria) |

## Conto e spese
SPY al 100%; sopra, a debito (6,75% su 360), 5% del conto per titolo, al massimo 10 insieme (posti pieni: si salta; stesso giorno prima la caduta più grande), un posto per società. Partenza 10.000 $, quote intere. Spese: in asta 0,05% per lato; fuori dall'asta il mezzo scarto mediano alle 15:58 di 300 eventi a caso (quotazioni, misurato **prima** dei rendimenti), almeno 0,25%. Accanto: il doppio.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma)
1. Ordinaria trovata per almeno l'80% degli ammessi; 30 legami a caso giusti almeno 29.
2. 30 eventi a caso: non sono stacchi di cedola non registrati né errori di stampa (si guarda solo fino a t); al massimo 5 su 30. Se sono di più si completano le cedole prima di andare avanti.
3. Eventi V0 almeno 300, in almeno 6 anni; conteggi per anno. Misura dello scarto scritta.
4. Nessuna riga dal 2025.

## Esame e lettura (2017-2024)
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[...], n_versioni=8)`: 8 perché conta le 4 della 200 (se la 200 non è calcolata, le loro Sharpe mancano dall'elenco ma il conto resta 8). La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. rendimento in più positivo in almeno 6 anni su 8;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, due numeri (come `prova_190/prova.py`);
4. con le spese raddoppiate batte ancora lo SPY;
5. senza il 2020 il rendimento in più resta almeno la metà;
6. togliendo i 10 eventi migliori la gamba aggiunta resta positiva dopo il debito.

**Segnale rimescolato** (200 giri, seme 201): negli stessi giorni, al posto di ogni caduto un privilegiato ammesso preso a caso. La lettura 1-5 deve passare al massimo 10 volte e la V0 superare il 95° centile.
Accanto, senza peso: eventi di dicembre a parte (vendite per le tasse) e il guadagno per evento sopra PFF.

## Periodo chiuso
Una volta sola, per la V0, dopo il PASS di backtest-auditor. Pulito.

## Stima (non misura)
+2 punti l'anno sopra lo SPY; probabilità di passare **0,12** (il rischio grosso è lo scarto, e i casi si affollano nei crolli, quando il debito aggiunge discesa).

## Precisazioni della sessione principale (27/12/2026, prima di ogni conteggio e di ogni rendimento)
* **Esecuzione di riferimento: senza aste**, perché il piano gratuito e il conto demo non le hanno: entrata e uscita alle 15:58 al prezzo di chiusura giornaliero (o d'asta vera se c'è) peggiorato del mezzo scarto misurato, minimo 0,25% per lato **sempre**, anche quando c'è l'asta. Accanto, senza peso, la versione con le aste a 0,05%.
* Se nella seduta t+1 il titolo non scambia, l'ordine si perde. Se non scambia il giorno dell'uscita, si esce alla prima seduta con scambi.
* La cedola che stacca mentre il titolo è in mano si incassa se è nota.
* Società ordinaria trovata: per il legame fra ordinaria e società si può usare `ricerca/legame.py`; fra privilegiata e ordinaria valgono radice del simbolo e nome, come scritto sopra.

# Prova 200: privilegiati e obbligazioni da 25 $ comprati a fine mese da chi è costretto a vendere (4 versioni)
Regole scritte il 27/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento né segnale guardato: controllate solo la risposta e la copertura dei dati.

## Idea e fonti
Le azioni privilegiate e le obbligazioni quotate da 25 $ sono poco scambiate. I fondi che le replicano (il più grande è PFF) cambiano composizione l'ultimo giorno del mese e vendono all'asta di chiusura qualunque sia il prezzo. Chi lascia in anticipo un ordine d'acquisto in asta, sotto il prezzo del giorno prima, viene eseguito solo se la vendita schiaccia il prezzo.
**Chi paga**: il fondo che replica l'indice (cioè i suoi soci). Il conto piccolo è un vantaggio: le quantità sono troppo piccole per i grandi.
* PFF segue l'indice ICE delle privilegiate (passaggio dal vecchio indice S&P fra febbraio e novembre 2019): https://www.sec.gov/Archives/edgar/data/0001100663/000119312518339754/d667127d497.htm
* Note di operatori, non studi: vendite dei fondi a fine mese sui titoli sottili (https://innovativeincomeinvestor.com/if-giant-preferred-etf-ishares-preferred-and-income-pff-driving-the-boat/, visto solo il riassunto della ricerca, la pagina rifiuta la lettura); previsioni mensili dei flussi di PFF (https://fixedincomebeacon.substack.com/p/february-2026-pff-rebalance). Nessuno studio rivisto trovato. Contro: la vendita è prevedibile e altri possono già comprare; chi viene eseguito può essere eseguito per le notizie cattive.
**Ripetizioni**: la 169 usava ordini limite in asta sulle azioni (14,6% l'anno, irregolare); la 88/153/158 comprano fondi a fine mese; la 156 lo sconto dei fondi. Singoli privilegiati e obbligazioni da 25 $ mai provati (cercato «privilegiat», «baby», «PFF»). Famiglia nuova «privilegiati quotati», insieme alla 201.

## Dati (Alpaca, gratuiti; risposta provata il 27/12)
* Elenco: `ricerca/dati/titoli_alpaca.csv` (attivi e usciti), nomi con preferred, notes due, senior notes, subordinated notes, debentures, perpetual; fuori fondi, ETF, convertibili e obbligatoriamente convertibili (circa 760 candidati).
* Barre giornaliere grezze e rettificate (`/v2/stocks/bars`, `feed=sip`), anche di titoli usciti (provati).
* Aste ufficiali (`/v2/stocks/auctions`): vale solo lo scambio di chiusura con codice **6** (asta vera, con quantità); il codice M da solo non è un'asta. Copertura contata in cinque fine mese (titoli con asta vera): 44 (mag 2017), 147 (nov 2019), 231 (lug 2021), 276 (ott 2023), 296 (giu 2024).
* Cedole: `/v1/corporate-actions` è **incompleto** (1 su 4 provati nel 2019); si completa con Yahoo dove c'è. Il conto sta sui prezzi grezzi più le cedole note: una cedola mancante abbassa il risultato, non lo alza. Si conta quante mancano.
* Contanti `ricerca/contanti.py`; SPY e PFF rettificati. Niente dopo il 31/12/2024 (`ricerca/vault.py`).

## Segnale ed esecuzione (nessun dato del giorno serve per decidere)
La mattina dell'**ultima seduta del mese**. Ammessi: chiusura precedente fra 15 e 30 $, almeno 60 sedute di storia, controvalore mediano delle 60 sedute precedenti almeno 50.000 $, serie senza buchi oltre 20 sedute (un buco apre una serie nuova: simboli riusati). Fra gli ammessi, i **20 con il controvalore mediano più basso** (più esposti ai fondi).
Per ciascuno un ordine limite in chiusura (`cls`) di 500 $, quote intere, limite = (chiusura precedente − cedola che stacca quel giorno, se nota) × 0,98.
**Eseguito** solo se il prezzo dell'asta vera è **strettamente sotto** il limite e la quantità in asta è almeno 10 volte la nostra; prezzo = quello d'asta. Uscita: 10 sedute dopo, in chiusura all'asta vera; senza asta, chiusura giornaliera meno il mezzo scarto misurato.

## Versioni: 4
| Versione | Limite sotto la chiusura precedente | Uscita |
|---|---|---|
| **V0 fissata** | 2% | 10 sedute |
| V1 | 1% | 10 sedute |
| V2 | 4% | 10 sedute |
| V3 | 2% | 5 sedute |

## Conto e spese
SPY sempre al 100%; gli eseguiti si comprano a debito sopra (al massimo 10.000 $, cioè 200% in tutto con gli ordini in attesa). Debito 6,75% l'anno su 360 giorni. Partenza 10.000 $. In asta 0,05% per lato (prudenza); uscita senza asta: mezzo scarto mediano alle 15:58 dalle quotazioni di 300 casi a caso (misurato **prima** dei rendimenti), almeno 0,25%. Accanto: 0,30% per lato ovunque.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 30 titoli a caso: il nome è davvero un privilegiato o un'obbligazione da 25 $; almeno 28 su 30.
2. La spinta esiste: dal 2020, quantità mediana in asta dell'ultima seduta almeno 2 volte quella della decima seduta del mese, stessi titoli. (Solo quantità, nessun prezzo.) Prima del 2019 l'indice era un altro: si riporta a parte.
3. Nessun salto oltre il 30% non spiegato nelle serie usate (elenco); conteggi di ammessi, ordini, eseguiti per anno. Almeno 150 eseguiti della V0 in tutto, altrimenti «non misurabile».
4. Nessuna riga dal 2025.

## Esame e lettura, scritti prima (2017-2024, 8 anni)
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)`. Se la 201 è già calcolata, si riporta accanto anche con 8 versioni. La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. rendimento in più sullo SPY positivo in almeno 6 anni su 8;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza), come in `prova_190/prova.py`;
4. con 0,30% per lato batte ancora lo SPY;
5. senza il 2020 il rendimento in più resta almeno la metà;
6. il guadagno medio per eseguito, sopra PFF sugli stessi giorni, è positivo e più alto di quello degli stessi ordini messi la **decima seduta del mese** (controllo calmo).

**Segnale rimescolato** (200 giri, seme 200): invece dell'ultima seduta, ogni mese una seduta a caso (stesse regole). La lettura 1-5 deve passare al massimo 10 volte e il rendimento della V0 deve superare il 95° centile.
V1-V3 si riportano e non sostituiscono la V0. Esame intero accanto.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, dopo il PASS scritto di backtest-auditor. Pulito: nessuna prova della famiglia ha visto il 2025-2026.

## Da verificare sul demo (non blocca il calcolo)
Che Alpaca accetti ordini `cls` con limite su questi simboli (quote intere) e li esegua in asta.

## Stima (non misura)
+1 punto l'anno sopra lo SPY (capitale usato poco: forse 2.000 $ in media per metà del mese, 3-5% a operazione attiva se l'effetto c'è); probabilità di passare **0,15**.

## Precisazioni della sessione principale (27/12/2026, prima di ogni conteggio e di ogni rendimento)
* **Come si eseguirebbe davvero**: gli ordini d'asta con limite esistono solo nel piano a pagamento di Alpaca (30.000 $ di deposito, 0,0040 $ per azione, https://alpaca.markets/elite) o su altri intermediari; il conto demo non usa le aste. Lo 0,05% per lato copre la commissione (0,017% su un titolo da 25 $). Se passa, questo limite va scritto accanto al risultato.
* Il limite si arrotonda al centesimo per difetto. Il prezzo d'asta deve stare almeno un centesimo sotto il limite.
* Se un titolo eseguito è già in mano, l'ordine nuovo non si manda. Con uscita a 10 sedute non succede quasi mai.
* I due numeri della condizione 3 si calcolano come in `prova_190/prova.py`.
* Si riporta anche il capitale usato in media e il guadagno per eseguito sopra PFF con l'errore, raggruppato per mese: serve a dire se un «non passa» vuol dire «non c'è» o «troppo pochi casi».

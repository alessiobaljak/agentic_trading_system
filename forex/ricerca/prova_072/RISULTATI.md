# Prova 72: fermata prima dei rendimenti (controllo 4 sui dati fallito)

2 gennaio 2027.

## Riepilogo
* **Nessun rendimento è stato calcolato.** L'esame non è stato eseguito: né «passa» né «no».
* Il controllo 4 delle regole chiede al massimo 35% di entrate mancate nel 2023. Nella versione fissata (A) sono il **50,0%** (17 su 34). Le regole dicono di fermarsi.
* Gli altri controlli passano. Nel 2016-2022 e nel 2024 le entrate mancate sono 0%.

## La prova come è scritta
`forex/ricerca/prova_072/REGOLE.md` (salvataggio `75d52159`, non modificato): nei giorni in cui le società pagano le cedole più grosse si vende la loro valuta (franco, corona svedese, euro) contro il dollaro, dalle 16:00 di Londra alle 16:00 di Londra. Letture scelte prima: `AMBIGUITA.md` (10:22 UTC).

## Controlli sui dati (`controlli.txt`)
| Controllo | Soglia | Franco | Corona svedese | Euro | Esito |
|---|---|---|---|---|---|
| 1. Simboli scaricati | almeno 85% | 20/20 | 25/25 | 44/44 | passa |
| 2. Giorni di segnale in primavera | 60% / 55% / 50% | 92,4% | 81,5% | 82,2% (aprile e maggio) | passa |
| 3. Anno con meno giorni di segnale | almeno 8 | 10 | 11 | 12 | passa |
| 4. Entrate mancate, 2016-2022 e 2024 | al massimo 8% | 0% | 0% | 0% | passa |
| 4. Entrate mancate, 2023 (A, le tre insieme) | al massimo 35% | 4 su 11 | 5 su 9 | 8 su 14 | **fallisce: 50,0%** |
| 5. Un pagamento per paese | data, ritardo, segnale, ora | vedi sotto | | | nessun errore trovato |

* Giorni di segnale uguali a quelli scritti nelle regole: al percentile 95 franco 131, corona 124, euro 146; al percentile 90 244, 248, 255.
* Cedole: 219, 336, 669; scartate per mancanza di storia 3, 6, 7. Resa massima 9,8%, 13,2%, 14,0% (nessuna fuori dai limiti).
* Controllo 4 nelle altre versioni, 2023: B 41,0% (16 su 39), C 33,3% (5 su 15).
* Controllo 5 (ore di Greenwich; stacco, pagamento, segnale, entrata), 2019: Svizzera NESN 15/4, 17/4, sì, 15:00. Svezia VOLV-B 4/4, 10/4, sì, 15:00. Germania SIE 31/1, 4/2, sì, 16:00. Francia TTE 19/3, 21/3, no, 16:00. Spagna IBE 9/1, 11/1, no, 16:00. Italia ENI 20/5, 22/5, sì, 15:00. In tutti il ritardo in giorni feriali è quello delle regole e il prezzo c'è al minuto esatto. Le date di pagamento vere delle società non sono state controllate.

### Perché fallisce (`entrate.csv`, `entrate_2023.csv`, `dato_2023.py`)
Il primo prezzo dopo le 16:00 di Londra arriva 60 o 120 minuti dopo: sono ore intere mancanti, il difetto del 2023 scritto in `forex/README.md`. Fra marzo e maggio 2023, su **tutti** i 66 giorni feriali (non solo quelli di segnale), il prezzo entro 5 minuti manca nel 62,1% dei casi per USDCHF, 59,1% per USDSEK, 47,0% per EURUSD; negli altri anni al massimo 1,5%. Il segnale cade soprattutto in quei mesi: la soglia di 35% è più stretta del buco della fonte.

### Come cambia il numero secondo il conteggio (informazione, la lettura non si cambia)
| A, 2023 | Quota mancante | Contro 35% |
|---|---|---|
| Entrate tentate e mancate (lettura scritta prima) | 17 su 34 = 50,0% | fallisce |
| Giorni di segnale senza prezzo | 21 su 45 = 46,7% | fallisce |
| Periodi di segnale rimasti senza nessuna entrata | 2 su 19 = 10,5% | passerebbe |

## Implementazione
`segnale.py` (cedole, segnale, giri, prezzi), `controlli.py`, `entrate.py`, `dato_2023.py`, tutti in `forex/ricerca/prova_072/`. Commit delle regole `75d52159`; i programmi non sono salvati in git. **Il calcolo dei rendimenti e delle spese non è stato scritto né eseguito**: niente `serie_*.csv`, `per_coppia.csv`, `operazioni_*.csv.gz`, e niente controllo a mano di tre operazioni (avrebbe calcolato rendimenti).

## Versioni provate
Nessuna calcolata. A, B, C sono in `varianti.csv` con «rendimenti calcolati: no».

## Risultati per versione e per anno; sensibilità alle versioni vicine
Non calcolati. Mesi in guadagno, operazioni con guadagno prima e dopo le spese, le 21 coppie da sole, i giorni estremi, la quota del dollaro: non calcolati.

## Anomalie e possibili errori
* Il titolo delle regole dice 45 società dell'euro, l'elenco ne ha 44 (vale l'elenco; in tutto 89 simboli).
* Buco del 2023 alle 16:00 di Londra (sopra). Non è un errore dei motori.
* Per cercare esempi di uso degli interessi ho fatto un elenco dei soli nomi dei programmi di altre prove che chiamano `spese.notte`; nessun file aperto. Nessun comando fermato dal blocco.

## Versioni non previste che proporrei (non eseguite)
Nessuna versione nuova di segnale. Decide la sessione principale, per iscritto, prima di ogni rendimento, se:
1. lasciare la prova ferma;
2. cambiare solo la soglia del controllo 4 per il 2023 (per esempio 65%, sopra il buco misurato), senza toccare segnale, entrata e uscita. È la mia proposta, sapendo che è una soglia cambiata dopo averla vista fallire (nessun rendimento visto) e che il 2023 sarebbe giudicato su circa metà delle entrate alla loro ora.

## Domande aperte
1. La soglia del 2023 del controllo 4 si può riscrivere, o la prova si chiude come non eseguibile con questi dati?
2. Se si riscrive, la C (33,3%) e la B (41,0%) restano con la stessa soglia della A?

## Cosa non è verificato
Rendimenti, spese, interessi, esame; le date di pagamento vere; la correttezza delle cedole di Yahoo contro una seconda fonte; i prezzi di USDSEK, USDCHF ed EURUSD oltre la loro presenza all'ora di entrata.

## Fatti per la scheda
* Fra marzo e maggio 2023, alle 16:00 di Londra, il prezzo entro 5 minuti manca in 47-62 giorni su 100 per EURUSD, USDCHF e USDSEK (arriva 1 o 2 ore dopo); negli altri anni del 2016-2024 al massimo 1,5 su 100.
* Yahoo (`chart`, `events=div`) dà la data di stacco e non quella di pagamento; 89 società svizzere, svedesi e dell'euro provate rispondono dal 2014 (Roche come `RO.SW`).

## Letture delle regole
Tutte in `AMBIGUITA.md`. Quella che conta qui è il punto 5: entrate mancate divise per entrate tentate, le tre valute insieme.

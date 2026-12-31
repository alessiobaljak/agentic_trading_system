# Prova 276: le società con più attività seguono in ritardo quelle con una sola

## Riepilogo
**La prova si è fermata prima di ogni rendimento**: il cancello delle regole non passa in nessun mese e il controllo dei 50 nomi fallisce.
Esame intero: no (non calcolato; anni in perdita: non calcolati). Non promettente così com'è scritta. Il periodo chiuso non è stato letto. Il dizionario non è stato allargato.

## La prova come è scritta e scala di tempo
`REGOLE.md`: «**Cancello**: in ogni mese dal 2016-03 almeno 100 società a più industrie ammesse e almeno 30 industrie con 5 o più società a segmento unico; altrimenti la prova si ferma prima dei rendimenti. In più, 50 nomi presi a caso si controllano a mano: se più di 5 sono assegnati male, ci si ferma.» Scala mensile, 2016-2024.

| Condizione | Chiesto | Misurato | Esito |
|---|---|---|---|
| Società a più industrie ammesse, in ogni mese | almeno 100 | minimo 17, mediana 25, massimo 34 (105 mesi su 105 sotto) | no |
| Industrie con 5 o più società a segmento unico | almeno 30 | minimo 33, mediana 37, massimo 39 | sì |
| Nomi assegnati male su 50 | al massimo 5 | 12 (10 anche senza i due casi di canale di vendita); giudizio a mano del ricercatore | no |
| Lettura 1-4 (SPY, probabilità, rimescolato, esame) | | non calcolate | |

Società ammesse diverse in tutto: 74, di cui 16 uscite dalla borsa (2.623 mesi-società).

Dove si perdono (mediana al mese, `imbuto.csv`): 1.500 nell'universo, 486 con almeno due segmenti di ricavi, 91 con almeno il 70% assegnato, 25 con due industrie da almeno il 10%. I nomi dei segmenti sono troppo vaghi (zone geografiche, «industrial», «consumer», «services»): è la prima causa di fallimento scritta nelle regole.

## Implementazione
`scarica.py` (40 archivi trimestrali «notes» della SEC 2015-2024), `segmenti.py`, `dizionario.csv`, `dati.py`, `cancello.py`, `imbuto.py`. Uscite: `cancello.csv`, `controllo_50.csv`, `controllo_50_giudizio.csv`, `imbuto.csv`; dati in `ricerca/dati/p276/` (3,8 MB). Nessun salvataggio in git. Il conto del portafoglio non è stato scritto.

## Varianti provate
Calcolate: nessuna. Tre previste, registrate in `varianti.csv` come non calcolate.

## Risultati
Nessuno (nessuna tabella contro lo SPY).

## Variante migliore e sensibilità
Nessuna.

## Anomalie e possibili errori
* Il primo giro dello scarico ha toccato 3,1 GB di memoria (limite dell'incarico: 3 GB); fermato e ripreso con pezzi più piccoli. Durante un'attesa il sistema ha segnalato un processo chiuso per mancanza di memoria: non si sa quale. Il cancello ha toccato 2,9 GB.
* Controllo del salvataggio delle regole nella storia di git non fatto (vietato dall'incarico).
* Non verificato: quante società perde la regola «con la sola dimensione BusinessSegments» (i ricavi scritti con due dimensioni, per esempio «OperatingSegments», sono esclusi).
* Non verificato sui documenti: il giudizio sui 50 nomi.

## Varianti non previste che proporrei (non eseguite)
Serve una prova nuova, scritta prima: la classificazione dei segmenti dal codice SIC dichiarato dalla società per segmento, se esiste in una fonte accessibile, o un'assegnazione a mano società per società. Non basta allargare il dizionario di questa prova.

## Domande aperte
Nessuna.

## Letture scelte
In `AMBIGUITA.md` (scritte alle 03:25 UTC, prima dei segmenti e dei prezzi).

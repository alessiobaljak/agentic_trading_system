# Prova 276: le società con più attività seguono in ritardo quelle con una sola («complicated firms»)

Scritta dallo scout il 31 dicembre 2026, prima di ogni rendimento. Nessun risultato di altre prove visto.

## Perché dovrebbe funzionare
Cohen e Lou, «Complicated firms», Journal of Financial Economics 104 (2012), 383-400 (https://researchonline.lse.ac.uk/id/eprint/38780): una notizia
che riguarda un'attività entra subito nel prezzo di chi fa solo quella, e dopo circa un mese nel prezzo di chi ne ha diverse, perché va ricomposta
pezzo per pezzo. La versione di lavoro dello studio riporta circa 1,18% al mese fra comprati e venduti; una tesi successiva (van Duijvenbode,
https://thesis.eur.nl/pub/69974/Final-version-Master-Thesis-D.M.-van-Duijvenbode-533097.pdf, dati 1977-2021) circa 0,6% al mese prima delle spese e
in calo. Stima dello scout: se riesce, 2-4 punti l'anno sopra lo SPY; probabilità di passare tutta la lettura circa 6%.
Parenti (solo nomi): 94, 250, 270. Domanda diversa: la società è ricostruita come somma dei suoi stessi settori, coi ricavi per segmento.

## Dati e disponibilità
* SEC, «Financial Statement and Notes Data Sets» (https://www.sec.gov/dera/data/financial-statement-and-notes-data-set), gratis, dal 2009. Controllato il
  31/12/2026: nel file di dicembre 2024 `dim.tsv` contiene voci `BusinessSegments=Nome;` e i ricavi per segmento stanno in `num.tsv` (95 depositi nel
  solo mese, 88 con almeno due segmenti; i mesi dei bilanci annuali ne hanno molti di più). Servono i file 2015-2024: uno alla volta, si tengono solo
  le righe utili in `ricerca/dati/p276/` (al massimo 1.500 MB di passaggio, 200 MB finali) e il file si cancella. SEC: 1 richiesta al secondo.
* Si usano solo i bilanci annuali (10-K), ricavi dell'intero esercizio, voci il cui nome comincia con `Revenue` o `SalesRevenue`, con la sola
  dimensione `BusinessSegments`; si escludono eliminazioni, «corporate», «other», «reconciling». Il dato vale dal giorno di deposito, per 18 mesi.
* Prezzi e società come nella regola comune: Alpaca dal 2016, `correggi()`, `simboli_noti()`, `legame.attacca()`; codice SIC dal file `sub.tsv` del
  deposito. SPY da `dati/SPY.csv`.

## Dal nome del segmento al settore (scritto prima dei rendimenti)
Settori = le 48 industrie di Fama e French, definite sui codici SIC (tabella pubblica di Kenneth French, `Siccodes48`). Il ricercatore scrive un
dizionario `parole -> industria` usando **solo** la lista dei nomi dei segmenti e le descrizioni dei SIC, senza guardare prezzi, lo salva in
`dizionario.csv` e non lo tocca più. Un nome che porta a due industrie o a nessuna resta non assegnato. La società conta se almeno il 70% dei ricavi
dei segmenti è assegnato.
**Cancello**: in ogni mese dal 2016-03 almeno 100 società a più industrie ammesse e almeno 30 industrie con 5 o più società a segmento unico;
altrimenti la prova si ferma prima dei rendimenti. In più, 50 nomi presi a caso si controllano a mano: se più di 5 sono assegnati male, ci si ferma.

## Universo
Ultimo giorno di borsa del mese: azioni ordinarie americane, chiusura grezza almeno 5 $, fra le 1.500 con il controvalore mediano più alto nei 63
giorni, con ricavi in almeno due industrie diverse, ognuna almeno il 10%.

## Segnale (noto alla chiusura dell'ultimo giorno del mese)
Per ogni industria: rendimento totale del mese, media a pesi uguali delle società a segmento unico (nessun segmento o uno solo nell'ultimo
bilancio), prezzo almeno 5 $, senza la società stessa. Segnale = somma dei rendimenti delle industrie pesata con le quote di ricavi della società,
**meno** il rendimento dell'industria del suo codice SIC (così non è la sola spinta del settore principale).

## Entrata, uscita, quote, spese
Entrata e uscita all'apertura del primo giorno del mese dopo; tenuta un mese; 10.000 $. Spese di `stock/README.md`: commissione 0, tasse SEC e FINRA
sulle vendite, 0,0043 $ per azione per lato, scarto 0,02% sulle 100 più scambiate e SPY, 0,05% sulle altre, dividendi, debito 6,75%, prestito 3% sui
corti (difficili escluse), margini e chiusure forzate.

## Versioni (tre)
* **V1, fissata**: comprato il quinto col segnale più alto, pesi uguali, 100%.
* V2: come V1 ma il segnale senza sottrarre il settore principale.
* V3: SPY 100% più comprato il quinto alto (50%) e venduto il quinto basso (50%), con il numero dei corti non apribili in quote intere.

## Lettura scritta prima (tutta, sulla V1, 2016-2024; primo ingresso alla prima data che passa il cancello)
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80: `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato, 100 giri (segnali scambiati a caso fra le ammesse del mese): il criterio 1 passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.

Accanto, solo come informazione: rendimento contro il paniere a pesi uguali delle ammesse.

## Periodo chiuso (solo dopo lettura, esame e PASS del revisore)
Stesso codice e stesso dizionario (i nomi nuovi si assegnano con le stesse parole). Passa se rende più dello SPY con discesa non peggiore, Sharpe
almeno metà di quello 2016-2024 e discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Nomi dei segmenti troppo vaghi (cancello); effetto consumato dopo il 2012; effetto solo nel lato venduto o nelle società piccole; spese del ricambio.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Prezzi e società si prendono da `ricerca/serie_complete.py` (`barre()` e `attacca_serie()`), scritto oggi, al posto di `simboli_noti()` e `legame.attacca()`: stesso scopo, più
società coperte. Nient'altro cambia.

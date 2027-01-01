# Prova 027: tre stili insieme, ogni mese (forza degli ultimi mesi, valore, interessi)

Scritta il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato e nessun conteggio che usi i prezzi.

## Perché dovrebbe funzionare
Tre premi diversi, pagati da persone diverse, che spesso perdono in momenti diversi: la valuta che è salita continua (paga chi si adegua tardi); la valuta diventata troppo a buon mercato rispetto ai prezzi del paese risale (paga chi insegue la moda); la valuta con il tasso alto rende (paga chi vuole protezione nelle crisi). Insieme si spera meno anni in perdita che con uno solo.
Fonti: L. Menkhoff, L. Sarno, M. Schmeling, A. Schrimpf, «Currency momentum strategies», Journal of Financial Economics, 2012; C. Asness, T. Moskowitz, L. Pedersen, «Value and momentum everywhere», Journal of Finance, 2013 (formule qui sotto); T. Kroencke, F. Schindler, A. Schrimpf, «International diversification benefits with foreign exchange investment styles», Review of Finance, 2014 (i tre stili insieme).
Parenti nel registro: 4 (solo interessi, con il freno sulla paura), 7, 8; azioni 73 e 81. La domanda qui: i tre stili insieme chiudono ogni anno in guadagno?

## Dati (gratuiti)
* Cambi giornalieri della Banca centrale europea dal 1999 (`eurofxref-hist.zip`), **tagliati al 31/12/2024 appena letti**.
* Tassi ufficiali (`spese.tassi`).
* Prezzi al consumo: Banca dei regolamenti internazionali, `WS_LONG_CPI` (`https://data.bis.org/static/bulk/WS_LONG_CPI_csv_flat.zip`, risponde a una richiesta piccola il 1° gennaio 2027; l'altro indirizzo `stats.bis.org` dava errore; anche `api.db.nomics.world` risponde). Tagliati al 2024 appena letti. Da controllare: che le serie di Australia e Nuova Zelanda (trimestrali) ci siano per tutte le date; se manca un paese, fermarsi.
* Prezzi a un minuto 2016-2024 per eseguire.

## Valute e gruppo, decisi prima
Gruppo: dollaro, euro, sterlina, yen, franco, dollaro canadese, australiano, neozelandese, corona svedese e norvegese (10), scambiate contro dollaro. Le 48 coppie una per una si riportano a parte. Corona danese e dollaro di Hong Kong (cambio legato) non entrano nelle classifiche.

## Segnale (ultimo giorno lavorativo del mese, prezzi di quel giorno)
Per ogni valuta contro dollaro (il dollaro vale 0):
* **Forza**: guadagno dalla fine del mese di 12 mesi fa alla fine del mese scorso (si salta l'ultimo mese), cambio più differenza dei tassi mese per mese.
* **Valore**: log(media del cambio, in dollari per unità, da 5,5 a 4,5 anni fa / cambio di oggi) − (inflazione di 5 anni del paese − inflazione di 5 anni americana). Prezzi al consumo dell'ultimo mese o trimestre finito almeno 4 mesi prima.
* **Interessi**: tasso ufficiale della valuta meno quello americano, noto il giorno del segnale.
Ogni stile: classifica delle valute, peso = posto meno la media dei posti, scalato perché i comprati sommino 1 e i venduti 1 (pari merito: media dei posti).

## Entrata, uscita, quote, leva
Primo giorno lavorativo del mese dopo, alle 10:00 di Londra (entro 30 minuti, altrimenti il primo prezzo dopo). I pesi dei tre stili si sommano con un terzo ciascuno, si toglie la riga del dollaro, e il tutto si scala perché la somma dei valori assoluti delle 9 posizioni sia **3 volte il conto**. Si scambia solo la variazione di peso; si tiene fino al mese dopo. Nessuna protezione. L'ultimo mese del 2024 si chiude al 31/12. Si scrive l'esposizione netta sul dollaro e la massima su ogni valuta.

## Spese
`spese.differenza` all'ora in cui si compra su ogni quantità comprata, `scarto` sugli ordini, `spese.notte` ogni notte su tutta la posizione (margine 0,75% l'anno per verso: con 3 volte il conto sono circa 2,25% l'anno).

## Versioni
| | cosa |
|---|---|
| **A (fissata)** | tre stili, 10 valute |
| B | solo forza e valore (senza interessi), 10 valute |
| C | tre stili, 16 valute: le 10 più zloty, fiorino, corona ceca, rand, peso messicano, dollaro di Singapore |

**Coppie una per una** (versione A): punteggio della valuta = media dei tre posti fra le 16 più la lira turca (17); posizione 1 volta il conto, comprata se la prima valuta ha punteggio più alto, venduta se più basso, niente se pari. Le coppie con corona danese o dollaro di Hong Kong non hanno la regola (si contano e si dicono). Lira venduta: anche il conto con 20 punti di interesse in più.

## Conto a mente
12 decisioni l'anno. Spese di scambio piccole (qualche decimo di punto l'anno); interessi di margine circa 2,25% l'anno. Ipotesi dai tre studi, molto ridotta perché pubblicati: 5-7% l'anno prima delle spese con 3 volte il conto, **3-4% netto**. Ogni anno in guadagno solo se gli stili si compensano; nove anni su nove sono difficili. Probabilità stimata di passare l'esame: **4 su 100**.

## Esame (2016-2024)
Serie giornaliera su `dati.calendario()`, `esame.esame` con i tre Sharpe. Guadagno netto positivo, **nessun anno in perdita**, t robusto almeno 3, probabilità almeno 0,80. Accanto: i tre stili uno per uno (informano, non si scelgono), mesi in guadagno su 100, giorni difficili (7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024), differenza doppia, quota per valuta.

## 2025-2026
Solo se passa: stesso codice, versione A. Guadagno netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; guadagno dovuto solo agli interessi (lo si vede dalla B); margine sugli interessi che si mangia il premio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* **Secondo controllo, scritto adesso, che informa e non decide**: la stessa versione A, senza cambiare niente, sul 2005-2015 con i soli cambi giornalieri della Banca centrale europea, i tassi ufficiali della stessa fonte di `prepara_tabelle.tassi` e spese doppie di quelle del 2016-2024. Si riportano rendimento per anno, Sharpe e anni in perdita. Serve a capire se un risultato del 2016-2024 è fortuna.
* I prezzi al consumo si usano com'erano pubblicati o, se ci sono solo quelli di oggi, lo si scrive.

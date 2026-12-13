# Prova 221 (TL) — le vendite per le tasse a fine anno e il rimbalzo di gennaio fra le monete

Regole di strategy-scout del 13 dicembre 2026 (giro delle 20:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_tasse_di_fine_anno_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**. La esegue strategy-researcher (in modalità verifica prima). **Nota di data**: il segnale si legge il 1° gennaio 2027;
per misurare in avanti il primo evento vero le regole vanno committate **prima del 1° gennaio 2027**. Il calcolo sullo sviluppo si può fare subito.

## Il perché
* **Chi è costretto e quando**: chi ha perdite sulle monete può venderle entro il 31 dicembre per sottrarle dalle tasse dell'anno; per le crypto americane non c'era la regola del «riacquisto vietato entro 30
  giorni» (wash sale) nei periodi studiati, quindi si vende e si ricompra subito. Il prezzo delle monete perdenti dell'anno è spinto in giù a dicembre da vendite non legate al valore e rimbalza a gennaio
  quando finiscono. Chi perde: chi vende per tasse a prezzi bassi; chi guadagna: chi compra le perdenti prima di gennaio.
* **Fonti** (cercate il 13 dicembre, abstract e riassunti letti, non i testi interi): Cong, Landsman, Maydew e Rabetti, NBER working paper 30716 (il tax-loss harvesting dei trader americani sulle crypto cresce
  con i controlli fiscali, regole del riacquisto assenti nel periodo); Reinganum (JF 1983) e Roll (JF 1983) e Grinblatt e Keloharju (NBER 8745) sull'effetto gennaio nelle azioni e le vendite fiscali di dicembre.
  **Nessuno studio serio trovato su un rimbalzo di gennaio nelle crypto** (solo un articolo giornalistico senza metodo, CoinEdition): è proprio per questo una misura da fare.
* **Controllato nel registro** (`--cerca tasse, fiscal, dicembre, gennaio`): nessuna prova uguale; 129 (inizio del mese sul Bitcoin) e 99 (ETF) sono lontane.
* **Il rischio detto prima**: 4 eventi nello sviluppo (gennaio 2021, 2022, 2023, 2024) sono pochi, e il rimbalzo di gennaio può essere solo l'inversione dei perdenti (prove 67, 85). Il 2021 e il 2023 sono anni
  di mercato in rialzo, il 2022 di ribasso. Per costruzione la prova **non può dare un t da 3** con 4 eventi: serve a decidere se vale la misura in avanti e l'apertura del periodo chiuso (gennaio 2025 e 2026).
* **Stima onesta su 1.000 USDT**: se riesce, +8% in 14 giorni sul lato netto a 200% di esposizione su metà del conto = +40 USDT l'anno; probabilità 0,05; **atteso circa 2 USDT**, una volta all'anno.

## Dati e segnale (fissi)
Candele orarie dei perpetui di Binance già in casa. Universo: le **100 monete con più volume in dollari dei 30 giorni al 31 dicembre**, con almeno 90 giorni di storia al 1° gennaio; se sotto 25 monete,
l'evento si salta e si scrive (il 2021 può succedere). Rendimento dell'anno YTD = ln(chiusura oraria delle 23:00 UTC del 31 dicembre) − ln(apertura delle 00:00 UTC del 1° gennaio dello stesso anno, o dal primo giorno
di dato se la moneta è nata durante l'anno e ha almeno 90 giorni). Segnale = rango di YTD (basso = perdente). Ingresso all'**apertura delle 05:00 UTC del 1° gennaio** (mezzanotte della costa est americana);
si esce alle 05:00 UTC del 8 gennaio (A) o del 15 gennaio (B, C). Tutti gli eventi dello sviluppo: gennaio 2021, 2022, 2023, 2024. L'evento del gennaio 2025 è nel periodo chiuso e non si guarda.

## Le 3 varianti (fisse)
* **A**: neutra, **long il 20% con YTD più basso, short il 20% più alto**, pesi inverso di σ30, esposizione 100% per lato, 7 giorni, ordini a mercato.
* **B**: come A, 14 giorni.
* **C (per i rialzi)**: solo il lato long di B (i perdenti), esposizione 100%.
Nessuna soglia da cercare. Riferimento non giudicato: il verso opposto di A (momento fino a gennaio).

## Cancello 0
Quota di monete **sullo stesso lato** di F5 per evento (a caso circa 25%; si scrive); correlazione per rango di YTD con il segnale di F5 (−S7) e con il rendimento a 28 giorni (sopra 0,6: «è il momento/inversione
già provato», si scrive e il giudizio è «non nuova»).

## Cosa si misura e come si giudica
Per evento e per variante: rendimento netto (spese 0,05% mercato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero), numero di monete per lato. **Condizione per dire «vale la misura in avanti»**
(scritta prima, tutte): (1) A e B positivi in almeno **3 eventi su 4**, (2) media netta degli eventi ≥ +2% per A e ≥ +3% per B sull'esposizione, (3) a mercato fermo la media di C meno il Bitcoin a pari
esposizione è positiva in 3 eventi su 4, (4) l'ordine dei lati non si inverte guardando metà dell'universo (le 50 più grandi), (5) cancello 0 passato. **Il verdetto «promettente» pieno non esiste con 4 eventi**:
se la condizione passa, il verdetto è «da misurare in avanti» (gennaio 2027) e la sessione principale decide se aprire il periodo chiuso (gennaio 2025 e 2026) una volta sola. Con meno di 3 eventi positivi: no.

## Conto delle prove
Famiglia nuova (tasse di fine anno), 3 varianti ma pochi eventi: +3. Probabilità 0,05.

## Cosa si consegna
`research/programma7/duecentoventunesima.py` (nome provvisorio), `RISULTATI_...md`, tabella evento per evento e moneta per moneta (colonna `netto`). A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.

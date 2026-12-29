# Prova 218: scegliere le strategie secondo il clima del mercato

Scritta il 29 dicembre 2026, prima di ogni calcolo. Idea del proprietario: «voglio che per le strategie in paper, anche quelle con anno in
perdita, tu cerchi di capire come poterle usare tutte insieme (vuol dire fare in modo di decidere quando usare una e quando un'altra)».
Qui decide il **clima del mercato** noto quel giorno. La scelta in base al rendimento passato delle strategie è la domanda della prova 217.

Chi l'ha scritta non ha letto risultati, revisioni, stato, leve, registro, paper o demo. Ha letto `README.md`, `VAULT.md`, `INCARICHI.md`,
il codice `prova_217/{dati,motore,prova,commissione,controllo}.py`, `prova_001/esame.py`, `giudizio.py`, `contanti.py` e la descrizione
delle 12 strategie data dall'incarico.

**Parenti (solo i nomi)**: prova 217 (sceglie dal rendimento passato delle strategie); azioni 76 (direttore d'orchestra, sceglie dal
rendimento passato fra serie); azioni 96 (stati nascosti sullo SPY, decide solo dentro o fuori dallo SPY); azioni 75 (tassi della Fed,
dentro o fuori dallo SPY). Domanda diversa: **quale delle 12 strategie** usare, secondo un clima osservabile, senza guardare come è andata.

## 1. Perché dovrebbe funzionare
Le 12 hanno nature diverse, e gli studi dicono che ciascuna natura è pagata in climi diversi.
* **Borsa sopra la media lunga e calma**: conviene essere dentro, anche con un po' di leva; sotto la media la volatilità è più alta e
  conviene uscire (Faber, «A Quantitative Approach to Tactical Asset Allocation», 2007; Gayed e Bilello, «Leverage for the Long Run», 2016).
  Meno rischio quando la volatilità è alta (Moreira e Muir, «Volatility-Managed Portfolios», 2017, nber.org/papers/22208; repliche
  successive meno favorevoli).
* **Volatilità alta**: chi fornisce liquidità, comprando ciò che gli altri sono costretti a vendere, è pagato di più quando il VIX è alto
  (Nagel, «Evaporating Liquidity», 2012, nber.org/papers/w17653). La deriva notturna è più forte dopo le vendite (Boyarchenko, Larsen e
  Whelan, «The Overnight Drift», Fed di New York, rapporto 917; un aggiornamento del 2026 la dà per indebolita).
* **Borsa in discesa e agitata**: le strategie che seguono la direzione soffrono nei rimbalzi violenti (Daniel e Moskowitz, «Momentum
  Crashes», nber.org/papers/w20439). Servono quelle senza direzione di mercato e i titoli di Stato.
* **Fine mese sui titoli di Stato e vigilie di festa**: effetti di calendario, con poco capitale impegnato e senza dipendere dalla tendenza
  (Etula, Rinne, Suominen e Vaittinen, «Dash for Cash», 2020, per il fine mese).

Nessuno studio trovato misura tutti e quattro i climi con queste strategie: la tabella della sezione 3 è un'ipotesi ragionata. Nei video
trovati (YouTube, per esempio youtube.com/watch?v=eRKY8XcIl9w sul filtro di clima, non visionato per intero) l'idea di accendere e spegnere
le strategie secondo il clima è comune, ma senza regole precise: non vale come fonte.

## 2. La misura del clima (due domande, quattro climi)
Tutto si calcola con i dati fino alla **chiusura di D-1**, dove D è il giorno della decisione.
* **Tendenza**: chiusura corretta dello SPY di D-1 sopra la media delle ultime 200 chiusure (D-1 compreso) = **salita**, altrimenti
  **discesa**. Dato: `stock/ricerca/dati/SPY.csv` (Yahoo, già usato dalla 217). Se non ha 200 giorni prima del primo giorno che serve, si
  riscarica da Yahoo la stessa serie, fino al 31/12/2024.
* **Agitazione**: VIX di chiusura di D-1 minore o uguale alla **mediana di tutte le chiusure del VIX dal 2 gennaio 1990 a D-1** =
  **calma**, altrimenti **agitata**. La mediana cresce nel tempo e non usa il futuro. Dato: FRED, serie VIXCLS, gratuito, senza chiave
  (`https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS&cosd=1990-01-02&coed=2024-12-31`). Controllato il 29 dicembre 2026 con una
  richiesta di un mese: risponde; i giorni di festa sono vuoti e si saltano. In avanti: il VIX di chiusura esce da Cboe la sera stessa.
* Ora in cui è noto: la sera di D-1 (dopo le 16:15 di New York). Si scambia non prima di D.

Climi: **C1** salita e calma; **C2** salita e agitata; **C3** discesa e calma; **C4** discesa e agitata.

## 3. Quali strategie in ogni clima (versione fissata, decisa dalla natura)

| Strategia | natura | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| 13 | lunga e corta di notte, senza direzione | | sì | sì | sì |
| 176 | lunga e corta di notte, senza direzione | | sì | sì | sì |
| 20 | vigilie di festa sullo SPY, poco tempo dentro | sì | | sì | |
| 35 | compra il calo di giornata su QQQ | | sì | | |
| 50 | SPY con freno sul VIX | | sì | | |
| 56 | SPY con freno sulle notizie | | sì | | |
| 96 | SPY con freno sulla volatilità | | sì | | |
| 60 | SPY dosato sulla volatilità, fino a 1,5 | sì | | | |
| 61 | SPY intero più tendenza su altre attività | sì | | | |
| 116 | SPY dal 50% al 125% | sì | | | |
| 153 | SPY intero più titoli di Stato a fine mese | sì | | | |
| 88 | titoli di Stato a fine mese, senza azioni | | | sì | sì |

Il perché di ogni colonna:
* **C1**: dentro pieno e con leva (60, 61, 116, 153), più le vigilie (20).
* **C2**: la tendenza regge ma ci sono scosse: SPY solo con un freno (50, 56, 96), acquisto dei cali **solo sopra la media lunga** (35),
  fornitura di liquidità (13, 176).
* **C3**: niente SPY tenuto fisso: senza direzione (13, 176), titoli di Stato (88), vigilie (20).
* **C4**: solo senza direzione (13, 176) e titoli di Stato (88). Il calo di giornata (35) resta fuori: comprare i cali in un mercato che
  scende è una scommessa sulla direzione.
* La 61 contiene lo SPY intero: per questo, anche se ha una gamba di tendenza, sta solo in C1.

## 4. Quote, decisione, leva, spese
* Calendario e dati: `prova_217/dati.py` (`carica()`), le 12 serie nette con le stesse date, esposizioni massime L e costi; 13 e 176 con la
  commissione per azione (`dati/p217/`). Si rifà il controllo di `controllo.py`.
* **Decisione**: D = ultimo giorno di borsa di ogni settimana (versione B: di ogni mese). Le quote nuove valgono dai rendimenti datati
  **D+2** (come nel motore della 217: nessuno sguardo avanti anche per le serie notturne).
* **Disponibile** in D: la strategia ha almeno 63 giorni di storia prima di D (D meno primo giorno >= 63).
* **Primo giorno**: la prima decisione è l'ultimo giorno di borsa di un mese, non prima di dicembre 2015, con almeno 8 strategie
  disponibili. Il giudizio parte da D+2 di quella decisione, uguale per tutte le versioni e i confronti; le versioni settimanali
  continuano poi ogni settimana. Prima di allora i dati servono solo per le medie.
* **Quote**: parti uguali fra le strategie disponibili del clima, **al massimo 1/3 del capitale** ciascuna (`motore.quote_uguali(on,
  tetto=1/3)`); il resto in contanti. Nessuna disponibile: tutto in contanti.
* **Stesso rischio dello SPY**: tutte le quote si moltiplicano per m = volatilità dello SPY / volatilità del paniere scelto, sugli ultimi
  63 giorni fino a D-1 (`motore.moltiplicatore`). Serve solo a dosare, non a scegliere.
* **Leva**: `motore.con_tetto` (somma di quota per L al massimo 1,9 alla decisione); se in chiusura supera 2, si rientra a 1,9 il giorno
  dopo (`motore.simula`). Vale anche di notte, perché L è l'esposizione massima di ogni serie.
* **Spese**: 0,05% sul capitale mosso per L a ogni cambio (`SPESA`), comprese le correzioni verso le quote nuove; debito 6,75% l'anno su
  360 giorni quando le fette superano il conto; contanti liberi al tasso di `contanti.py`; prestito dei titoli venduti allo scoperto già
  dentro le serie (3% l'anno).

## 5. Versioni (quattro, tutte riportate; è fissata la A)
* **A (fissata)**: tabella della sezione 3, decisione settimanale, con m.
* **B**: come A, decisione mensile (meno cambi, clima meno fresco).
* **C**: come A, senza m (m = 1): dice quanto del risultato viene dalla scelta e quanto dalla leva.
* **D (imparata)**: come A, ma in ogni clima si usano le strategie disponibili che, nei giorni passati di **quello stesso clima** (fino a
  D-1), hanno avuto rendimento medio sopra zero (sopra i contanti per le serie con `cassa` vera). Il clima di un giorno è quello che
  l'avrebbe governato (dati di due giorni di borsa prima). Con meno di 63 giorni di quel clima nella sua storia, la strategia segue la
  tabella di A.

Solo A può passare. Le altre sono informazione e non la sostituiscono.

## 6. Confronti
1. **SPY** comprato e tenuto, stessi giorni.
2. **Le 12 sempre tenute in parti uguali** (tutte le disponibili, senza tetto per strategia e senza scegliere), con la stessa frequenza,
   lo stesso m, la stessa leva e le stesse spese della versione confrontata (`parti_uguali` della 217, adattata alla frequenza).

## 7. La lettura (scritta prima)
La A passa solo se sono vere **tutte**:
1. rende più dello SPY (annuo composto) con una discesa massima non peggiore;
2. fa meglio delle 12 in parti uguali: annuo composto più alto, Sharpe oltre i contanti più alto, discesa non peggiore;
3. le due probabilità di battere lo SPY almeno 0,80: (a) `probabilita_di_battere_lo_spy` e (b) la probabilità con lo sconto della serie
   differenza A meno SPY. Si usa `prova_001/esame.py` con `contanti=`, `sharpe_versioni=` (le quattro di questa prova), `n_versioni=4`;
   per la (b) la differenza va senza `contanti` e con gli Sharpe delle quattro differenze;
4. **esame intero** (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80;
5. **clima rimescolato**: 100 giri (seme 218) in cui la sequenza dei climi alle decisioni è fatta scorrere in tondo di un numero a caso di
   settimane (almeno 26 dall'inizio e dalla fine); restano uguali la frequenza dei climi e la loro durata. Disponibilità, m e spese si
   ricalcolano. I punti 1, 2 e 3 sono veri tutti insieme in **al massimo 5 giri su 100**. Si riporta anche quanti giri hanno Sharpe e annuo
   sopra quelli di A.

Se passa: revisione (backtest-auditor), poi, solo con il PASS, il 2025-2026.

## 8. Il 2025-2026
Stesso codice, nessun cambiamento. Per passare, la A deve rendere più dello SPY degli stessi giorni con una discesa non peggiore, e rendere
più delle 12 in parti uguali. **Per queste 12 strategie il 2025-2026 è già stato visto** (`VAULT.md`, 17 dicembre 2026): non è un periodo
pulito. La conferma vera è in avanti, nel paper.

## 9. Cosa sapere prima di credere al risultato
* Le 12 sono nel paper perché sono state scelte conoscendo il passato: batterlo lo SPY con loro è più facile del vero. I controlli che
  isolano il merito del clima sono il punto 2, il punto 5 e la versione C.
* La tabella è scritta oggi, da chi conosce a grandi linee la storia della borsa del 2016-2024: non è del tutto alla cieca.
* La media a 200 giorni e il VIX sono in ritardo sui crolli veloci, e D+2 aggiunge due giorni.
* I climi in discesa sono probabilmente pochi giorni in pochi episodi: poche prove indipendenti.
* Alcune strategie hanno già un proprio freno o dosaggio di volatilità (50, 96, 60): il clima rischia di ripeterlo.

**Cosa la fa fallire**: uno qualunque dei punti 1-5; in particolare, rendere come o meno delle parti uguali (il clima non aggiunge niente),
climi rimescolati che passano altrettanto, o un guadagno che viene solo da m (leva).

## 10. Cosa consegnare
* **Prima di ogni rendimento**: `risultati/clima.csv` (giorno, tendenza, agitazione, clima) e il numero di giorni e di decisioni in ogni
  clima per anno (dati fino al 31/12/2024). Non è stato contato scrivendo le regole. La tabella della sezione 3 non cambia dopo.
* Le quattro versioni, le parti uguali e lo SPY: annuo, discesa, Sharpe oltre i contanti, anno per anno; le cinque condizioni con i numeri;
  la riga «esame intero».
* Strategie in uso in ogni clima e quote medie; cambi di clima e di strategie l'anno; spese e interessi; m medio e massimo; leva massima;
  tagli per la leva; contributo per strategia e per clima.
* La A **senza ciascuna delle 12** (dodici righe), accanto alle parti uguali senza la stessa.
* `varianti.csv` con tutte e quattro le versioni, anche le fallite. Codice in `stock/ricerca/prova_218/`, dati in
  `stock/ricerca/dati/p218/`.

## 11. Controllo della sessione principale prima di salvare (29 dicembre 2026, nessun rendimento guardato)
Nessuna regola cambiata. Due precisazioni sui dati: se FRED rifiuta la richiesta si usa la copia in casa `stock/ricerca/dati/p81_fred_VIXCLS.csv`, se copre dal 2 gennaio 1990, altrimenti la chiusura del VIX di Cboe o Yahoo
già in casa, dopo aver controllato che coincida sui giorni in comune; tutto tagliato al 31/12/2024. Chi ha scritto le regole ha fatto una richiesta di un mese del VIX con lo strumento per le pagine web dopo che il blocco gli
aveva fermato lo scaricamento da terminale: è un dato di mercato e non un risultato, ma si scrive.

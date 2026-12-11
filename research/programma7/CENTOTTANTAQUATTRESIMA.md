# Prova 184 (TE) — la tendenza a più orizzonti sulle monete grandi, come la pubblicano Zarattini, Pagani e Barbon

Regole scritte l'11 dicembre 2026 da strategy-scout, **prima di ogni calcolo** (nessun segnale guardato). Non toccano il registro (lo aggiorna la sessione principale).
La esegue strategy-researcher (prima in modalità verifica), il giudizio lo dà backtest-auditor. Idea «da manuale» richiesta dal proprietario l'11 dicembre.

## Il perché
* **Studio**: Zarattini, Pagani e Barbon, «Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins», Swiss Finance Institute Research Paper 25-80
  (SSRN, maggio 2025, rivisto ottobre 2025): insieme di canali di Donchian su nove orizzonti (da 5 a 360 giorni), mai uno solo, sulle monete più grandi, solo
  acquisto, pesi dalla volatilità. Numeri esatti non letti da noi (solo riassunti): vanno rifatti, non creduti. I fattori pubblicati su dati vecchi spesso non reggono.
* **Chi perde dall'altra parte**: chi vende o compra tardi per vincoli (fondi che ribilanciano, chi non segue la tendenza lenta). Perché non è F5: F5 incassa il
  funding di chi usa la leva; qui si segue il prezzo e si sta **fuori dal mercato** nei ribassi lunghi, quindi dovrebbe guadagnare quando F5 e G1 soffrono (salite
  del mercato intero: le loro perdite peggiori, `programma7/misure_g1/PERDITE_G1_F5.md`).
* **Perché non è già provata**: registro `--cerca Donchian`: solo la prova 34 (4 ore, con stop e funding); `--cerca trend`: indicatori da 15 minuti a 4 ore (1, 3, 10, 46).
  Mai: canali **a giorni su più orizzonti insieme**, con pesi dalla volatilità, tenuti per settimane. Lezione dichiarata: gli indicatori sul prezzo da soli perdono
  dopo i costi; qui il giro è lento (pochi cambi di stato), quindi si misura prima il giro.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +250 (rendimento 25% a esposizione massima 100%, Sharpe circa 1), probabilità 0,05 (gli indicatori hanno fatto 0 su 60
  nelle prove 1, 3, 36, 46, 149, 171; qui l'ipotesi è che l'insieme su più orizzonti e il pesare per volatilità cambino la storia). **Atteso circa 12 USDT l'anno.**
  Si **somma** a F5/G1 (tendenza lenta contro funding: diverso motore), non le sostituisce.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal 1° gennaio 2021 (le candele a 1 giorno ci sono) al 31 dicembre 2024.** Tutta la prova, varianti, soglie, esame: solo qui.
* **Periodo chiuso: dal 1° gennaio 2025 in poi: nessun calcolo, nemmeno guardarlo.** Lo apre una volta sola la sessione principale, solo se la prova passa l'esame
  e la revisione, con queste regole già fissate. **Per passare nel periodo chiuso**: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo (stesso
  conto, stessi costi, nessuna ritaratura).

## Dati
Pannello giornaliero `research.programma6.seconda.pannello()` (candele a 1 giorno e funding veri, fino al 6 dicembre 2026: si taglia al 31 dicembre 2024). Universo:
ogni giorno le **20 monete con più dollari scambiati nei 30 giorni prima**, solo con almeno 365 giorni di storia al giorno della decisione (serve il canale più lungo).

## Segnale (fissato qui, nessun parametro da cercare)
Orizzonti L ∈ {5, 10, 20, 30, 60, 90, 150, 250, 360} giorni. Per ogni L e ogni moneta, a ogni mezzanotte UTC (con le candele fino al giorno prima compreso):
* **entra** se la chiusura del giorno supera il massimo dei **massimi** dei L giorni prima (canale alto); **esce** se la chiusura scende sotto il punto di mezzo del
  canale (alto più basso, diviso 2) dei L giorni prima. Tra entrata e uscita lo stato resta (non si ricalcola). [La regola di uscita è fissata da noi; non verificata sul testo dello studio.]
* quota della moneta = (numero di orizzonti in cui è dentro) / 9, da 0 a 1.
**Pesi**: peso_i = quota_i × (1/σ_i) / Σ_j (1/σ_j) sulle 20 monete (σ = volatilità dei 30 giorni prima; la somma comprende anche chi ha quota 0, quindi l'esposizione
totale è sotto il 100% quando poche monete sono in tendenza). Tetto 25% a moneta.

## Le 2 varianti (fisse)
* **A, solo acquisto** (come nello studio): pesi sopra, contanti il resto (nessun rendimento sui contanti).
* **B, acquisto e vendita**: stato simmetrico (canale basso / punto di mezzo per la vendita), pesi con segno, somma dei valori assoluti con lo stesso tetto 100%.
Perché due: B misura se la gamba corta aggiunge o toglie (nelle crypto di solito toglie); **entrambe nel conto, nessuna scelta dal risultato**.

## Esecuzione e costi
Decisione alla mezzanotte, ordine all'apertura della candela del giorno dopo il segnale (stessa mezzanotte). Ribilancio solo se la variazione di peso di una moneta supera
1 punto (altrimenti i pesi derivano). Costi confermati dal proprietario: 0,05% a mercato (0,02% con limite: si riporta anche questa versione), scarto 0,01% su BTC, ETH, SOL e
0,02% sulle altre, **funding vero** sulle posizioni tenute. Nessun ritorno sui contanti.

## Esame (in vigore dall'11 novembre e dal 27 novembre)
`research/programma6/ASTICELLA.md`, sezione 7; verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto da 0,80 contando le famiglie,
**ogni anno 2021-2024 positivo**, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle settimane (lunedì-domenica) del periodo di sviluppo.
In più, scritto prima: **correlazione con F5 e con G1 sugli stessi giorni** (se sopra 0,3, non porta niente al portafoglio); quante entrate e uscite l'anno; spese l'anno;
quota di tempo in contanti; l'anno peggiore.

## Conto delle prove
**1 famiglia nuova** (strategia di tendenza, non parente di F5/G1), 2 varianti: il conto sale di 2 e N di 1 (la sessione principale scrive il numero). Probabilità 0,05.

## Cosa si consegna
`research/programma7/centottantaquattresima.py`, `RISULTATI_CENTOTTANTAQUATTRESIMA.md`, `risultati_centottantaquattresima/` (settimane_A.csv.gz, settimane_B.csv.gz, colonna
`netto`), ogni variante in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`184: TE: la tendenza a più orizzonti (canali di Donchian a 9 orizzonti, 20 monete, pesi dalla volatilità; Zarattini, Pagani e Barbon 2025): A solo acquisto, B acquisto e
vendita; sviluppo 2021-2024, periodo chiuso dal 2025; promettente solo con l'esame in vigore e correlazione sotto 0,3 con F5 e G1.`

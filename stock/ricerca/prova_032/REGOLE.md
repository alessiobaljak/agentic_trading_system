# Prova 32: le operazioni dei membri del Congresso (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
I membri del Congresso devono dichiarare le operazioni in titoli (loro, del coniuge e dei figli a carico) entro 30 giorni da quando le
conoscono e comunque entro 45 dal giorno dell'operazione (legge STOCK Act del 2012). Le dichiarazioni sono pubbliche. Gli studi non
concordano, ed è per questo che si prova sui nostri dati:
* Ziobrowski, Cheng, Boyd e Ziobrowski 2004, «Abnormal returns from the common stock investments of the U.S. Senate», Journal of
  Financial and Quantitative Analysis 39(4): acquisti dei senatori 1993-1998 con rendimento in eccesso (circa +12% l'anno, dichiarato
  dagli autori; dati vecchi, **prima** della legge sulla pubblicità).
* Ziobrowski, Boyd, Cheng e Ziobrowski 2011, «Abnormal returns from the common stock investments of members of the U.S. House of
  Representatives», Business and Politics 13(1): circa +6% l'anno 1985-2001.
* Eggers e Hainmueller 2013, «Capitol Losses: The Mediocre Performance of Congressional Stock Portfolios», Journal of Politics 75(2):
  nessun vantaggio (rendimenti in linea o sotto il mercato) nei dati 2004-2008.
* Tahoun 2014, «The role of stock ownership by US members of Congress on the market for political favors», Journal of Financial
  Economics 111 (guadagni legati ai contratti pubblici e alle commissioni, da ricontrollare il dettaglio). Altri studi dopo il 2012
  (per esempio sui dati del STOCK Act) vanno cercati da chi esegue, con autore e anno, e scritti nella consegna: nessuno è dato per letto.
* Il video «I Tested the Viral Claude Day Trader Repo» (13 dicembre 2026, `stock/fonti/video_day_trader_skill.md`) e la skill
  `.claude/skills/trader-pelosi/SKILL.md` ricordano il limite: quando la dichiarazione è pubblica l'operazione ha già giorni o settimane.
  **Qui si compra solo dopo la pubblicazione**: il test è proprio se resta qualcosa.
Chi perde dall'altra parte: chi vende o compra gli stessi titoli senza conoscere l'informazione politica (cioè il mercato nel suo insieme);
ma dopo la pubblicazione l'informazione è pubblica e il vantaggio, se c'è, è nella lentezza con cui i prezzi la assorbono per i titoli meno
seguiti. Probabilità bassa, ma il dato è nuovo (nessuna prova del registro usa dichiarazioni dei membri).
**Cercato nel registro** (`stock/REGISTRO.md`, `PROPOSTE_SCOUT.md`) per Ziobrowski, Eggers, Congresso, Pelosi, STOCK Act: nessuna riga.

## Il dato: come si ricostruisce l'elenco 2016-2024 (fonti esatte)
**Camera dei Rappresentanti (parte principale)**: sito dell'ufficio del Clerk, pubblico, senza registrazione.
1. Indice annuale: `https://disclosures-clerk.house.gov/public_disc/financial-pdfs/<ANNO>FD.zip` (dentro `<ANNO>FD.txt` con tabulazioni e
   `<ANNO>FD.xml`; colonne Prefix, Last, First, Suffix, **FilingType**, StateDst, Year, **FilingDate**, **DocID**). Si tengono le righe con
   `FilingType = P` (Periodic Transaction Report; le correzioni dei rapporti sono nuove righe P con nuova FilingDate). Controllato il 13 dicembre
   2026: l'indirizzo risponde (200) dalla macchina della sessione; 2016: 765 righe P, 2020: 733, 2024: 451. Chiamate: **1 per anno**, 11 anni
   (2014-2024: il 2014-2015 serve solo alla famiglia E, che chiede 24 mesi di passato), circa 90 KB l'una.
2. Rapporto: `https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/<ANNO>/<DocID>.pdf` (circa 57 KB; provato su un rapporto del 2020).
   Circa **5.500-6.500 chiamate** per 2014-2024 (somma delle righe P), circa 300-400 MB, una chiamata ogni mezzo secondo: circa un'ora.
   Lettura: `pdftotext -layout` (presente) e il lettore di `.claude/skills/trader-pelosi/ptr.py` (`parse`); si tengono le righe
   con codice titolo **[ST]** (azioni; fuori opzioni [OP], fondi, obbligazioni, immobili), tipo operazione P (acquisto) o S (vendita, anche parziale),
   proprietario (vuoto = membro, SP, JT, DC), simbolo fra parentesi, fascia dell'importo (si usa l'estremo **inferiore**, mai una cifra
   centrale: «$1.001 - $15.000» vale 1.001). La data dell'operazione si legge solo per contare il ritardo; **non entra mai in un segnale**.
3. **Limite dichiarato, da misurare prima di ogni rendimento**: molti rapporti degli anni fino al 2018 (DocID che comincia per 9, per
   esempio) sono **scansioni senza testo**: 2 su 4 nel campione del 2016 non avevano testo. Non c'è OCR sulla macchina. Si conta, per anno: rapporti P,
   con testo, scansionati; righe [ST] lette. Si usano **solo i rapporti con testo** (c'è un pregiudizio verso chi deposita in elettronico,
   dichiarato). Se in un anno più del 60% dei rapporti è scansionato, quell'anno resta nel calcolo ma si scrive in testa a RISULTATI.md quanta
   parte dei membri manca. Nessun rapporto scansionato si legge a mano o con un modello di immagini in questa prova (sarebbe una seconda
   lettura, solo se la prova trovasse una candidata).
4. Simbolo → prezzi: Alpaca giornaliere aggiustate e non aggiustate (come le prove 18-31); simboli senza dati (società uscite, cambi di
   nome) si **contano** per anno e si lasciano fuori. Prezzi di titoli fuori dalle 500 più scambiate: da **scaricare** (l'universo delle
   prove 18-29 non basta: i membri comprano anche titoli piccoli); chiamate stimate: un simbolo ciascuno, circa 1.500-2.500 simboli, 9 anni
   di barre giornaliere (circa 20-40 MB compressi). Da verificare: quanti simboli distinti escono dal conto.
**Senato (parte S, fuori dall'esame principale)**: il sito `efdsearch.senate.gov` chiede a una persona di accettare un accordo sull'uso
legale dei dati prima di ogni ricerca; la skill dice di **non** automatizzarlo e questa prova non lo fa. Le copie comunitarie
(`house-stock-watcher-data` e `senate-stock-watcher-data` su S3) rispondono 403 da questa macchina (provato il 13 dicembre 2026) e la storia
di GitHub non si apre da questa sessione. Quindi **l'esame principale usa solo la Camera**; il Senato entra solo se il proprietario mette a
disposizione l'esportazione fatta da lui accettando l'accordo (`stock/da_fare_proprietario.md`), e in quel caso come **seconda lettura**
con le stesse varianti, senza cambiare l'esame.
**Commissioni (solo famiglia D)**: servono, per ogni mese 2016-2024, le commissioni di ogni membro. Fonte da provare: file delle commissioni
del progetto pubblico `unitedstates/congress-legislators` (il file «corrente» non basta: serve la storia del 114°-118° Congresso). Se non si trova un elenco
**storico gratuito**, la famiglia D si dichiara **senza dato** (2 varianti, restano nel conto di N per prudenza) e non si calcola.

## Quando il segnale è pubblico (la regola più importante)
* Il rapporto è pubblico non prima della **FilingDate** dell'indice (data del deposito); il sito lo mette online dopo un tempo non misurato.
  Per prudenza: il segnale esiste alla **chiusura del primo giorno di borsa dopo la FilingDate** (f); l'ordine è alla **chiusura di f+1**
  (stessa convenzione della prova 28: segnale con la chiusura, ordine alla chiusura del giorno dopo). Mai la data dell'operazione.
* **Una seconda lettura fissata ora** (non una variante nuova, non conta in N): se una variante diventa candidata, si rifà con l'ordine alla
  chiusura di f+5 giorni di borsa, per vedere se il guadagno sopravvive a una pubblicazione più lenta. Se non sopravvive, la candidata cade.
* Doppie dichiarazioni (stesso membro, stesso titolo, stesso tipo, nello stesso rapporto): un solo evento; più membri insieme: un evento
  per membro (conta per la famiglia B).

## Segnali e operatività
* **Universo delle azioni**: titoli [ST] con simbolo valido; fuori i fondi (stesso elenco di `dati_comuni`); al segnale: prezzo non aggiustato
  almeno 5 $ e volume medio in dollari delle ultime 20 sedute almeno 2 milioni (valori noti al segnale); gli eventi esclusi si contano per motivo.
* **Posizione**: ogni evento valido apre una posizione del **5% del capitale** sul titolo, tenuta H giorni di borsa (entrata alla chiusura di f+1,
  uscita alla chiusura di f+1+H), coperta con un 5% opposto in SPY («pari»). Più eventi sullo stesso titolo mentre è in tenuta: l'orologio riparte,
  il peso non raddoppia. Somma dei pesi sul titolo al massimo 100% (se gli eventi aperti superano 20, i pesi si riducono in proporzione).
  Capitale a vuoto: fermo, senza interesse. Posizioni aperte al 31 dicembre 2024: chiuse a quella chiusura.
* **Famiglie** (`griglia.py`, 18 varianti):
  A **acquisti** (4 filtri × 2 tenute = 8): tutti gli acquisti; importo di almeno 15.001 $; di almeno 50.001 $; solo proprietario vuoto (il membro,
  non il coniuge né i figli).
  B **gruppo** (2): almeno 2 membri diversi comprano lo stesso titolo entro 30 giorni di borsa (le pubblicazioni contano; entra alla seconda).
  C **vendite** (4 = 2 filtri × 2 tenute): venduto il titolo, comprato lo SPY (lato inverso; pubblicate le vendite di titoli, tipo S o S parziale).
  D **commissioni** (2): acquisti dei membri di una commissione del settore del titolo (Servizi finanziari → banche e assicurazioni; Forze armate →
  difesa; Energia e Commercio → energia, sanità, comunicazioni; Scienze → tecnologia); mappa dei settori con `dati/sec_sic.csv`; **solo se esiste l'elenco storico**.
  E **buon passato** (2): acquisti di membri che, sui soli acquisti già pubblicati negli ultimi 24 mesi (almeno 10), hanno un rendimento in eccesso medio sullo SPY
  a 63 giorni positivo (calcolato solo con dati noti al segnale: nessuna sbirciata).
* **Costi**: come la prova 18 (0,02% per lato sulle 100 più scambiate, 0,05% sulle altre dell'universo delle 500), **0,10% per lato** per i titoli fuori
  dalle 500 (stima: aspettare la prova 30 per sostituirla: se `prova_030/risultati/costi_per_fascia.csv` esiste prima del calcolo, **seconda lettura**
  con i costi misurati); tassa SEC sulle vendite; prestito del 3% l'anno sui titoli venduti allo scoperto (famiglia C) e 0,3% sullo SPY venduto; SPY 0,01% per lato.
* **Periodo**: eventi pubblicati dal 2 gennaio 2016 al 31 dicembre 2024 (famiglia E ne chiede due prima: rapporti dal 2014). Il 2025-2026 non si guarda.

## L'esame
`ricerca/prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più lo sconto per le prove con **N = 18** varianti in 5 famiglie
(metodo di `prova_018`, dispersione V delle 18). Una variante è **candidata** solo se: passa con lo sconto, **ogni anno positivo**, t robusto almeno 3,
beta fra −0,3 e +0,3, batte lo SPY con probabilità 0,80, e **ha almeno 150 eventi** nei 9 anni (sotto, il dato non basta e si scrive «poco materiale»).
Accanto, per capire: numero di eventi per anno, ritardo mediano fra operazione e pubblicazione, Sharpe senza costi, correlazione fra le famiglie.
Le candidate vanno a backtest-auditor; poi il periodo chiuso (`stock/VAULT.md`): per questa prova sono le pubblicazioni dal 2025 a settembre 2026,
una volta sola, con lo stesso codice (rapporti e prezzi del 2025-2026 da scaricare allora).

## Cosa si consegna
`griglia.py`, un lettore dell'indice e dei rapporti (`scarica_rapporti.py`, `leggi_rapporti.py`) con **controllo del dato prima di ogni rendimento** (per anno: rapporti P,
con testo, scansionati, righe [ST], simboli senza prezzi; scritto in `risultati/controllo_dati.md`), `prova.py`, `RISULTATI.md` (tabella delle 18 varianti
ordinata per Sharpe netto, candidate, distribuzione degli Sharpe, eventi per anno). Nessuna cifra di guadagno prima del controllo del dato.

# Prova 87: ricerca nei dati sui soldi che entrano ed escono dai fondi ogni giorno, per paese e per valuta (dato mai usato)

Terreno scritto il 2 gennaio 2027 da strategy-scout-forex, prima di ogni calcolo. **Qui c'è solo il terreno, nessuna ricetta**: la regola la trova chi cerca, guardando i dati. Chi scrive non ha visto risultati di altre prove né rendimenti: ha solo contato giorni, buchi e dimensioni.

## 1. La domanda
Un risparmiatore che compra un fondo sul Giappone senza copertura del cambio compra anche yen; chi compra lo stesso fondo **con** la copertura no; chi compra un fondo a leva «contro lo yen» scommette solo sulla valuta. Le società dei fondi pubblicano gratis, giorno per giorno, quante quote esistono. È la cosa più vicina a un registro pubblico di chi compra e chi vende valute. **Sapere dove vanno questi soldi dice dove andrà il cambio nei giorni, nelle settimane o nei mesi dopo, abbastanza da pagare le spese?**

## 2. Perché vale la pena (e perché serve una ricerca, non un'idea)
Gli studi dicono che l'informazione c'è, ma **non vanno d'accordo sul verso**:
* **Continua**: Bräuer, «Exchange Rate Expectations and Currency Demand», novembre 2025 (350 coppie di fondi con e senza copertura, sei valute, 2014-2025): i soldi che passano al fondo senza copertura anticipano la valuta a un giorno, a un mese e a dodici mesi; le regole mensili arrivano a un guadagno per unità di rischio di 0,58, contro 0,24 delle regole classiche. Weng e Grover, Deutsche Bank, aprile 2017 (riportato da Bloomberg, 18 maggio 2017; fondi senza copertura, 18 paesi, 250 miliardi): un afflusso grande porta il giorno dopo +5 punti base alle valute più rischiose, +2 all'euro, **−3 allo yen**.
* **Torna indietro**: Brown, Davies e Ringgenberg, «ETF Arbitrage, Non-Fundamental Demand, and Return Predictability», Review of Finance 2021 (2.196 fondi americani, 2007-2016): i fondi che hanno appena ricevuto più soldi rendono da 1,1 a 2 punti **in meno** al mese degli altri. Davies, «Speculation Sentiment», Journal of Financial and Quantitative Analysis 2022: chi compra fondi a leva è una folla che sbaglia, il mercato va poi dall'altra parte (borsa americana, 1,1-1,7 punti il mese dopo).
* Un fondo vero ci lavora: AE Capital, Melbourne, «programmi che seguono i flussi di soldi e cercano le valute dove sta per girare l'umore» (Bloomberg, 19 settembre 2017).
* **Chi paga**: la folla che insegue il rendimento appena visto, e chi fabbrica le quote e deve comprare o vendere la valuta a qualunque prezzo entro sera.

Parenti per nome: 30 e 31 (fondi che riportano i pesi al posto), 45 (soldi che seguono la borsa forte), 71 (grandi gestori sui contratti a termine), 72 (cedole), 81 (ricerca nei dati giornalieri), e in coda i flussi dei fondi giapponesi. Nessuna usa le quote giornaliere dei fondi, i fondi con e senza copertura, i fondi a leva sulle valute o i flussi per tipo di cliente della Norvegia.

## 3. I dati nuovi (gratuiti, senza registrazione, provati il 2 gennaio 2027)
**A. iShares, fondi americani.** `https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&userType=individual&component=fundDownload&portfolioId=NUMERO`. Dentro `componentsByNameMap.fundDownload.containersByNameMap.historical.dataPointsByNameMap`: `asof` (data), `nav` (valore della quota), `sharesOutstanding` (quote esistenti). Circa 1 MB a fondo, una richiesta ogni 2 secondi. Controllati 50 fondi: **2.266 giorni nel 2016-2024, da 250 a 254 l'anno, 2 giorni senza quote** (29 e 31 marzo 2024); quote già corrette per i frazionamenti.
* Un paese, senza copertura: EWA 239607 australiano; EWC 239615 canadese; EWD 239684 svedese; EWL 239685 franco; EWU 239690 ed EWUS 239691 sterlina; EWJ 239665 e SCJ 239666 yen; ENZL 239672 neozelandese; ENOR 239673 norvegese; EDEN 239621 danese; EWW 239670 messicano; EZA 239680 sudafricano; EPOL 239676 polacco; TUR 239689 turco; EWS 239678 Singapore; EWH 239657 Hong Kong; euro: EZU 239644, EWG 239650, EWQ 239648, EWI 239664, EWP 239683, EWN 239671, EWO 239609, EWK 239610, EFNL 239647, EUFN 239645. Fuori dalle nostre valute ma utili: EWY 239681 Corea, MCHI 239619 e FXI 239536 Cina.
* Con copertura e gemello senza: HEWJ 259624 ed EWJ; HEZU 268708 ed EZU; HEFA 259622 ed EFA 239623 o IEFA 244049; HEEM 268704 ed EEM 239637 o IEMG 244050; HAWX 273768 e ACWX 239594; HSCZ 273771 e SCZ 239627.
* Gruppi di paesi e obbligazioni: IEV 239736, IEUR 264617, EPP 239674, IGOV 239830, ISHG 239829, EMB 239572, TLT 239454, SHY 239452. L'elenco intero (526 fondi) sta in `https://www.ishares.com/us/product-screener/product-screener-v3.1.jsn?dcrPath=/templatedata/config/product-screener-v3/data/en/us-ishares/ishares-product-screener-backend-config&siteEntryPassthrough=true`.
* Quanto si muovono (2016-2024): giorni con quote cambiate su 100, messicano 56, yen 32, canadese 25, tedesco 22, turco 22, euro 20, australiano 20, polacco 19, sterlina 14, franco 13, sudafricano 13, svedese 12, neozelandese 12, **norvegese solo 4**; fondi con copertura 42-49. Patrimoni medi da 32 milioni (Norvegia) a 13,9 miliardi (Giappone).

**B. iShares, fondi europei** (stesso contenuto, più `totalNetAssets` e `currency`): `https://www.blackrock.com/varnish-api/uk-retail01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=ishares-uk&locale=en_GB&userType=individual&component=fundDownload&portfolioId=NUMERO`. Sono i risparmiatori **europei** che scelgono se tenere il dollaro: borsa americana senza copertura 251900 e 253743, coperta in euro 251903, coperta in sterline 251904; mondo senza copertura 251882, coperto in euro 251891, coperto in sterline 251892. 2.282-2.286 giorni nel 2016-2024, 4-8 senza quote.

**C. ProShares, fondi a leva sulle valute**: `https://accounts.profunds.com/etfdata/ByFund/SIGLA-historical_nav.csv` (data, valore, quote in migliaia, patrimonio), dal 2008. Contro l'euro EUO (2 volte) ed EUFX (1 volta), a favore ULE; contro lo yen YCS, a favore YCL; contro l'australiano CROC. EUO, YCS, ULE, YCL: 2.264 giorni nel 2016-2024; EUFX e CROC chiusi a maggio 2022, **ma il file c'è ancora**. Anche fondi a leva su borse estere: EPV, UPV, EWV, EZJ, EFU, EFZ, EFO.

**D. State Street**: `https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-SIGLA.xlsx` in minuscolo: FEZ (euro, dal 2002), SPDW, SPEM, CWI, BWX (obbligazioni in valuta), GXC, GLD. E la borsa americana coperta in euro: `https://www.ssga.com/uk/en_gb/institutional/library-content/products/fund-data/etfs/emea/navhist-emea-en-sppe-gy.xlsx` (dal 31 ottobre 2018) con il gemello `spy5-gy` (dal 2012).

**E. Banca centrale norvegese, flussi veri per tipo di cliente, ogni settimana**: `https://www.norges-bank.no/globalassets/marketdata/moa/valutahandel/publtab.xlsx`, milioni di corone. 886 settimane di fila dal 2010, nessun buco nelle righe principali: acquisti netti di valuta estera di banche estere, clienti finanziari, clienti non finanziari, compagnie petrolifere, clienti norvegesi ed esteri, la banca centrale stessa; fogli 1 insieme, 2 a pronti, 3 a termine. Una colonna per settimana: anno, numero e date nelle righe 5-7. Copre solo le banche nordiche, circa un decimo degli scambi in corone (lo dice la banca).

**Licenze**: dati pubblicati per uso personale, con diritti riservati alle società: nel repository pubblico **non si salvano mai i file scaricati**, solo il programma e i risultati.

## 4. Quando un dato è noto (da rispettare sempre)
* Quote e valori del giorno d: dalle **8:05 di Londra del secondo giorno lavorativo dopo d**. È prudente: il 2 gennaio 2027, sabato, l'ultimo giorno scritto era il 31 dicembre.
* Norvegia: la settimana finisce la domenica ed esce il **mercoledì dopo alle 10:00 di Oslo**: si usa dalle 10:30 di Oslo di quel mercoledì, da giovedì se mercoledì è festa.
* I flussi si calcolano da soli: (quote di oggi − quote di ieri) × valore. Il valore della quota contiene già il cambio: attenzione a non far passare il cambio di oggi per un flusso.
* Le quote possono arrivare in ritardo di un giorno rispetto all'ordine del cliente, e chi le fabbrica può aspettare: lo dice lo stesso Davies. Salti di oltre un terzo in un giorno esistono nei fondi piccoli e sono veri.

## 5. Gli anni
* **Si cerca sul 2016-2020**, rendimenti compresi, quante volte si vuole. Prima del 2016 i flussi (dal 1996 per i paesi), i prezzi 2013-2015 e i cambi della Banca centrale europea dal 1999 servono da storia per i segnali e per insegnare a un programma, non per giudicare.
* **Il 2021-2024 non si legge mai.** Ogni file arriva fino a oggi, quindi va tagliato **nella stessa riga in cui si legge**, con `anni_di_ricerca.FINE` (31 dicembre 2020; diventa 2024 solo nel giudizio): prima del taglio non si stampa, non si conta e non si salva niente. Il programma che scarica si scrive per primo e si congela con le ricette, perché il giudizio lo userà uguale.
* Prezzi e altri dati solo con `forex/ricerca/anni_di_ricerca.py`.
* In `forex/ricerca/dati/p087/tmp/quote/` ci sono già i 50 fondi di A e sette di B, dal 2013 al **2020**, tagliati: giorno, nav, quote.

## 6. Che cosa può variare
Tutto: quali fondi, come si sommano per valuta, flussi in dollari o in rapporto al patrimonio o agli scambi, con o senza copertura, a leva, da soli o contro il gemello; il verso; l'ora in cui si entra; quanto si tiene, da poche ore a sei mesi; una coppia, un gruppo o tutte le 48; regole scritte a mano o programmi che imparano; i flussi da soli o insieme a prezzo, interessi, posizioni, calendario, borse; ordini a mercato o in attesa. I segnali deboli si mettono insieme. Nessun tetto ai tentativi: si scrive quanti sono.

**Limiti, solo questi**: leva al massimo 5 volte il conto di 10.000 $ quando si apre; tutte le spese di `forex/README.md` sempre accese (`spese.differenza`, `spese.scarto`, `spese.notte`; per 3 nelle ore e con le notizie elencate lì); se manca il prezzo dell'entrata non si entra, se manca quello dell'uscita si esce al primo dopo; chi vende lire turche riporta anche il conto con 20 punti di interesse in più.

## 7. Trappole di questo dato
* **Fondi chiusi**: gli elenchi di iShares mostrano solo i fondi vivi oggi; diversi fondi con copertura di un paese solo sono stati chiusi e mancano. ProShares tiene anche i chiusi.
* Un fondo copre spesso più valute (EFA, EEM): il peso di ognuna cambia negli anni; se si usa, il peso va fissato con quello che si sapeva allora.
* Pochi flussi nei paesi piccoli: per la corona norvegese 4 giorni su 100, lì vale di più la fonte E.
* A fine trimestre e a fine anno i flussi grandi sono spesso spostamenti tecnici fra fondi.
* Le quote dei fondi americani si muovono nelle ore di New York, quando Tokyo e Londra sono chiuse.

## 8. Come finisce
1. Da una a tre **ricette congelate**, o nessuna, con il programma `ricette.py` che va da solo su qualunque anno e il numero dei tentativi fatti. Ogni ricetta dice: coppie, ora (di quale città), entrata, uscita, quote, leva, e il perché economico se si è trovato.
2. Le ricette si salvano in git prima del giudizio. **Un altro** ricercatore le calcola una volta sola.
3. **Per passare**: l'esame intero sul 2016-2024 (guadagno dopo tutte le spese, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le ricette) **e**, sul 2021-2024 da solo, ogni anno in guadagno e probabilità da 0,95 (`esame.giudizio`).
4. **Nel 2025-2026**: stesso codice, guadagno netto sopra zero nel 2025 e sopra zero nei mesi del 2026, guadagno per unità di rischio almeno la metà di quello del 2016-2024, discesa al massimo una volta e mezza.

## 9. Il conto a mente
* Con il numero di Deutsche Bank (circa 4 punti base il giorno dopo per un flusso medio, valute più rischiose), leva 4 e posizioni cambiate per intero ogni giorno: 4 × 4 × 260 = circa 41 punti lordi, ma circa 36 di spese (3,5 punti base a giro): ne restano 5. Se lo stesso segnale si tiene quattro giorni senza perdere forza le spese scendono a circa 12, interessi compresi: ne restano quasi 30. **Tutto dipende da quanto dura l'effetto, ed è la prima cosa da misurare.**
* Con il numero di Bräuer (0,58) e un'oscillazione del 15% l'anno: circa 9 punti prima delle spese, circa 5 dopo. Da solo non basta: serve sommare più tipi di flusso.
* **Come può chiudere in guadagno ogni anno**: molte valute, tre folle diverse (americani, europei, chi scommette con la leva) e tenute di giorni, non di mesi.
* **Stima onesta**: probabilità di una ricetta che passi tutto circa 6 su 100; se passa, 8-15 punti l'anno.

## 10. Cosa la farebbe fallire
I flussi inseguono il prezzo e non dicono niente di più del prezzo stesso (controllo obbligato: la ricetta rifatta mettendo al posto del flusso il rendimento passato della valuta); i due giorni di ritardo cancellano l'effetto; i fondi sono troppo piccoli rispetto al mercato dei cambi e il segnale vive solo nelle valute care da scambiare.

## Ricette congelate
Congelate il 2 gennaio 2027, prima che qualcuno legga il 2021-2024 (prezzi e flussi). Valgono per intero le regole scritte in testa a `ricette.py`; i file che contano sono sette, `ricette.py`, `impara.py`, `segnali.py`, `flussi.py`, `base.py`, `prezzi.py` e `motore.py`, e non si cambiano più. Comando: `FOREX_GIUDIZIO=87 PYTHONPATH=. python3 -m forex.ricerca.prova_087.ricette N`.

1. **Ricetta 1, imparata**: undici coppie (euro, sterlina, corona svedese e norvegese, australiano, neozelandese e canadese contro dollaro; euro contro australiano, canadese, yen e neozelandese); segni e pesi dei flussi li decide un programma all'inizio di ogni anno, solo con gli anni già finiti dal 2006.
2. **Ricetta 2, tre gambe**, segni e pesi scritti a mano: si seguono i soldi americani nei fondi sull'Europa meno quelli europei nei fondi sull'America (euro, sterlina e corone contro dollaro); si seguono i soldi americani nei fondi sull'Europa meno quelli nei fondi dell'altro paese (euro contro australiano, canadese, yen, neozelandese); si va contro i soldi americani nei fondi sulla Cina (australiano, neozelandese, canadese).
3. **Ricetta 3, due gambe**: la 2 senza la Cina.

* **Flusso**: variazione delle quote di ogni fondo in rapporto alle quote del giorno prima, sommata su 5-126 giorni; noto dalle 8:05 di Londra del secondo giorno lavorativo dopo.
* **Ordini**: a mercato alle 8:05 di Londra, solo se la quota si sposta di oltre 0,05 volte il conto.
* **Quote**: segnale diviso per l'oscillazione della coppia (120 giorni); tutte insieme al massimo 5 volte il conto.

Il numero di ricette contate nell'esame è 3.

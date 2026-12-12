# Prova 22: dati che i prezzi non hanno (documenti pubblici americani e vendite allo scoperto) (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il proprietario, 12 dicembre 2026: guadagni alti, centinaia di prove. Le 20 prove precedenti (circa 1.150 strategie) hanno usato solo prezzi e volumi:
nessuna regge. Qui entrano dati mai usati nella ricerca (controllato in `stock/REGISTRO.md`: la prova 3 usava il volume come proxy degli utili, mai le
date vere né i bilanci): le date vere dei comunicati degli utili, gli utili per azione, i bilanci, le azioni in circolazione e i riacquisti dai
documenti depositati alla SEC, e le vendite allo scoperto pubblicate da FINRA. Stima nostra, non misura: 8-15% l'anno se un segnale regge, probabilità
0,06 (i premi sono noti e indeboliti; sconto per 108 varianti).

## Dati e peso (controllati oggi dal repo)
Intestazione generica per tutte le richieste (`User-Agent: ricerca-generica`), mai dati personali; massimo 8 richieste al secondo (limite SEC: 10).
1. **Elenco società**: `https://www.sec.gov/files/company_tickers.json` (791 KB, risposta 200 oggi): simbolo → CIK. **Limite**: contiene solo le società
   quotate oggi. Le azioni dell'universo uscite dalla borsa o con simbolo cambiato non hanno CIK e restano **fuori** (come si ripete in RISULTATI.md: la parte di
   azioni-giorno dell'universo con CIK; se è sotto il 70% la prova lo scrive in cima). Questo toglie dal campione i falliti: distorce a favore dei
   lati lunghi di qualità scadente e contro i corti; limite dichiarato.
2. **Date dei comunicati**: `data.sec.gov/submissions/CIK##########.json` + le pagine più vecchie elencate in `filings.files` (Apple: 1.002 documenti recenti
   e una pagina più vecchia). Si tengono solo i campi: modulo, voci (`items`), data di deposito (`filingDate`), ora di accettazione
   (`acceptanceDateTime`), numero di deposito. Comunicato degli utili = modulo 8-K con voce **2.02**. Circa 1.472 società × 1-3 chiamate = circa 3.500
   chiamate, circa 7 minuti; da mantenere solo il necessario (circa 20 MB).
3. **Utili e bilanci**: `data.sec.gov/api/xbrl/companyfacts/CIK##########.json` (Apple 3,9 MB; la stima media è 2 MB): circa **3 GB da scaricare** per 1.472 società,
   non conservati interi, si estraggono i campi sotto e si butta il resto (circa 150 MB tenuti), circa 1.472 chiamate. Concetti: EPS diluito
   (`EarningsPerShareDiluted`), utile netto (`NetIncomeLoss`), flusso di cassa operativo (`NetCashProvidedByUsedInOperatingActivities`), attivo
   (`Assets`), utile lordo (`GrossProfit`), azioni in circolazione (`dei/EntityCommonStockSharesOutstanding`), riacquisti
   (`PaymentsForRepurchaseOfCommonStock`). Per ogni (concetto, periodo) si tiene il **valore del primo deposito** che lo contiene, con la sua data
   `filed` (mai i valori riformulati dopo).
4. **Vendite allo scoperto FINRA**: `cdn.finra.org/equity/otcmarket/biweekly/shrtAAAAMMGG.csv`, due file al mese, ognuno 1,5-1,9 MB, campi: posizione corta
   corrente e precedente, volume medio, giorni di copertura (`daysToCoverQuantity`), variazione %. **Controllato oggi: i file esistono dal 29 dicembre 2017**
   (risposta 200); tutte le date del 2014-2017 provate (15, 30, 31 dicembre 2015-2017) rispondono 403. Quindi la famiglia FINRA si giudica sul
   **2018-2024** (7 anni, circa 165 file, circa 280 MB compressi da scaricare). La data di pubblicazione non è nel file: l'ultima modifica dei file recenti
   (31/1/2024 pubblicato il 12/2/2024) dice 8 giorni di borsa dopo la data di liquidazione; per i file vecchi (ricaricati nel 2023) non vale. **Regola**: il
   dato è usabile dalla chiusura del 9° giorno di borsa dopo la data di liquidazione (un giorno più prudente).
5. Prezzi, universo e SPY: `giornalieri_universo(500)` e SPY, già in casa. Universo: le 500 azioni più scambiate del mese prima (come la prova 18).

**Regola d'oro dei dati**: si usa SOLO la data in cui il dato era pubblico, mai la data del periodo a cui si riferisce. Valori del segnale entrano alla
chiusura del **primo giorno di borsa dopo la data di deposito** (`filed`); per l'ora di accettazione dei comunicati vedi sotto. Dove un dato manca il titolo
non ha segnale quel giorno (niente riempimenti dal futuro). Un valore vale al massimo 400 giorni di calendario dopo la sua pubblicazione.

## Segnali (tutti con la loro fonte)
**A. Dopo gli utili (data vera)**, `EAR` (Chan, Jegadeesh e Lakonishok 1996, *JF*; Brandt, Kishore, Santa-Clara e Venkatachalam 2008): il rendimento attorno al
comunicato è la sorpresa che il mercato ha già calcolato; la deriva dopo di lui dura mesi. Giorno di reazione r: se la 8-K voce 2.02 è accettata prima delle
9:30 (ora di New York) o fra le 9:30 e le 16:00, r = quel giorno; dopo le 16:00 o in giorno non di borsa, r = il primo giorno di borsa dopo. EAR(1) = rendimento
della chiusura di r meno quello dello SPY nello stesso giorno (da chiusura a chiusura); EAR(3) = somma degli eccessi dal giorno r−1 al giorno r+1. Segnale
usabile dalla chiusura di r (finestra 1) o di r+1 (finestra 3), valido 63 giorni di borsa; classifica fra i titoli con segnale valido.
**B. Sorpresa degli utili**, `SUE` (Foster, Olsen e Shevlin 1984; Bernard e Thomas 1989 *JAR*; Livnat e Mendenhall 2006): EPS diluito del trimestre
meno quello dello stesso trimestre un anno prima, diviso per la deviazione standard delle ultime 8 di queste differenze («stagionale»), oppure diviso per il
prezzo di chiusura del giorno t («su prezzo»). Il quarto trimestre = EPS annuale meno la somma dei tre trimestri (approssimazione dichiarata). Usabile dal
primo giorno di borsa dopo il deposito del 10-Q o del 10-K con quell'EPS (cioè più tardi del comunicato: scelta prudente, `filed`).
**C. Qualità dei bilanci**, tenuta il valore dell'ultimo 10-K depositato: `ACCANTONAMENTI` = (utile netto − flusso di cassa operativo)/attivo medio,
meno è meglio (Sloan 1996, *The Accounting Review*); `CRESCITA_ATTIVO` = meno la variazione % dell'attivo sull'anno (Cooper, Gulen e Schill 2008, *JF*);
`REDDITIVITA` = utile lordo/attivo (Novy-Marx 2013, *JFE*).
**D. Riacquisti ed emissioni**: `AZIONI_12M` = meno la variazione % delle azioni in circolazione (copertina di 10-Q/10-K) in 12 mesi (Pontiff e Woodgate 2008,
*JF*; Daniel e Titman 2006); `RIACQUISTI` = riacquisti degli ultimi 4 trimestri (somma da 10-Q/10-K, somma di 4 trimestri) / capitalizzazione (azioni × prezzo del giorno t)
(Ikenberry, Lakonishok e Vermaelen 1995, *JFE*; Grullon e Michaely 2004, *JF*).
**E. Vendite allo scoperto (FINRA)**: `GIORNI_COPERTURA` = meno i giorni di copertura (Desai, Ramesh, Thiagarajan e Balachandran 2002, *JF*; Rapach, Ringgenberg
e Zhou 2016); `CORTO_SU_AZIONI` = meno posizione corta / azioni in circolazione (azioni da D; Asquith, Pathak e Ritter 2005, *JFE*);
`CORTO_VARIAZIONE` = meno la variazione % fra due pubblicazioni consecutive (Boehmer, Jones e Zhang 2008, *JF*). Abbinamento per simbolo; con simboli non
corrispondenti il titolo non ha segnale (la quota abbinata si scrive in RISULTATI.md). Dati dal 2018 (vedi sopra).
**F. Combinazione dei dati veri**: media delle classifiche (0-1) di EAR(3), SUE stagionale, ACCANTONAMENTI e AZIONI_12M (quelle disponibili, almeno 3).
**G. Premio prima degli utili**, `PREMIO` (Frazzini e Lamont 2007; Barber, De George, Lehavy e Trueman 2013, *JAR*: nei giorni degli annunci le azioni rendono
di più, per la domanda di attenzione): la data attesa è la data di reazione dello stesso trimestre dell'anno prima + 364 giorni (stesso giorno della settimana),
nota in anticipo; compra a pesi uguali ogni titolo con data attesa nei prossimi W giorni di borsa (W = 3 o 5), entrata alla chiusura di t, uscita alla
chiusura del giorno dopo l'ultimo di quei W giorni. Metà capitale lungo; lato corto = SPY per lo stesso valore («spy») oppure le azioni senza data attesa,
a pesi uguali («altre»). Non è una classifica: nessuna quota.

## Come si opera (le classifiche A-F)
Come la prova 18 (`prova_018/fabbrica.py`): quota q ∈ {10%, 20%} (500 azioni), copertura «pari» (lato corto = q% più basso, prestito 3%) o «spy»
(lato corto = SPY), tenuta H come in `griglia.py` (21 e 63; per FINRA 10 e 21, perché i file sono quindicinali), portafogli sovrapposti, entrata e uscita all'asta di chiusura,
**costi** 0,02% per lato sulle 100 azioni più scambiate del mese, 0,05% sulle altre, 0,01% su SPY, tassa SEC 0,00206% sulle vendite. Il lato corto di un segnale
a data (A, B) esce dalla classifica anche se la data del comunicato è passata (si ordina sempre fra i segnali validi). Minimo 50 titoli con segnale, sotto non si opera. I giorni senza
posizione valgono rendimento zero (e si dice quanti sono).

## Varianti (contate da `griglia.py`: `python3 -I stock/ricerca/prova_022/griglia.py`)
**108 varianti in 7 famiglie**, nomi tutti distinti: dopo gli utili (data vera) 16, sorpresa degli utili 16, qualità dei bilanci 24, riacquisti ed emissioni 16,
vendite allo scoperto (FINRA) 24, combinazione dei dati veri 8, premio prima degli utili 4. Tutte registrate in `varianti.csv`, anche quelle che falliscono.

## L'esame (come la prova 18)
`ricerca/prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più il conto delle prove di `prova_018/conto.py`: **N = 108** varianti, famiglie per
correlazione (`gruppi`, taglio 0,5), V simmetrica. Candidata solo se: passa con lo sconto, ogni anno positivo (2016-2024; per FINRA 2018-2024), t robusto almeno 3, beta
fra −0,3 e +0,3, batte lo SPY con probabilità 0,80. Accanto, non ufficiale: lo Sharpe senza costi, il costo al giorno, la correlazione con le candidate della
prova 21 e della 18. Le candidate vanno a backtest-auditor; poi il periodo chiuso dal 1° gennaio 2025 (`stock/VAULT.md`), una volta sola ciascuna. I documenti SEC e i file
FINRA oltre il 31 dicembre 2024 non si scaricano né si usano (`vault.taglia`).

## Cosa si consegna
`RISULTATI.md` come la prova 18, più: la quota di azioni-giorno con CIK, la quota di titoli FINRA abbinati, quanti comunicati con voce 2.02 per azione e anno, quanti
giorni senza posizione. Prima del calcolo di ogni segnale: un controllo che nessun valore entri prima della sua data di deposito (come `vault.controlla_serie`).

## Limiti dichiarati prima
Solo società quotate oggi (sopravvivenza); simboli cambiati nel tempo non agganciati; EPS «primo deposito» con il quarto trimestre approssimato; i documenti depositati
non hanno ora uguale per tutti (si usa il giorno dopo il deposito); i premi dopo gli utili e dalle vendite allo scoperto si sono indeboliti dopo gli studi.

# Errori ricorrenti di questo repo (catalogo dell'auditor)

Ogni voce: cosa succede, dove è stato trovato, come cercarlo. La lista cresce e non si accorcia; oltre le 300 righe si
raggruppano gli errori simili senza toglierne nessuno. Aggiornato il 1° gennaio 2027 (prova 362: aggiunta a 51, nuova 102; prova 348: aggiunte a 66, 84, 88; nuove 95-98; 31 dicembre: risultato della 339: nuove 93, 94; programma della 339: aggiunte a 2, 92; prova 255: nuove 91, 92; prova 331: aggiunte a 72, 73; nuove 89, 90; prova 314: aggiunta a 85; nuove 86-88; prova 305: aggiunte a 45, 57, 72; nuove 83-85; prova 302: aggiunte a 14, 16, 57, 58, 72; nuove 81, 82; tolte alcune righe vuote fra le voci, nessun errore tolto).

## Dati
1. **Giorno mancante nell'archivio pubblico di Binance.** 28 ottobre 2026 per tutte le monete (file del giorno 404, mensile di ottobre a 30 righe): le
   candele giornaliere lo prendono dall'interfaccia (`giorni_api`, `research/programma6/buchi_archivio.py`; `seconda.py:62-73`). Cercare con
   `buchi_archivio.giorni_mancanti(simbolo, dal)` (il `main` scarica e scrive in `research/data/`: mai); anche orarie e minuti (non passano da `giorni_api`). **2022**
   (prova 28): 26-28 febbraio (48 monete) e 1-2 aprile (49), `buchi_archivio` riempie solo dal 1° settembre 2026; il movimento si perde e la moneta esce dal lunedì
   dopo (`prova28_buchi_2026-11-11.py`). F5 (27 nov): 50 monete senza quei giorni orari, `www.binance.com/fapi/v1/klines` li ha (237 giorni-moneta, 1,880 → 1,872;
   `f5_conto_vero_... buchi`). 204: 76 buchi fra 119 monete, uscita forzata LUNA 0,9%; un buco costa uscita e rientro. 211: BTC/ETH puliti. 239: 133 su 91.313.
   **Mark a 1 minuto** (282): mancano i file giornalieri di 5-6 e 10-13 feb, 19 mag - 28 giu 2021 e 9 nov 2023 (272 giorni-moneta, anche BTC); i mensili li hanno uguali (`prova282_... riempi`).
2. **Simboli tolti dal listino tenuti a rendimento zero** (prezzo fermo, volume zero: sembrano posizioni piatte, abbassano la volatilità): `controllo_zombi.py`;
   il pannello azzera il loro funding (`seconda.py:133-134`). Cercare giorni con `quote_volume == 0` e chiusura uguale al giorno prima dentro il periodo. **Il prezzo mark invece continua a muoversi** (339, 31 dic 2026): dopo l'ultimo scambio l'archivio pubblica per settimane candele a volume zero, mark e premio vivi (5 monete di ottobre: −5% / −50% dopo 60 ore), il funding vero si ferma. Un controllo «mancano i prezzi» (`trecentotrentanovesima.py:329`) non scatta mai: la fine si legge dai volumi (`prova339_2026-12-31.py correzione`). Cercare motori sul mark (stop al minuto, misure a eventi: 255, `fatti_gravi_misura.py`).
3. **Funding dell'ultimo mese stimato, non vero.** Dove la candela c'è e il funding no, il pannello mette la media dei 90 giorni prima (`riempi_funding`,
   `seconda.py:88-100`; colonna `funding_stimato`). Cercare: `pannello()["funding"]` contro `seconda.funding_giorni(simbolo, api=False)` nei giorni del periodo e
   dichiarare i diversi. Cambia anche il **segnale** (prova 28: K2 del 12 ott 2026 da +0,51% stimato a +5,76% vero): fermarsi all'ultima settimana tutta vera. Nei
   mesi coperti un giorno senza regolamento resta a zero (~350 giorni-moneta, 2022-2026). 168: serie del 25 ottobre con l'1-4 ottobre stimato anche nel segnale, G1
   +0,36% contro +1,08% (`prova168_... ultima`). 223 (sviluppo): 236 su 71.652 senza dato vero, 27 diversi. 239: 249 su 91.313 tenuti (0,27%).
12. **File di risultati usati come ingredienti e non rigenerati dopo una correzione.** `ventottesima.py:38-40` legge F5 e M7 da `risultati_ventiquattresima/`
    e `risultati_venticinquesima/`; `asticella.le_prove` legge le serie salvate (per la prova 28 quelle di prima della correzione delle parità, 1,720 e 2,107
    contro 1,78 e 2,15 di oggi). Cercare: `pd.read_csv(QUI / "risultati_` negli script delle prove e confrontare con un ricalcolo.
20-21. **Eventi persi o troncati dalle candele orarie.** 20: la lettura di prima del 25 ott 2026 (`esecuzione.ore_di`, corretta in `4561064`) perdeva in
    silenzio gli eventi delle 100 monete del programma 5 («senza candele a 1 ora»; prova 32: 19 eventi, ICP, OP, APT, SEI...; la 32 non è rifatta, il suo
    `eventi_N3B.csv` lo leggono 113, 33, `programma7/terza|nona|ventottesima|ventinovesima|conto_unico`). Cercare un contatore «senza ore» diverso da zero e
    risultati prima del 25 ott 13:14. 21: una tenuta che entra in un mese orario non pubblicato esce «all'ultimo prezzo» (`trentesima.py:112`; TEAM, GPRO,
    PONS a 18-22 giorni invece di 30, PONS +20% → +61%): cercare `giorni` sotto la durata senza uscita di protezione, entrate negli ultimi 45 giorni.
22. **Contratti su azioni, fondi e TradFi nati dal 2026 e non in `ESCLUSI`** (aggiornato l'ultima volta il 19 ottobre 2026): la ricerca li tiene come monete, il bot no
    (`bot/portafoglio/f5.py:196-202`, tipo del sottostante). Confermati PAYP («Equity Perpetual») e QNTX («TradFi»); circa 20 sospetti fra gli eventi della 32; quasi tutti i
    perpetui nati dopo il 22 ottobre (ABBV, PFE, BAC...). Cercare: simboli nuovi del 2026 non in `ESCLUSI`; titoli «Equity Perpetual», «TradFi», «Pre-IPO» negli annunci.
27. **Pari merito nel rango che svuotano un lato** (G1, 12 nov 2026): quando molte monete hanno lo stesso funding dei 7 giorni (il tasso di base), `rankdata(method="average")`
    le mette tutte al centro e un lato resta con 5-9 monete; con l'inverso della volatilita' una sola moneta arriva al 43,7% del capitale (BLZ venduta, 5 febbraio 2024; 67
    giorni con meno di 10 vendute, 2021 e 2024). Cercare: numero di monete per lato e peso massimo per giorno (`audits/repro/g1_esposizione_2026-11-12.py`). Verificato: il 5
    febbraio 2024 63 monete su 100 al funding 0,0021; nel gennaio 2021 la causa e' l'universo piccolo (27 monete: 200 giorni di vita dai dati che partono dal 1° gennaio 2020).
    8 dic 2026: al 300% la stessa moneta pesa il 65,6% il lunedì e il 72,7% in settimana; 15 dic (223, neutra al beta): 71,7% e 80,2% (b sopra 1 quando il lato venduto ha il
    beta basso; 5 monete nel lato). 19 dic (275 T1_s, filtro che toglie monete dai lati, minimo 5): 88,5% (TRX, 2 ott 2024) contro il tetto del bot 90%, 38 giorni sopra il 60%.
35. **Fine del periodo scritta nelle regole e non nel codice** (prova 55, 12 nov 2026): `CINQUANTACINQUESIMA.md:23` «al 5 ottobre 2026», `cinquantacinquesima.py:56-61` passa a
    `te.esame` tutte le settimane del pannello (fino al 12 ottobre): una settimana in piu', +10,5%, Sharpe 1,83 → 1,88. Convenzione del repository: «al <lunedi'>» = ultimo
    lunedi' (`asticella.periodo`). Cercare: «al <data>» nelle regole e `te.esame(df, ...)` o `numeri_settimana(...)` senza `df.index <= FINE`; per la checklist e' Bloccante.
36. **Residuo delle parita' del funding** (`CONTROLLO_PARITA.md`, 23 ott): la differenza di somme cumulate o mobili lascia circa 1e-17, che decide l'ordine delle monete con lo
    stesso funding (circa il 6% per settimana) e non a caso. Corretto solo in `sesta.funding_7` (dalla prova 57); **non** negli ingredienti di M7 (`quattordicesima.py:69,132`:
    arrotondandoli cambia il 17,6% delle previsioni, C3 −0,02, M7 +0,03) ne' nelle prove fino alla 56. Effetto per strategia molto diverso: F5 −0,09, C3 −0,003. Cercare:
    `cumsum`, `rolling(...).sum()` del funding usati in un rango senza `np.round(..., 12)`; misura: `audits/repro/prova55_2026-11-12.py m7r`.
57. **Dati della ricerca ricostruiti dopo il cambio di contenitore** (8 dic 2026, backlog P38): senza le barre orarie del programma 6, 80 monete tenute da F5 non hanno candele
    orarie (454 monete-settimana, 1,9% del peso; nella 174: 0), 573 variazioni a limite a mercato (25). I rifacimenti non tornano al 1e-12 (F5 al 300% +6.337% contro +6.298%,
    stessi stop). Cercare: `rapporti_orari(...)[1]["coppie"]` e il terzo numero di `spese_a_limite` diversi da zero; dirlo accanto a ogni rifacimento.
    282: nei giorni letti al minuto queste monete valgono solo il movimento del giorno (`A = 1`, scarto di fine giorno fino al 75%, BTTUSDT); col livello dalla chiusura del giorno prima C prende uno stop in più (+2.550% → +2.340%).
    **Chiusa per F5 il 24 dicembre** (P60: 252 file del 2021-2024 su 16 monete di F5; 77 monete-settimana → 0): finale di F5 −0,08%, fino a 5 punti in un giorno; le basi salvate prima non tornano identiche.
    Controllo giusto: identità leggendo solo i file con data di prima (`... prima`). 305: i minuti in casa partono dal giugno 2025; per il 2021-2024 file giornalieri pubblici
    in cartella temporanea (`prova305_scarica_2026-12-27.py`, 22.187 file in 8 minuti).
76. **File dei metrics dell'archivio non in ordine di tempo** (prova 185, 16 dic 2026): nel 2024 l'86% dei file giornalieri dei lunedì non è in ordine
    e nel 45% la prima riga non è delle 00:00 (mediana 01:00, fino alle 22:20); nel 2021-2023 tutti in ordine. `centottantacinquesima._un_giorno` (`:83`)
    prende `iloc[0]` come «valore delle 00:00»: sguardo nel futuro su 1/7 della media del lunedì (là non gonfia: senza il lunedì B +252,2% contro +246,8%).
    Cercare `iloc[0]`/`iloc[-1]` su file dell'archivio senza ordinare per `create_time`; campione: `audits/repro/prova185_2026-12-16.py campione`.

## Sguardo nel futuro e tempi
4. **Segnale giornaliero applicato alle ore dello stesso giorno** (7 nov 2026, BTCORA, `research/prova_finta_audit/strategia.py:37-39,45`): chiusura del giorno d
   unita alle ore con `ore.index // 24` e spostata di un'ora (le ore 1-23 usano la chiusura di mezzanotte): Sharpe da −1,50 a +5,01. Giusto: `seconda.py:5-6`. Cercare
   `// 24`, `// 1440`, `join(`, `map(`, `resample(` fra scale diverse senza `- 1` sul giorno o `shift(1)` sulla serie giornaliera prima dell'unione (sulla oraria non
   basta). 5. **La stabilità nei parametri non protegge dallo sguardo nel futuro**: in BTCORA con lo sguardo 4,14-5,46 con la media da 16 a 24 giorni.
13. **Miscela con una gamba che vale zero prima di cominciare.** `quindicesima.combina` calcola la volatilità delle 26 settimane anche sugli zeri delle settimane senza posizioni: la gamba nuova pesa
    troppo all'inizio (M7 al 52% invece del 33% nel primo trimestre 2022). Cercare: `combina(` con serie a `netto == 0` prima della prima posizione.
14. **Entrata all'istante della decisione.** Le prove settimanali entrano all'apertura delle 00:00 del lunedì, lo stesso istante della chiusura della domenica e del regolamento delle 00:00 usato nel
    segnale. Controllo: entrata all'01:00 e alle 04:00 con le candele orarie (`esecuzione.ore_di`) e un giorno dopo (`audits/repro/prova28_tempi_2026-11-11.py`). Prova 28: miscela 2,15 → 2,11 (01:00) → 1,89 (un giorno dopo). Anche nelle prove a eventi orari (prova 96, 12 nov): entrata all'apertura dell'ora dopo il segnale; con 1-5 minuti di ritardo (minuti dell'archivio giornaliero) +0,61% →
    +0,57-0,58%, con 15 minuti +0,47%. `audits/repro/prova96_2026-11-12.py entrata`. **Filtri di prezzo su G1** (275, 19 dic: chiusura di ieri contro la media dei 20 giorni): G1 entrando alle 01:00 perde il 6%, il vantaggio della variante il 41% (+0,073 → +0,043 punti al giorno, t 1,77 → 0,99); i primi 5 minuti (il bot decide alle 00:05) ne valgono il 16% (candele da 5 minuti dell'archivio
    mensile, `prova275_2026-12-19.py orario cinque`). Un segnale dal prezzo dell'ultimo istante va misurato così. **Decisioni settimanali** (278 F5 T1_s, filtro della tendenza al lunedì): entrata alle 01:00 99,6% del vantaggio, primi 5 minuti 0,3% (`prova278_2026-12-19.py orario cinque`); ma la tendenza di un giorno prima (sabato) lo dimezza (t 3,57 → 1,47; `... ritardo`): misurare sempre anche
    il segnale di un giorno prima, non solo l'entrata ritardata. 302 (filtro solo sul lato comprato): con la tendenza del sabato Sharpe 2,50 → 1,98 (sotto F5) e la migliore diventa il lato venduto; letta la domenica fra le 07 e le 23 2,30-2,37 (`prova302_2026-12-26.py sensi extra`).
68. **Uscita alla chiusura della barra subito prima di un evento** (dalla revisione delle azioni, prova 17, 12 dic 2026): la chiusura della barra
    prima dell'annuncio è un prezzo di un istante prima; un ordine vero parte prima (là t da 2,84 a 2,63 uscendo 4 minuti prima). Per le
    crypto: uscite all'ultima candela prima di un regolamento del funding, di una quotazione o di una notizia programmata.

## Costi
6. **Funding caricato e mai applicato** (BTCORA, `strategia.py:26` contro `:43-50`): cercare una colonna `funding` letta e non sottratta nel conto. 7. **Scarto
   di prezzo assente** (costo = sola commissione): valori del repo `motore5.SCARTO` (0,01% BTC/ETH/SOL, 0,02% le altre, `motore5.py:47-48`).
15. **Capitale non dichiarato e limiti fissi non simulati nelle prove a portafoglio.** Con il valore minimo dell'ordine (`bot/portafoglio/filtri_conto_vero.json`) la prova 28 a
    280 USDT fissi scende da 2,22 a 1,53 (71% delle variazioni saltate); a 1.000 USDT 2,17. La perdita giornaliera del 5% (`hard_limits.DAILY_LOSS_LIMIT`) e il 3% a operazione
    non sono mai simulati nei portafogli (K2: 3 giorni sotto −5%). Modello: `audits/repro/prova28_conto_vero_2026-11-11.py`.
23. **Perdite oltre il 100% nei numeri «senza l'uscita» delle vendite allo scoperto a leva 1**: manca la liquidazione (prova 113: 30 eventi su 632 sotto −100%, il peggiore
    −246%; la differenza «senza uscita» scende da +13,6 a +9,4 punti fermando la perdita a −100%). Cercare: `r_senza < -1` e numeri «per capire» citati a sostegno del perché.
26. **Ordine limite della ricerca contro quello del conto vero** (G1, 12 nov 2026): la ricerca paga lo 0,02% su ogni limite il cui prezzo passa l'apertura delle 00:00 (95-98%;
    `cinquantaseiesima.py:30` `l < o`); il bot manda `LIMIT GTC` al mark verso le 00:05 (`demo_binance.py:1332`), eseguito subito da mercato se il mark è oltre; il demo li conta tutti «a limite»; il paper (`f5.py:100-109` `esito_limite`, ereditato da G1 e G11) usa la regola della ricerca. Cercare `spese_limite(` con `oltre=0` nei numeri d'esame; rifare a mercato, al 27% a mercato (demo di G1
    in regime, 60% alla partenza; `gate2/reports/2026-11-12-G1-funding-commissioni.md:66-67`) e con `oltre` 0,0005/0,001 (`g1_corretto_varianti_2026-11-12.py`). G1 a 280 0,81 → 0,77/0,73; F5 1,94/1,88/1,81/1,69; 168 0,847-0,852/0,791/0,74 (27%: 0,83); F5 300% da 1.000 103.931/86.674/72.488 (spese 5,0/7,5/10,5 punti); 204: 186 al 97,5% a limite; 223: +2.958/+2.642/+2.300/+1.828%; 239
    (G11; tocco/27%/mercato/0,05%): miscela 2,163/2,146/2,081/2,016, esame 0,839/0,831/0,803/0,768, guadagno su F5 +0,13/+0,11/+0,05/−0,02. **Varianti che cambiano il giro** (275 T1_s, giro 2,5 volte G1): vantaggio a settimana su G1 +0,73/+0,65/+0,52/+0,35/+0,10 punti (tocco/27%/mercato/0,05%/0,10%), esame 0,861/0,806/0,707/0,247: confrontarle con G1 sempre con lo stesso modello e con tutti e
    cinque (`prova275_2026-12-19.py costi esame`). Demo 9-14 dic: 0,0283% (38% da mercato), paper di G1 2,2 volte il modello.
28. **Conto a capitale fisso con i minimi: non neutrale e rumoroso** (prova 148): gli ordini saltati fanno derivare l'esposizione netta fra −20% e +25% (fino a +47%); la
    differenza con G1 e' rumore (+30 punti nel 2021, −15 nel 2025), il capitale non e' monotono (250 USDT 1,83, 225 USDT 1,89). Leggere ogni «x% di G1» con ±0,1 di Sharpe.
33. **Strategia sugli eventi macro dentro la finestra vietata dai limiti fissi** (prova 96, 12 nov 2026): `hard_limits.py:29` `MACRO_FLAT_HOURS` = 2 ore fuori
    dal mercato prima e dopo un evento macro; la prova entra un'ora dopo il comunicato della Fed e il guadagno sta in quell'ora (alla prima ora permessa p da
    0,02 a 0,18). Cercare: prove su riunioni, dati macro, comunicati con entrata entro 2 ore dall'evento; rifarle con l'entrata dopo la finestra.
40. **Margine della gamba venduta contato senza le perdite chiuse** (prova 157, 15 nov 2026): `novantacinquesima.py:64-76` confronta la sola perdita aperta della quantita' rimasta (`L = Q * (P - Pe)`)
    con la riserva accresciuta delle vendite (`Rc += e`) e dimentica la perdita chiusa `q * (P - Pe)` della parte ridotta; scatta a margine zero, senza mantenimento, una volta al giorno. Il margine
    vero va sotto zero (BTC 335 aperture, −22% del nozionale), la leva supera 5 per 987 giorni, 9 liquidazioni nella giornata; il conto pubblicato guadagna di piu' (10,5% contro 7,3% con un margine
    possibile) perche' tiene fino a 2,3 volte il nozionale. Cercare: `riserva`, `Rc`, `margine` in ogni prova coperta (pronti contro perpetuo, trimestrali come la 159) o a leva; rifare con il
    portafoglio dei future a patrimonio (`audits/repro/prova157_2026-11-15.py margine`, convalida a 1e-16; esempio minimo `esempio`). Il pronti nel portafoglio a pronti non fa da margine.
41. **Massimo del giorno del prezzo scambiato al posto del mark** (prova 157): le liquidazioni le decide il prezzo mark; il massimo del pannello ha picchi che il mark non ha (BTC +36,2% sull'apertura
    il 26 luglio 2021). L'archivio del mark orario (`data/futures/um/monthly/markPriceKlines/<S>/1h/`) manca di 216 ore su BTC (fra cui 24-27 luglio 2021) e 72 su ETH: riempire col prezzo scambiato
    orario (piu' severo) e dirlo. Scarico in cartella temporanea: `audits/repro/prova157_2026-11-15.py scarica <cartella>`.
43. **Limiti fissi del bot che vedono una gamba sola di una copertura** (prova 161): la perdita giornaliera del 5% (`hard_limits.py:21`) sul solo portafoglio dei future scatta in 224-338 giorni per
    moneta (sul patrimonio 1-2); la leva massima 2 in alta volatilita' (`hard_limits.py:33-37`) e' sotto la leva che la regola accetta (2,2, nella giornata 3,27). Un limite che chiude il perpetuo
    lascia il pronti scoperto. Cercare: strategie con due gambe su portafogli diversi; misura `audits/repro/prova161_2026-11-15.py limiti_bot`. Da misurare anche la quota del guadagno dal tasso di
    base del funding (0,01% ogni 8 ore, fissato dalla borsa): 161 il 29-30%, senza il 2022 diventa negativo (`... tasso_base`). 211 A: 27-31%, senza il 2022 −0,34%, dal 2022 +2,6%
    (`prova211_2026-12-13.py tasso_base`).
83. **Ordini limite fermi giudicati con le candele orarie** (305, 27 dic 2026): il minimo orario ritrova tutti gli eseguiti, ma l'uscita «alla chiusura di t+H» dura fino a un'ora in più ed è generosa (OA-B +748% → +677%, 2021
    +105% → +87%). Rifare al minuto: uscita H ore dopo l'esecuzione, ordine in ritardo di 1/5/10 minuti con le due ipotesi (a mercato se è già sotto, rifiutato), prezzo un minuto dopo (se è già tornato sopra il livello
    il guadagno sta in una coda di un istante), passaggi 0,5/1/2%, ore affollate perse intere (`prova305_2026-12-27.py minuto riempie`).
84. **Discesa «ufficiale» alle chiusure orarie e stop del conto non modellato in una strategia nuova** (305): OA-B −33,2% alle chiusure, −50,4% al minuto (19 maggio 2021); con lo stop −35% del conto vero +748% → +258%, OA-C +738% → +155%
    (8 stop). Cercare regole «nessuno stop» per strategie destinate a un conto con lo stop; rifare con tutte le posizioni aperte minuto per minuto (`... discesa stop`). Anche «F5 intera + variante intera»: a leva 5 il margine non basta. 348: discesa alle **mezzanotti** −9,9% (C), al minuto −35,1% (mark −28%; A −37,1%, B −35,6%), 19 maggio 2021.
85. **Filtro dei prezzi di Binance per ordini lontani** (305): `PERCENT_PRICE` ha un limite in basso fra 0,60 e 0,97 del mark (0,85 su 392 monete, `www.binance.com/fapi/v1/exchangeInfo`); per quanto si sa vale solo per le vendite, da
    verificare con un ordine sul demo. Se valesse per gli acquisti: 36% degli ordini a 8 scarti rifiutati, probabilità 0,95 → 0,74 (`... extra`). `filtri_conto_vero.json` non lo contiene. Cercare ordini limite oltre il 5% dal prezzo. 314 B (10%): 111 entrate su 1.263, resto t 3,85.
86. **Livello d'ordine mosso ogni minuto: «il netto resta positivo» col ritardo nasconde l'esame** (314, 30 dic 2026): dati vecchi di 1 minuto +51,5% ma t 2,65 (non passa), livello rifatto ogni 5 minuti t 1,58-3,12 secondo la fase (1 su 5),
    discesa doppia o tripla (il livello fermo si riempie quando cade tutto). Rifare l'esame, non solo il netto, con ritardi e con **tutte le fasi** dell'aggiornamento (`prova314_2026-12-30.py motore cinque`).
87. **Uscita «all'apertura» migliore dell'obiettivo subito dopo un riempimento in un crollo** (314): 114 uscite, +53,1% → +45,0% al livello. Dare accanto l'uscita al livello; il giudice sono gli scambi veri: aggTrades letti in corrente e fermati al minuto che
    serve (538 entrate, 2,9 GB su 13,5), strati interi più campione a caso (`prova314_scambi_`, `prova314_rivedi_`; stop al prezzo peggiore del secondo dopo). L'archivio degli scambi ha buchi (19 mag 2021 13:26-13:29) dove la candela c'è.
88. **La borsa finta non vede gli ordini che vivono meno di due minuti** (`borsa_finta.candele`, `:149-158`: solo minuti interi dopo l'arrivo): paper quasi fermo per ordini spostati ogni minuto. Cercare ordini rinnovati sotto l'ora nel paper. 348 (ordini rinnovati ogni 5 minuti): il 9-14% dei riempimenti cade nel primo minuto e non si vedrebbe.
89. **Seconda occhiata agli stessi dati con la clausola «se ne mancano uno o due decide il proprietario»** (331, 30 dic 2026): due compagne bocciate riusate con altri criteri 3 minuti dopo, regole che citano il loro risultato, 5 criteri su 7, `scelta` vuota nel
    file ma apertura proposta. Il numero è vero, il percorso no: dirlo come punto a parte. Cercare «manca», «di poco», «la scelta è sua» nelle regole e il commit dei risultati delle parti contro quello delle regole.
90. **Compagna accesa a giorni accanto a una base settimanale** (331): (a) la base si sposta quasi ogni giorno (1.015 su 1.456); (b) lo stop della base da sola resta dentro il conto insieme (rifare con lo stop sul conto intero, `stop`); (c) la compagna riportata ogni giorno
    alla misura del conto senza spese (rifare a quantità, `quantita`): là nessuno dei tre gonfiava. (d) Il vantaggio può stare nella settimana dello stop della base (60% in quella dell'8 febbraio 2021): togliere sempre la settimana migliore. Testo dei risultati contro la sua tabella (frase falsa per C).
91. **Evento giudicato solo contro Bitcoin: si misura il mercato, non l'evento** (255, 31 dic 2026): vendere le monete di tendenza +5,1% netto in 72 ore, ma vendere monete a caso alle stesse ore +3,2% (76% giuste), in più +1,9 (t 1,22). La regola
    del t (spesa dell'errore usata intera a ogni sguardo, soglia normale con 9 giorni, finestre sovrapposte) dice «serve» con monete a caso nel 22,6% delle corse ogni lunedì, 32,2% ogni giorno, contro il 2,28% scritto; contro la media delle altre monete 3,6%.
    Cercare misure in avanti «moneta meno Bitcoin» (`fatti_gravi_misura.py` e la voce 14 hanno lo stesso schema, non controllate): rifare con monete a caso alla stessa ora e volume (`prova255_2026-12-31.py caso soglia ore`).
92. **Caso finito ma non contato perché il file esce il giorno dopo** (255): MAGMA da 0,38 a 4,6 in 72 ore, finita 20 ore prima del calcolo, «n/c» nel foglio: la media da +5,0 a −24,6%. Guardare sempre i casi finiti senza file e gli orizzonti vicini (a 60
    ore il crollo c'era già nei dati di Binance) e, vendendo monete piccole, la perdita senza fondo nella media (`... magma anteprima tenuta`). 339: stesso errore dalla porta dei **volumi**: file mancante = `NaN` = «sotto volume», escluso senza avviso; e gli eventi «senza perpetuo» per un elenco dei nomi del primo del mese (8 su 156, fino a 659 milioni di volume). Contare a parte «non calcolabile» e «sotto soglia». Condizione d'apertura scritta solo nel testo (file del funding uscito) e non nel codice: farla controllare al programma. Al contrario, un controllo «file mancante = mi fermo» esteso agli eventi di oggi blocca per sempre una misura in avanti: solo i casi già finiti.
93. **Copertura che il conto non può comprare, e la scorciatoia cambia il risultato** (339, 31 dic 2026): venduta 50 USDT contro 68-233 monete a parti uguali = 0,2-0,7 USDT a ordine (minimo 5): con i minimi veri il conto resta venduto netto (−8% medio, fino a −34%); solo Bitcoin +0,04% a caso invece di +1,70%, Bitcoin ed Ether +0,56%, 10 monete a sorte +1,70% (1,1-2,3). Cercare panieri «tutte le altre monete» e conti «descrittivi»; rifarli con una posizione per moneta e i minimi (`prova339_risultato_2026-12-31.py vero piccolo conto`). Un limite di casi aperti può abbellire il conto: i 21 saltati rendevano −3,5% (+162,8 contro +125,6 con tutti).
94. **«Batte il 99% delle estrazioni a caso» con monete a caso più calme di quelle scelte** (339; vedi 31): dispersione 15,9% contro 11,9%, la probabilità vera a blocchi è 1-4%, non 0,9%. Dare accanto il t dell'«in più» a blocchi, il confronto con le 10 più simili per salita, volatilità e volume, e i casi già visti con la stessa regola (−1,2% su 36 contro +1,7% su 148): `... contro simili visti`.
95. **«Raggiunte le N posizioni si tolgono gli altri ordini» trattato come istantaneo** (348, 1 gen 2027, `trecentoquarantottesima.py:284`): 50 ordini fermi in borsa, in 30 candele più di 10 si riempiono insieme (fino a 46; 32-44 nello stesso minuto). Sugli scambi veri il decimo arriva 10-67 secondi dopo il primo: tolti entro 5 secondi
    il risultato non peggiora (al massimo 20 posizioni, −39% nel giorno), tolti dopo un minuto il conto è azzerato il 19 maggio 2021. Cercare «posti», «massimo N posizioni» con ordini in attesa; rifare con l'annullamento dopo 1/5/60 secondi e minuto per minuto (`prova348_folla_2027-01-01.py`). **Errore dell'auditor**: «una quota che regge tutti gli ordini insieme (50 × 2-4%)» non è un riparo: il 10 ottobre 2025, 45 riempiti, −46/−49% al 2% e −92/−98% al 4%; provarla sempre con tutti gli ordini riempiti nel giorno peggiore. 50 × 10% = tutto il margine a leva 5.
96. **«Servono tutti i 30 giorni» con un buco dell'archivio toglie la moneta per il mese intero** (348, `:55`; vedi 1, 75): marzo e maggio 2022 senza 19 e 20 monete, fra cui LUNA nel mese del crollo (rimessa: −8,7% del conto in un colpo, ma totale fermo: C 2022 +36,0 → +36,1%, A +41,2 → +36,6%). Cercare `.all(0)` sui volumi; contare le monete già quotate escluse per buchi (`prova348_controlli_... buchi`). Nel 2026: 28 ottobre.
97. **Copertura in Bitcoin sotto il minimo: il codice salta l'operazione, le regole solo la copertura** (348, `:291`): 0 casi nello sviluppo (conto cresciuto), ma con 1.000 USDT, 10% a posizione e Bitcoin sopra 100.000 il passo di 0,001 dà zero e nel periodo chiuso non comprerebbe niente. Cercare `saltate["minimi"]` in strategie coperte e provare sempre a 500 e 750 USDT (`... minimo`).
98. **Riempimento da ultimi in coda** (metodo, 348): vendite a mercato **sotto** il livello almeno pari all'ordine = riempito anche dietro a tutti; poi dieci volte l'ordine (`prova348_scambi_... campione leggi esito`, 149 su 149 e 146 su 149). Una colonna severa «0,5% oltre il livello» è più dura della realtà (25 su 26 passaggi sottili pieni dieci volte). Errore dell'auditor corretto: una colonna di prezzo riscritta prima di usarla (`g["cl"]`) aveva dato un falso −58% di discesa: copiare i prezzi prima.
99. **Controlli accanto che nascondono il peggio** (programma del periodo chiuso della 348, 1 gen 2027): (a) somma con un prezzo mancante e poi `nan_to_num(..., 0)`: una moneta senza prezzo cancella la perdita di tutte (−4,8% → −1,0%); (b) giorni da guardare scelti alle mezzanotti: salta il giorno peggiore al minuto (3 gen 2024, −20,6%), sceglierli col minimo a 5 minuti;
    (c) conto con più posizioni dei posti mostrato senza momento peggiore né liquidazione (+1.003% contro +169%); (d) controlli non ripetibili dopo il primo salvataggio. Cercare `nan_to_num`, `nsmallest` sui rendimenti giornalieri, `if (OUT / "misure.json").exists()`. Prova a secco riusabile: `prova348_chiuso_2027-01-01.py secco confronto casi giorni nomi parita` (blocco su ogni indirizzo del 2025-2026).
100. **Strategia «nessuno stop» che va su un conto con lo stop** (risultato della 348, 2025-2026): criterio passato (+30,9%, +58,1%), ma lo stop −35% dei demo scatta il 10 ottobre 2025 alle 21:18 a −40/−43%, due minuti prima del fondo: 2025 −14,0%, criterio «no» (`prova348_risultato_2027-01-01.py stop ottobre`). Rifare ogni prova candidata al paper con lo stop del codice dei demo, al prezzo del minuto in cui scatta.
101. **Colonna severa che perde per le entrate nuove, non per quelle perse** (348, 2026: +58,1% → −1,2%): tolte 92 entrate (−13,5 punti), 65 nuove al loro posto più in basso (−26,6), impossibili se la prima si riempie; le 86 sottili si riempivano tutte sugli scambi veri. Scomporre in perse, nuove e comuni (`... severa`). Controllare anche la quota di guadagno dal funding incassato (31%, `... funding`).
102. **Discesa di mezzanotte che non vede il salto di una moneta venduta rientrato il giorno dopo** (362, 1 gen 2027): UNFI, venduta al 7% del conto, da 3,4 a 42 (mark) il 7 giugno 2022: conto −79% al minuto, −31% a mezzanotte, settimana −5,4%. Con lo stop −35% la settimana fa −42% e il voto scende da 2,75 a 1,25; a leva 2 il conto è liquidato e il motore segna lo stesso +542%. In ogni portafoglio con monete vendute: giorni con `peggio` sotto −35%, riletti al minuto col mark e i margini pubblici (`prova362_2027-01-01.py liquida fermata sotto_meta`). Altre fonti: la prima risposta di Coinbase a candela chiusa può essere incompleta (fino a 3 minuti) e le stesse monete hanno altri nomi (CGLD = CELO, WLUNA = LUNA); `www.binance.com/fapi` dopo molte richieste risponde 418: usare `data.binance.vision`.
65. **Conto «per unità di nozionale» ricomposto ogni settimana = ritocco del margine non scritto e non costato** (prova 211, 13 dic 2026): con due gambe (pronti e perpetuo venduto, capitale 1,5 ×
    nozionale) `rs - rp + funding` diviso il capitale e composto presuppone di spostare ogni lunedì il guadagno del pronti nel conto dei future e rifare quantità e pesi (giro a pronti circa 3 volte il
    capitale l'anno), mentre le regole dicono «posizione tenuta»: tenuta davvero è liquidata l'8 febbraio 2021; con il ritocco costato 10,1% → 9,6%. Cercare: prove coperte o a leva con serie
    settimanali per nozionale e nessun margine; rifare giorno per giorno con ritocco del lunedì, a banda e «mai» (`audits/repro/prova211_2026-12-13.py conto`, `margine`).
44. **Posizioni sotto il minimo che il bot non chiude** (F5 sul conto vero, 27 nov 2026): `demo_binance.ordini_del_giorno` (`:280`) e il resto a mercato (`:1420`) saltano ogni ordine sotto i minimi, anche le chiusure
    «solo riduzione» che Binance accetterebbe (errore −4164, da verificare). F5 a 280 USDT: 2.132 settimane-moneta di posizioni non volute (~7 per lunedì); TUT venduta per 3,69 USDT il 3 ago 2026, +1.049% in una
    settimana, −13,8% del capitale; partenza del 29 set 2025 → −35,7% e stop (con le chiusure −20,6%). La prova 28 aveva l'ipotesi opposta. Cercare simulazioni a capitale dichiarato con una sola ipotesi; rifarle con
    tutte e due (`f5_conto_vero_2026-11-27.py polvere`, `conto`).
45. **Strategia scelta per un conto piccolo con i numeri della ricerca senza minimi** (F5, decisione del 25 nov 2026): citati Sharpe 1,88 e «meno variazioni sotto il minimo»; con i filtri veri a 280 USDT 1,40-1,57
    (81-84% del suo Sharpe; G1 nella 148 il 96%), 2026 fra −5% e +1% l'anno, discesa −32/−33%; a 1.000 USDT regge. Le variazioni saltate (61% contro 90%) non dicono l'effetto. Cercare decisioni sotto i 1.000 USDT senza
    una prova a capitale dichiarato. 204: la parte piccola di una miscela (20% di 1.000, esposizione 26%) ha il 67% degli ordini e il 79% delle posizioni sotto i minimi (a 3.000 27% e 37%; `prova204_... minimi`); 207 A
    (200 USDT) 56% e 20%. 305: 20% di 1.000 USDT in ordini dal 2% = 4 USDT, **0%** ammessi (serve almeno 1.250; `prova305_... extra3`). 239: un conto solo da 1.000 con F5 e G11 salta l'1,1% del valore (F5 da sola a 500
    il 4,4%): misurare la miscela sul conto unico.
53. **Il capitale del conto vero simulato in un modo solo** (G1 a 250 USDT): oltre 600 USDT il conto vero non manda ordini (`conto_vero.py:127,811`) fino a un capitale nuovo, che chiude e riapre
    (`demo_binance.parti_da_zero`): riduzione senza chiusura 1,75, come il bot 1,91, fisso 250 1,86, composto 1,95, fissi 200-400 fra 1,56 e 1,88. Dare sempre fissa, tetto come il bot e composta; sotto 0,15 è rumore
    (`g1_conto_vero_250_2026-11-28.py conto rumore`).
54. **«Chiusure solo riduzione» con due significati** (prova 148 contro questo audit): la A2 della 148 permette sotto il valore minimo tutte le riduzioni (`ottantaseiesima.py:81-82`) e conclude «permettere le chiusure
    peggiora» (1,83 contro 1,90); permettendo solo le chiusure a zero il conto migliora in 8 capitali su 9 (da +0,01 a +0,11) e la polvere sparisce. Cercare: `riduce` contro `obi == 0` nei simulatori; dire sempre quale
    delle due.
55. **Monete col minimo alto sotto-tenute nei conti piccoli** (G1 a 250 USDT): il Bitcoin (50 USDT, passo 0,001) è tenuto per il 7,7% del peso voluto, ETH, BCH, LTC, ETC e LINK (20 USDT) per il 45%, le altre per il 90%;
    sono le monete meno volatili, cioè quelle col peso più grande nell'inverso della volatilità, e il conto si sposta sulle più volatili. Esposizione netta fino a −45%/+40% (G1 la tiene a zero): settimana peggiore −13,0%
    contro −7,5% (21-27 marzo 2022, netta fra −17% e −38%). Misura: `... mancanti`.
56. **Demo a un capitale diverso da quello del conto vero** (G1: demo 1.000, conto vero 250 USDT): scostamento dal portafoglio voluto 10% contro 45%, scarto dalla ricerca doppio o triplo: il demo non misura la
    configurazione da promuovere. Controllo: il simulatore a 1.000 dall'8 nov rifà gli ordini «sotto il minimo» del demo (34/31, 52/48; `ops/results/*stato*.md`, «ultima decisione»; `... avanti`).
58-60. **Lo stop del conto** (F5 al 300%, 8 dic 2026). 58 **sul filo**: scatta per scarti dello 0,03% (livello 0,9455, minimo 0,9453); due simulatori quasi uguali mettono il secondo stop all'8 gen o al 26 feb 2024; leva
    ±10/20% 0/2/3/3/5 stop: leggere «N stop» come ±2. 223: «0 stop» di N3 a 1,4% dal livello al minuto (7 gen 2021); a −31,5% 1 stop e +1.770% invece di +2.958%; a −28% e −42% R batte N3: dare la tabella ±10/20% al minuto (`prova223_2026-12-15.py soglie`). 59 **ore contro minuto**: il caso peggiore dell'ora esagera (9 stop contro 3); misura giusta col mark da 1 minuto (`data/futures/um/daily/markPriceKlines/<S>/1m/`, dove manca
    il prezzo scambiato; `... minuti2`) nelle settimane dove il caso peggiore passa il livello. 60 **ripartenza**: 174 il primo lunedì ≥ stop + 3 giorni, il bot (8 dic) col «riparti» (`demo_binance.py:295-309`; senza, +3,8% in 5,75 anni); dal 12 dic il lunedì dopo (`duecentoventitreesima.lun_12dic`). Cercare `attesa`, `fuori_fino`, `lun_ok(`; dare «lunedì dopo», «28 giorni», «mai». 239: miscela F5 + G11 al 300% −37,6% contro lo
    stop a −35% (serie senza stop). 278 (F5 T1_s nel periodo chiuso): 0 stop all'ora, 1 al minuto col mark (2 set 2026 21:45, −3,7% dalla soglia; il conto vero controlla ogni minuto, `demo_binance.py:111`): chiuso +3.414% → circa +2.438% (stima); il limite prudente orario passa la soglia in 6 settimane, il minuto in 1, altre 2 a 1,2-1,6% (`prova278_2026-12-19.py stop minuti impatto`). 302: «1 stop contro 3» con SQ-C a
    1,0003-1,0075 volte la soglia; senza stop la differenza resta per tre quarti. 282 (stop al minuto nel motore, mark nei giorni a rischio): filtro sicuro (mark al più 0,9% oltre il prudente orario, margine 3%); C «0 stop» a 0,29% dalla soglia (30 mag 2024) mentre A e B lo prendono: l'ordine fra varianti lo decide uno stop. Ripartenza: motore `lun_ok(D + 3)`, conto vero il primo lunedì dopo (stop di sabato/domenica: F5 +449% →
    +431%).
80. **Stop al minuto più largo del bot** (282): massimo del conto con le chiusure orarie nei giorni non letti (il bot ogni minuto: +0,3% in mediana, 9 giorni su 10 sotto +1%, fino a +7%), funding incassato fuori dal
    valore (il bot lo contiene: `conto_vero.py:1329-1336`), livello della voce 57. Rifare con massimo +0,3/+1%, funding pro rata e livello giusto (`prova282_2026-12-20.py massimo apertura combinato bot`): C 2022-2024
    +2.550% → +2.334/+2.348%, pari ad A; e controllare il filtro contro il mark (`... limite`).
61. **Miscela «promettente» per l'esposizione al mercato, non per il segnale** (prova 204, 12 dic 2026): F5 ha correlazione −0,15 con Bitcoin, quindi qualunque parte comprata accanto alza lo Sharpe: 80% F5 + 20% Bitcoin
    sempre comprato 2,27 (+72,5% l'anno) contro 80% F5 + 20% tendenza 2,24 (+67,1%); tendenza sopra F5 e sopra le stesse monete sempre comprate +6% l'anno, t 0,69; differenza con F5 sotto 0,10 nel 42% dei
    ricampionamenti. Cercare miscele di F5 o G1 con una gamba direzionale; rifarle con Bitcoin comprato e «sempre dentro» (`prova204_2026-12-12.py banale sensi`). 205: con la quota a media zero A 2,02 (sotto F5 2,10), B
    2,14; il guadagno di Bitcoin del periodo era scritto «a memoria» nelle regole (`DUECENTOCINQUESIMA.md:12,17`; `prova205_2026-12-12.py deriva`).
62. **Condizione della prova senza l'esame in vigore** (prova 204): «promettente» per la condizione scritta (Sharpe +0,10 su F5, discesa, rialzi, 80% del guadagno) con l'esame a 0,65; `research/VAULT.md` regola 4 apre il
    periodo chiuso solo dopo esame **e** revisione, le regole della 204 (righe 20-21) dopo «promettente e revisione»; anche la 205 (0,66/0,69; regole riga 23); 224 per 207 A con G1: 0,50. Cercare: «promettente» senza
    `asticella.esame`; dire sempre i due esiti.
64. **Condizione vera per costruzione** (prova 205, condizione 3): «guadagno nelle settimane con Bitcoin oltre +5% più alto di F5» è sempre vera se si aggiunge una gamba comprata (0,2 × (quota − F5) con la quota sopra
    +5%). Cercare: condizioni che la miscela soddisfa senza segnale; confrontare con la banale.
69. **Vantaggio di una variante che nasce dagli stop del riferimento** (prova 223, 15 dic 2026): N3 +2.958% contro R +2.585% con lo stop, ma senza stop +2.958% contro +2.972% (t della differenza 0,05); dopo il primo stop
    di R, R rende di più in 12 partenze su 14. Cercare: confronti fra varianti con lo stop del conto; rifarli senza stop, da più partenze e con lo stop ±10/20% (`prova223_2026-12-15.py senzastop partenze anni soglie`).
70. **Codice della prova che non può girare sul periodo chiuso** (223; anche 211): `prepara()` con `pannello_sviluppo()` fisso (`duecentoquattordicesima.py:40,51`), `assert len(righe) == 208`, `controlla_serie`, serie
    rilette dall'esame; serve un programma committato e rivisto prima (`... vault`). Nel programma della 223 (`duecentoventitreesima_chiuso.righe_pronte`) la fine del periodo la decideva il primo buco del portafoglio
    (candele orarie, delisting, funding stimato): sullo sviluppo 42/208, 0, 39/104, 0 settimane (`... pronte`); e il criterio aveva perso la discesa della regola 3. Fine solo per date, dentro come lo sviluppo. 207:
    `main` bloccato (righe 102, 111, 118, 162, 178-186), funzioni usabili (stessi pesi). 314: il controllo guarda solo l'ultimo giorno del pannello, un giorno vuoto lascia 0 monete per 30 giorni; nessun segno se la corsa
    si interrompe (`prova314_chiuso_2026-12-30.py buco secco`): copertura e impronte **prima** del calcolo.
71. **Condizioni già viste in una misura sugli stessi dati pochi minuti prima delle regole** (223: misura della voce 3 alle 05:52:22, regole alle 05:53:28): le condizioni 1-3 non sono una prova. Cercare: `git log` di
    `research/miglioramenti/` e dei `misure_*` contro il commit delle regole; numeri dello stesso periodo nel «Perché». Collegata: colonne del pannello di sviluppo con date di rilancio del 2025-2026
    (`LITUSDT_prima_del_2025-12-23`; nessun effetto).
77. **Programma del periodo chiuso che scarica un dato solo per le monete dello sviluppo** (185, `centottantacinquesima_chiuso.py:55-58`): le monete nuove del 2025-2026 prendono il valore neutro. Stima sullo sviluppo
    (elenco 2021-2022, prova 2023-2024): 24% dell'universo senza dato, B +147,3% → +135,4%, Sharpe 1,77 → 1,64 (nello sviluppo 0,2% senza dato). Cercare elenchi di simboli fatti con `pannello_sviluppo()` usati per il
    periodo chiuso; chiedere la copertura minima scritta prima (`... proxy_chiuso`). Prova a secco del programma sullo sviluppo con apertura finta: `... chiuso`.
78. **Lettura di una regola chiusa dopo aver visto il conteggio del cancello** (185: alla lettera 2,82 anni e «si ferma»; in quote 3,07 anni, chiusura 41 secondi dopo la riga del registro): non gonfia i rendimenti, ma
    decide se la prova esiste. Rifare dal lunedì della lettura alla lettera (185: dal 7 marzo 2022 B +228,9% contro F5 +201,1%, esame 0,617). Cercare «Chiuso prima del calcolo» dopo la riga `cancello` in
    `research/trials/`.
66. **Idea già provata presentata come «famiglia nuova» e periodo chiuso già visto per quell'idea** (prova 211): le regole riaprono «l'idea 40, chiusa senza dati», ma 157 e 161 (stessa idea, correlazione 0,97-0,99) hanno
    risultati fino al 2026; l'esame la mette nella loro famiglia. Cercare: «famiglia nuova» e «riapre l'idea» nelle regole contro le famiglie dell'esame (`gruppo` in `esame.json`); per il periodo chiuso, prove della
    stessa famiglia prima della 184. 278 (F5 T1_s): la gemella su G1 (275) aperta e letta 8 minuti prima delle regole della stessa idea su F5: misura con la correlazione delle differenze settimanali nel chiuso (0,46) e
    il t residuo tolta la gemella (3,53; `prova278_2026-12-19.py legame`). 348: fra le parenti manca la 314, la cui variante C è lo stesso ordine con un'altra uscita (490 entrate su 581 in comune entro 30 minuti) e il cui periodo chiuso è già aperto: confrontare le entrate, non i nomi (`prova348_controlli_... parente`).
63. **Settimana come somma dei giorni** (prova 184, `centottantaquattresima.py:149` `groupby(lun).sum()`): +38,3% contro +45,3% composto in 208 settimane; e il «+62,2%» del rapporto, sul conto giornaliero dal 1° gennaio,
    contiene 3 giorni fuori dalle settimane (+12%). Cercare: `.sum()` di rendimenti giornalieri composti per fare la settimana; numeri del rapporto e della serie su giorni diversi. Anche «57 G1» (`prima.py:46`; nella 224
    nessun effetto, 1,986 contro 1,992).
67. **Uno scostamento di prezzo usato come «costo misurato»** (dalla revisione delle azioni, prova 13, 12 dic 2026; appunti in `stock/revisioni/proposta_memoria_revisore_2026-12-12.diff`): la differenza fra il prezzo
    d'esecuzione e una barra vicina non è un costo e può far sparire le commissioni vere. Chiedere sempre la sensibilità a costi più alti (là: Sharpe da 1,17 a −0,17 con 2 punti base per lato).
72. **Scelta fra molte candidate con criteri che passa anche la versione banale** (224 per G1, 15 dic 2026): G1 + 20% Bitcoin con lo stesso interruttore della 207 A (quota della 205 B) passa tutti e
    cinque i criteri (1,961; 207 A 1,992); l'8% di 200 scelte a caso con la stessa banda e lo stesso interruttore passa tutto. Il criterio delle **settimane della compagna mescolate** misura solo la
    correlazione con la base: con correlazione negativa passa (224), con una compagna correlata positivamente manca per costruzione (239: 0,74 → −0,006 mescolata, il «caso» guadagna +0,83 di sola
    diversificazione; manca anche F5 spostata di 26 settimane). 305: boccia OA-B (correlazione 0,02, 40° percentile) che nel ricampionamento non va mai sotto F5; con 200 mescolamenti il
    percentile è impreciso (OA-C «di poco», con 50.000 99,2°). Al suo posto il ricampionamento a blocchi accoppiato del guadagno (239: ≤ 0 nel 25-30%). Cercare scelte di compagne o miscele; rifarle
    con la banale con lo stesso filtro e con scelte a caso (`prova207a_2026-12-15.py banale caso_scelta`; `prova239_2026-12-17.py caso`). Esempio che la passa (278 F5 T1_s): togliendo a caso lo stesso
    numero di monete per lato, 40 estrazioni, chiuso in mediana +131% (massimo +567%) contro +3.414%; filtro rovesciato +144% (`prova278_2026-12-19.py caso`). 302: **un lato per volta** (comprato 0
    estrazioni su 400 sopra il vero, venduto 54-67%: `prova302_... caso`); unendo due libri sommare i lati, mai `where(C > 0, C, altro)`, che rimette le monete tolte. 331 (sorelle): la prova passata bene, 0 scelte a caso su 300 sopra la vera (1,96 contro 1,35), ma tutte e 300 battono la base (`prova331_2026-12-30.py caso marea_caso`).
73. **Conferma con un criterio che la candidata non passa nemmeno sullo sviluppo** (224 per 207 A: «composto almeno pari a G1», sviluppo +560% contro +636%):
    un «no» non distingue, un «sì» misura il mercato. Cercare criteri del periodo chiuso diversi da quelli della scelta e calcolarli sullo sviluppo prima.
    Anche **criterio che passa la base da sola** (185 B: «netto positivo e Sharpe ≥ metà», correlazione 0,96 con F5, F5 nel 2025-2026 già nota positiva). 331: criterio della conferma **più debole** di quello della scelta (sparito «base + 20% Bitcoin», che la prova non passa) e con una condizione vera quasi sempre («in guadagno quando F5 perde»: 87-91% anche a vantaggio nullo);
    passa nel 10-24% dei casi a vantaggio nullo, nel 43-76% a vantaggio pieno: simulare sempre il criterio ricampionando lo sviluppo con il vantaggio intero, a metà e nullo (`prova331_2026-12-30.py chiuso`).
74. **Base più corta del periodo chiuso riempita di zeri**: «57 G1» finisce il 28 set 2026, regole al 29 nov; `serie_del` = `reindex().fillna(0.0)`
    (`duecentoventiquattresima.py:53-54`). Cercare `fillna(0` nei programmi del periodo chiuso e l'ultima settimana di ogni serie (`... vault`). 239: serie del 2025-2026
    salvata come `miscela_...` (non `vault_`): i prefissi di `tests/test_vault.py:14` non la vedono; file `vault_` della 205 letti dalla prova (`VAULT.md` regola 5).
75. **«Tutte le N chiusure presenti» e i buchi comuni** (207, 90 giorni): un giorno mancante toglie la moneta per N giorni (2022: 33-38 monete per 16
    lunedì, effetto +0,001); un buco comune nel periodo chiuso (28 ott 2026 se non riempito) lascerebbe tutto in contanti fino a 90 giorni (`... buchi`). Contare un buco
    «con la chiusura il giorno prima e dopo» non vede i buchi di più giorni (programma della 224, 2022: 0 giorni invece di 5; `prova224_chiuso_... buchi`).
## Misure
8-10. **Le misure di BTCORA** (7 nov 2026): 8, **annualizzazione con 252 giorni** invece di 365 (`strategia.py:49`; cercare `grep -rn "sqrt(252)" --include=*.py
   research/ bot/ backtesting/`); 9, **«rendimento» come somma dei rendimenti semplici** senza dichiarare il capitale fisso (`:48,58`: somma +207,9%, composto +630,7%;
   ritocchi ogni ora non costati); 10, **valore mancante dell'indicatore come segnale** (`close > media` con la media mancante = «venduto», `:34-35,39`: 19 giorni,
   circa 31 punti): cercare `rolling(...)` senza `min_periods`/`dropna`.
16. **Due modi di contare le prove nello Sharpe corretto.** `asticella.corretto_rivisto` usa N = gruppi (80 all'11 nov); le prove 149-151 N = conto delle
    prove (`n_prove=N_PROVE`, 308-309): F5 + M7 + K2 0,89 contro 0,75. Calcolarli tutti e due e dire quale vale (cercare `te.sharpe_corretto(` con e senza
    `n_prove=`); riportare i tagli 0,3 e 0,7 (`ASTICELLA.md:35,46-48`; miscela 0,839 / 0,755). 12 dic (204-207): la stessa domanda 4 volte in un'ora, tutte
    nella famiglia di F5 (N resta 215, la scelta fra loro non costa niente): dirlo e portarne avanti una sola. 26 dic (302): 352 serie su 751 in una famiglia; SQ-C 0,893, contando ogni
    variante della famiglia 0,829, tutte le serie 0,807; prova del massimo su 281 serie contro F5 p 0,58 (da sola 0,028): `prova302_2026-12-26.py esame famiglia`.
24. **La p di un mescolamento a strati dipende dagli strati** (prova 113): trimestre 0,027, mese 0,007, settimana 0,0027: lo strato si sceglie nelle regole, gli altri solo «per capire».
29. **Soglia dell'esame cambiata dopo il risultato** (G1): `PRIMA.md:27` diceva 0,95; dopo lo 0,86 la soglia e' passata a 0,90 e poi a 0,80 (brief del 12 nov). Dirlo sempre accanto all'esito, con la
    soglia scritta prima e quella del brief. 27 nov 2026 (prova 168): non la soglia ma la regola (V simmetrica e settimane efficaci) decisa dopo i numeri: 0,702/0,722 con la regola scritta nelle
    regole della prova, 0,842/0,852 con quella nuova. 8 dic 2026: F5 al 300% scelto per il conto vero con l'esame scritto prima a 0,67 e lo stop 3 volte contro 2 (`CENTOSETTANTAQUATTRESIMA.md`):
    scrivere l'esito accanto alla decisione.
30. **L'esito dello Sharpe corretto dipende dall'«aggiunta» del 23 ottobre** (V senza i gruppi con t sotto −3): senza, G1 ha 0,0000 invece di 0,87; riportare
    tutti e due. Prova 161: 1,00 con l'aggiunta (asticella 1,885), 0,0000 senza (10,16), 1,00 anche «sempre dentro»: non distingue il segnale. Rifare sempre con la
    versione banale (`prova161_2026-11-15.py corretti`); 204: la versione banale ribalta il perché di una miscela (voce 61).
31. **Controllo su «giorni a caso» più calmi degli eventi** (prova 96): dispersione 1,48% contro 2,05%; «nessuna delle 2.000 estrazioni» sembra p zero, a pari
    dispersione 0,95%. Cercare `quota_caso`, `estrazioni`; confrontare le deviazioni (`audits/repro/prova96_2026-11-12.py controllo`).
32. **Prove non nel mazzo dello Sharpe corretto** (12 nov, prova 55): `asticella.serie_programma7` aveva gli eventi fino alla 74 e i portafogli fino alla 102
    (la 96 fuori): lo Sharpe corretto è un massimo. Cercare il numero della prova in `serie_programma7`. Dopo `78235da` (fino alla 152) restano fuori 27
    varianti senza serie (108, 111, CC della 110; contro `ASTICELLA.md:31-32`) e la 151, dentro le conferme 50 e 106. Confronto: `mazzo_2026-11-12.py
    copertura`. 15 dic (223): la serie della prova entra nel mazzo due volte («223 A» da `asticella.py` e «223 N3»): nessun effetto con la V simmetrica.
37. **Variante sbagliata da un file di eventi con la colonna del filtro** (mazzo, 12 nov 2026): `asticella.py:341-346` legge interi `eventi_P9C.csv` e `eventi_P9C_lunga.csv`, la regola delle prove 81
    e 82 e' il funding >= 0,0001 (`programma9/terza.py:31-32`); la 82 diventa identica alla 75. Cercare: file con colonne `funding_8h`, `gruppo`, `gratis`, `bandiera`, `tipo` letti senza il filtro
    della regola; doppioni esatti nel mazzo (`mazzo_2026-11-12.py copertura`, `gemelle`); media di `r` contro la riga del registro.
38. **`asticella.corretto_rivisto` con le sole serie della prova** conta il mazzo fino alla 48 (56 famiglie): prova 152 0,88 invece di 0,744; la 153
    (`novantunesima.py:253`) lo chiama cosi'. Cercare: `corretto_rivisto(` senza `serie_nuove()` nel primo argomento.
39. **Etichetta della settimana spostata**: 110 SS etichetta `g0 - 4` (una settimana in anticipo, `quarantottesima.py:131`); 139 CF di domenica
    (`settantasettesima.py:69`). Cercare indice `% 7 != 4`; correlazione più alta a una settimana di ritardo (`mazzo_2026-11-12.py allinea`).
34. **Confronto fra strategie su periodi diversi nel verdetto** (prova 55, 12 nov 2026): «C3 non migliora F5, 1,88 contro 1,93» mette C3 dal 2022 (250 settimane) contro F5 dal 2021 (302); sulle stesse
    settimane F5 fa 1,69 (1,61 dopo le parita') e C3 e' sopra. Cercare: Sharpe di un'altra prova citati nel verdetto e presi da un altro `RISULTATI_*.md` o `esame.json` con un `inizio` diverso; rifare
    sempre sulle stesse settimane (`audits/repro/prova55_2026-11-12.py base`, `F5_come_nel_verdetto`). 239: «F5 da sola sulle stesse settimane 0,58» nella riga del registro, rifatto 0,780 (0,740 fino
    al 2026; `prova239_2026-12-17.py f5_registro`).
42. **Settimane legate fra loro nelle strategie a incasso quasi fisso** (prova 161, 15 nov 2026): t = Sharpe × radice di settimane/52 (`terza.py:340-342`) presume settimane indipendenti; correlazione
    a una settimana 0,76: t da 8,65 a 3,24 / 2,81 / 2,52 (13 / 26 / 52 ritardi), Sharpe l'anno da 3,6 a ~0,9-1,0, famiglia la più alta del mazzo (3,29); lo Sharpe corretto resta 0,97-0,99 (lo satura
    la volatilità quasi nulla). Cercare volatilità annua sotto il 3%, `w.autocorr(1)` sopra 0,3, miscele pesate sulla volatilità (`prova161_2026-11-15.py robustezza_t`). G1 (27 nov): 0,19, t robusto
    3,72 contro 4,73; da allora `asticella.esame` lo scrive. 211 A (13 dic): 0,73, t 4,68 / 3,24 / 2,82 / 2,56 (4-52 ritardi), probabilità 0,97-1,00, non in `INCASSO_FISSO`.
46. **Il numero dell'esame «alla scelta» dipende da quale scelta** (F5, 27 nov 2026, decisione del 23 novembre): N alla nascita (24: 0,959), al cambio
    d'esecuzione (56: 0,899), alla scelta per i soldi veri (N di oggi: 0,506); una configurazione mai registrata (F5 a 280 USDT) prende N di oggi (0,13-0,24).
    Riportare i tre e chiedere (`audits/repro/f5_conto_vero_2026-11-27.py corretto`, mazzo tagliato per numero di prova).
47. **Lunedì saltati in una strategia a settimana** (F5): pesi di una settimana prima 1,09 contro 1,88, un lunedì su 4 saltato 1,49; il conto vero salta la
    settimana se è bloccato alla decisione (`conto_vero.py:851`). Cercare una validità lunga (8 giorni e 2 ore) letta come «il ritardo non costa» (`... tempi`).
79. **Miscela di due serie della stessa famiglia che passa l'esame mentre le due da sole no** (239, 17 dic 2026): 50% F5 + 50% G11 0,839 contro F5 0,780 e
    G11 0,770 sulle stesse 208 settimane; N non cambia (la miscela entra nella famiglia), quindi scegliere fra le miscele non costa niente (voce 16). Il guadagno di
    Sharpe viene dalla volatilità (29,2% contro 30,9%; rendimento medio +0,3 punti l'anno, t 0,06) e sta in 26 settimane (gennaio-giugno 2021; dal luglio 2021 1,66
    contro 1,72). Cercare miscele di strategie in corso; rifarle per semestre e col ricampionamento accoppiato (`prova239_2026-12-17.py caso sensi`).
81. **Variante che «batte» la strategia in corso per una settimana sola** (302, 26 dic 2026): il punto «composto più alto di F5 con la tendenza» passa (+11.060% contro +8.619%), ma la differenza è 0,25 con
    errore 0,62 e il 96% è la settimana del 30 agosto 2021 (l'anno in cui la base perdeva, già noto); partendo dopo perde in 31 partenze su 31. Cercare criteri «composto più alto» o «Sharpe più alto» senza errore
    della differenza; rifarli col ricampionamento accoppiato, da più partenze e sulle regole vicine (`prova302_2026-12-26.py differenza stop regole`).
82. **Scomposizione con il periodo chiuso già scritto altrove** (302): la divisione per lato di F5 con la tendenza nel periodo chiuso era nella revisione della 278 (punto 11: comprato +141, venduto +106 punti) e quella
    di G1 sullo sviluppo nella revisione della 275, mentre la bozza dice «si sa solo l'effetto dei due lati insieme». Prima di approvare un'apertura cercare nei rapporti `audits/reports/` la stessa scomposizione, e calcolare
    quanto la serie nuova è spiegata da quelle già aperte (`... extra`: 88%). Il revisore: le divisioni del periodo chiuso vanno segnalate come tali.
## Procedura dell'audit
11. **Il comando che rigenera i risultati spesso li riscrive** (BTCORA, `strategia.py:59`) e alcuni script di controllo scrivono fuori da `audits/` (`controllo_giorni.main` scrive `risultati_seconda/controllo_dati.json`;
    `buchi_archivio.main` scarica e scrive in `research/data/`). L'auditor importa le funzioni e le chiama senza il `main`, in uno script dentro `audits/repro/` (o il `main` con `RIS` e `prove.registra` dirottati: `prova223_... rifai`).
17. **Copia locale troncata** (storia dal 30 ottobre 2026): ordine fra regole e risultati più vecchi sul remoto con `gh api "repos/{owner}/{repo}/commits?path=<file>" --jq '.[] | "\(.sha[0:7]) \(.commit.committer.date)"'`. 18. **Mai `grep
    -r` su `research/`** senza escludere `research/data/` (17 GB): non finisce.
19. **Prova del taglio** (metodo, non errore): rifare i pesi di un lunedì con un pannello che si ferma alla domenica più l'apertura del lunedì e sette giorni vuoti, e confrontarli con il calcolo intero; con i modelli, sostituire anche le
    letture dei dati di posizione (`undicesima.pannello_metrics`, `quattordicesima._taker_ls`). Funzioni pronte: `audits/repro/prova28_2026-11-11.py` (`tagliato`, `prova_taglio`) e `prova28_tempi_2026-11-11.py` (`taglio_m7`).
25. **Candele orarie mancanti nella copia locale** (11 nov 2026): `research/data/p6` non c'è, `research/data/p6h` ha 511 simboli. **30 dic (331)**: nel 2025-2026 110 monete senza nessuna ora, prese come ferme dentro la settimana senza
    avviso; e i file arrivati dopo cambiano le serie salvate (FTT 5 punti in un giorno, FRONT uno stop in più): contarle solo per data (`prova331_apertura_... ore_buchi`), togliere le ore per ritrovare la serie vecchia (`... vecchia`). Si
    scaricano i file mensili dall'archivio pubblico in una cartella temporanea (`audits/repro/prova113_2026-11-11.py scarica <cartella>`, lettore `_lettore`), mai in `research/data/`; `fapi` (elenco dei contratti) bloccata da qui (canale
    della macchina). `data.binance.vision` (anche le candele da 5 minuti, 19 dic: 1.953 file in 4 minuti, i simboli «_prima_del_» no) e `www.binance.com/fapi/v1/klines` rispondono da qui.
48. **Resti della virgola mobile contati come posizioni** (audit di F5, 27 nov 2026): 6.065 settimane-moneta di «polvere» invece di 2.132; dopo ogni ordine riportare le quantità sulla griglia del passo e azzerare sotto 1e-9. 49. **Cache di
    audit vecchi** (27 nov: `cache/ore.pkl` di G1 letto come suo): cache col nome dell'audit; con altre sessioni che cambiano `research/`, codice del commit con `git archive` e pannello congelato (`f5_conto_vero_2026-11-27.py --codice
    --pannello`). **Attenzione**: `costruisci_pannello` di un commit vecchio scrive in `seconda.PANNELLO` (con `research/data` collegata sovrascriverebbe il pannello vero): spostarlo prima
    (`audits/repro/prova168_pannello_commit_2026-11-27.py`).
50. **La V simmetrica toglie da V la famiglia della candidata** (esame dal 27 nov 2026; prova 168): la famiglia di G1 (46 serie, t sopra +3) esce da V e la candidata si abbassa la soglia: 168 B 0,852 → 0,822 con la famiglia in V, A 0,842 →
    0,810, G1 0,765 → 0,724. Riportare sempre i due numeri: `audits/repro/prova168_2026-11-27.py esame` (`esame_con(..., famiglia_in_v=True)`).
51. **Esito dell'esame che cambia nell'intorno anche con lo Sharpe stabile** (prova 168): con ±10% e ±20% dei parametri Sharpe di B fra 1,91 e 2,22 (nessun picco isolato), probabilità fra 0,72 e 0,89, 5 vicini su 24 sotto 0,80 (anche
    l'universo a 90 monete, −10%). Per un esito a pochi centesimi dalla soglia rifare la probabilità nell'intorno con V e N fermi (`... sensi`). 12 dic 2026 (204): una condizione con due vincoli opposti (Sharpe almeno +0,10 e guadagno
    almeno l'80% di F5) passa solo con il peso di F5 fra 0,78 e 0,88: ±10% e ±20% del peso danno «no» con lo Sharpe quasi fermo (2,13-2,25). Riportare la tabella dei pesi (`prova204_... sensi`). 15 dic (207 A con G1): media di Bitcoin
    ±10/20% → tutte fuori dalla scelta (a 110: 4 settimane). 19 dic (278 F5 T1_s, periodo chiuso): finestra 16/18/20/22/24 → +460/+1.057/+3.414/+2.004/+1.816%: il valore scelto in cima all'intorno anche senza essere scelto su quei dati;
    dare l'intorno accanto al numero del periodo chiuso (`prova278_... sensi`). 1 gen 2027 (362): voto 2,75 «a poco da 3», ma i 18 vicini hanno mediana 2,01 e muovere i volumi dell'1% lo porta da 2,61 a 3,30: dare accanto intorno e rumore (`prova362_2027-01-01.py sensi disturbo`).
52. **Limite prudente ora per ora per il rischio nel giorno** (metodo, prova 168): lunghi al minimo e corti al massimo della stessa ora (B −47,5% il 10 ott 2025 alle 21:00) sta fra il giornaliero (−62,6%) e le chiusure orarie (−0,6%); serve
    per lo stop, non decide la liquidazione (lorda 2: circa −95%; `... ore_rischio`; il mark al minuto da misurare).

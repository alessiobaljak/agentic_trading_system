# Verifica della prova 288 (F5T con la gamba lunga su BTCDOMUSDT), modalità verifica

Fatta il 21 dicembre 2026. Regole: `research/programma7/DUECENTOTTANTOTTESIMA.md` (commit b1f5136, committate, ora 20:25 UTC). Nessun rendimento calcolato.
Letti: le regole, `duecentottantasettesima.py` (motore orario con stop, copiato dalla 278 e dalla 282), `vault.py`, `esecuzione.ore_di`, `seconda.simbolo_base`,
`esclusi.py`, `tipi_contratto.json`. Scaricati e contati i dati di BTCDOMUSDT, solo conteggi.

## 1. Eseguibile? Sì, con un codice nuovo e le scelte qui sotto
* La base (F5T della 278 con tetto 30% della 282 C, motore orario con stop) c'è già: `duecentottantasettesima.periodi` e `simula_r(P, "rif")`; in 287 il riferimento dà il
  cancello zero e gira in circa 1 minuto (la 287 intera, 8 serie, 244 secondi). Il rendimento del riferimento è già su file (`risultati_duecentottantasettesima/giorni_287_rif.csv.gz`).
* Manca il codice della gamba: un `simula` che somma al conto la gamba BTCDOMUSDT con le candele orarie (non si può solo sommare le serie giornaliere, vedi punto 3 sullo stop).
  Nessun motore esistente va toccato: il codice nuovo sta in `research/programma7/duecentottantottesima.py` e copia `simula_r` aggiungendo la gamba.
* BTCDOMUSDT **non è nel pannello**: è in `programma6/esclusi.py` (ESCLUSI) e nel tipo ufficiale è `INDEX` (`tipi_contratto.json`, onboardDate 17 giugno 2021), quindi
  `vault.pannello_sviluppo()` non lo dà e non lo darà. È l'eccezione scritta che le regole prevedono («se il contratto non è nell'universo»): la gamba si legge da un
  caricatore a parte (sotto), senza toccare il pannello né l'universo di F5. `vault.ore_sviluppo("BTCDOMUSDT")` invece funziona (passa da `esecuzione.ore_di` e `quarta.ore`,
  che leggono `research/data/p6g/BTCDOMUSDT/ore/*.zip`) e taglia alle ore fino al 31 dicembre 2024.

## 2. Dati: come si scaricano e buchi
* Fonte: `https://data.binance.vision/data/futures/um/monthly/{klines/BTCDOMUSDT/1d|klines/BTCDOMUSDT/1h|fundingRate/BTCDOMUSDT}/BTCDOMUSDT-{1d|1h|fundingRate}-AAAA-MM.zip`
  (stesso schema di `research/src/dati.url_mese`; stessa cartella delle altre monete: `research/data/p6g/BTCDOMUSDT/{giorni,ore,funding}/`). Il 2021-01..2021-05 risponde 404; dal 2021-06 al 2024-12 tutti 200.
* Scaricati ora (solo conteggi): 43 mesi di candele orarie e 43 di funding (2021-06..2024-12). Le candele giornaliere erano già in parte sul disco, con file fino a dicembre 2026, e
  anche il funding fino a novembre 2026 (ci sono file 2025-2026 nella cartella): **il codice nuovo deve tagliare tutto al 31 dicembre 2024** (`vault.controlla_serie`), come per le altre monete.
* Primo giorno nei file: candele giornaliere 21 giugno 2021; candele orarie dal 21 giugno 2021 ore 03:00 (le prime 3 ore di quel giorno mancano nell'archivio); funding dal 21 giugno 2021 ore 08:00.
* Buchi fino al 31 dicembre 2024: giorni 1.290 su 1.290 (nessuno mancante); ore 30.957 (dal 21/6/2021 ore 03:00 a fine 2024) senza nessuna ora mancante nel mezzo; funding 3.869 righe
  (8 ore, 3 al giorno), 1.290 giorni coperti, nessun giorno senza funding; nessun prezzo zero; salto massimo fra chiusura e apertura seguente 0,12%.
* Volume (dollari al giorno): 2021 11,0 milioni di media, 2022 10,7, 2023 5,0, 2024 5,9; giorno più basso 405.670 (2023). Limite dell'1%: a 10.000 USDT di conto la variante B (25% = 2.500)
  sta sotto l'1% anche nel giorno più basso (soglia 4.057); la C al massimo 40% = 4.000, sotto di un soffio (4.057). Nessun giorno fuori limite; a 1.000 USDT nessun problema.
* Funding: rate positivo = paga chi è lungo; valori fra −0,30% e +0,69% a ogni 8 ore (estremi presenti, non cancellati: nessun tetto).

## 3. Punti ambigui e scelta proposta (una sola per punto)
1. **Da quando si parte.** Il periodo principale (2022-2024) è pieno. Il 2021 («dal primo giorno possibile»): il motore gira come in 287 dal 4 gennaio 2021 (208 settimane, stesso confronto
   col riferimento 2021-2024); la gamba è zero prima del suo primo giorno utile. A e B non possono partire il 21 giugno (le prime ore mancano): partono il **22 giugno 2021 00:00 UTC**
   (primo giorno con 24 ore complete); C parte il **20 settembre 2021** (primi 90 giorni chiusi, vedi punto 2). Il periodo «2021-2024» ha quindi la gamba solo da giugno o settembre: si scrive; la
   condizione «ogni anno positivo» e l'anno 2021 si leggono con questa avvertenza. Perché: un solo codice, stesso riferimento e stesso calcolo della 287.
2. **Il beta dei 90 giorni (C).** Rendimento giornaliero di F5T = variazione del capitale di fine giorno del riferimento (`E` di `simula_r(P_C,"rif")`, senza la gamba, stop compresi: nei
   giorni fermi vale 0). Rendimento giornaliero della dominanza = chiusura del giorno / chiusura del giorno prima (UTC, dalle candele orarie: chiusura ora 23). Pendenza della retta con intercetta,
   cov/var, sulle 90 coppie dei giorni D−90 … D−1, con D il giorno in cui si decide (00:00 UTC); h = clip(−β, 0, 0,40), se β ≥ 0 h = 0. Il beta si stima sul riferimento senza gamba (non sul
   conto con la gamba) per evitare un cerchio. Varianza zero (non succede) → h = 0.
3. **Stop del conto con la gamba dentro.** Lo stop guarda il valore **del conto intero** (F5T più gamba), ora per ora, con la stessa soglia e le stesse regole della 287/278 (massimo, fase, 65%).
   Quando scatta, si chiudono F5 e la gamba (costo della gamba: 0,07% sul nozionale), il conto sta fermo come nel riferimento e riparte con la stessa regola (lunedì dopo 3 giorni); la gamba è
   ferma finché F5 è fermo (non ha senso coprire un portafoglio vuoto). Il valore orario del conto = capitale F5 della settimana × percorso orario di F5 + guadagno orario della gamba (nozionale fissato
   alle 00:00 del giorno × variazione della dominanza dall'apertura). Limite scritto: stop all'ora, non al minuto, come la 287.
4. **Quando si cambia la quota.** Ogni giorno alle 00:00 UTC (chiusura dell'ora 23), il nozionale torna a h × valore del conto (conto = F5T + gamba, dopo tutti i guadagni e costi del giorno prima);
   l'ordine è eseguito al prezzo di apertura dell'ora 00:00 del giorno dopo il segnale, cioè il prezzo di chiusura dell'ora 23 come nella 287 (non c'è un ritardo di un'altra ora). Dentro il giorno la quota
   non si tocca. Il lunedì non è un caso speciale. Nei giorni fermi per lo stop la gamba è zero (punto 3).
5. **Costi della gamba.** Solo sul volume scambiato |nuovo nozionale − nozionale alla deriva| ogni giorno (e l'apertura, la chiusura per lo stop): 0,05% a mercato + scarto 0,02% (contratto non BTC/ETH/SOL:
   `motore5.scarto` dà 0,02% per i nomi non elencati) = 0,07%; scarto triplo: 0,05% + 0,06% = 0,11%. Nessun costo dentro la settimana a parte questo.
6. **Funding della gamba.** Tasso vero del contratto agli istanti 00:00, 08:00, 16:00 UTC (file mensili, tagliati al 2024); chi regola alle 00:00 del giorno D+1 paga/incassa il nozionale del giorno D (stessa
   convenzione di `seconda.py`); sul nozionale alla deriva al momento del regolamento. Lungo paga il tasso positivo e incassa il negativo. Nessun tasso stimato.
7. **Quale F5T è il riferimento.** F5T della 287: tendenza T1_s (278) con il tetto 30% della 282 C, motore orario; si rifanno **prima** i due cancelli zero della 287 (278 T1_s e 282 C_ora, entro lo 0,1%) e un
   terzo: la gamba a quota zero deve dare esattamente la serie del riferimento (tutte le serie giornaliere uguali). La 278 e la 282 non servono altrimenti: il riferimento è `288_rif` = quella serie.
8. **La gamba da sola (non è una strategia).** Rendimento del giorno = nozionale/conto del giorno × variazione della dominanza − costi − funding, in quota del conto del giorno prima (la gamba si calcola con la quota di ogni variante). La sua correlazione per rango (Spearman) con F5T si misura sui giorni 2022-2024 e sui giorni dalla partenza della gamba; con G1 si usa
   `programma7/risultati_prima/giorni_G1.csv.gz` colonna `netto` (colonna `giorno` = giorno dall'epoca; il file va fino al 2026: **si taglia al 31 dicembre 2024**, giorno 20088). Il «rango molto negativo»
   non ha soglia scritta: si scrive il numero e il giudizio è dell'esaminatore. La condizione 6 usa un'altra cosa (punto 9).
9. **Correlazione nei giorni peggiori (condizione 6).** I giorni peggiori = il 5% più basso dei rendimenti giornalieri di F5T (riferimento) nel periodo (2022-2024: 55 giorni su 1.096; dalla partenza
   della gamba: il 5% dei giorni da allora). Correlazione di Pearson fra il rendimento giornaliero di F5T e quello della dominanza (non scalato dalla quota: la quota non cambia il segno) in quei giorni;
   deve essere strettamente minore di zero in tutte e due le finestre. Una volta sola per periodo (non per variante: è la stessa per A, B e C).
10. **Giorni sotto −4,5% e −3%.** Come 287 (punto 10 del «Chiuso prima del calcolo»): giorni UTC del motore, confronto stretto, riferimento con meno di 4 giorni → non valutabile → non passa; «al massimo 0,75 volte».
    Il conto è F5T + gamba. Giorni sotto −4,5% con il rendimento della gamba in quei giorni: elenco dei giorni del riferimento 2022-2024 con rendimento di F5T, della gamba (in quota del conto) e del conto intero.
11. **Composto, Sharpe, discesa, deviazione, stop.** Come nella 287 (`misure_periodo`, discesa con le chiusure orarie, il massimo ricomincia dal 1° gennaio 2022; «non peggiorano» senza tolleranza); il
    composto 95% = (1+var)/(1+rif) ≥ 0,95; con scarto triplo (anche per il riferimento) ≥ 0,90 — lo scarto triplo vale anche per la gamba (0,11%) e per le monete di F5.
12. **Punto 3 «ogni anno positivo» e 2021.** L'anno 2021 conta intero per il riferimento e per la variante (la gamba arriva a giugno o a settembre): è così che il punto è eseguibile. Se un anno è negativo anche nel
    riferimento, la variante non può passare il punto 3 e lo si scrive.
13. **t robusto.** Uguale alla 287: settimanale ufficiale (`asticella.RITARDI`) e giornaliero con 28 ritardi della differenza con il riferimento, su 2021-2024 e 2022-2024; poi `asticella.esame(nuove, candidate)`
    (parte `in_vigore`) con le tre varianti nel conto delle famiglie, accanto, come numero in più.
14. **«Se passano più varianti vale la più piccola (A prima di C prima di B).»** Si intende: A, poi C, poi B (l'ordine scritto; B è la quota più grossa, 25%; C è fra 0 e 40%). Se non è così, la sessione principale lo dice
    prima del calcolo.
15. **Nomi e registro.** `288_A_10`, `288_B_25`, `288_C_beta`, `288_rif`, più le righe `_scarto_triplo`, il cancello zero e la riga di sintesi, come nella 287; registro `research/trials/duecentottantottesima.csv`
    (scritto da `prove.registra`); il codice si chiama `research/programma7/duecentottantottesima.py`, i risultati `risultati_duecentottantottesima/`.
16. **Giorni con la candela oraria della dominanza mancante.** Nessuno dopo il 21/6/2021 ore 03:00; le 3 ore del 21/6/2021 non si usano (la gamba parte il 22). Se in futuro mancasse un'ora: la gamba non si tocca
    quel giorno (come nella 287 punto 8) e si conta.
17. **Limite di dimensione (regola «1% del volume»).** Si scrive il peso massimo della gamba in quota e il volume medio e minimo; si calcola come controllo su 10.000 USDT di conto e non toglie varianti (sopra:
    nessun giorno fuori limite, quindi non cambia niente). Se un giorno fosse fuori, la variante B è «fuori dal conto» come scritto, ma non si ricalcola con una quota più piccola.

## 4. Tempi stimati
Cancelli zero e periodi (come la 287): circa 1,5-2 minuti; 4 serie (rif, A, B, C) più 4 con scarto triplo, ciascuna con il percorso orario più la gamba: circa 3-5 minuti; misure, t e esame: meno di un minuto.
In tutto circa 6-8 minuti (la 287 intera: 244 secondi). Carica la memoria come la 287.

## 5. Dubbi che richiedono la sessione principale
* Il punto 14 (ordine di preferenza «A prima di C prima di B» è letto come l'ordine scritto).
* Il punto 3 (stop sul conto intero e gamba ferma durante lo stop): è la lettura più semplice, ma cambia il riferimento solo se il contratto di indice prende l'ordine di chiusura nello stesso momento.
* I file 2025-2026 di BTCDOMUSDT già presenti sul disco (giorni e funding) non si leggono: il codice taglia, ma ATTENZIONE: il mio primo conteggio ha letto per errore anche questi file (ha stampato solo l'ultima data, 19 dicembre 2026, e il numero di righe; nessun prezzo o rendimento); tutti i conteggi dei buchi e dei volumi del punto 2 sono poi rifatti fino al 31 dicembre 2024. Nessun rendimento calcolato.

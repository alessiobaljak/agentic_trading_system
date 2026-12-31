# Prova 271: letture scelte

## Prima stesura, 2026-12-31 01:35 UTC (nessun rendimento calcolato, nessun dato mensile ancora guardato)

1. Gennaio 2016: le barre di Alpaca cominciano il 4/1/2016. Il rendimento di gennaio 2016 si misura dalla chiusura `all` del 4/1/2016
   (le regole vogliono la serie dal febbraio 2016).
2. Numero di azioni: si prende il frontespizio (`azioni_frontespizio.parquet`); dove la società non ne ha uno noto da meno di 400 giorni,
   dalle voci di `conti/`, nell'ordine: numero sul frontespizio, azioni in circolazione, media ponderata di base, media ponderata unica;
   di ogni documento si tiene solo la data più recente. Noto dal giorno dopo `depositato`; senza data di deposito, dopo 75 giorni.
   Un numero più vecchio di 400 giorni non si usa.
3. Frazionamenti: il numero si moltiplica per il rapporto f(prima)/f(dopo), con f = chiusura `raw` / chiusura `all`, per i salti di
   almeno 1,2 volte (in un verso o nell'altro) successivi alla data a cui il numero è riferito. Per il frontespizio la data di
   riferimento è `data`; per le voci di `conti/` è il giorno di deposito (i bilanci depositati dopo un frazionamento riportano già i
   numeri nuovi). I giorni di `rettifiche_sbagliate.csv` non sono frazionamenti.
4. «Azioni ordinarie americane»: società che depositano 10-K o 10-Q (fuori chi deposita solo 20-F o 40-F, cioè le straniere con
   ricevute di deposito); fuori i fondi e i prodotti quotati con un elenco proprio (nomi nell'elenco di Alpaca, codici di settore
   dei fondi e una lista a mano), e i simboli con punto diversi dalle classi ordinarie.
5. La società di una serie viene da `legame.attacca()`. Ogni società conta una volta sola al mese: resta la serie con più dollari
   scambiati nel mese (vale anche per FB e META e per le società con più classi).
6. Serve una barra (volume sopra zero) l'ultimo giorno di borsa del mese t; senza chiusura di fine mese t−1 il titolo non ha rendimento
   e non entra fra le 500.
7. Uscita per società sparita a metà mese: si esce all'ultima chiusura che c'è, il ricavato resta fermo fino al mese dopo.
8. Ultimo mese: la serie finisce il 31/12/2024 alle chiusure (nessuna asta del 2025).
9. Aste: dove manca l'asta di apertura si usa l'apertura della barra del giorno, e si conta.

## Seconda stesura, 2026-12-31 01:51 UTC (dopo i controlli dei dati, prima di ogni rendimento di portafoglio)

10. Dati mancanti aggiunti (`scarica.py`, `vecchi.py`): società con attività oltre 4 miliardi senza alcuna serie (simbolo preso dai moduli
    degli amministratori, barre scaricate con il giorno di validità); simboli riusati o rinominati (serie `SIMBOLO~`); CBS e VIAC
    attaccati a mano a Paramount. Senza dati restano almeno: HSP, First Republic e Signature (non depositano alla SEC), e le società
    il cui legame con la serie di prezzi manca e non è stato trovato con questi due modi.
11. `rettifiche_sbagliate.csv`: applicata come `correggi()` (notte zero) alle chiusure `all`, sia per il segnale sia per il conto.
12. Frazionamento = salto del rapporto `raw`/`all` di almeno 1,2 volte, come è scritto nelle regole. Difetto noto: anche alcuni
    scorpori grandi fanno quel salto (GE 2023, CAG 2016, EXC 2022, HPE 2017, HLT 2017, ARMK 2023...) e gonfiano il numero di azioni
    fino al bilancio dopo. Non si cambia la definizione.
13. Controllo dei venti ricambi più alti (fatto uno a uno): GME 1/2021, AMC 6, 7 e 8/2021, UAL 6/2020, SMCI 2, 3, 8 e 11/2024,
    MSTR 3 e 11/2024, ROKU 9, 10, 11 e 12/2019, TLRY 9/2018, PTON 9/2020, GME 6/2021, AMD 9/2018, PLUG 1/2021. Nessuno è un errore
    di frazionamento o di numero di azioni che cambi la scelta: il numero torna con la grandezza nota della società e i volumi sono
    quelli consolidati. MSTR 3/2024 usa la media ponderata (14 milioni contro circa 17 in circolazione: ricambio 5,5 invece di circa
    4,4, sempre nel quinto alto). PTON 9/2020: volume molto alto ma reale nelle barre (mese della trimestrale). Errori: 0 su 20.
    Il controllo passa.
14. Più classi senza un numero unico (Visa, UPS, Berkshire, Comcast, Nike, Ford e altre): restano fuori, si contano.
15. SPY si compra e si vende all'apertura di Yahoo (`dati/SPY.csv`), con la stessa commissione per azione delle altre; lo SPY di
    confronto il primo giorno parte dall'apertura.
16. Dove stanno le spese di `stock/README.md` (tutto in `conto.py`): commissione Alpaca 0; 0,0043 $ per azione per lato (`COMM`);
    tassa SEC 20,60 $ per milione venduto (`SEC`); FINRA 0,000166 $ per azione, massimo 8,30 $ (`FINRA`, `FINRA_MAX`); scarto 0 alle
    aste; prestito 3% l'anno sul valore dei corti ogni giorno di calendario (`PRESTITO`, /360); dividendi pagati dai corti (dentro i
    prezzi `all`); debito 6,75% /360 sui lunghi oltre il valore del conto (`DEBITO`, il ricavato dei corti non lo riduce; accanto, solo
    informazione, compensato); margine controllato ogni chiusura (corti, lunghi 25%, SPY 30%); interessi sui contanti: zero;
    adesione a operazioni volontarie 100 $: il conto non aderisce mai, costo zero. Lo scarto di 0,02%-0,10% non si applica: si scambia
    solo alle aste (e alle chiusure nelle uscite forzate o di società sparite, dove non è contato).
17. Il numero «giorni efficaci mai sopra i veri» e gli anni col guadagno composto (conto meno interessi composti) si riportano accanto
    all'esame.

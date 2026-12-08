# Taratura T15: la prova 15 rifatta con il banco — cosa ci si aspetta

Scritto l'8 dicembre 2026 **prima del calcolo sui prezzi veri** (nessun calcolo sui prezzi veri in locale: lo fa il lavoro di GitHub).
Il codice: `prove/banco_lotto0_taratura.py` (il segnale `calma`, i ponti, il testo); i test: `tests/test_banco_lotto0_taratura.py`.

## Perché

Il banco di prova (`banco.py`, regole `BANCO.md`) ha bocciato 18 idee su 18 e il proprietario sospetta che sia rotto. Per controllarlo si
rifà con il banco una prova già calcolata con il suo programma: la **prova 15 sullo SPY** («più investiti quando il mercato è calmo, meno
quando è agitato», `P015_calma_e_agitazione.md`, `p015.py`, `P015_risultati.md`), che dava uno Sharpe con i costi di **0,95 contro 0,93**
del tenere lo SPY (0,947 e 0,928 nella revisione, `REVISIONE_P015.md`).

## T15 non è un'idea

* **Non entra nel conto delle prove**: famiglia «taratura»; le sue serie restano in memoria per l'esame e **non si salvano** in `serie/`;
  l'esito del banco su T15 non conta. Il risultato va in `banco/T15_risultati.md`.
* **Come si lancia**: lavoro di GitHub «azioni-ricerca» con **`prova=p015t`** (`python -m stock.prove.p015t`: il nome passa il controllo
  del lavoro, `pNNN` più una lettera). **Non con `banco-T15`**: il lavoro accetta solo `banco-Ixxx`, e `banco.py --idea T15` senza
  `--finta` si ferma (T15 non è un codice della coda e non ha una scheda `SCHEDA_T15.md`); anche se partisse, salverebbe le serie in
  `serie/`. `banco.py` non è stato toccato.
* In locale, solo dati finti: `python -m stock.prove.banco --idea T15 --finta` e `python -m stock.prove.p015t --finta`.

## Cosa è uguale alla prova 15

Il segnale, con gli stessi numeri (`strategia_calma` di `stock/strategie/tendenza.py`): alla chiusura dell'ultimo giorno di borsa di ogni
settimana (ISO) la deviazione standard annua dei rendimenti giornalieri delle ultime 21 sedute (22 chiusure rettificate dello SPY);
quota = 16% / agitazione, tagliata a 1,5; posizione voluta quota × 98% del conto; ordine a mercato all'apertura del giorno di borsa dopo,
azioni intere; nessun ordine se il cambio è sotto il 10% del conto. Il capitale (100.000), le commissioni (Interactive Brokers «fisso»),
i dividendi nel simulatore, il conto dei rendimenti dalla prima esecuzione e lo Sharpe sui rendimenti grezzi (media su deviazione dei
rendimenti giornalieri × √252, `p035.sr`) sono gli stessi. I test controllano su dati finti che nei giorni in cui la prova 15 decide il
banco legge la stessa quota (lo stesso prodotto, alle azioni intere su un conto di mille miliardi) e che cambiare i dati dopo la decisione
non cambia niente.

## Cosa è diverso, e quanto può pesare

Le stime qui sotto sono **a tavolino, non calcoli**; i «ponti» le misurano nello stesso lavoro di GitHub (sezione dopo).

| # | Differenza | Prova 15 | Banco (T15) | Effetto atteso | Dove si misura |
|---|---|---|---|---|---|
| 1 | **La leva** (la più grande) | quota × 98% fino al 147%, in media il 114% (revisione) | tagliata al 98% (le «quote oltre il 98% ridotte» si contano: attese circa 280-340 decisioni su circa 469, le settimane con l'agitazione sotto il 16%, stima) | Sharpe grezzo da 0,95 a circa **0,91 (fra 0,85 e 0,97)**. Il vantaggio della prova 15 veniva per metà dalla leva negli anni calmi (revisione, punto 2), che il banco toglie; con la leva sparisce anche l'interesse del 6% (la revisione: circa −0,015 di Sharpe per punto di interesse) | da A a C |
| 2 | **I costi dello SPY** | scarto misurato: 0,185 + 0,5 punti base a ordine | quelli dei titoli non misurati: **5 + 2 punti base a ordine, dieci volte tanto** (`p011.costi_per` legge solo `ESITO_CONTROLLI_UNIVERSO.md`, dove lo SPY non c'è; lo scarto dello SPY, 0,37 punti base, è in `ESITO_CONTROLLI.md`) | per T15 poco: circa 40-90 ordini di un quinto del conto, circa −0,01 di Sharpe. **Per le idee che comprano e vendono lo SPY ogni giorno o ogni notte pesa molto di più** (vedi sotto) | da C a B |
| 3 | **Il periodo** | prezzi dal 2016: prima esecuzione l'8 febbraio 2016 | prezzi dal novembre 2015: prima decisione l'8 gennaio, esecuzione l'11 gennaio 2016 | quattro settimane in più, in un mese di calo: qualche centesimo in giù sia per T15 sia per lo SPY (−0,01/−0,03, stima) | da C a B; la colonna «dall'8 feb 2016» |
| 4 | **I contanti** | a zero | al tasso dei buoni (DTB3), sulla parte in contanti: almeno il 2%, in media forse il 10-15% | +0,01/+0,02 di Sharpe grezzo (circa il 2% l'anno di tasso medio 2016-2024, a memoria, sul 10-15% del conto) | da «contanti a zero» a «al tasso» |
| 5 | **La soglia del 10%** | il valore delle azioni intere da scambiare almeno il 10% del conto | le quote (in mano, voluta) lontane strettamente più di 10 punti | dicono cose diverse solo entro il valore di un'azione dal 10% (lo SPY fra 190 e 590 dollari su un conto di 100-250 mila: 0,1-0,4 punti); da lì i due conti vanno per strade vicine. Sui dati finti con lo SPY a 200 dollari: 44 ordini uguali su 86, Sharpe 0,814 contro 0,827; con un'azione da 2 dollari ordini e conto identici. Atteso sui prezzi veri: **B e T15 a contanti zero entro ±0,03**, il primo ordine diverso al bordo della soglia | B contro T15 (la riga del confronto dice se il primo giorno diverso è al bordo) |
| 6 | Senza il segnale | nessun ordine | fuori (vende tutto) | con i prezzi veri non succede (la storia dal novembre 2015 basta): atteso «senza il segnale 0» | righe dei dati |
| 7 | La chiusura del 31 dicembre 2024 | nessuna | con i costi d'uscita | meno di 0,001 di Sharpe | — |
| 8 | I prezzi | Alpaca `1Day_raw` | Alpaca `1Day_allora` (il simbolo di allora) | per lo SPY le stesse barre: nessuno | A |
| 9 | **L'esame** | Sharpe grezzo; Sharpe corretto con 25 serie (soglia 0,95); 32 trimestri | oltre i contanti; Sharpe corretto con circa 196 serie (le 194 di oggi più le due di T15 in memoria; soglia 0,80); i trimestri dal 2016 oltre i contanti (35-36) | lo Sharpe oltre i contanti è circa 0,10-0,14 sotto quello grezzo (lo SPY: circa 0,81-0,82 sui giorni della prova 15, stima della revisione); i due Sharpe corretti **non si confrontano** | — |

## I numeri da confrontare (`banco/T15_risultati.md`, sezione «La taratura: la prova 15 rifatta»)

| Riga | Atteso (Sharpe grezzo con i costi; SPY sugli stessi giorni; ordini) | Se non torna |
|---|---|---|
| **A**. Il codice della prova 15 com'era sugli stessi prezzi (leva 1,5, interesse 6%, prezzi e calendario dal 2016, i suoi costi) | **0,95** (costi doppi 0,85); SPY **0,93**; **126 ordini (59 vendite)**; guadagni +282,9% / +236,3% / +194,9%; perdita massima −24,2%; dal 2016-02-08. Tolleranza ±0,01 di Sharpe, ±2 ordini | sono cambiati i prezzi di Alpaca o il codice: va capito **prima** di tutto il resto |
| **C**. Come A senza leva (quota al massimo 1) | circa **0,91** (0,85-0,97); SPY 0,93; circa 40-90 ordini; perdita massima fra −14% e −22% | è la misura della differenza 1: nessun allarme, è un numero nuovo |
| **B**. Il codice della prova 15 senza leva con il calendario, i prezzi, i costi e la chiusura finale del banco | C fra −0,03 e +0,01; SPY 0,90-0,93 (il gennaio 2016 in più) | — |
| **T15 nel banco, contanti a zero** | **B ± 0,03**; il primo ordine diverso «al bordo della soglia» | oltre ±0,03, o «NON al bordo», o «senza il segnale» sopra zero: **il banco ha un errore**, da cercare |
| T15 nel banco, contanti al tasso | contanti a zero +0,01/+0,02 | — |
| T15 nel banco, oltre i contanti (l'esame) | contanti al tasso −0,10/−0,14; lo SPY oltre i contanti sugli stessi giorni circa 0,78-0,82 | — |
| L'esito del banco su T15 | **bocciata**, quasi certo: lo Sharpe corretto resta sotto 0,80 (la prova 15 stessa aveva 0,67 contro 0,95, con molte meno serie nel conto) e la condizione 1 (battere lo SPY oltre i contanti) è un testa o croce | non conta: anche la prova 15 era bocciata |

## Come si legge

* **Il banco fa i conti giusti** se A ritrova la prova 15 pubblicata e T15 a contanti zero ritrova B (lo stesso segnale sugli stessi
  prezzi, con gli stessi costi). Le differenze fra le righe sono quelle volute dalle regole, e la tabella dice quanto pesa ognuna.
* **Una bocciatura di T15 non vuol dire che il banco è rotto**: la prova 15 fu bocciata anche dal suo programma. Vuol dire quanto
  costano, su una strategia nota, le regole del banco (niente leva, costi dei titoli non misurati, esame oltre i contanti, conto di oggi).
* **Da guardare a parte, anche se T15 torna**: i costi dello SPY (differenza 2). Il banco fa pagare allo SPY 7 punti base a ordine,
  mentre lo scarto misurato è 0,37 punti base (metà 0,185) e la regola di `BANCO.md` dice «metà della mediana dello scarto misurato più
  0,5 punti base **dove c'è**» (la precisazione dell'8 dicembre scrive già «per lo SPY 5 punti base più 2»: è quello che il programma
  fa, ma lo scarto dello SPY è misurato, in `ESITO_CONTROLLI.md`, che `p011.costi_per` non legge). Per T15 vale poco; per un'idea che
  compra e vende lo SPY ogni notte (la I9, non ancora calcolata: due ordini a notte) fa circa 14 punti base al giorno invece di 1,4, cioè
  circa 30 punti percentuali l'anno di costi in più (stima a tavolino). La I104 (lo SPY dentro o fuori ogni giorno) passava da 0,07 senza
  costi a −0,10 con i costi del banco: con lo scarto misurato la caduta sarebbe circa un decimo (stima), e 0,07 resta comunque lontano
  da 0,78 dello SPY. Se sia la regola voluta o un difetto lo decide la sessione principale con il proprietario; le idee che comprano o
  vendono lo SPY (forma B, e la copertura della forma C) andrebbero rilette con questo in mente.

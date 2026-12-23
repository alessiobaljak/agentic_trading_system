# Prova 154: contro i soldi che entrano ed escono dai fondi quotati (creazioni e riscatti), sopra uno SPY sempre intero. Regole scritte prima, 23 dicembre 2026

## Perché (meccanismo)
Quando molti comprano un fondo quotato per fretta (non perché sanno qualcosa), il suo prezzo e quello dei titoli che contiene vengono spinti in su; gli
operatori autorizzati creano quote nuove e le vendono. Il numero di quote in circolazione, pubblico ogni giorno, mostra quella spinta, che poi rientra.
Chi perde: chi ha inseguito il fondo di moda. Studio: Brown, Davies e Ringgenberg, «ETF Arbitrage, Non-Fundamental Demand, and Return Predictability»,
*Review of Finance* 25 (2021), 937-972 (versione per il convegno AEA 2018: `https://www.aeaweb.org/conference/2018/preliminary/paper/HGzHsdRe`, letta in
parte): 2007-2016, fondi ordinati ogni mese per creazioni nette; il decimo con più riscatti rende il mese dopo da 83 a 199 punti base più del decimo con
più creazioni. Il loro campione ha anche fondi a leva, obbligazioni e materie prime: noi usiamo solo fondi azionari SPDR, quindi ci aspettiamo molto meno.
**Date**: campione fino a dicembre 2016, studio pubblico da fine 2016 [Probabile: data della prima versione da verificare]. Il 2016 conta come **già visto**; 2017-2024 è fuori campione.
**Nel registro non c'è** (cercati «Ringgenberg», «shares outstanding», «quote in circolazione», «creazioni», 43, 51, 62, 68): la 51 e la 62 sono vendite allo scoperto, la 68 il ribilancio dei fondi a leva in giornata.
**Dato mai usato nella ricerca.** Stima nostra: se regge, +2 punti l'anno sopra lo SPY; probabilità 0,25; guadagno atteso circa 0,5.

## Dati (controllati il 23 dicembre: scaricabili gratis, nessun rendimento guardato)
* Quote in circolazione e valore per quota di ogni giorno, da State Street: `https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-<simbolo minuscolo>.xlsx`
  (intestazione alla quarta riga: `Date, NAV, Shares Outstanding, Total Net Assets`; righe di note in fondo da scartare; User-Agent «ricerca-azioni contatto@example.com»).
  Si taglia al 31/12/2024 **prima** di salvare (`vault.py`); si salva la data dello scarico.
* Lista fissata ora (57 fondi, tutti provati: rispondono): XLB XLE XLF XLI XLK XLP XLU XLV XLY XLRE XLC XAR XBI XES XHB XHE XHS XME XOP XPH XRT XSD XSW XTL XTN KBE KIE KRE XITK XNTK DIA MDY SPLG SPMD SPSM SPTM SPYG SPYV SPYD SDY MDYG MDYV SLYG SLYV SPDW SPEM GXC FEZ DWX WDIV GNR GII RWR RWX RWO CWI.
  SPY è escluso dal segnale (è la base). Se un file non si scarica più, il fondo si esclude e lo si scrive; nessun sostituto.
* Le quote di State Street **non sono rettificate** per i frazionamenti (visto su SPSM, 3 a 1, 2017): si rettificano con `yfinance` `Ticker.splits`. Controllo: dopo la rettifica, ogni salto giornaliero delle quote oltre il 50% si elenca in `VERIFICA.md` e si confronta col salto del valore per quota.
* Il file è quello di oggi: il fornitore può avere corretto il passato (trappola 44). In avanti il paper salva una copia al giorno.
* Prezzi: Yahoo rettificati (dividendi dentro; chi è corto li paga), `dati_comuni.giornalieri_yahoo` dal 2014; SPY e SSO; contanti `ricerca/contanti.py`.

## Segnale (ogni fine mese)
`T0` = ultimo giorno di borsa del mese m; `P(m)` = penultimo. Ammessi: almeno 252 giorni di storia delle quote prima di `P(m)`; patrimonio (`NAV × quote` a `P(m)`) almeno 50 milioni (filtro dello studio); mediana del valore scambiato al giorno nei 63 giorni fino a `T0` almeno 5 milioni di dollari.
`F = quote rettificate a P(m) / quote rettificate a P(m−1) − 1` (se manca il giorno, l'ultimo valore precedente). Si ordinano gli ammessi per `F`; `n` = 20% degli ammessi arrotondato, minimo 5. **Lunghi**: gli `n` con `F` più basso (riscatti); **corti**: gli `n` con `F` più alto (creazioni). Parità: ordine alfabetico. Pesi uguali nel lato.
Ordini all'asta di chiusura di `T0` (le quote di `P(m)` sono pubbliche da prima), tenuti fino alla chiusura del `T0` dopo; nessun ribilancio nel mese.

## Varianti (6)
| V | Conto |
|---|---|
| **V1 (fissata ora)** | 50% in SSO (cioè SPY al 100%) + 50% fondi lunghi + 50% fondi corti; nessun debito, il ricavato dei corti non rende |
| V2 | SPY 100% + 50% lunghi (a debito) + 50% corti |
| V3 | solo la coppia, 100% lunghi e 100% corti, contro i contanti (misura dell'effetto, non si giudica contro lo SPY) |
| V4 | senza corti: SPY 50% + 50% fondi lunghi |
| V5 | come V1 ma ogni settimana (flusso degli ultimi 5 giorni fino al penultimo giorno della settimana, ordini alla chiusura dell'ultimo) |
| V6 | controllo: come V1 con il flusso vecchio di 12 mesi |

Corti: solo fondi che oggi Alpaca segna prestabili (`/v2/assets`, `easy_to_borrow`); gli altri escono dal lato corto senza sostituto in peso (il lato si ripartisce fra i rimasti), dichiarato.

## Costi
SPY 0,02% per lato; SSO e tutti i fondi 0,05% (accanto, senza giudicare, 0,02%); tassa SEC e FINRA; prestito dei corti 3% l'anno; debito 6,75% l'anno su 360 giorni, solo sui lunghi oltre il 100% del conto (il ricavato dei corti non lo riduce). Margine controllato ogni giorno come in `README.md`. Leva di notte mai oltre 2 volte.

## Periodo, esame, lettura, consegne
* Rendimenti dal primo giorno di borsa del 2016 al 31/12/2024. Esame `ricerca/prova_001/esame.py` con `contanti=` sul 2016-2024 (contro lo SPY tenuto) e, con lo stesso codice, sul **2017-2024** (fuori campione, è quello che decide la lettura). Accanto il criterio del proprietario (rendimento sul conto sopra lo SPY E discesa non peggiore). N come da `esame.py` in vigore.
* **Lettura fissata ora**: interessante solo se, sul 2017-2024, V1 passa il criterio del proprietario, V3 (coppia, dopo i costi e il prestito) ha rendimento sopra i contanti positivo, e V1 rende più di V6. In quel caso va al revisore; il periodo chiuso si apre solo per V1 e solo se lo decide la sessione principale. Se vince un'altra variante, non si promuove.
* Accanto, senza giudicare: lato lungo e lato corto separati; per anno; beta e correlazione con lo SPY (anche nei giorni sotto −2%); 1.000 sorteggi a caso dei due gruppi (seme 154) con lo stesso `n`; V1 con ordini alla chiusura del giorno dopo; quota dei corti non prestabili; 2007-2015 (campione degli autori, fondi disponibili allora).
* **Cosa può sbagliare** (in cima al rapporto): fondi scelti fra quelli vivi oggi; prestabilità di oggi; quote registrate un giorno dopo da alcuni fondi (il ritardo di un giorno lo copre solo in parte).
* Consegne: `scarica.py`, `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md` (max 25 righe), `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), prove automatiche (nessun dato dal 2025; segnale senza il giorno `T0`; frazionamento non scambiato per flusso). Nessuna serie dal 2025.

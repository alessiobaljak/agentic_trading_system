# Prova 230: azioni collegate da proprietari comuni (13F), comprate quando le collegate sono scese
Scritta il 30 dicembre 2026 dallo scout, prima di ogni rendimento. Conto di partenza 10.000 $.

## Perché dovrebbe funzionare
Due azioni possedute dagli stessi grandi gestori vengono comprate e vendute insieme: chi ha riscatti o deve ridurre il rischio vende quello che ha, non quello che vale meno. La spinta non viene
da notizie sulla società e rientra. Chi paga: il gestore costretto a vendere. Fonte: Antón e Polk, «Connected Stocks», Journal of Finance 69(3), 2014 (campione 1990-2008, fondi comuni:
circa 9% l'anno prima dei costi, comprando le collegate scese e vendendo le salite; numero preso da riassunti, non dal testo intero); Coval e Stafford, 2007 (vendite forzate dei fondi).
Cautele scritte prima: lo studio è vecchio, usa i fondi comuni (qui i 13F, più grezzi), e il guadagno stava anche nel lato corto.
Domanda diversa dalle parenti: azioni 48 (13F come scelta dei titoli migliori), 214 (legame per sede), 187 (legame per testo), 82 e 91 (settore). Qui il legame è **chi possiede**.

## Dati (gratuiti)
* SEC, «Form 13F Data Sets» (`sec.gov/data-research/sec-markets-data/form-13f-data-sets`): 55 archivi dal secondo trimestre 2013 al 2026, controllato il 30/12/2026 (circa 2-110 MB l'uno).
  Si usa solo il deposito originale con `FILING_DATE` non oltre l'ultima seduta del mese (l'eventuale correzione solo dalla sua data). Dal 2023 il campo del valore è in dollari, prima in
  migliaia: si controlla e si scrive in `AMBIGUITA.md`. Si scartano opzioni (`PUTCALL` pieno) e righe non in azioni (`SSHPRNAMTTYPE` diverso da SH).
* Da codice del titolo (CUSIP) a simbolo del giorno: file «fails to deliver» della SEC (CUSIP e simbolo, per mese), come fa il codice della prova 144; società della serie con `ricerca/legame.py`.
* Prezzi: barre giornaliere Alpaca dal 2016 con `asof`, `rettifiche.correggi()`, barre a volume zero buttate, universo da `simboli.simboli_noti()`; rendimento totale dello SPY da Yahoo.
* SEC: User-Agent `ricerca-azioni contatto@example.com`, al massimo 2 richieste al secondo.
* **Controllo prima di ogni rendimento**: in ogni mese almeno il 90% del valore scambiato dell'universo ha un CUSIP abbinato e almeno 100 gestori utili; altrimenti ci si ferma.

## Universo e legame
* Ogni fine mese: le 500 azioni ordinarie americane con più scambi in dollari nei 63 giorni prima, prezzo almeno 5 $, niente fondi quotati.
* «Gestori utili»: quelli che nell'ultimo deposito noto hanno fra 20 e 200 titoli dell'universo (fuori i fondi a indice e i giganti).
* Forza del legame fra i e j: somma, sui gestori utili che hanno tutti e due, di (valore di i + valore di j), divisa per (valore totale di i + valore totale di j fra tutti i gestori utili).
  Si escludono le coppie con lo stesso codice di settore SIC a due cifre.
* Paniere delle collegate di i: le 30 con legame più forte, pesate per il legame.

## Segnale (noto alla chiusura dell'ultima seduta del mese)
r = rendimento del titolo nel mese (ultime 21 sedute, chiusura della penultima seduta compresa nel dato: il prezzo usato è quello delle 15:45), c = rendimento pesato del paniere nello stesso periodo.

## Versioni (tre, tutte riportate; **fissata la A**)
* **A**: fra il terzo di titoli con r più basso, i 50 con c più basso. Si comprano in parti uguali con il 100% del conto (al posto dello SPY), senza debito. Cambio una volta al mese.
* **B**: SPY 100% sempre, più lungo il gruppo di A con il 50% e corto con il 50% i 50 titoli con c più alto fra il terzo con r più alto.
* **C**: come A, ma il legame conta solo i gestori utili «in vendita»: nell'ultimo trimestre noto le loro quote nei titoli dell'universo, valutate ai prezzi di prima, sono scese di almeno il 10%.

## Esecuzione e spese
Entrata e uscita all'asta di chiusura del primo giorno di borsa del mese dopo il segnale. Spese di `stock/README.md`: scarto 0 nelle aste più 0,0043 $ per azione per lato; tasse SEC e FINRA sulle
vendite; in B corti con prestito 3% l'anno, dividendi pagati, margine e debito 6,75% l'anno sui lunghi oltre il 100%, quote intere allo scoperto (dire quante posizioni non si aprono con 10.000 $).
Interessi sui contanti come `contanti=`.

## Periodo
Sviluppo: gennaio 2016 - 31 dicembre 2024 (108 mesi; il primo segnale è fine gennaio 2016). Dal 2025 chiuso (`stock/VAULT.md`).

## Lettura (scritta prima; serve tutto, sulla versione A)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni, discesa più grande non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra quello dello SPY; serie differenza con lo sconto per le sole 3 versioni).
3. Segnale rimescolato: 100 giri in cui ogni titolo riceve il paniere di collegate di un altro titolo estratto a caso dello stesso mese (stessi pesi). Il criterio 1 passa al massimo in 5 giri.
4. Esame intero con `prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`) e `ricerca/giudizio.py`: al massimo un anno 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto, solo informazione: la stessa A con c sostituito da r del titolo (la semplice inversione di un mese).
**2025-2026** (una volta, dopo il PASS del revisore, stesso codice): la versione fissata rende più dello SPY con discesa non superiore.
**La farebbe fallire**: il guadagno uguale a quello dei panieri rimescolati (è solo inversione di un mese); il peso di titoli piccoli e agitati che scendono più dello SPY nei crolli; i 13F vecchi di 45-135 giorni.

## Si consegna
`AMBIGUITA.md`, `RISULTATI.md`, `varianti.csv`, serie giornaliere, controllo dei dati (quota abbinata e gestori utili per mese). Dati in `ricerca/dati/p230/`, gli archivi 13F si cancellano dopo l'estrazione.

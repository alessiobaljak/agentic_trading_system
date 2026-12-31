# Prova 270: i settori clienti e fornitori arrivano in ritardo (regole scritte prima di ogni rendimento, 31 dicembre 2026)

## Perché dovrebbe funzionare e la fonte
Chi studia un settore guarda poco i settori che comprano da lui o gli vendono: una notizia sul cliente arriva nel prezzo del fornitore con
settimane di ritardo. Perde chi scambia il proprio settore senza guardare la filiera.
Fonte: Lior Menzly e Oguzhan Ozbas, «Market Segmentation and Cross-Predictability of Returns», Journal of Finance 65 (2010), pagine
1555-1580 (https://ideas.repec.org/a/bla/jfinan/v65y2010i4p1555-1580.html). È un risultato vecchio, pubblicato: va atteso più debole.

## Dato e disponibilità
* Tavole di impiego della BEA, riepilogo annuale 1997-2023:
  `https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip`, file
  `Use_Tables_Supply-Use_Framework_1997-2023_Summary.xlsx` (gratis, scaricato il 31/12/2026, 20 MB).
* Per le decisioni dell'anno A si usa la tavola dell'anno A−2 (pubblicata di sicuro). Le tavole sono quelle riviste di oggi: lo si scrive.
* Prezzi dei fondi: Yahoo (rettificati per il segnale) e apertura per l'esecuzione; i 24 fondi qui sotto hanno tutti i giorni 2015-2024.
  Si tagliano al 31/12/2024.

## Universo e tabella fondo-settore (fissa, codici BEA del riepilogo)
MOO 111CA; XOP 211; XME 212, 331; OIH 213; XLU 22; ITB 23, 321; SMH 334; XLI 332, 333, 335; CARZ 3361MV; ITA 3364OT; PBJ 311FT;
XLB 322, 325, 326, 327; XLE 324; XRT 441, 445, 452, 4A0; IYT 481, 482, 483, 484, 485, 486, 487OS, 493; IGV 511; IYZ 513; XLK 514, 5415;
KBE 521CI; IAI 523; KIE 524; IYR HS, ORE; IHF 621, 622, 623; PEJ 713, 721, 722.
Ogni altro settore della tavola (e la pubblica amministrazione, la domanda finale, le importazioni) si ignora e i pesi si rifanno sul resto.

## Segnale (noto alla chiusura dell'ultimo giorno del mese)
Per il fondo k: quota delle **vendite** dei suoi settori che va a ciascun altro fondo (i clienti) e quota dei suoi **acquisti** che viene da
ciascun altro fondo (i fornitori), dalla tavola; i flussi dentro lo stesso fondo si tolgono. Più settori nello stesso fondo: si sommano i
dollari prima di fare le quote. Segnale clienti = media pesata del rendimento totale del mese appena chiuso dei fondi clienti; segnale
fornitori = idem; **segnale = media dei due**.

## Entrata, uscita, quote, spese
Asta di apertura del primo giorno del mese seguente, tenuta un mese, pesi uguali. Conto di 10.000 $. Spese di `stock/README.md`: commissione
0, tasse sulle vendite, 0,0043 $ per azione per lato, dividendi, debito al 6,75% oltre il 100%, corti con prestito 3% (accanto, prestito
zero, informazione), quote intere allo scoperto, margini. Prima decisione 31 dicembre 2015.

## Le versioni (tre, scritte prima)
* **V1, fissata**: i 5 fondi col segnale più alto, 100% del conto.
* **V2**: SPY 100% più i 5 col segnale più alto comprati (50%) e i 5 col più basso venduti allo scoperto (50%).
* **V3**: come V1 con il solo segnale clienti.

## La lettura scritta prima (V1; le altre si riportano)
1. Più dello SPY degli stessi giorni con discesa peggiore non superiore (2016-2024).
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY; serie differenza con lo sconto per 3 versioni), con
   `prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Rende anche più dei 24 fondi a pesi uguali, stesse spese.
4. Segnale rimescolato: 200 giri con i segnali scambiati a caso fra i fondi ogni mese; il criterio del punto 1 passa al massimo in 10.
5. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.
Si riporta accanto, solo come informazione, la stessa regola con il rendimento proprio del fondo al posto del segnale.

## Il 2025-2026
Solo dopo 1-5 e il PASS del revisore, stesso codice (tavole A−2). Passa se rende più dello SPY con discesa non superiore.

## Cosa la farebbe fallire
Effetto svanito dopo il 2010; fondi troppo larghi per settori della tavola; il guadagno è solo tecnologia contro il resto.

## Stima prima del calcolo (un giudizio, non un numero misurato)
Se riesce: da 2 a 4 punti l'anno sopra lo SPY. Probabilità che passi tutto: circa 3 su 100.

## Parenti (solo nomi)
«Tendenza fra settori» (11), «i settori che anticipano il mercato» (82), «il fornitore segue in ritardo il suo grande cliente» (246),
«le azioni legate dagli stessi analisti» (269). Domanda diversa: fra settori, con i legami veri della filiera presi dalla tavola BEA, che
nel registro non compare (nessuna idea per Menzly, Ozbas, «input-output», BEA, «filiera»).

## Cosa si consegna
`AMBIGUITA.md` prima dei rendimenti, la tabella dei pesi dell'anno 2016 e 2024, `varianti.csv` (3 righe), la tabella contro SPY e fondi a
pesi uguali, ogni punto con il suo numero, l'esame intero.

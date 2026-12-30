# Prova 256: ambiguità chiuse prima di ogni rendimento

Scritto il 30 dicembre 2026 alle 21:23 UTC (orologio della macchina), dopo lo scarico e il controllo dei dati e il conteggio dei segnali, **prima di calcolare qualunque rendimento della regola**.

## Controllo dei dati (file `controllo_dati.json`, `segnali_per_anno.csv`)
13 fondi, Yahoo, 1999 - 31/12/2024: nessun giorno doppio, mancante o in più rispetto al calendario dello SPY, nessun vuoto, massimo e minimo coerenti con apertura e chiusura. Massimo = minimo in due soli giorni del 1999 (XLB, XLI;
quello di XLI ha volume zero), fuori dai periodi usati. SPY del file comune `dati/SPY.csv` uguale allo scarico (scarto massimo del rendimento 0,000002). Esito: controlli passati.

## Letture scelte
1. **Prezzo vero di allora (frazionamenti)**. Yahoo dà prezzi già corretti. Dentro il periodo si usano i frazionamenti che Yahoo riporta (QQQ 2:1 nel 2000, IWM 2:1 nel 2005, XLF 1,231 nel 2016, scorporo di XLRE). **XLB, XLE, XLK, XLU, XLY** hanno
   un frazionamento 2:1 successivo al 2024 (dicembre 2025): Yahoo non lo riporta nella finestra chiesta e la scheda del titolo non lo dà. Il rapporto 2 viene **dalle conoscenze del ricercatore, non verificato su una fonte**; lo rende plausibile il livello
   scaricato (XLK 116 a fine 2024, cioè metà del prezzo noto di allora). Nessun prezzo del 2025 è stato chiesto. Tocca solo il numero di quote intere e la tassa FINRA, non l'IBS né i rendimenti.
2. **Costo delle aste**: `stock/README.md` (sezione «I dati») scrive che chi usa le aste conta anche 0,0043 $ per azione per lato. Le regole non lo nominano, ma questa strategia entra all'apertura ed esce alla chiusura: **si conta** (versione più severa),
   per la variante e per l'originale.
3. **Quote**: parte intera di (valore del conto alla chiusura di t × leva / 2) / prezzo vero di apertura di t+1.
4. **Rendimento**: valore della posizione alla chiusura u = quote × apertura vera di t+1 × AdjClose(u) / AdjOpen(t+1), con AdjOpen = Open × AdjClose / Close.
5. **Posti**: un fondo tenuto all'apertura di t+1 (anche se si vende quella sera) non si ricompra e il suo segnale si perde; il posto va al candidato dopo. Un fondo venduto alla chiusura di t con segnale in t si può ricomprare all'apertura di t+1.
6. **Originale**: QQQ, un posto solo, compra valore del conto × leva (1,5, e 1 accanto), stesse spese, contanti, margine.
7. **Interessi sui contanti**: il giorno d, tasso di `contanti.py` × contanti rimasti dopo gli acquisti dell'apertura di d (i soldi di una vendita rendono dal giorno dopo).
8. **Debito**: dopo le vendite della chiusura di d, parte delle posizioni ancora aperte oltre il valore del conto × 6,75% × giorni di calendario fino alla seduta dopo / 360, addebitata quel giorno.
9. **Periodo**: segnali dal 4 gennaio 2016; le posizioni ancora aperte il 31 dicembre 2024 si chiudono a quella chiusura, con le spese. 2000-2015 (solo informazione): conto a parte da 10.000 $ dal 3 gennaio 2000.
10. **Contanti 2000-2005** (solo informazione): `contanti.py` parte dal 2006; per il periodo 2000-2015 si scarica FRED DTB3 2000-2015 in `dati/p256/`. L'esame 2016-2024 usa `contanti.py`.
11. **SPY**: rendimento totale da `dati/SPY.csv`, stessi giorni (il primo è dal 31/12/2015 al 4/1/2016), senza spese.
12. **Rendimento e discesa** delle condizioni 1 e 2: del conto intero (interessi compresi), composto con 252 giorni l'anno come in `esame.py`; Sharpe e prove statistiche oltre i contanti.
13. **Condizione 3**: (a) `probabilita_di_battere_lo_spy` di `esame(V0, SPY, contanti, sharpe delle 3 versioni, 3)`; (b) probabilità con lo sconto di `esame(versione − SPY, sharpe delle 3 serie differenza, 3)`. Tutte e due almeno 0,80.
14. **Rimescolato**: per fondo e anno si estrae, senza ripetizioni, lo stesso numero di giorni fra quelli con IBS definito; quando i candidati sono più dei posti, l'ordine è a caso; un solo generatore, seme 256.
15. **Anni col composto in perdita**: per anno, guadagno composto del conto meno guadagno composto dei soli contanti; accanto si riporta anche il composto dei rendimenti giornalieri oltre i contanti (quello di `esame.py`).
16. **Registro**: il brief vieta di leggere la storia di git; non si controlla il commit delle regole e la colonna commit lo scrive.

## Dove sta ogni costo di `stock/README.md` (file `prova.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna riga di costo |
| Scarto 0,02% per lato (0,05% accanto) | `SCARTO`, applicato al valore comprato e venduto in `simula` |
| Tassa SEC 20,60 $ per milione venduto | `SEC`, in `costo_vendita` |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `FINRA`, `FINRA_MAX`, in `costo_vendita` (lo 0,000003 $ del registro degli scambi non si conta: il README tiene il valore vecchio) |
| Aste 0,0043 $ per azione per lato | `ASTA`, all'acquisto e in `costo_vendita` |
| Dividendi | dentro AdjClose / AdjOpen |
| Debito 6,75% su 360 | `TASSO_DEBITO`, in `simula` |
| Margine 30% sui fondi, chiusura forzata | `MARGINE`, in `simula` |
| Interessi sui contanti | `contanti.py`, in `simula` e nell'esame |
| Prestito titoli, dividendi dei corti, margine dei corti, debito con gamba corta | non servono: nessuna vendita allo scoperto |
| Base 10.000 $ | `BASE` |

## Aggiunta delle 21:27 UTC circa (dopo il primo lancio: l'esame 2016-2024 era già calcolato e registrato)
17. Lo scarico da FRED dei contanti 2000-2005 è stato fermato dal collegamento in uscita (la macchina non raggiunge fred.stlouisfed.org). Non si ritenta in altro modo. Nel 2000-2015 (solo informazione, fuori dall'esame) si usa
    `contanti.py`, che parte dal 2006: **dal 2000 al 2005 i contanti rendono zero**. Nessun effetto sul 2016-2024. Il secondo lancio non riscrive le righe già registrate: controlla che i numeri siano identici.

# Prova 43: il decadimento dei fondi con leva, venduti allo scoperto in coppia (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Un fondo che promette 3 volte il rendimento **di ogni giorno** (TQQQ, UPRO, SOXL) o l'opposto (SQQQ, SPXU, SOXS) deve ricomprare o rivendere ogni sera
in direzione del mercato: sui mesi, per pura matematica, rende **meno** della leva promessa quando la borsa è mossa (il «decadimento»: circa
(L² − L)/2 volte la varianza all'anno per il fondo lungo, (L² + |L|)/2 per l'inverso; con 22% di volatilità e L = 3 circa 15% e 30% l'anno: stima nostra, da misurare).
Chi perde dall'altra parte: i piccoli risparmiatori che comprano la leva per mesi pensando di avere «3 volte il mercato», e i fondi stessi che pagano
costi di rifacimento. Vendendo allo scoperto **insieme** il lungo e l'inverso, in uguale valore e rifatti ogni mese, la direzione del mercato quasi si
annulla e resta il decadimento di entrambi: guadagna **anche quando la borsa scende** (più volatilità = più decadimento).
Fonti: Cheng e Madhavan 2009, «The Dynamics of Leveraged and Inverse Exchange-Traded Funds», *Journal of Investment Management* 7(4); Avellaneda e Zhang 2010,
«Path-Dependence of Leveraged ETF Returns», *SIAM Journal on Financial Mathematics* 1; Jarrow 2010, «Understanding the Risk of Leveraged ETFs», *Finance
Research Letters* 7; video «The Truth About Volatility Decay» (https://www.youtube.com/watch?v=Ct0CzFIysww, autore e data da verificare: spiega solo il
meccanismo; nessun guadagno dichiarato conta).
**Cercato nel registro** (leva, SPXL, TQQQ, SQQQ, decadimento, coppia, Cheng, Avellaneda): nessuna prova (la 28 usa miscele senza leva, le 34-42 il VIX; qui strumento e
meccanismo sono diversi). Famiglia nuova: **decadimento dei fondi con leva**.

## Dati
Yahoo, prezzi giornalieri **aggiustati** (rendimento totale; ogni fondo da solo, mai mescolato con numeri di azioni: lezione prova 23): coppie
(TQQQ, SQQQ), (UPRO, SPXU), (SOXL, SOXS), (TNA, TZA). Controllo accanto con Alpaca 2016-2024 (`barre_alpaca`, aggiustamento `all`). Stessi giorni per ogni coppia: si parte dal
primo giorno in cui esistono entrambi. SPY da `ricerca/dati/SPY.csv` per il confronto. Periodo **dal primo giorno comune (2010-2011) al 31 dicembre 2024** (`vault.py`). Se un fondo ha un buco
o chiude, la coppia si ferma e si dice.

## Regole
* Ribilancio **mensile** (o trimestrale) all'**asta di chiusura dell'ultimo giorno di borsa** del periodo (segnale: nessuno, solo calendario).
  Venduti allo scoperto i due fondi **in uguale valore**, ognuno metà del capitale (lordo 1,0; liquidi di vendita a interesse zero: prudente). Tra un ribilancio e l'altro
  nessun ritocco (i valori si spostano: fa parte del risultato).
* Rendimento del mese = −0,5 × (prodotto dei rendimenti giornalieri del fondo A − 1) − 0,5 × (idem fondo B), poi costi.
* **Costi**: 0,05% per lato su ogni cambio di valore (fondi con leva: prudente, stima, non misurato); tassa SEC sulle vendite 20,60 $ per milione (`stock/README.md`);
  **prestito**: principale **5% l'anno** sul valore venduto (stima prudente: le prove 15 e 21 usavano 1,5-3% per azioni facili; i fondi inversi con leva sono spesso più cari), accanto 3% e 10%.
* Cambi di posizione all'anno: 12 ribilanci mensili (24 ordini) o 4 trimestrali (8 ordini). Mai sopra 24.

## Varianti (tutte e sole queste, 8)
4 coppie × 2 ribilanci (mensile, trimestrale). **Conti accanto, non varianti**: prestito 3% e 10%; lordo 0,5 invece di 1,0; i due fondi tenuti **lunghi** (per dire quanto vale il decadimento);
ogni fondo da solo corto (mostra la direzione); correlazione con lo SPY; i mesi peggiori (salti al rialzo di un inverso).

## L'esame
`ricerca/prova_001/esame.py`: batte lo SPY con probabilità ≥ 0,80 (strategia in pari: si guarda anche il guadagno per unità di rischio accanto), sconto **N = 8**,
ogni anno positivo, t robusto ≥ 3, discesa massima non oltre −35%. Si riportano il mese peggiore e gli anni 2011, 2015, 2018, 2020, 2022. Se un mese supera −25% la variante non passa,
qualunque Sharpe. Candidata → backtest-auditor (deve controllare le divisioni inverse di SQQQ e SPXU e la disponibilità del prestito) → periodo chiuso. **Dato mancante**: elenco dei fondi prestabili
con il loro costo sul conto demo Alpaca (da leggere dal conto prima del paper).

## Cosa si consegna
`prova.py`, `scarica.py`, `RISULTATI.md` (max 25 righe), `varianti.csv`, test del motore (rendimento del mese con un caso a mano).

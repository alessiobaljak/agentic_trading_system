# Prova 126: la rottura dei primi 5 minuti su QQQ, SPY e TQQQ (un solo strumento, un'operazione al giorno), con stop controllato sulle barre al minuto (regole scritte prima del calcolo, 21 dicembre 2026, scout)

**Dichiarazione.** Famiglia **«rottura dell'apertura»** (vicine 19, 37, 38, 89, 100, 124): non alza N (le azioni non hanno sconto per il numero delle prove, `stock/README.md` e decisione dell'11 dicembre). **Diversa dalla 89** (area di rumore sullo SPY e QQQ, stop su VWAP e banda: regola di Zarattini, Aziz e Barbon 2024) e dalla 37 (100 titoli, obiettivo 2R): qui la regola dello **studio del 2023**, mai provata: direzione dalla prima barra di 5 minuti, entrata subito dopo, stop corto in unità di ATR, uscita alla chiusura. **Diversa dalla 124** (venti titoli a volume anomalo con barre da 5 minuti): uno strumento solo, costo vero minimo, stop sulle barre al minuto. Il periodo chiuso non è stato visto per questa regola.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: serve un rendimento sul conto sopra lo SPY, anche con leva, e che guadagni anche quando la borsa scende. Questa regola ha un **lato corto naturale** (la direzione la decide la prima barra, quindi vende anche nelle giornate che aprono male), costa pochissimo (un solo fondo, spread di un centesimo) e dentro la giornata la leva 4 non paga interessi (si chiude ogni sera).
* **Fonte**: Zarattini e Aziz, «Can Day Trading Really Be Profitable? Evidence of Sustainable Long-term Profits from Opening Range Breakout (ORB) Day Trading Strategies», SSRN 4416622 (aprile 2023, rivista a settembre 2025; `https://papers.ssrn.com/abstract=4416622`; sintesi in `https://concretumgroup.com/can-day-trading-really-be-profitable/` e `https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy`): QQQ 2016-2023, rendimento dichiarato 676% contro il fondo tenuto, 33% l'anno contro 15%, 1.795 operazioni, **senza scarto di prezzo**; le stesse regole su TQQQ dichiarano 1.484%. Video: «I Backtested the Opening Range Breakout With an ATR Filter» (`https://www.youtube.com/watch?v=1Lq9OUAdGKs`, trovato il 21 dicembre 2026 con ricerca su youtube.com; solo un titolo, nessuna regola completa: non conta come prova) e un video che riporta il risultato di Zarattini e Aziz su QQQ e TQQQ; i guadagni dichiarati non contano.
* **Limiti dichiarati dalla fonte e dai critici**: dati senza costi; una riproduzione su cinque indici (`https://www.mql5.com/en/blogs/post/776235`) dice «lordo riprodotto, netto zero»; un articolo (`https://www.quantinsti.com/articles/opening-range-breakout-strategy/`) dice che togliendo un solo lunedì la versione classica perde. Per questo la prova ha il controllo «senza i migliori giorni» e il costo misurato.
* **Chi perde dall'altra parte**: chi ha ordini grandi da eseguire a pezzi all'apertura (impatto sul prezzo) e chi commercia sui salti notturni; la direzione dei primi 5 minuti continua per un'ora per questo flusso (Gao, Han, Li e Zhou 2018, *JFE*, «Market intraday momentum», già nelle prove 8 e 68 in forma diversa).
* **Stima del guadagno (non misura)**: lordo dello studio circa 0,11% per operazione contro costi attesi di 0,04-0,06% (due lati) → se regge, QQQ a leva 1 fa 8-15% l'anno con discesa −10%; a leva 4 (conto da 25.000 $ in su) 30-60% l'anno con discesa −35/−45% (non oltre quella dello SPY solo con leva 2-3). Probabilità circa **12%** che una variante batta lo SPY sul conto con discesa non peggiore; circa 5% che passi l'esame intero (ogni anno positivo: il 2016 della 89 era negativo). Guadagno atteso circa **1,5 punti l'anno sopra lo SPY** (circa 15 punti × 0,10).
* Cercato nel registro (Zarattini, Aziz, ORB, rottura, QQQ, TQQQ, 5 minuti, apertura): 37, 38, 89, 100, 124; la regola del 2023 su un solo fondo non è mai stata provata.

## Dati
Barre al minuto di Alpaca (feed sip, `adjustment=all`, ora di New York) di QQQ, SPY e TQQQ, 2016-2024 (circa 2,6 milioni di righe, scarico leggero; stesso codice di `prova_122/scarica.py` o `prova_124/scarica.py`), barre giornaliere aggiustate degli stessi fondi per l'ATR a 14 giorni (media semplice dei veri intervalli dei 14 giorni **prima**), contanti `contanti.py`. Fino al 31/12/2024 (`vault.py`). Mezze giornate saltate. Controllo delle serie prima del calcolo (buchi, frazionamenti di TQQQ, giorni senza la barra delle 9:30).

## Regola (V1 = l'originale dello studio)
* **Segnale**: la barra 9:30-9:35 (apertura del minuto 9:30, chiusura del minuto 9:34). Chiusura > apertura → lungo; chiusura < apertura → corto; uguale → nessuna operazione.
* **Entrata**: ordine a mercato all'**apertura del minuto 9:35**; prezzo = apertura del minuto ± scarto (sotto). Un'operazione al giorno al massimo.
* **Stop**: distanza = 0,10 × ATR a 14 giorni; prezzo di stop = entrata ∓ distanza. Si controlla **a partire dal minuto 9:35 stesso** sulle barre al minuto: lungo, se il minimo ≤ stop; corto, se il massimo ≥ stop. Uscita = il peggiore fra il prezzo di stop e l'apertura del minuto (salto), ∓ scarto del minuto. **Il minuto dell'entrata ha tre letture**, decise ora: **prudente** (lo stop conta se il minuto lo tocca), **medio** (conta solo se la chiusura del minuto è oltre lo stop), **ottimista** (nel minuto dell'entrata lo stop non conta). **Vale la media** (lettura ufficiale per esame e criterio); le altre due si scrivono accanto come intervallo. Se l'esito dipende dalla lettura (ufficiale promettente, prudente no), si scrive «non decidibile con barre al minuto» e non si apre il periodo chiuso.
* **Uscita**: ordine a mercato all'**apertura del minuto 15:55**, ± scarto. Accanto, non ufficiale: uscita all'asta di chiusura (chiusura del minuto 15:59, scarto 0), perché sul demo le aste scadono (README).
* **Dimensione**: valore = leva × 40.000 $ (conto fisso, nessun interesse composto fra le operazioni), azioni intere. Dentro la giornata nessun interesse sul debito (si chiude ogni sera).
* **Scarto per lato** (misurato prima di ogni rendimento, scritto in `risultati/costi_minuto.csv`): mediana per anno e per fondo della mezza ampiezza (massimo meno minimo, diviso chiusura, diviso 2) della barra al minuto delle 9:35 per l'entrata e delle 15:55 per l'uscita; per l'uscita con lo stop, la mezza ampiezza **della barra in cui scatta**; minimo 0,02% (README). Il controllo (c) raddoppia lo scarto.
* Vendita allo scoperto di QQQ, SPY e TQQQ: prestito facile; si conta 0 dentro la giornata (nessun costo overnight).

## Le varianti (6, tutte e sole queste)
| V | Strumento | Barra del segnale | Stop | Leva |
|---|---|---|---|---|
| V1 | QQQ | 5 minuti | 10% ATR | 1 (originale) |
| V2 | SPY | 5 minuti | 10% ATR | 1 |
| V3 | TQQQ | 5 minuti | 10% ATR | 1 (come lo studio) |
| V4 | QQQ | 5 minuti | nessuno (solo uscita alle 15:55) | 1 |
| V5 | QQQ | 15 minuti (entrata all'apertura del minuto 9:45) | 10% ATR | 1 |
| V6 | QQQ | 5 minuti, ma solo se il salto notturno (apertura delle 9:30 contro chiusura di ieri) ha lo stesso segno della barra | 10% ATR | 1 |
**Leva** (non sono varianti): ogni serie si moltiplica per 1, 2 e 4 (lineare, costi compresi) solo per la tabella del conto; per il criterio vale la leva più alta fra 1, 2, 4 con discesa non oltre −34%.

## Controlli
(a) direzione contraria per V1; (b) **direzione a caso** (200 estrazioni, seme 126; stessa entrata, stesso stop, stesse uscite): V1 vale solo se batte il 95° percentile della direzione a caso (annuo sul conto e Sharpe oltre i contanti); (c) V1 con scarto doppio; (d) V1 senza i 10 giorni migliori (risposta alla critica «un solo lunedì»); (e) V1 con le tre letture del minuto d'entrata (intervallo); (f) correlazione con lo SPY e con la 13 (promossa).

## Misure ed esame
2016-2024: annuo sul conto, discesa, Sharpe oltre i contanti, t robusto, anni non positivi (con 2018 e 2022 in chiaro), numero di operazioni l'anno, quota che tocca lo stop, rendimento medio per operazione contro il costo (punti base), correlazione con lo SPY. **Criterio del proprietario**: annuo sul conto sopra lo SPY (14,4%) con discesa non oltre −34%. **Esame** (`prova_001/esame.py` con `contanti=`): Sharpe, t robusto da 3, ogni anno positivo, probabilità da 0,80 di battere lo SPY, giudizio dal 2016. Nessuno sconto per il numero delle prove.
**Versione per il periodo chiuso** (fissata ora): la variante con annuo più alto che passa il criterio e il controllo (b), con la leva più alta consentita; se nessuna, il periodo chiuso non si apre. Una volta sola, stesso codice.

## Cosa NON prova
L'ordine d'asta sul demo; lo slittamento oltre il prezzo dello stop nei minuti di crollo; l'esecuzione reale all'apertura del minuto 9:35 (la 122 ha misurato 0,2% sulle 500 azioni a 9:31, ma QQQ e SPY sono molto più liquidi); il 2025-2026 (chiuso).

## Consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv`, `prova.py`, `scarica.py`, `VERIFICA.md` (quadratura contro un calcolo a mano di 3 giorni, tre letture del minuto), serie giornaliere.

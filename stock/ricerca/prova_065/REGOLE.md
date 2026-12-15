# Prova 65: i fondi di fattore: la bassa contro l'alta volatilità e la rotazione dei fattori, coperti con lo SPY (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
(A) Chi ha un limite da rispettare rispetto a un indice (gestori con obiettivo di battere l'indice, senza leva) compra i titoli ad alto beta per guadagnare di più e li paga troppo; chi gioca alla lotteria fa lo stesso: le azioni ad alto beta rendono poco per il loro rischio, quelle a bassa volatilità molto di più. Fonti (non lette per intero, estremi da ricontrollare): Frazzini e Pedersen 2014 (Journal of Financial Economics 111, «Betting against beta»); Baker, Bradley e Wurgler 2011 (Financial Analysts Journal, «Benchmarks as limits to arbitrage»); Bali, Cakici e Whitelaw 2011 (JFE, effetto del massimo). Qui, in modo **quotato e a bassa rotazione**: il fondo S&P 500 a bassa volatilità contro quello ad alto beta (SPLV, SPHB; Yahoo, risposta 200, dal giugno 2011).
(B) I fattori rendono in serie: un fattore che ha reso bene negli ultimi mesi tende a rendere bene ancora (Ehsani e Linnainmaa 2022, Journal of Finance 77(3): 1877-1919, «Factor Momentum and the Momentum Factor»; Gupta e Kelly 2019, Journal of Portfolio Management; una replica su 72 fattori: arXiv 2009.04824 — non letto per intero). Qui si applica a **5 fondi di fattore quotati**, coperti con lo SPY.
**Perché è diversa dalle prove già fatte**: la 46 e la 47 sono segnali **per titolo** (inclusi i 212 pubblicati, tra cui beta e volatilità) con molti titoli e rotazione mensile alta; la 11 fa tendenza fra **settori**, la 28 fra paesi e classi. Qui sono pochissimi fondi (due o cinque), nessuna rotazione di titoli, costi quasi nulli; **dato mai usato come mattone**: i fondi di fattore quotati (USMV, MTUM, QUAL, VLUE, SPLV, SPHB). La 61 usa classi diverse dalle azioni.
**Guadagna anche quando la borsa scende?** Sì per costruzione: lungo-corto pari beta, nel 2018 e nel 2022 il fondo ad alto beta ha perso più di quello a bassa volatilità (da confermare dal calcolo, non guardato). Rischio: 2020 (rimbalzo dell'alto beta), 2023.
Stima nostra: 3-6 punti l'anno sul capitale se regge, probabilità 0,15; guadagno atteso circa 0,7. Probabilità bassa: rotazioni fra pochi fondi su poco più di 11 anni di dati.

## Dato (verificato il 15 dicembre 2026, una richiesta per fondo, nessun rendimento calcolato)
Yahoo (agente «Mozilla/5.0»), grafico mensile, risposta **200**, primo mese con prezzo: `SPLV` giugno 2011 (188 mesi), `SPHB` giugno 2011 (188), `USMV` novembre 2011 (183), `MTUM` maggio 2013 (165), `VLUE` maggio 2013 (165), `QUAL` agosto 2013 (162). Per la prova: giornaliero Yahoo (aggiustato per dividendi), SPY da `dati/SPY.csv`, FRED `DFF` e `DTB3`. Periodo giudicato **2016-2024**; il 2011-2015 (o dal primo prezzo) serve solo alle finestre e ai beta. Nessun dato dal 2025. Limiti scritti: i fondi sono i sopravvissuti di oggi (nessun fondo di fattore importante è uscito, ma i fondi nuovi di oggi sono stati scelti perché sono grandi); due soli fattori in comune con il vero fattore (i fondi sono panieri semplici, non le serie degli studi).

## Segnale e tempi
Decisione l'**ultimo giorno di borsa di ogni mese, alla chiusura**; ordini all'**apertura del giorno dopo**; rendimento = apertura-apertura. `β_i(t)` = beta del fondo sullo SPY con rendimenti giornalieri **fino a t** su 252 giorni, tagliato fra 0,3 e 2,0.
- **Gamba A (alta contro bassa)**: lungo `SPLV` per 1 unità, corto `SPHB` per `β_SPLV/β_SPHB` unità (pari beta: nessuna esposizione di mercato per costruzione).
- **Gamba B (fattore contro mercato)**: per ogni fondo `i` in {USMV, MTUM, QUAL, VLUE, SPLV}: rendimento in eccesso `x_i = r_i − β_i · r_SPY` su `L` mesi (fino a t).
Costi: **0,05% per lato** su ogni fondo scambiato (fondi di fattore: meno liquidi dello SPY; valore del brief), 0,01% per lato sullo SPY più tassa SEC sulle vendite; **prestito del corto 0,5% l'anno** (fondi grandi, facili) sul valore venduto; dividendi dei fondi venduti pagati; il ricavato non rende interessi (prudente); il resto in contanti a `DTB3`. Banda: si cambia una posizione solo se `|Δpeso| ≥ 0,05`.

## Varianti (6, tutte e sole queste)
1. Gamba A sola, pari beta, ribilanciata ogni mese, capitale a pieno: lungo SPLV 1, corto SPHB `β_SPLV/β_SPHB`.
2. Gamba A sola ma a pari **dollari** (1 contro 1) (misura quanto viene dal beta).
3. Gamba B, **tendenza dei fattori** (serie nel tempo): per ogni fondo lungo se `x_i` su L = 12 mesi > 0, corto se < 0; ogni fondo 20% del capitale (somma lorda al massimo 100%); gamba coperta con lo SPY per la somma `Σ ± 0,2 · β_i` (così il totale è pari beta).
4. Come la 3 con `L = 6` mesi.
5. Gamba B **a classifica**: i 2 fondi con `x_i` su 12 mesi più alto lunghi (50% del capitale ciascuno), i 2 più basso corti (50% ciascuno), coperti con lo SPY per beta; il quinto resta fuori.
6. Miscela 50/50 del rendimento della variante 1 e della 3 (pesi fissi decisi ora).
Perché 6: la base (1), il controllo di dollari (2), tendenza a due finestre (3, 4), a classifica (5), miscela (6). Nessuna finestra e soglia decise dopo il calcolo.

## Confronto con il tenere lo stesso titolo
Base principale: **la gamba lunga comprata e tenuta** (SPLV per 1 e 2; i fondi lunghi al 20% nelle 3-6; per la 5 i 2 migliori ai pesi fissi) con probabilità almeno 0,80; lo SPY tenuto come secondo confronto. Per fondi coperti questo confronto è severo e ovvio in rialzo; lo si scrive.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py`: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N scritto da `asticella` (famiglia nuova «fondi di fattore»; N = 6 + famiglie già contate), ogni anno solare positivo, batte la gamba lunga con probabilità almeno 0,80. Accanto, senza giudicare: **2018, 2020, 2022**, rotazione e costo per anno, quota di mesi con almeno una posizione, correlazione con lo SPY (deve essere vicina a 0) e con la prova 11.

## Cosa si consegna
`scarica.py` (Yahoo, 6 fondi), `prova.py`, `RISULTATI.md`, `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test (beta calcolato senza i giorni dopo la decisione; ordine all'apertura del giorno dopo; pari beta per la gamba A; banda 0,05; il prestito solo sul corto).

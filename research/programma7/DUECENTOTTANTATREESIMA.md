# Prova 283 (CP): G1, F5 e le versioni con la tendenza con 1.000 e con 10.000 USDT veri

Regole della sessione principale del 20 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (20 dicembre 2026), sulle tabelle del 2025-2026 delle prove 275 e 278: «la tabella considera il 300%? fai due simulazioni con 1000 e con
10000». Le tabelle sono al 300% e su un conto «a frazioni»: ogni peso si compra esatto, a qualunque capitale. Il conto vero no: Binance rifiuta gli ordini
sotto il valore minimo (5 USDT per quasi tutti i perpetui, 20 per ETH, BCH, LTC, ETC e LINK, 50 per BTC) e arrotonda la quantità al passo. Il bot salta ogni
ordine sotto il minimo (`bot/portafoglio/demo_binance.py`, `ordini_del_giorno`), anche quando chiuderebbe una posizione. La prova 148 l'ha misurato per G1 a
capitale fisso (280 USDT: Sharpe 1,90 contro 1,98 senza minimi); qui con il capitale che cresce, per le cinque strategie, a 1.000 e a 10.000 USDT.

## Le strategie e i pesi
Al 300% (pesi ×1,5), con le scelte di sempre: **G1**, **G1 con la tendenza** (T1_s della prova 275), **G1 con la tendenza a metà** (T1_m), **F5**, **F5 con la
tendenza** (T1_s della prova 278). I pesi del giorno (G1) o del lunedì (F5) si prendono dal codice delle prove 275 e 278 (`duecentosettantacinquesima.py`,
`duecentosettantottesima.py`) senza cambiarli.

## Il conto con i minimi (nuovo, nel file della prova)
Copiato da `ottantaseiesima.py` (`conto_vero`, prova 148), con una sola differenza: **il capitale cresce**. Per ogni giorno, alla decisione (00:00 UTC per
G1, il lunedì alle 00:00 per F5; negli altri giorni F5 non manda ordini e le posizioni seguono i prezzi):
* l'obiettivo di ogni moneta è peso × il valore del conto in quel momento;
* l'ordine è la differenza fra obiettivo e posizione, arrotondata verso zero al passo della quantità (passo × prezzo di apertura);
* l'ordine si salta se è sotto il valore minimo o sotto la quantità minima (come il bot oggi, anche le chiusure);
* i filtri sono quelli del listino del 6 novembre 2026 (`risultati_ottantaseiesima/filtri_binance_2026-11-06.json`); per le monete che allora non c'erano,
  5 USDT senza passo.
Spese: ordini limite all'apertura per un'ora, poi a mercato, sui soli ordini eseguiti (come le prove; commissioni 0,05% a mercato e 0,02% a limite, scarto
0,01% su BTC, ETH e SOL e 0,02% sulle altre); funding vero sulle posizioni tenute. Rendimento dei prezzi da un'apertura all'altra. **Nessuno stop** in
questo motore (è giornaliero): si confronta con la stessa strategia nello stesso motore senza minimi, così l'unica differenza è il minimo degli ordini.

## Le varianti
5 strategie × {senza minimi, 10.000 USDT, 1.000 USDT} = 15 serie; le serie «senza minimi» sono i riferimenti, le 10 con i minimi sono le varianti.
**Il controllo del motore**: senza minimi, il motore deve ridare il conto giornaliero delle prove (`terza.conto` con le spese a limite) entro lo 0,1% del
capitale finale sul 2021-2024; e a capitale fisso con 280 USDT deve ridare la variante A della prova 148 sugli stessi giorni (Sharpe entro 0,02).

## Cosa si misura
Per ogni serie, separatamente sul 2021-2024 (sviluppo) e sul 2025-2026 (dal 30 dicembre 2024 al 13 dicembre 2026, come le prove 275 e 278): **il saldo finale
in USDT** partendo da 1.000 e da 10.000, il guadagno di ogni anno, Sharpe dei giorni, discesa più grande (fine giorno), la quota di ordini saltati, la quota
del capitale rimasta fuori dai pesi voluti in media (somma delle differenze), e il rapporto fra il guadagno con i minimi e senza. **Nessuna decisione**: i
numeri al proprietario.

## Il periodo chiuso
Il 2025-2026 si legge **per decisione del proprietario** (la sua richiesta del 20 dicembre è sulle tabelle del 2025-2026): il periodo chiuso si apre per
questa prova, una volta sola, con il programma controllato prima sullo sviluppo (`vault._deve_essere_aperto(283)`, `vault.pannello_aperto(283)`).

## Cosa si consegna
`research/programma7/duecentottantatreesima.py` (opzioni `sviluppo` e `chiuso`), `RISULTATI_DUECENTOTTANTATREESIMA.md`, `risultati_duecentottantatreesima/` e
`research/trials/duecentottantatreesima.csv`. A schermo al massimo 20 righe.

## Conto delle prove
Misura dell'esecuzione, non una strategia nuova: le serie con i minimi non entrano nel conto delle prove (nessun nome `giorni_*`).

## Chiuso prima del periodo chiuso (verifica e sviluppo di strategy-researcher, 20 dicembre 2026; letture della sessione principale)
Si accettano le letture di `verifica_duecentottantatreesima.md`, con le risposte alle tre domande:
1. Il controllo «senza minimi contro il conto delle prove» passa per G1, G1 con la tendenza e a metà (entro lo 0,015%) e non per F5 e F5 con la tendenza
   (0,11% e 5,3%): il conto settimanale delle prove conta il funding sui pesi del lunedì, il motore giornaliero sulle posizioni che seguono i prezzi
   (senza funding coincidono entro lo 0,02%). Il motore giornaliero è più vicino al conto vero e **resta il riferimento**: ogni strategia con i minimi si
   confronta con se stessa senza minimi nello stesso motore. Lo si scrive accanto ai numeri.
2. Le chiusure sotto il valore minimo: vale **il bot di oggi** (`ordine_saltato`: la chiusura intera parte anche sotto il minimo; le riduzioni parziali e gli
   ordini sotto la quantità minima si saltano). Era l'intenzione delle regole («come il bot oggi»); la frase «anche le chiusure» era sbagliata.
3. Sul 2025-2026 i conti partono vuoti il 30 dicembre 2024 con 1.000 e 10.000 USDT (i pesi continuano dal 2021).
Sviluppo 2021-2024: con i minimi il guadagno è circa quello senza minimi (rapporto 0,99-1,02) a 1.000 e a 10.000 USDT; ordini saltati dal 5% al 23%.

## Aggiunta su richiesta del proprietario (20 dicembre 2026, dopo i numeri del 2025-2026)
«io ti ho chiesto questa simulazione con 1000 e 10000 dal 2021 ad oggi al 300% e con il capitale guadagnato che viene sempre reinvestito»: opzione
`continuo` del programma, le stesse 15 serie in una corsa sola dal 4 gennaio 2021 al 13 dicembre 2026, conti da 1.000 e da 10.000 USDT che crescono, stesso
motore (nessuno stop) e stessa apertura (283). Risultati in `RISULTATI_DUECENTOTTANTATREESIMA_CONTINUO.md`.

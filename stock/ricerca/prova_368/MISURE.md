# Prova 368: le 480 misure, con la formula

Tutto è calcolato alla chiusura della seduta `t` e usa solo dati fino a `t` compreso. `t` è il numero della seduta nel calendario di `barre_tutte.parquet` (le sue date distinte in ordine, 2.264 dal 4/1/2016 al 31/12/2024, la prima è 0).

## 0. Serie di base (per ogni serie `col`)
* `o`, `c` = `o_a`, `c_a` di `barre_tutte.parquet` passati da `correggi()` di `stock/ricerca/rettifiche.py`. `c_r` = prezzo grezzo. `d` = `dollari`.
* `H`, `L`, `VW` = `c × h_a/c_a`, `c × l_a/c_a`, `c × vw_a/c_a`, con `h_a, l_a, c_a, vw_a` di `dati/p176d_barre.parquet` uniti per (`simbolo`, `data`) solo se i due `c_r` distano meno dell'1%; altrimenti vuoti (circa 1,2% delle righe dell'universo).
* `v` = `d / c` (quote scambiate corrette). `c1` = chiusura precedente della serie. `r = c/c1 − 1`, `n = o/c1 − 1` (notte), `g = c/o − 1` (giorno).
* `m_t` = media di `r` (tagliato fra −0,9 e 3) sui 1.000 titoli non fondi con `c_r(t−1) ≥ 5` e la mediana più alta di `d` nelle 63 sedute fino a `t−1` (almeno 20).
* `b` = beta su `m` delle ultime 252 sedute (almeno 60). `e = r − b_t × m` (il `b` del giorno `t` solo per `e` di quel giorno, mai ricalcolato dopo).
* Finestra `W` = le ultime `W` sedute della serie, `t` compreso. Con meno di 0,8·W valori la misura è vuota.

## A1. Sommatorie, W = {1,2,3,5,10,21,42,63,126,252}: 40 misure
`c_t/c_{t−W} − 1`; somma di `e`; somma di `n`; somma di `g`.

## A2. Forma della finestra: 122 misure
Con W = {5,10,21,42,63,126,252} (7 finestre), 12 misure = 84:
dev.std di `r`; dev.std di `e`; massimo di `r`; minimo di `r`; asimmetria di `r`; quota di giorni con `r>0`; `c/max(c) − 1`; `c/min(c) − 1`; `(c − min L)/(max H − min L)`; media di `(H−L)/c`; media di `(c−L)/(H−L)`; media di `c/VW − 1`.
Poi:
* `ln(media d_W / media d_252)`, W = {5,10,21,42,63,126}: 6
* `ln(media di |r|/d)` (illiquidità), 7 finestre: 7
* correlazione fra `r_s` e `ln(d_s/d_{s−1})`, 7 finestre: 7
* correlazione fra `r_s` e `r_{s−1}`, W = {10,21,42,63,126,252}: 6
* beta di `r` su `m`, W = {21,42,63,126,252}: 5
* `dev.std(n)/dev.std(g)`, 7 finestre: 7

## B. Indicatori tecnici, P = {5,10,14,21,42,63}: 18 × 6 = 108 misure
EMA con `span=P`, `adjust=False`; RSI, ATR e ADX con la media di Wilder (`alpha=1/P`). `TP = (H+L+c)/3`.
1. RSI; 2. `M = (EMA_P(c) − EMA_3P(c))/c`; 3. `M − EMA_max(2, arrotonda(0,75P))(M)`; 4. `c/SMA_P − 1`; 5. `c/EMA_P − 1`; 6. Bollinger %b = `(c − SMA + 2σ)/(4σ)`; 7. larghezza `4σ/SMA`; 8. stocastico K = `(c − min L)/(max H − min L)`; 9. D = media a 3 di K; 10. CCI = `(TP − SMA(TP))/(0,015 × media |TP − SMA(TP)|)`; 11. ADX; 12. `+DI − −DI`; 13. MFI su `TP × v`; 14. Chaikin = `Σ(((c−L)−(H−c))/(H−L) × v)/Σv`; 15. `Σ(segno(r) × v)/Σv`; 16. ATR/c; 17. Aroon su − Aroon giù; 18. efficienza `|c_t − c_{t−P}| / Σ|c_s − c_{s−1}|`.
Divisione per zero = vuoto.

## C. Il giorno e lo stato del titolo: 16 misure
`n`; `g`; `(H−L)/c`; `(c−L)/(H−L)`; `|c−o|/(H−L)`; `v/media21(v)`; `c/VW − 1`; ombra alta `(H − max(o,c))/c`; ombra bassa `(min(o,c) − L)/c`; sedute dal massimo di 252 diviso 252; sedute dal minimo diviso 252; `ln c_r`; `ln` mediana di `d` su 63; sedute di storia (tagliate a 2.000); `r/dev.std63(r)`; `e/dev.std63(e)`.

**Fin qui 286.**

## D. Le relazioni fra titoli: 178 misure
**La rete** si ricostruisce quando `t % 21 == 0` e vale da quella seduta fino alla ricostruzione dopo. Titoli: l'universo del mese con almeno 150 valori di `e` nelle ultime 250 sedute. `Z` = matrice 250 × N di `e`, ogni colonna con media 0 e dev.std 1, vuoti = 0. `C = Z'Z/250`. Gli altri titoli dell'universo hanno le misure D vuote.
Nelle formule `E_W(i)` = somma di `e` su W al giorno `t` (il giorno della misura, non della rete); `dv_W(i) = ln(media d_W / media d_252)`. `W7 = {1,2,3,5,10,21,63}`.

### D1. I 20 gemelli (28)
Per `i`: i 20 `j ≠ i` con `C(i,j)` più alto, pesi `max(C,0)` a somma 1. Per ogni W di W7: media pesata di `E_W(j)`; `E_W(i)` meno quella; dev.std pesata di `E_W(j)`; media pesata di `dv_W(j)`.

### D2. I gruppi ricavati dai dati, K = 10 e K = 50 (70)
Autovettori di `C` dal 2° al (K+1)-esimo, righe portate a lunghezza 1, `KMeans(K, n_init=10, random_state=368)`. Per ogni W di W7 e ogni K: media di `E_W` degli altri del gruppo; `E_W(i)` meno quella; posto (da 0 a 1) di `E_W(i)` nel gruppo; quota del gruppo con `E_W>0`; media del gruppo di `dv_W`. Il numero del gruppo non è una misura.

### D3. Chi si muove prima e chi dopo (26)
`L_k(i,j)` = correlazione, sulle 250 righe di `Z`, fra `e_i` di `k` sedute prima ed `e_j` (k = 1..5). La diagonale è zero.
* Per `j` e per ogni k: i 20 `i` con `L_k(i,j)` più alto; `spinta_k(j) = Σ w_i × e_i(t−k+1)`, pesi `max(L_k,0)` a somma 1: 5.
* Lo stesso con i 20 più negativi, pesi `max(−L_k,0)`: 5.
* `M = media dei L_k`, `A = M − M'`. Punteggio di guida `media_j A(i,j)`: 1.
* I 20 che guidano `j` (`A(i,j)` più alto, pesi la parte positiva): media pesata di `E_W(i)`, W = {1,2,3,5,10,21}: 6.
* I 20 guidati da `j` (`A(j,i)` più alto): lo stesso: 6.
* Gruppi di guida (Bennett, Cucuringu, Reinert 2022, forma semplice): autovettori della matrice `i·A` con i 10 autovalori di modulo più grande, parte reale e immaginaria affiancate, righe a lunghezza 1, `KMeans(10, n_init=10, random_state=368)`. `F(a,b)` = media di `A` fra il gruppo `a` e il gruppo `b`. Per `j` nel gruppo `b`: `Σ_a max(F(a,b),0) × media E_W del gruppo a / Σ_a max(F(a,b),0)` per W = {1,5}: 2; `media_a F(b,a)`: 1.

### D4. Il posto nella rete (9)
Correlazione media di `i` con gli altri; la stessa meno quella della rete di 12 ricostruzioni prima; media delle sue 20 correlazioni più alte; la stessa meno quella di 12 ricostruzioni prima; in quante liste dei 20 gemelli compare, diviso 20; peso nel primo autovettore (segno fissato rendendo positiva la somma); quota dei suoi 20 gemelli che erano gemelli anche alla ricostruzione prima; dimensione del suo gruppo con K=10 e con K=50.

### D5. I movimenti comuni ricavati dai dati (45)
Autovettori `V_K` (N × K) di `C` per K = {3,10,30}. Il movimento comune di `i` al giorno `s` è la riga `i` di `V_K V_K' x_s`, dove `x_s` è il vettore di `e_s/σ` (σ = dev.std usata in `Z`, vuoti = 0), riportato in rendimento moltiplicando per `σ_i`. Non dipende dal segno né dall'ordine degli autovettori.
* Per ogni K e ogni W di W7: somma su W del movimento comune (21) e `E_W(i)` meno quella somma (21).
* Per ogni K: `1 −` varianza del residuo / varianza di `e_i` sulle 250 righe (3).

**D = 28 + 70 + 26 + 9 + 45 = 178. Fin qui 464.**

## E. Il contesto del mercato, uguale per tutti i titoli: 16 misure
Somma di `m` su {1,5,21,63,252}; dev.std di `m` su {21,63}; quota dell'universo con `c` sopra la media a 50 e a 200 sedute; dev.std fra titoli di `r` oggi e media delle ultime 21; correlazione media fra coppie (ultima rete) e la stessa meno quella di 12 ricostruzioni prima; VIX (chiusura di `p34_yahoo_VIX.csv`); VIX/VIX3M; VIX meno VIX di 5 sedute prima.

**Totale: 40 + 122 + 108 + 16 + 178 + 16 = 480.**

## Preparazione
* Misure A-D: ogni giorno posto in percentile fra i titoli dell'universo, riportato fra −0,5 e +0,5; vuoto = 0. `ln c_r`, dimensione dei gruppi e simili seguono la stessa regola.
* Misure E: `(x − media)/dev.std` delle righe di allenamento di quell'anno, tagliate a ±3, divise per √12.
* Salvate in `float16`.

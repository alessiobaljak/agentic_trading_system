# Prova 365: mattoni, operazioni, ricerca (parte di REGOLE.md)

## Quadro
Matrici giorno × titolo. Fondi: giorni dello SPY dal 4/1/1999; un fondo non ancora nato o senza barra è vuoto (NaN). Prezzi corretti: fattore = chiusura corretta / chiusura, applicato ad apertura, massimo, minimo. Volume a zero = vuoto. Tutto ciò che si calcola al giorno t usa solo dati fino alla chiusura di t.

## Foglie
Fonti: `io` (il titolo), SPY, QQQ, TLT, IEF, GLD, HYG, UUP, VIX (le fonti diverse da `io` danno la stessa colonna a tutti i titoli; il VIX non ha volume).
* Tipo L (livelli, in logaritmo): `lO lH lL lC lV` (volume), `lD` (chiusura × volume), e `rel(M) = lC(io) − lC(M)`, M fra le fonti con prezzo.
* Tipo X (senza unità): `r = lC − lC[t−1]`, `notte = lO − lC[t−1]`, `giorno = lC − lO`, `amp = lH − lL`, `pos = (C−L)/(H−L)` (0,5 se H=L), `ombra_su = (H − max(O,C))/(H−L)`, `ombra_giu = (min(O,C) − L)/(H−L)`, `corpo = (C−O)/(H−L)` (0 se H=L), `dv = lV − lV[t−1]`.
Azioni: solo `lO lC lV lD r notte giorno dv` per `io` (volume = dollari / chiusura corretta) e `rel(M)`; le fonti di mercato restano quelle dei fondi, con tutti i loro campi.

## Operazioni
Finestra `w`: intero `round(exp(U(ln 2, ln 252)))`. Ritardo `k`: intero `round(exp(U(ln 1, ln 63)))`. Una finestra con meno dell'80% di valori dà vuoto.
* L → X: `var(L,w)=L−L[t−w]`; `sopra_media(L,w)`; `dal_massimo(L,w)`; `dal_minimo(L,w)`; `rango_t(L,w)` (quota dei valori della finestra ≤ quello di oggi); `pendenza(L,w)` (retta ai minimi quadrati sul tempo, w≥3); `dispersione(L,w)`.
* L,L → X: `meno(L1,L2)` fra due di `lO lH lL lC` della stessa fonte.
* X → X: `media(w) media_esp(w) dev(w) massimo(w) minimo(w) somma(w) rango_t(w) z_t(w) asimmetria(w≥10) ritardo(k) diff(k) neg ass segno positivo=max(x,0) rango_titoli scarto_titoli media_titoli` (le ultime tre sullo stesso giorno, fra i titoli presenti: l'ampiezza del mercato è `media_titoli`).
* X,X → X: `+ − ×`, `diviso` (vuoto se |y|<1e−9), `maggiore` (1 se x>y, altrimenti −1), `max2 min2`, `corr(x,y,w≥10)`, `beta(x,y,w≥10)`.
* Soglia: `sopra(x,c)` = 1 se `z_t(x,252) > c`, altrimenti −1; c in {−2, −1,5, −1, −0,5, 0, 0,5, 1, 1,5, 2}.
* Condizione: `se(a,b,c)` = b dove a>0, altrimenti c.
Medie, distanze dalla media, canali, slancio, RSI, stocastico, bande, OBV, forza relativa, ampiezza del mercato sono casi particolari. Profondità al massimo 6 (la foglia vale 1), al massimo 20 nodi, la radice è di tipo X.

## Da formula a posizione
* Fondi: `p = clip((f − media252(f)) / dev252(f), −3, 3)` (almeno 200 valori), vuoto → 0. `H[t] = media di p[t−4..t]`.
* Azioni: `p = 2 × rango_titoli(f) − 1`; `H` come sopra.
* Guadagno di prova di una formula (solo per la ricerca): `g[t] = media sui titoli presenti di [H·R·q − spesa·|H[t]−H[t−1]|·q]`, `R[t] = O[t+2]/O[t+1] − 1`. Fondi: `q = 0,01 / max(σ60, 0,003)`, σ60 = dispersione di `r` sui 60 giorni fino a t. Azioni: `q = 1`, e da `H` si toglie la media del giorno.
* Non valida (fitness −infinito) se `p ≠ 0` in meno del 30% dei titoli-giorni della ricerca.

## Fitness
Fondi, blocchi 1999-2002, 2003-2007, 2008-2011 (le ultime 10 sedute del 2011 fuori). `S_b` = media/dispersione di `g` × √252.
`F = media(S_b) − 0,5 × dispersione(S_b) − 0,005 × nodi`.

## Ricerca (pseudocodice)
```
per isola i in 1..4 (un processo ciascuna), generatore numpy PCG64(365000 + i):
    P = 800 formule diverse a caso (metà piene, metà libere, profondità 2..5)
    per generazione in 1..25:
        valuta F di ogni formula di P non ancora vista (testo canonico: argomenti di + × max2 min2 in ordine alfabetico)
        E = le 20 migliori di P
        nuove = []
        finche' |E| + |nuove| < 800:
            u = caso uniforme
            scelta di un genitore = la migliore di 5 prese a caso da P
            u<0,50: scambio di due rami dello stesso tipo fra due genitori
            u<0,80: un ramo a caso sostituito con un ramo nuovo (profondita' 1..3)
            u<0,95: un'operazione, finestra, soglia o foglia cambiata con una dello stesso tipo
            altro : formula nuova a caso
            si accetta se rispetta profondita' e nodi e non e' mai stata vista (100 tentativi falliti: formula nuova a caso)
        P = E + nuove
```
Numero fisso: circa 80.000 formule diverse. Nessun arresto anticipato. Scelta di primitive e foglie: uniforme fra quelle del tipo richiesto (foglie: prima la fonte, `io` con probabilità 0,6, poi il campo).

## Scelta, conferma, stabilità
```
A = tutte le formule con F > 0, ordinate per F (poi meno nodi, poi testo)
scelte = []
per f in A: se |corr(g_f, g_s)| <= 0,5 sul 1999-2011 per ogni s in scelte: scelte += f ; fino a 200
tieni f se Sharpe di g_f sul 2012-2015 (meno le ultime 10 sedute) > 0
tieni f se F(f con finestre e ritardi x1,25) >= F(f)/2  e  F(f con x0,8) >= F(f)/2   (arrotondate, dentro 2..252 e 1..63)
tieni le prime 100 ; K = quante sono
punteggio s[t,i] = somma su k di p_k[t,i] / max(30, K)
scrivi l'elenco e il suo sha256; SOLO ADESSO parte l'esame 2016-2024
```

## Azioni (versione C)
Universo, fissato all'ultima seduta di ogni mese per il mese dopo: serie di `barre_tutte.parquet` senza barre a dollari zero, legate a una società con tipo «forte» o «confermato» (`serie_complete.attacca_serie` con `L=legame_tutte.parquet`; così escono i fondi), chiusura grezza > 5 $, prime 300 per mediana dei dollari delle ultime 63 sedute; tolte le serie CBX, IGZ, ZBZX e IBO fino al 2018. Apertura e chiusura corrette passano da `correggi()`.
Tre ricerche: impara dal 1/7/2016 alla fine del 2017, del 2020, del 2023 (meno le ultime 10 sedute); si applica a 2018-2020, 2021-2023, 2024. Dentro ciascuna: il primo 75% dei giorni in tre blocchi uguali per `F`, l'ultimo 25% per la conferma. 4 isole × 300 formule × 8 generazioni, semi 365000 + 10 × ricerca + isola; resto identico. Punteggio = media dei `p` con almeno 30 posti. Prima del 2016-07 le finestre lunghe sono vuote: si scrive quante formule ne risentono.
Portafoglio: ogni sera le 30 azioni col punteggio più alto a pesi uguali; tenuto = media dei pesi voluti degli ultimi 5 giorni; ordine all'apertura dopo; SPY venduto per il valore delle azioni, riportato in pari ogni giorno a quote intere.

## Controllo contro il caso
Giro g = 1..20 (C: g = 1..10), generatore PCG64(365100 + g). `R` (e l'apertura-apertura dello SPY usato nella parte azioni) si sposta in tondo per righe di uno scarto uniforme fra 252 e lunghezza − 252: uno per il tratto 1999-2015, uno per il 2016-2024 (azioni: uno per ogni tratto che impara e uno per ogni tratto applicato); dove dopo lo spostamento manca il valore vale 0. Mattoni, σ60, universo e spese restano. Si rifà **tutto**: ricerca con gli stessi semi, scelta, conferma, stabilità, portafoglio, confronto. Il confronto è con lo SPY vero (non spostato) degli stessi giorni.

## Tempi (stima da una misura con numeri a caso, `dati/p365/tmp/tempi.py`)
Un'operazione sul quadro dei fondi 1-12 millesimi di secondo, sulle azioni 4-75. Con numba, rami comuni tenuti in memoria e 4 processi: giro dei fondi circa 9 minuti (21 giri: 3,2 ore), secondo passaggio per lo sconto 10 minuti, giro delle azioni circa 12 minuti (11 giri: 2,2 ore). Totale circa 5,6 ore: **stima, con poco margine**.
Prima di ogni fitness chi calcola misura 2.000 formule a caso (solo valori, nessun rendimento). Se la stima totale supera 6 ore: generazioni dei fondi a 20, poi 15, e delle azioni a 6; uguali nel giro vero e in quelli contro il caso; scritto in `AMBIGUITA.md` prima dei rendimenti. Se non basta, si toglie C. Il numero dei giri non si riduce.

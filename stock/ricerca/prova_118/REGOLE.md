# Prova 118: Gestione con leva, stop sul conto e presa di profitto sopra le serie già promosse (regole scritte prima del calcolo, 21 dicembre 2026)

**Dichiarazione 1: i segnali sono GIÀ STATI VISTI.** Nessun segnale nuovo, nessuna entrata o uscita nuova: si prendono serie giornaliere già calcolate
(la 13 e le sette promosse) e si cambia solo **quanto conto è investito ogni giorno** (la leva). Le serie non si ricalcolano e non si ritoccano.
**Dichiarazione 2: il periodo chiuso delle basi è GIÀ STATO APERTO** (`stock/ricerca/CHIUSO_TUTTE.md`, aperto il 17-20 dicembre 2026) e il 2025-2026 è
stato visto. Il 2025-2026 della 118 **non è una prova pulita**: si può calcolare solo come conferma debole, dopo esame e revisione; il giudizio vero è il
2016-2024 (`stock/VAULT.md`). Anche i giorni 2016-2024 sono gli stessi delle basi.
**Dichiarazione 3: la parte «leva fissa» della base 13 è già in parte nota**: la 117 ha scritto che la 13 a leva 2 fa 18,9% l'anno contro 14,7% dello
SPY sui giorni di quella prova. Quella riga (gestione A, base 1) non dà un rendimento nuovo; le novità sono la discesa massima, le gestioni B, C, D e
la base 2.

## L'idea e il perché
Idea del proprietario (21 dicembre 2026): «usare leva, presa di profitto e stop, con l'obiettivo di fare profitto», sulle strategie già promosse; il
suo criterio (20 dicembre): «la regola è fare più dello SPY». Le promosse battono lo SPY nello Sharpe ma non nel rendimento sul conto piccolo (la 13:
10,5% l'anno contro 14,4% dello SPY): la leva sposta il rendimento, non lo Sharpe (prova 108: la leva sui fondi non migliora lo Sharpe).
Perché provare lo stesso: (1) la 13 ha discesa massima −9,1% e volatilità bassa, quindi c'è rischio non usato, e il rendimento sul conto è
l'obiettivo del proprietario; (2) la leva per volatilità costante è un fatto pubblicato: Moreira e Muir 2017, «Volatility-Managed Portfolios»,
*Journal of Finance* (leva inversa alla volatilità recente: alza lo Sharpe su fattori e borsa; i fattori pubblicati su dati vecchi spesso non reggono
più); (3) lo stop sul conto e la presa di profitto sono l'ipotesi del proprietario, **senza una fonte che la sostenga**: su una serie con guadagno medio
stabile, togliere leva dopo un massimo o dopo un rialzo toglie guadagno più spesso di quanto eviti perdite. Si prova per vedere, non perché sia attesa.
**Cosa è già stato fatto e non si ripete**: le prove 37 (rottura del primo quarto d'ora, stop a metà intervallo, obiettivo 2R: perdono), 38 (schemi
giornalieri della skill con la sua catena di stop e obiettivi: perdono tutti) e 89 (area di rumore con stop su VWAP e banda: non passa) mettono stop e
obiettivi **dentro la giornata, su ogni operazione, con un segnale nuovo**. La 118 li mette **sul conto intero, sulla serie giornaliera già fatta,
senza segnale**. Leva: solo la 108 (fondi a leva SSO e SPXL con la media a 200 giorni): lì la leva non migliora lo Sharpe; qui la leva è sul conto
(margine di Alpaca), non con fondi a leva, e sulle serie promosse non è mai stata provata.

## Le due basi (file salvati, versione fissata in `stock/ricerca/CHIUSO_TUTTE.md`, giorni di borsa 2016-2024)
Tipo di serie dalla nota «Controllo dei tipi» di `stock/ELENCO_PROVE.md`. **Tipo E** = già oltre i contanti: conto = serie + contanti
(`stock/ricerca/contanti.py`, stessi contanti di ogni prova). **Tipo C0** = serie sul conto (fuori dalla borsa il conto non rende nulla): oltre i
contanti = serie − contanti.
* **Base 1: la 13** (`stock/ricerca/prova_013/risultati/serie_1.csv`, colonna `netto`, tipo E; inizio 28 novembre 2016).
* **Base 2: le sette promosse in parti uguali (1/7 ciascuna), sul conto, ribilanciate il primo giorno di borsa di ogni mese** (nessun costo di
  ribilanciamento: le parti stanno nello stesso conto e le operazioni si compensano; limite dichiarato). Le sette (file e colonna da `CHIUSO_TUTTE.md`):
  13 (`serie_1 · netto`, E), 20 (`serie_nette · CAL`, C0), 50 (`serie_nette · B3_VIX9D_sopra_VIX_fuori`, C0), 56 (`rendimenti_giornalieri · 4`, C0),
  88 (`rendimenti_giornalieri · V3`, E), 96 (`rendimenti_giornalieri · V4`, C0), 116 (`rendimenti_giornalieri · V5`, C0; la sua serie ha già il
  prestito del 6,75% sulla parte oltre il 100% a leva 1). Periodo: dal primo giorno in cui tutte e sette hanno un dato (la 13 comincia dopo le altre).
  Giorni mancanti di una parte dentro il periodo: rendimento sul conto zero, e si scrive quanti sono. Si scrive anche la base 2 senza gestione.
* Lo SPY tenuto sugli stessi giorni (stessi dati della riga «SPY (borsa tenuta)» di `ELENCO_PROVE.md`) è il confronto.

## Le quattro gestioni (fissate prima; vietato cambiare numeri, aggiungerne o toglierne: 2 basi × 4 = **8 varianti**)
Sia L(t) la leva del giorno t: il conto del giorno t rende `L(t) × r_base(t)` (con i costi sotto). **L(t) si decide con i dati fino alla chiusura di
t−1**; mai il giorno stesso. La leva si applica all'esposizione intera del giorno (la 13 ha 0,5 lungo e 0,5 corto: a leva 2 diventa 1 e 1).
* **A. Leva fissa 2.** L = 2 ogni giorno.
* **B. Leva 2 con stop sul conto.** L = 2; se il conto della gestione (con i suoi costi) a fine t−1 è sceso del **10%** o più dal suo massimo, L = 1 dal
  giorno t finché il conto a fine di un giorno non torna al massimo (uguale o sopra); poi di nuovo 2. Parametro fisso 10%. Il massimo è quello del
  conto della gestione B stessa (non della base).
* **C. Leva per volatilità costante** (Moreira e Muir 2017): L(t) = 0,15 / σ(t), con σ(t) la deviazione standard dei rendimenti sul conto della
  **base senza leva** negli ultimi 20 giorni di borsa fino a t−1, per √252; L fra 0 e 2 (tagliata ai due estremi). Ricalcolata ogni giorno. Per i primi
  20 giorni L = 1. Bersaglio 15% fisso (circa la volatilità dello SPY; non si ritocca).
* **D. C più presa di profitto.** Come C; in più: se il conto della gestione D a fine t−1 è salito del **20% o più in 63 giorni di borsa**
  (conto(t−1)/conto(t−64) − 1 ≥ 0,20), L(t) = min(L_C(t), 1) per i **21 giorni di borsa** successivi (da t a t+20); durante i 21 giorni non scatta una
  seconda volta; dopo si ricontrolla ogni giorno. **Perché**: è l'ipotesi del proprietario («presa di profitto»), da provare; non ha una fonte. Si
  scrive il numero di scatti per base e per anno: se sono zero, D = C e si dice così (non è un risultato di D).

## Costi (confermati dal proprietario, più quelli della leva)
* **Costi di scambio della serie**: la serie è già netta; con leva L i costi, le tasse e il prestito dei corti **scalano con L** (per la 13: netto × L
  sui giorni; non si rimisura l'impatto sull'asta: con quantità doppie i costi d'asta potrebbero crescere più che in proporzione; si scrive come
  limite e come controllo si rifà la base 1 con i costi d'asta ×1,5 dalla leva 1,5 in su, solo gestione A).
* **Debito per comprare oltre il 100%**: 6,75% l'anno su 360 giorni, giorni di calendario (`stock/README.md`), solo sulla **parte lunga netta oltre
  il 100% del conto**: debito(t) = max(0, L(t) × lunga_netta(t) − 1) × conto. Lunga netta di una serie in pari come la 13 = 0 (lunghe finanziate dalle
  corte; **nessun interesse sul debito fino a leva 2**, come scritto dal proprietario); di una parte lunga = la sua esposizione del giorno (96 e 116:
  `posizioni.csv`; le altre: 1 nei giorni in cui il rendimento sul conto è diverso da zero, 0 negli altri: approssimazione da chiudere in
  `VERIFICA.md`; 88: 1 nei suoi giorni dentro). Base 2: la lunga netta del conto è la somma pesata (1/7) delle parti. Per la 116 la serie contiene già
  il prestito a leva 1: quello di leva L si ricalcola sulle esposizioni e si toglie quello già dentro la serie (si scrive come si è fatto). Si scrive
  accanto, come lettura prudente (non è una variante), il debito sempre su (L − 1) × conto.
* **Cambio di leva**: 0,02% sul valore cambiato = |L(t) − L(t−1)| × conto(t−1) × 0,0002, ogni giorno (come ordine limite). Per A non si paga dopo
  l'inizio.
* **Limite di Alpaca**: al massimo leva 2 di notte. Controllo: esposizione lorda del conto di notte (lunghe + corte, dopo la leva) ≤ 2 × conto. La 13
  ha lorda 1, quindi leva 2 è il massimo. Nella base 2, se L(t) × lorda_base(t) supera 2, quel giorno L(t) si taglia a 2 / lorda_base(t); si scrive
  quanti giorni. Leva 3, 4 o 5 non si prova: Alpaca non la dà di notte (risposta alla domanda «leva 5» del proprietario: il limite è del broker).
* Nessun interesse sui contanti fuori dalla borsa nella parte C0 (la serie ha zero); nella parte E i contanti si prendono come ovunque.

## Controlli (si scrivono sempre)
1. **Conto mai sotto zero**: il conto di ogni variante deve restare sopra zero; si scrive il giorno peggiore sul conto e il conto più basso. Un giorno
   peggiore sotto −40% sul conto (soglia di manutenzione del margine, circa 25-30% del valore delle posizioni) vale come chiusura forzata e si segna.
   Una variante con conto sotto zero è scartata come numero non credibile (lezione della 109).
2. **Leva massima**: L(t) massima, media e giorni a 2; giorni tagliati dal limite di Alpaca; per C quante volte è stata tagliata a 0 e a 2.
3. **Controllo a caso**: gestione C con σ(t) calcolata su 20 giorni scelti a caso fra quelli prima di t (seme 118, senza reinserimento, solo giorni
   passati). Se la C vera non batte la C a caso, la leva «per volatilità» non vale più della leva media. In più, per leggere C, la gestione A con leva
   fissa uguale alla leva media di C (due righe, non varianti).
4. **Confronto con la base senza gestione** (L = 1) e con lo SPY: Sharpe oltre i contanti, rendimento annuo sul conto, discesa massima, t robusto,
   anni, per ogni variante. Riga unica del confronto per base: base, A, B, C, D, SPY.

## L'esame (scritto prima, come le prove: `stock/ricerca/prova_001/esame.py`)
Su ogni variante, rendimenti giornalieri del conto con i costi sopra, 2016-2024 (giorni comuni della base): **Sharpe oltre i contanti** (conto − contanti),
**t robusto (ritardi di 20) almeno 3**, **ogni anno solare positivo** (oltre i contanti; si scrive anche sul conto), **batte lo SPY tenuto sugli stessi
giorni con probabilità almeno 0,80** (giorni efficaci, ritardi 20, controllo a 65, come le altre prove). Niente sconto per il numero delle prove
(`stock/METODO.md` sezione 1). Passa una variante solo se soddisfa tutto. **Avvertenza scritta prima**: una leva costante non cambia il t (a parità
di costi) né il segno degli anni; quindi una gestione A su una base con un anno negativo non può passare l'esame. Per la 13 gli anni da guardare sono
quelli rifatti oggi (la 117 ha scritto 2019 e 2023 negativi per la 13 rifatta; la tabella di `ELENCO_PROVE.md` li dà positivi: si ricalcolano e si
scrive la differenza). Ogni variante si registra, anche fallita.

**La regola del proprietario (scritta prima, accanto all'esame, 20-21 dicembre)**: «fare più dello SPY». Una variante la soddisfa se, nel 2016-2024:
(1) **rendimento annuo sul conto** (composto) **sopra quello dello SPY tenuto sugli stessi giorni** e sopra il **14,4%** (SPY nel 2016-2024 intero);
(2) **discesa massima non oltre quella dello SPY** sugli stessi giorni e comunque non oltre **−34%** (SPY: −33,7%). La regola del proprietario e
l'esame sono due liste: una variante può soddisfare la prima e non il secondo (si scrive «più dello SPY ma non passa l'esame»; non va in paper per
questo, ma si riporta al proprietario con i numeri). Si scrive anche quanto diventerebbero 1.000 euro reinvestiti ogni giorno (solo per leggere, stessa
serie).

## Cosa NON prova
* Gli ordini veri su Alpaca (il margine reale, la chiamata di margine dentro il giorno, i tassi del prestito che cambiano, la scarsità dei titoli da
  vendere con quantità doppie); un conto di 1.000 euro non permette quantità doppie su titoli costosi.
* Il costo d'asta delle quantità doppie (non rimisurato, vedi sopra). Il minimo dentro la giornata del conto (si usa la chiusura).
* Il 2025-2026: non pulito (dichiarazione 2).

## Il periodo chiuso
Resta chiuso (`stock/VAULT.md`); si apre una volta sola per la variante che passa esame e revisione, con lo stesso codice. Condizioni scritte prima:
rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa non oltre 1,5 volte quella del 2016-2024, Sharpe sopra lo SPY. Valore:
conferma debole, per la dichiarazione 2.

## Cosa si consegna
`RISULTATI.md` (al massimo 20 righe, tabella base, A, B, C, D, SPY per base), `varianti.csv` (8 righe), `prova.py` (legge solo i file salvati sopra e
`stock/ricerca/contanti.py`; nessuno scarico), `VERIFICA.md` (ambiguità chiuse prima del calcolo: esposizione delle parti senza posizioni, giorni
mancanti, prestito già dentro la 116, quanti giorni tagliati dal limite di 2), serie giornaliere per variante, tabella degli scatti di D e delle volte
che B va a leva 1, controlli 1-4. **Dati che servono**: tutti già in casa (serie salvate, contanti, SPY). Nessun costo, nessuna registrazione.
Famiglia: **nuova, «gestione con leva sopra serie promosse»** (vicina alla 108); nessuno sconto per le prove (regola delle azioni dell'11 dicembre).

# Prova 306 (AS): ordini d'acquisto «a scatto» già pronti molto sopra il prezzo, per salire insieme alle impennate

Regole scritte da strategy-scout il 27 dicembre 2026 (giro delle 20:17), rilette e adottate dalla sessione principale **prima di ogni calcolo della prova**. Idea 329. Lo scout dice chiaro che **non ha un perché forte**: è la migliore di un giro debole.

**Da dichiarare**
* **Parenti, con i numeri già visti** (nessuna è questa prova, ma il verso è in parte già visto):
  * E-002 del programma 5 (12 monete, 2020-2022, al minuto): **vendere** con un ordine limite molto sopra perde al lordo (4 scarti, 24 ore: −1,72% su 1.333, 2021 −5,04%, 2022 +0,35%; 6 scarti: −2,29% su 443). Comprare allo stesso livello è il rovescio, prima dei costi e dello scivolamento: quindi positivo nel 2021 e negativo nel 2022;
  * E-001 (2020-2022): dopo una salita oraria di 3-5 scarti il prezzo in media continua (+1,5% a 24 ore), male nel 2022; J-002 e J-003 (entrata all'apertura dell'ora dopo): sul periodo C2 bene, sulle 100 monete di V2 **quanto un ingresso a caso nello stesso mese** (era il mercato);
  * prova 104 (rincorrere le fiammate delle monete piccole, −1,74% a operazione), prova 295 (comprare nella giornata di forte rialzo: +0,5-0,7% a evento, esame non passato), prove 34 e 171 (rotture: perdono o quasi zero).
* **Che cosa è nuovo, ed è la domanda**: l'ordine è già pronto e si entra **mentre** la salita avviene, sulle 100 monete di ogni momento, al livello in scarti orari, come conto intero e accanto a F5; e si chiede se rende più che comprare Bitcoin nelle stesse ore.
* Le tre celle sono **lo specchio esatto delle tre della prova 305** (5 scarti e 4 ore, 8 e 4, 5 e 24): non sono scelte sui numeri sopra.
* Il 2025 e il 2026 sono già stati visti da J-002/J-003: il periodo chiuso non si apre; chi passa si conferma in avanti.

## 1. Il perché
In un'impennata chi è venduto con leva viene chiuso a forza e compra a qualunque prezzo; chi arriva tardi compra dopo. Chi ha già l'ordine pronto entra prima di loro. Continua perché la leva torna sempre. **Contro**: non si offre niente a nessuno (si paga a mercato nel momento peggiore), è un segnale di solo prezzo, e molte salite di un'ora tornano indietro.
Fonte: idea mia. Il modo è quello classico delle rotture di volatilità (Larry Williams; per esempio il video «Larry Williams Momentum Intraday Breakout Strategy», https://www.youtube.com/watch?v=JbmD7sFqRXI, visto solo il titolo).

## 2. Dati e periodo
Solo sviluppo, 4 gennaio 2021 - 29 dicembre 2024. Candele a 1 ora (`vault.ore_sviluppo`), pannello (`vault.pannello_sviluppo`), funding vero. Universo: le 100 monete di F5 del giorno dell'ora t (`universo_del_giorno`, anche le rimosse poi), **senza BTCUSDT** (ordine minimo 50 USDT).
**Minuti**: per ogni moneta e giorno in cui il massimo orario tocca il livello (e per il giorno d'uscita) si scaricano le candele a 1 minuto dall'archivio pubblico di Binance (come ha fatto il revisore nella 305). Si taglia tutto dopo il 31 dicembre 2024.

## 3. Segnale ed esecuzione (la severa è quella ufficiale)
* sigma(t-1) = scarto tipo dei rendimenti logaritmici orari nelle 720 ore fino a t-1 compresa (almeno 500), come nella 305.
* Per ogni ora t e moneta senza posizione: `L = chiusura(t-1) * exp(k * sigma(t-1))`.
* L'ordine (d'acquisto a mercato che scatta a L) è attivo **dal minuto 1 al minuto 59** dell'ora (il minuto 0 serve a metterlo). Se l'apertura del minuto 1 è già a L o sopra, per quell'ora l'ordine non c'è.
* **Scatta** al primo minuto m con `massimo >= L` (basta toccare: così restano dentro le false rotture). Prezzo pagato: `max(L, chiusura del minuto m)`, più lo scarto.
* **Uscita** a mercato alla chiusura del minuto `m + 60*H`, meno lo scarto. Nessuno stop, nessun obiettivo. Nuovo ordine sulla stessa moneta dalla prima ora intera dopo l'uscita. Se le candele finiscono prima, si esce all'ultima chiusura. Ordine solo se l'uscita sta entro il 29 dicembre 2024.
* **Senza minuti** per quel giorno: scatta se il massimo orario è >= L e l'apertura dell'ora è < L; prezzo `max(L, chiusura dell'ora t)`; uscita alla chiusura dell'ora t+H.
* **Taglia**: ogni ordine vale il **5% del conto** (valore alla chiusura dell'ora t-1); al massimo **40 posizioni insieme** (200%). Priorità a chi scatta prima (minuto), a parità in ordine alfabetico; chi arriva a conto pieno si salta e si conta. Conto composto, valutato alle chiusure orarie.

## 4. Costi
Entrata e uscita a mercato: 0,05% per lato, scarto 0,01% su ETH e SOL e 0,02% sulle altre. Funding di ogni pagamento fra l'entrata e l'uscita.

## 5. Varianti (3, nessuna scelta dopo)
| nome | k | H |
|---|---|---|
| AS-A | 5 | 4 ore |
| AS-B | 8 | 4 ore |
| AS-C | 5 | 24 ore |

## 6. Cancello 0 e controlli
* **Cancello 0** (si legge una volta, sugli scatti veri prima di guardare rendimenti): almeno 40 giorni UTC diversi con uno scatto e almeno 5 in tre anni su quattro; e i minuti coprono almeno il 95% degli scatti. Altrimenti «inconcludente».
  Contati dallo scout solo sul massimo orario (senza la regola del minuto 1, nessun rendimento): AS-A 10.019 scatti in 1.290 giorni (1.716 / 2.742 / 3.219 / 2.342 per anno), AS-B 2.361 in 810 (374 / 684 / 851 / 452), AS-C 7.887 in 1.261 (1.357 / 2.140 / 2.525 / 1.865).
* Cinque controlli, tutti sulla **media netta per operazione** tranne il quarto:
  1. **Ore a caso**: per ogni ora con almeno uno scatto si estrae un'ora dello stesso anno, la stessa per tutte le monete di quell'ora; acquisto a mercato all'apertura, uscita alla chiusura dopo H ore (a t'+H), stessi costi; moneta senza candela saltata. 1.000 estrazioni, seme 306. Il vero deve superare il 95° percentile.
  2. **Contro Bitcoin**: la media di (netto dell'operazione − (chiusura di BTCUSDT all'ora t+H / chiusura all'ora t − 1)) deve essere sopra zero, con t l'ora dello scatto.
  3. **Scarto largo**: scarto 0,30% in entrata e in uscita: media ancora sopra zero.
  4. **Stop del conto**: stop a −35% dal massimo, letto alle chiusure orarie, chiude tutto e riparte il lunedì dopo: il composto in quattro anni resta sopra zero.
  5. **Senza i 5 giorni migliori** (per somma dei netti del giorno di scatto): media ancora sopra zero.

## 7. Esame e lettura (settimane lunedì-domenica)
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, 3 varianti nel conto, ogni anno positivo, t robusto da 3.
2. **Come compagna** (regola del 15 dicembre): 80% F5 + 20% variante, quota fissa, riportata ogni lunedì; base `risultati_duecentocinquantasettesima/base_F5.csv.gz`. Tutte: (a) Sharpe a 52 settimane almeno 0,10 sopra F5 da sola; (b) discesa più grande non più profonda; (c) anni negativi non più di F5; (d) Sharpe sopra F5 + 20% Bitcoin e discesa non più profonda; (e) guadagno di Sharpe sopra il 95° percentile di quello con le settimane della variante mescolate (10.000 giri, seme 306).
3. **Promettente** = cancello 0, i cinque controlli, e poi il punto 1 o il punto 2. Dal revisore.

## 8. Si riporta (descrittivo, senza verdetto e da non adottare)
Per variante e anno: scatti, saltati a conto pieno, giorni, media e mediana nette, quota in guadagno, composto, discesa alle chiusure orarie e sui minuti, esposizione massima e media, i 5 giorni migliori e peggiori; quanto si paga sopra L in media; il risultato con scarto 0,50%; l'ordine nel libro dal minuto 5; con BTC dentro; le settimane del Bitcoin sopra +5% e sotto −5%; correlazioni settimanali con F5, F5 con la tendenza, Bitcoin, OA-B e OA-C della 305; la base F5 con la tendenza per la compagna.

## 9. Se passa, prima del paper
Con 1.000 USDT ogni ordine vale 50 USDT da sola e 10 USDT all'80/20 (i minimi di 20 USDT di 5 monete restano fuori: da contare). Il bot non ha ordini a scatto rinnovati ogni ora, e il conto paper che copia il demo va controllato su questo tipo d'ordine (e sul limite di Binance agli ordini condizionati aperti). Ombra in avanti, revisione del percorso degli ordini, ok del proprietario.

## 10. Consegna
`trecentoseiesima.py`, `RISULTATI_TRECENTOSEIESIMA.md`, `risultati_trecentoseiesima/`, `research/trials/trecentoseiesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità. Il codice scaricato e i file stanno in cartelle separate.

## Chiuso prima del calcolo (27 dicembre 2026; verifica in `verifica_trecentoseiesima.md`, nessun rendimento guardato)
* **Cancello 0 passato**, minuti presenti al 100%: AS-A 10.013 scatti in 1.288 giorni (508 saltati a conto pieno), AS-B 2.341 in 801 (70), AS-C 8.088 in 1.259 (744); almeno 164 giorni in ogni anno.
* **Ore a caso, corretto**: uscita alla chiusura dell'ora t'+H-1, cioè **H ore esatte**, come l'operazione vera (il testo di sopra ne dava una in più).
* **Contro Bitcoin, corretto**: il rendimento di BTCUSDT si misura **sugli stessi minuti** dell'operazione (chiusura del minuto dello scatto → chiusura del minuto d'uscita), non sulle ore t e t+H; si scaricano i minuti di BTCUSDT per i giorni che servono.
* Ordine solo se c'è la chiusura dell'ora prima; tolto Bitcoin restano 99 monete; se manca il minuto 1 vale il primo minuto che c'è. Moneta libera dall'ora t+H+1; il posto fra i 40 resta occupato fino al minuto d'uscita compreso.
* Funding pagato nelle ore da t+1 a t+H; conto valutato come nella 305; uscita senza minuto: l'ultima chiusura disponibile (1 caso).
* Stop del conto: chiude a quella chiusura oraria con i costi a mercato, riparte il lunedì dopo e il massimo riparte da lì. Compagna: i cinque criteri, 10.000 giri, seme 306, stesse date della base F5.

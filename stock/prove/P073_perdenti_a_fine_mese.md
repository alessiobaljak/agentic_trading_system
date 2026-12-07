# Prova 73 — i perdenti dell'anno venduti allo scoperto nei giorni prima della fine del mese, contro lo SPY

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, committate prima del programma. È l'idea I116 di
`REGISTRO.md`, nella sola variante che lo scettico ha lasciato aperta («come pezzo della miscela, una sola variante»: `IDEE_DA_SSRN.md`,
pista 4 e allegato 1). Il proprietario l'ha approvata il 7 dicembre («Sì va bene»). Conta come **2 prove**: la strategia da sola e la
miscela con lei. Valgono le regole di `METODO.md`.

## Perché potrebbe funzionare

* **Lo studio.** Nathan, Suominen e Tasa, «The Intramonth Momentum Cycle» (2026; appendice
  https://danielrnathan.com/assets/pdf/The_Intramonth_Momentum_Cycle_Appendix.pdf). Il guadagno del momento (comprati i titoli saliti
  di più nell'anno, venduti quelli scesi di più) si concentra nei giorni prima della fine del mese.
* **Il motivo** (Etula, Rinne, Suominen e Vaittinen, *Review of Financial Studies* 33, 2020): a fine mese i fondi devono pagare in
  contanti e vendono; vendono soprattutto i titoli già deboli, che in quei giorni scendono di più.
* **Il lato che conta qui**: i perdenti contro il mercato, a pesi per capitalizzazione, nella finestra: −9,65 punti base al giorno
  (t −4,14), tabella IA.4 dell'appendice, 1980-2001 (numero controllato alla fonte dallo scettico il 7 dicembre).

## Sospetti, scritti prima

* **Prima del 2002 la concentrazione non è significativa**: vincenti meno perdenti 10,24 punti base al giorno nella finestra contro 7,01
  nel resto del mese, differenza 3,23 (t 0,84) (tabella IA.4). Il guadagno può essere il momento di sempre, non la fine del mese.
* **Il nostro periodo è dentro il campione degli autori** (1980-2025): non è una conferma indipendente.
* **Solo con i pesi per capitalizzazione**: a pesi uguali la finestra dà −6,01 punti base al giorno (t −2,76) per vincenti meno
  perdenti, cioè il contrario.
* **Il momento è bocciato da noi** (prova 13: Sharpe con i costi 0,59 contro 0,84 dello SPY) e la fine del mese anche (prove 6, 9, 14,
  40, 66 e 66b).
* **Stima dello scettico** (non una misura): solo perdenti contro lo SPY, t con i costi circa 1,8, 0,96 con i costi doppi.

## Previsione scritta prima

Da sola **non passa** (lo Sharpe del conto non può battere lo SPY stando nel mercato 6 giorni al mese). Nella miscela, probabilità di
passare circa **25%**: la parte più debole è il t con i costi doppi e senza marzo 2020.

## La regola (i numeri sono quelli dello studio e dello scettico, nessuno provato)

* **Il calendario.** I giorni di borsa sono quelli con la chiusura dello SPY di Alpaca. Per ogni mese, **τ** è l'ultimo giorno di borsa
  del mese; **τ−k** è il k-esimo giorno di borsa prima di τ.
* **Titoli.** L'S&P 500 del giorno τ−10, come le prove 11, 12, 31 e 70: composizione storica, cambi di simbolo, nessun sopravvissuto
  scelto dopo.
* **Il momento 12-2.** Per il mese m, il rendimento dalla chiusura dell'ultimo giorno di borsa del mese m−13 a quella dell'ultimo giorno
  di borsa del mese m−2 (11 mesi; l'ultimo mese saltato), con le chiusure rettificate per dividendi, frazionamenti e scissioni, come la
  prova 13. Servono le due chiusure, almeno 200 chiusure fra le due e la chiusura di τ−11; chi non le ha resta fuori.
* **I perdenti.** Fra i titoli con il momento: il **10% con il momento più basso** (il numero è n/10 per difetto; a pari valore in ordine
  alfabetico). Con meno di 300 titoli con il momento, quel mese si resta fuori.
* **I pesi: per capitalizzazione.** Capitalizzazione = azioni in circolazione × chiusura **non rettificata** di τ−11.
  * Le azioni sono quelle dichiarate alla SEC (`dei:EntityCommonStockSharesOutstanding`, `stock/prove/dati/P039_azioni.csv.gz`,
    `stock/dati/azioni_circolazione.py`): l'ultimo deposito **depositato** entro τ−11, riportato alla data di τ−11 con i frazionamenti
    avvenuti dopo la sua data di riferimento.
  * Un perdente senza il numero di azioni resta fuori e si conta. Se in un mese più del 20% dei perdenti non ha il numero di azioni, il
    mese si fa lo stesso con quelli che ce l'hanno, e si scrive.
* **Posizioni.**
  * All'asta di chiusura di τ−10: **venduti allo scoperto i perdenti per il 95% del valore del conto**, con i pesi per capitalizzazione,
    e **comprato lo SPY per il 95%**. Somma 1,9 volte il conto, sotto il limite di un conto con margine (2 volte), come le prove 29, 31
    e 70; il simulatore esegue le vendite prima degli acquisti. Le quantità si calcolano con il valore del conto e le chiusure di τ−10
    (come la prova 66: è solo la misura degli ordini), in azioni intere.
  * All'asta di chiusura di τ−4 si chiude tutto. Il conto tiene così i rendimenti da chiusura a chiusura dei giorni da τ−9 a τ−4 (sei
    giorni). Negli altri giorni il conto è in contanti.
* **I titoli che spariscono** dentro la finestra si chiudono come nella prova 70 (`liquida_dopo` 5).
* **Periodo.** Finestre da gennaio 2016 a dicembre 2024 (108 finestre al massimo). Il conto parte alla chiusura del 31 dicembre 2015 e
  finisce alla chiusura del 31 dicembre 2024.

## I costi (fissati prima, come la prova 70)

* I costi della prova 31 (`p011.costi_per`) per ogni titolo e per lo SPY: metà della mediana dello scarto misurato più 0,5 punti base di
  slittamento dove c'è, altrimenti 5 punti base più 2. Gli ordini all'asta di chiusura pagano come un ordine a mercato.
* Commissioni di Interactive Brokers «fisso».
* Prestito dei titoli venduti allo scoperto: **0,5% l'anno**, ogni notte sul valore venduto, come la prova 70.
* I contanti al tasso dei buoni del Tesoro, come le prove dalla 54.
* Versione con **tutti i costi raddoppiati**: il prestito all'1%.

## L'esame (uguale alla prova 70, oltre i contanti)

**Da sola**, devono essere vere tutte:
1. Sharpe oltre i contanti, con i costi, più alto del tenere lo SPY sugli stessi giorni;
2. Sharpe corretto ≥ 0,80, con tutte le serie del conto;
3. Sharpe oltre i contanti con i costi doppi sopra zero;
4. almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**, devono essere vere tutte:
1. costi doppi sopra zero;
2. correlazione con la miscela della prova 25 sotto 0,3;
3. miscela nuova (tre quarti la miscela, un quarto lei) più alta della miscela e dello SPY;
4. t della parte almeno 1,3, anche senza marzo 2020;
5. 80% dei 2000 campionamenti;
6. **condizione dello scettico, scritta prima**: i perdenti devono andare peggio dello SPY nella finestra più che nei giorni da 5 a 8 del
   mese. Si misura così: per ogni mese, il rendimento dei perdenti (gli stessi titoli, gli stessi pesi) meno lo SPY, da chiusura a
   chiusura, in punti base al giorno, prima dei costi, (a) nella finestra (da τ−10 a τ−4) e (b) dalla chiusura del 4° giorno di borsa
   del mese a quella dell'8°. La media di (a) deve essere più bassa della media di (b). Se no, quello che resta è il momento di sempre,
   non la fine del mese, e l'esame non è passato.

Le funzioni sono quelle delle prove 59-70.

**Da leggere accanto (non cambiano l'esito):**
* le tre letture di `confronti.righe`;
* l'alfa contro lo SPY con il suo t, e il beta;
* (a) e (b) della condizione 6, ciascuna con il t, e la stessa lettura nel resto del mese;
* la stessa regola **a pesi uguali** (lo studio dice che lì l'effetto si rovescia);
* la forma intera dello studio, da leggere: vincenti (il 10% con il momento più alto) comprati e perdenti venduti, pesi per
  capitalizzazione, 47,5% per lato, nella stessa finestra, con i costi;
* anno per anno, il 2020 e il 2022 a parte;
* quanti perdenti per mese, quanti senza il numero di azioni, i settori più presenti se la composizione storica li ha;
* i costi pagati, il prestito compreso;
* l'esame rifatto con le frazioni di azione, come la prova 70 (sola lettura).

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso, dal 2 gennaio 2025 al 30 settembre 2026, una volta. È la
prima apertura della famiglia «il momento dei titoli» (la prova 13 non l'ha aperto).

## Precisazioni prima del calcolo (7 dicembre 2026, dopo il programma e prima di qualsiasi esecuzione sui dati veri)

Il programma (`prove/p073.py`) chiude i punti che le regole lasciavano aperti; l'elenco intero è nella lista `AMBIGUITA` del
programma, che finisce anche nei risultati. Le scelte che contano di più:

* **La prima finestra è febbraio 2017, non gennaio 2016.** I prezzi di Alpaca partono fra novembre 2015 e gennaio 2016, e il momento
  12-2 chiede la chiusura della fine del mese m−13: come la prova 13 (dal 2017-02-01), le finestre con le posizioni sono al massimo
  95. Il conto parte lo stesso alla chiusura del 31 dicembre 2015 e i mesi prima stanno in contanti (la lettura più severa).
* **La composizione dell'indice a τ−10** è quella dell'ultima fine mese uguale o prima di τ−10 (il file della composizione ha solo
  le fine mese), come le prove 30 e 58.
* **Un'azienda con più simboli nell'indice** (per esempio GOOG e GOOGL) pesa una volta sola: la sua capitalizzazione si divide fra i
  suoi simboli.
* **Un perdente senza il numero di azioni non viene sostituito**; se nessun perdente l'ha, il mese resta in contanti.
* **Condizione 6, punto (b)**: i pesi di τ−11 contengono già il guadagno dei giorni 5-8 dello stesso mese, che renderebbe la
  condizione più facile. Decide la versione con i pesi riportati alla chiusura del 4° giorno di borsa del mese (il peso per il
  guadagno del titolo dal 4° giorno a τ−11 all'indietro, poi rinormalizzato); la versione con i pesi di τ−11 tali e quali si scrive
  accanto e non decide.
* **L'asta di chiusura** si simula con barre che hanno apertura, massimo e minimo uguali alla chiusura: l'ordine si esegue alla
  chiusura di τ−10 e paga metà scarto e slittamento come un ordine a mercato.

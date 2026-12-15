# Prova 228 (numero provvisorio), VP: vendere opzioni su Bitcoin ed Ether con i prezzi veri

Regole scritte il 15 dicembre 2026 dal cercatore di idee, **prima di ogni calcolo** e senza aver guardato nessun risultato nuovo. Da committare e numerare dalla sessione
principale. Sta accanto a `idee_2026-12-15_giro2017_opzioni.md` (dati e piattaforme, con le fonti). Le 225-227 sono già bozze: se i numeri cambiano, cambia solo il titolo.

## 1. Perché, e che cosa è già noto (il dubbio scritto prima)
* **Chi perde dall'altra parte**: chi compra protezione (put) dopo un calo e chi compra scommesse al rialzo (call lontane) paga un premio più alto di quello che poi serve: è il
  «premio della volatilità» (Carr e Wu, RFS 2009, «Variance risk premiums»; Coval e Shumway, JF 2001, «Expected option returns»; Bondarenko, 2014, «Why are put options so expensive?»: citati a
  memoria, da verificare) e, per il Bitcoin su Deribit, uno studio del 2017-2022 che misura un premio di varianza di 0,14 contro circa 0,02 dell'S&P 500 (risultato di ricerca del 15 dicembre,
  arXiv 2109.02776, titolo da verificare). L'indice DVOL ha prezzato più volatilità di quella uscita nel 73,6% dei giorni da aprile 2022 (CryptoQuant, risultato di ricerca).
* **Già provato e no**: la 110 con i prezzi veri (`REVISIONE_110.md`): la coppia al prezzo di oggi, ogni venerdì, BTC ed ETH, fa **+0,009% a settimana** (Sharpe 0,01); con lo scarto vero +0,10% (p 0,37).
  Il premio vero è l'87,3% di quello stimato dal DVOL; il pareggio chiede 87,1%. **Questa prova non rifà la 110**: prova **strutture diverse** (put lontana, strangolo, condor) e una
  regola con filtro, dove l'inclinazione delle opzioni (le put costano più delle call a pari distanza) potrebbe pagare quello che la coppia al prezzo di oggi non paga. Chi legge i risultati
  deve sapere che la serie «110 SS» dentro `compagne_f5/RASSEGNA.md` (Sharpe con F5 da 2,09 a 2,38) è la serie stimata: **quel guadagno non c'è** con i prezzi veri.
* **Il dubbio**: chi vende opzioni guadagna poco quasi sempre e perde molto nei crolli (110, giugno 2022: −25,7% in una settimana); sul conto da 1.000 USDT il contratto minimo (0,01 BTC lineare) è piccolo
  e l'atteso è basso (sezione 12).

## 2. I dati (e il cancello dei dati, prima di ogni calcolo)
Vedi `idee_2026-12-15_giro2017_opzioni.md` sezione 1. Si usano **solo** dati veri, mai la formula di Black e Scholes per il prezzo di una vendita (lezione della 110):
1. **Scambi veri delle opzioni di Deribit** del venerdì dalle 08:00 alle 09:00 UTC, per BTC ed ETH, dal 26 marzo 2021 al 27 dicembre 2024: da `research/data/deribit_opzioni/` (202 MB della revisione 110, se ci sono) o dall'archivio
   pubblico (oggi vuoto prima del 22 novembre 2024) o da Tardis (spesa: **solo dopo il sì del proprietario**).
2. DVOL orario e giornaliero (gratis, `get_volatility_index_data`), prezzi di consegna (gratis, `get_delivery_prices`), candele a 1 ora del perpetuo di Binance (per la volatilità realizzata).
3. **Cancello dei dati**: la prova parte solo se gli scambi esistono per almeno il **90% dei venerdì dello sviluppo per ogni moneta** (circa 185 su 205). Se no: **non si calcola sullo sviluppo**;
   si passa alla strada «in avanti» (sezione 10) e il verdetto sul passato è «senza dati». Niente prezzi stimati per sostituire quelli che mancano.

## 3. Le due fasce di strumenti e le settimane
* Opzioni **settimanali europee di Deribit** su BTC ed ETH, scadenza il venerdì alle 08:00 UTC. Si apre ogni venerdì alle 08:00 UTC e si chiude (scadenza) il venerdì dopo alle 08:00. 205 venerdì di apertura dal 26 marzo 2021 al 20 dicembre 2024
  (l'ultima scadenza è il 27 dicembre 2024: nessun dato dopo il 31 dicembre 2024).
* **Segnale e dati usati**: solo ciò che è chiuso alle 07:55 UTC del venerdì: DVOL (ultima candela oraria chiusa), volatilità realizzata dalle candele orarie, prezzo del sottostante. Le opzioni si «vedono» negli scambi dalle 08:00.
* **Prezzo di vendita vero** di ogni opzione: **mediana dei prezzi degli scambi in cui l'aggressore ha venduto** (campo `direction = sell`, cioè chi colpisce l'offerta di acquisto) di **quello strumento** fra le 08:00 e le 08:30; se meno di 2 scambi,
  fino alle 09:00; se ancora meno di 2, la struttura di quel venerdì **non si fa** (zero, soldi fermi) e il caso si conta. **Prezzo di acquisto vero** (le ali del condor): mediana degli scambi con `direction = buy`, stessa regola.
  Il prezzo è in moneta (BTC o ETH): in dollari = prezzo × indice del sottostante nello scambio (`index_price`).
* **Pagamento alla scadenza**: valore intrinseco in dollari con il **prezzo di consegna di Deribit** del giorno (`get_delivery_prices`); chi vende paga `max(S−K,0)` per una call, `max(K−S,0)` per una put (acquirenti delle ali: incassano).
  Semplificazione dichiarata: il margine è in dollari (come nelle opzioni lineari in USDC); le opzioni normali di Deribit regolate in moneta aggiungerebbero l'esposizione alla moneta: **non si conta**.
* **Costi**: commissione **0,03% del sottostante per opzione per lato** (provata sull'interfaccia pubblica: `taker_commission` 0,0003), al massimo il **12,5% del premio** (non verificato sulla pagina ufficiale); alla scadenza nel denaro **0,015%** del sottostante
  (la misura della 110; non verificata). Nessun altro scarto: il prezzo di vendita vero **contiene già** lo scarto di chi vende a mercato. Sensibilità, **non** per scegliere: (a) tutti i prezzi di vendita ridotti ancora dell'1% del premio; (b) consegna 0,03%;
  (c) prezzo = prezzo di riferimento (mark) meno 1,2% (lo scarto misurato dalla 110) dove gli scambi mancano. Le commissioni di 0,05% e 0,02% del proprietario valgono per i perpetui: qui valgono quelle vere di Deribit.
* **Quantità**: ogni variante vende nominale pari a **100% del capitale diviso 50% su BTC e 50% su ETH** (nominale = unità di sottostante × prezzo d'entrata; rendimento = guadagno in dollari / nominale di quella moneta, come la 110). Per A il capitale è anche il prezzo d'esercizio (copertura in contanti). Nessun cambiamento della quantità secondo i risultati.

## 4. Le varianti (fisse, quattro, una famiglia: stesso dato e stesso rischio)
Distanza dal prezzo: `d = z × DVOL × radice(7/365)`; prezzo d'esercizio = quello offerto più vicino a `S × exp(−d)` per le put e `S × exp(+d)` per le call.
* **A, put coperta in contanti** (z = 1,0): si vende una put; perdita massima = prezzo d'esercizio. Si fa ogni venerdì.
* **B, strangolo venduto** (z = 1,0 su tutti e due i lati): senza copertura, perdita teoricamente non limitata (misurata con la regola dei rischi, sezione 6).
* **C, condor di ferro** (strangolo z = 1,0 e acquisto delle ali z = 2,0; quantità: ogni coppia di ali al **10% di perdita massima della moneta**, quindi nominale = 10% / (distanza fra gli strike in percentuale del prezzo)): perdita massima fissata; più lento da riempire.
* **D, coppia al prezzo di oggi solo quando il premio è alto**: si vende la coppia (call e put al prezzo d'esercizio più vicino a `S`) soltanto se `DVOL ≥ 1,15 × volatilità realizzata sulle 168 ore precedenti (annualizzata)`, altrimenti niente (zero).
  Dichiarato: la coppia **senza filtro** è la 110 (già no, rivista con prezzi veri); D prova solo il filtro. Il filtro è fissato qui, **senza** aver guardato come cambia il rendimento della coppia della 110 (la revisione 110 ha dato soltanto il totale).
Fissi: z di A, B, C = 1,0; ali = 2,0; soglia di D = 1,15; 168 ore; mezz'ora di finestra. **Nessun'altra variante dopo i risultati.** Un solo conto: **1 famiglia nuova** per `asticella.py`.

## 5. Il cancello 0 contro F5 e G1 (prima di ogni rendimento)
La quota di monete in comune non ha senso (le varianti usano solo BTC ed ETH, F5 e G1 scelgono liste). Si usa:
1. **Correlazione settimanale** fra ogni variante e **F5** (`risultati_ventiquattresima/settimane_F5.csv.gz`) e **G1** («57 G1»), sulle settimane comuni 2021-2024. La posizione aperta il venerdì e chiusa il venerdì dopo si attribuisce alla settimana (lunedì-domenica)
   **in cui chiude**; è una scelta dichiarata, non cambia i numeri della miscela.
2. **Si ferma** se |correlazione| con F5 o con G1 supera **0,50** (è la stessa cosa con un altro nome); se la correlazione è sotto −0,30 si scrive «è il contrario di F5» (come la 193). Per le vendite di volatilità la correlazione bassa è l'ipotesi, quindi **la parte che interessa
   è l'opposto**: si scrive anche la correlazione con la **variazione assoluta settimanale di Bitcoin** e con il Bitcoin nelle **10% settimane peggiori** (per costruzione negativa: serve a sapere quanto).
3. Si scrive la correlazione con il rendimento settimanale di Bitcoin tenuto. Nessuna soglia.

## 6. Il rischio delle settimane peggiori (regole di bocciatura, scritte prima)
Per ogni variante, sul 2021-2024: la settimana peggiore, le 5 peggiori, la perdita media del 5% peggiore (ES 5%), la discesa massima, e **la settimana del 17 giugno 2022** da sola (nella 110, −25,7% con i prezzi stimati). Si rifà anche il calcolo **con il margine**: capitale usato = 40% del nominale (margine
della revisione 110: circa il 37% a leva 1), rendimento sul capitale usato.
**La variante non è «promettente» se**: la settimana peggiore è più profonda di **−15% del nominale** (per C: −10%), oppure la discesa massima è più profonda di **−35%**, oppure con le **3 settimane peggiori ingrandite di 1,5 volte** il rendimento medio diventa negativo.
Sul conto da 1.000 USDT una perdita di 15% in una settimana vale 150 USDT: sopra quella soglia la strategia non è usabile qui, qualunque sia lo Sharpe.

## 7. L'esame (sviluppo fino al 31 dicembre 2024; come le prove recenti)
Per ogni variante, dopo i costi: rendimento medio settimanale positivo e **ogni anno positivo** (2021 parziale dal 26 marzo, 2022, 2023, 2024), **t robusto da 3**, **Sharpe corretto da 0,80** con dispersione simmetrica e settimane efficaci (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, `research/programma6/ASTICELLA.md` sezione 7),
senza le 5 settimane migliori il rendimento resta positivo, le settimane saltate per mancanza di scambi **meno del 25%** (altrimenti «inconcludente»), e le regole del rischio della sezione 6. Prima dei costi, il margine medio a settimana (premio incassato meno pagamento alla scadenza) positivo e almeno 0,25% del nominale (la 110 trovò 0,25% per la coppia).
Con circa 205 settimane il t da 3 chiede uno Sharpe annuo di circa 1,5: è alto, ed è giusto che lo sia.

## 8. La regola delle compagne (proprietario, 15 dicembre; prova 224)
Una variante che perde in qualche anno **non si butta** se, accanto a F5 con quote fisse, fa meglio. Come `DUECENTOVENTIQUATTRESIMA.md`, scritta prima:
* Base **F5** (colonna `netto`) e, in un secondo conto, **G1** («57 G1»); riferimento 80% base + 20% Bitcoin tenuto (come la 205 A).
* Condizioni sulla scelta 2021-2024 (le cinque della 224): Sharpe della miscela 80% base + 20% variante **almeno 0,10 sopra** la base sola; discesa non più profonda; anni negativi non di più; Sharpe sopra la miscela con il Bitcoin; e il **controllo contro il caso** (200 mescolamenti delle settimane della variante, seme **228**; il guadagno vero sopra il 95° percentile).
  Candidata esclusa se la correlazione settimanale con la base supera 0,5. Almeno 150 settimane nel 2021-2024.
* Per le prove dalla 184 il 2025-2026 è chiuso: si scrive «passa la scelta, conferma da fare». Nessuna decisione finché il proprietario non ha visto i risultati («prima di qualsiasi decisione fammi vedere i risultati»).
* **Condizione in più per un venditore di rischio**: con la miscela, la settimana peggiore della miscela non più profonda della settimana peggiore della base sola di più di 3 punti, e la settimana del 17 giugno 2022 mostrata a parte.

## 9. Il periodo
Sviluppo: dal 26 marzo 2021 al **31 dicembre 2024** (ultima scadenza 27 dicembre 2024). **Dal 1° gennaio 2025 chiuso** (`research/VAULT.md`; dati con `research/src/vault.py`): **non si scaricano e non si guardano scambi di Deribit dal 2025 prima dell'apertura**; l'archivio
pubblico li ha già (dal 22 novembre 2024 in poi), quindi **la regola va rispettata dal programma**: la finestra di scarico si chiude al 31 dicembre 2024 e il codice rifiuta date dopo (controllo con `vault.controlla_serie` per le serie settimanali). Si apre una volta sola, con lo stesso codice, per una variante che ha
passato esame e revisione (`vault.segna_apertura(228, motivo)`).

## 10. Se mancano i dati dello sviluppo: la misura in avanti (da oggi)
La sessione principale fa partire **una fotografia oraria** (almeno ogni venerdì alle 08:00 UTC) di `public/get_book_summary_by_currency` (BTC ed ETH, opzioni): offerta, domanda, prezzo di riferimento, volatilità implicita, prezzo del sottostante, interesse aperto, un file al giorno. Con le stesse varianti A-D e il prezzo di
vendita = **l'offerta di acquisto della fotografia delle 08:00** (non il prezzo di riferimento), si misura **in avanti** dal venerdì 18 dicembre 2026. Verdetto non prima di **52 venerdì** (17 dicembre 2027); con 26 venerdì solo «inconcludente / da fermare» se il rendimento medio è sotto zero con t < −1. Il giudizio in avanti è **una misura**, non un esame sul passato: non cambia la soglia dello Sharpe corretto
per le prove nuove (la regola del 23 novembre vale: si giudica una volta quando viene scelta).

## 11. Cosa si consegna
`research/programma7/duecentoventottesima.py`, `RISULTATI_DUECENTOVENTOTTESIMA.md`, `risultati_duecentoventottesima/` (una riga a venerdì e variante: strumenti scelti, prezzi, scambi trovati, premio, pagamento, costi, rendimento; elenco dei venerdì saltati), le serie settimanali, ogni variante in `research/trials/`
(anche se no). A schermo al massimo 20 righe. Riportare: il cancello dei dati (quanti venerdì per moneta), il cancello 0, la tabella del rischio, per anno e per moneta, il confronto con la serie stimata della 110 (rapporto fra prezzo vero e stimato per le stesse settimane, **solo informazione**).

## 12. Stima per la sessione principale (USDT l'anno su 1.000, se riesce / probabilità / atteso)
Il margine vero fra premio e pagamento per la coppia è circa lo 0,25% del nominale a settimana (circa 13% l'anno lordo = 130 USDT a nominale 100%); dopo le commissioni resta poco. La parte nuova (inclinazione delle put lontane, condor) può dare di più o dare niente. Il contratto minimo
fa sì che con 1.000 USDT si metta al massimo 2 contratti BTC da 0,01 o circa 7 ETH da 0,1. **+100 / 0,05 / circa 5.** Costo della prova: zero se i 202 MB ci sono; 350-700 dollari per un mese di Tardis solo se mancano (decide il proprietario). Si propone di **farla solo se i dati ci sono già**; altrimenti di far partire la fotografia oraria (costo zero) e di tornarci fra sei mesi.

# Prova 19: la fabbrica in giornata, con le barre al minuto (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il proprietario, 12 dicembre 2026: «non sto cercando strategie da 7% annuo [...] le strategie ed idee provate devono essere centinaia,
migliaia se serve per trovare quella giusta». La prova 18 (111 segnali giornalieri fra azioni) non ha dato niente: mediana dello Sharpe netto
−0,29, massimo 0,38. Qui la griglia va dove il guadagno per scambio può essere più alto e i costi si pagano su movimenti più grandi:
**dentro la seduta, con le barre al minuto, nessuna posizione la notte**. Ogni cella è una variante registrata. Protezioni contro la fortuna:
(1) la griglia intera è scritta qui e in `griglia.py` (il programma che la genera; il numero e l'elenco sotto vengono da lì), e non si allarga
dopo aver visto i risultati (un'aggiunta è una prova nuova); (2) ogni famiglia è contata; (3) sconto per il numero di varianti; (4) le
vincitrici passano da backtest-auditor e poi dal periodo chiuso, una volta sola ciascuna.

Cercato nel registro (`REGISTRO.md`): la prova 8 (SPY, ultima mezz'ora contro la prima, fallita) e la 14 (stessa mezz'ora del giorno prima,
regole scritte, mai eseguita) esistono. Questa griglia **non** ripete la 14 (il segnale «stessa mezz'ora» resta lì); la famiglia 6 contiene la
forma della prova 8 applicata anche alle azioni (sull'SPY da solo è già bocciata: nel rapporto si scrive a parte il sottogruppo SPY).

## Le fonti (autori, titolo, anno; quelle marcate [verificata] le ho trovate con la ricerca, le altre sono da memoria: il ricercatore le ricontrolla)
* Rottura dell'apertura: Zarattini, Barbon e Aziz 2024, «A Profitable Day Trading Strategy For The U.S. Equity Market», SSRN 4729284 /
  Swiss Finance Institute 24-98 [verificata] (barre da 5 minuti, solo azioni con volume insolito all'inizio: «stocks in play»); Zarattini e
  Aziz 2023, «Can Day Trading Really Be Profitable?», SSRN 4416622 [verificata] (QQQ); Crabel 1990, *Day Trading with Short Term Price
  Patterns and Opening Range Breakout* (libro). I guadagni dichiarati dagli autori NON contano: gli autori vendono formazione; l'idea si
  prova sui nostri dati e con i nostri costi.
* Falsa rottura: Brooks 2012, *Trading Price Action: Trading Ranges* (libro); discussioni di trader sul «failed breakout».
* Salto d'apertura: Berkman, Koch, Tuttle e Zhang 2012, «Paying attention: overnight returns and the hidden cost of buying at the open»,
  *Journal of Financial and Quantitative Analysis* (chi compra all'apertura spinge su il prezzo, poi il prezzo rientra).
* Volume e movimento: Campbell, Grossman e Wang 1993, «Trading volume and serial correlation in stock returns», *Quarterly Journal of
  Economics* (dopo un calo con volume alto il prezzo tende a rimbalzare, senza volume tende a continuare).
* Prezzo medio del giorno (VWAP): Zarattini e Aziz 2023, «Volume Weighted Average Price (VWAP) The Holy Grail for Day Trading Systems»,
  SSRN 4631351 [verificata] (QQQ 2018-2023; Sharpe dichiarato circa 2; copie fatte da altri su QuantConnect hanno trovato molto meno:
  non conta come prova).
* Inizio e fine della seduta: Gao, Han, Li e Zhou 2018, «Market intraday momentum», *Journal of Financial Economics*.
* Scarto dall'indice che rientra: Nagel 2012, «Evaporating liquidity», *Review of Financial Studies* (il rimbalzo paga chi fornisce
  liquidità a chi vende in fretta; più forte nei giorni agitati). Idea nostra nella forma al minuto.
* Salto di un minuto (notizie implicite): Chan 2003, «Stock price reaction to news and no-news: drift and reversal after headlines», *Journal
  of Finance* (dopo una notizia il prezzo continua, senza notizia rientra). Qui la notizia non c'è come testo: la si legge dal volume (idea
  nostra: un movimento grande in un minuto con volume enorme = notizia; senza volume = nessuna notizia).
* Livelli di ieri (massimo, minimo, chiusura): supporti e resistenze, Murphy 1999, *Technical Analysis of the Financial Markets* (libro) e
  forum di trader; da noi già provati sulle crypto (prova 171 delle crypto: non portava soldi); qui sulle azioni con minuti e costi.
* Ricerca automatica: Gu, Kelly e Xiu 2020, «Empirical asset pricing via machine learning», *Review of Financial Studies*; López de Prado
  2018, *Advances in Financial Machine Learning* (libro: prova «in avanti» a finestre, nessuna regola scelta guardando il periodo di prova).

## Dati (quanto pesa scaricarli)
* **Strumenti**: SPY, QQQ, IWM + le **30 azioni più scambiate in dollari del mese prima**, mese per mese (`dati_comuni.universo_mensile(500)`,
  le prime 30 righe di ogni mese: già ordinate per dollari scambiati; prezzo almeno 5 $). Scelta mia: 30 e non 50, perché con le prime 30 l'ipotesi di
  costo (0,02% per lato) è la più credibile e il download è più leggero. Dal conto sull'elenco già salvato (non dai prezzi): **168 azioni
  diverse in 107 mesi, 3.859 coppie titolo-mese** (con il mese prima, per le medie a 20 giorni). Con 50 sarebbero state 226 azioni e 6.293 coppie.
* **Barre al minuto di Alpaca** (`barre_alpaca(..., "1Min", ...)`, tutte le borse, aggiustate «all»), 1° gennaio 2016 – 31 dicembre 2024.
  Stima del peso (da misurare con un mese di prova prima di lanciare tutto): per titolo-giorno 390 barre di seduta più le barre fuori seduta
  che Alpaca restituisce comunque (non si possono togliere nella richiesta); circa 55-80 milioni di righe per le azioni e circa 4,5 milioni per
  i tre fondi; 10.000 righe per richiesta, quindi 6.000-8.000 richieste: **ore di scarico (stima 2-5), gratuito**. Si salva in file compatti per titolo
  (giorni × 390 minuti; apertura, massimo, minimo, chiusura, volume, prezzo medio), solo la seduta 09:30-15:59.
  **Riduzione ammessa, una sola**: se dopo il mese di prova il download supera 8 ore, si scende alle prime 20 azioni; si scrive nel rapporto; il numero
  delle varianti non cambia.
* Nessun'altra fonte: il salto d'apertura si misura con le stesse barre al minuto (apertura della prima barra contro chiusura dell'ultima barra
  del giorno prima), senza prezzi d'asta (la revisione del 12 dicembre sulla prova 13 dice che il prezzo d'asta non si ricava dai minuti).

## Come si leggono i dati (uguale per tutte le varianti)
* Il tempo si conta in **barre di seduta k = 0...389** (k=0 è 09:30-09:30:59; k=389 è 15:59). Una barra k vale solo nei giorni con almeno 380 barre di
  seduta: le mezze giornate (dopo il Ringraziamento, vigilia di Natale, 3 luglio) si saltano. Barra senza scambi: aperta, massima, minima e chiusa
  = chiusura precedente, volume 0.
* **Mai guardare avanti**: un segnale che usa le barre fino alla k−1 compresa si esegue all'**apertura della barra k** (la prima della quale il
  segnale non conosce nulla). Mai la barra del segnale.
* **U** (unità di movimento) di uno strumento al giorno d = media, sui 20 giorni di seduta prima di d, di (massimo − minimo) / apertura del giorno.
  Serve almeno 15 giorni validi, altrimenti lo strumento non opera il giorno d.
* **Volume normale** della barra j = media del volume della barra j nei 20 giorni prima (almeno 15 validi); per una finestra di barre è la somma
  delle medie. **ρ(finestra)** = volume della finestra / volume normale della finestra.
* **Salto d'apertura** g = apertura della barra 0 / chiusura della barra 389 del giorno di seduta precedente − 1. **Prezzo medio del giorno
  (VWAP)** alla barra k−1 = somma(prezzo medio della barra × volume) / somma(volume) sulle barre 0...k−1.
* Un segnale che scorre le barre prende **il primo scatto del giorno** per strumento (una sola operazione per strumento e per giorno e per variante).
  Nessun scatto prima della barra 5 e nessuna entrata dopo la barra 330 (15:00), salvo dove scritto (famiglia 6).
* Giorni della prova: dal 1° febbraio 2016 (20 giorni di partenza) al 31 dicembre 2024; la famiglia 11 dal 1° gennaio 2019.

## Come si opera (tutte le varianti)
* **Uscita comune**: tutte le posizioni sono chiuse **a mercato alla chiusura della barra 388 (15:58:59)** al più tardi: nessuna notte, e niente
  asta di chiusura (il prezzo d'asta non è misurabile). «Dopo N minuti» = apertura della barra e+N (e = barra d'entrata), al più la fine seduta.
* **Stop e obiettivo** (dove scritti): controllati su ogni barra dopo l'entrata. Stop: se l'apertura della barra è oltre lo stop si esce all'apertura,
  altrimenti allo stop. Obiettivo: si esce all'obiettivo solo se il massimo (per i lunghi) lo supera di almeno 1 centesimo. Stop e obiettivo nella stessa
  barra: vale lo stop.
* **Forma «singolo»**: ogni strumento con scatto fa la sua operazione, peso 1/Nu (Nu = strumenti validi del giorno, circa 33): lordo massimo 1, senza leva.
  **Forma «classifica»**: fra le sole azioni valide (almeno 20) si comprano le 5 col valore più alto o più basso e si vendono le 5 opposte, peso 1/10 ciascuna.
  Capitale 1, rendimento giornaliero aritmetico = somma dei pesi × rendimenti netti delle operazioni; i giorni senza operazioni valgono 0.
* **Costi, ordini a mercato** (le varianti «mercato»), per lato sul valore: **0,02%** (ipotesi di `stock/README.md` per SPY, QQQ, IWM e le azioni
  più scambiate: copre mezzo scarto fra denaro e lettera, circa 0,005% su SPY e 0,01-0,02% sulle azioni, più lo slittamento); **0,04%** se l'ordine parte
  nelle barre 0-4 (primi 5 minuti: scarti più larghi); **0,04%** per le uscite a stop (lo stop va a mercato: slittamento in più); gli obiettivi pagano 0,02%
  (prudente: nessuno sconto da ordine limite). Più: tassa SEC 0,00206% e tassa FINRA 0,000166 $ per azione (divisa per il prezzo) sul **venduto**
  (anche per aprire un corto) [FINRA: valore 2025 da ricontrollare]. Commissione Alpaca 0. Prestito dei corti: nessun costo (non si tiene la notte;
  [da verificare su Alpaca]). Azioni non vendibili allo scoperto: oggi non c'è la storia; le prime 30 per scambi sono tutte facili da vendere, limite dichiarato.
* **Costi, varianti «limite»** (copia con ordine limite **solo in entrata** di ogni variante «contro»: sono le varianti che comprano dopo un calo o
  vendono dopo un rialzo, quelle dove un ordine limite ha senso): il prezzo limite è la **chiusura della barra del segnale**, valido 3 barre (k, k+1, k+2); si compra solo se
  il minimo di una di quelle barre è **strettamente sotto** il limite (si vende solo se il massimo è strettamente sopra); prezzo di esecuzione = il
  limite; costo 0,005% per lato (spese e imprecisioni, niente scarto); se non si esegue, nessuna operazione (si contano le non eseguite). Uscita e
  stop come nelle varianti a mercato, contati dalla barra successiva a quella dell'esecuzione; «dopo N minuti» conta dalla barra pianificata.
  Motivo: chi compra a limite sotto il prezzo viene eseguito soprattutto quando il prezzo continua a scendere (selezione avversa): lo si misura, non lo si ipotizza.
* **Non modellato (limite dichiarato)**: l'impatto del proprio ordine (piccolo per il conto previsto), gli ordini rifiutati, la regola americana
  dei conti sotto 25.000 $ (massimo 3 operazioni in giornata ogni 5 giorni: **vale per il demo e per i soldi veri**; una strategia in giornata la viola per
  costruzione, quindi se una candidata passa tutto, serve sapere se il conto la consente prima del demo: domanda al proprietario, non una condizione della prova).

## Le famiglie e le varianti (tutte e sole queste; verso «con» = nella direzione del segnale, «contro» = al contrario)
1. **Rottura dell'apertura (ORB)** [48]. Intervallo = barre 0...R−1 (massimo e minimo). Scatto = prima barra j ≥ R con chiusura sopra il massimo (lungo) o sotto il minimo (corto);
   entrata all'apertura della barra j+1. Niente operazione se (massimo − minimo)/apertura < 0,10%. R ∈ {5, 15, 30}; filtro ∈ {nessuno; ρ(barre 0...R−1) ≥ 1,5};
   uscita ∈ {fine seduta; stop all'estremo opposto dell'intervallo; stop al centro; stop all'estremo opposto + obiettivo a 2 volte l'ampiezza dell'intervallo sopra l'entrata};
   direzione ∈ {tutte; solo nel verso del salto d'apertura g (g=0: niente)}. 3×2×4×2 = 48.
2. **Falsa rottura** [18, tutte «contro»]. Dopo uno scatto come in 1 (j ≤ 300), se entro le F barre successive una chiusura torna dentro l'intervallo, si entra **all'opposto**
   (verso il centro) all'apertura della barra dopo il rientro; stop = estremo toccato dalla rottura; obiettivo ∈ {centro dell'intervallo; estremo opposto; solo fine seduta}.
   R ∈ {5, 15, 30}, F ∈ {5, 15}. 3×2×3 = 18.
3. **Salto d'apertura** [57]. |g| ≥ soglia × U. Forma «singolo», **contro** (vendere il salto in su, comprare quello in giù): soglia ∈ {0,25; 0,5; 1,0}, entrata ∈ {barra 1, 5, 30},
   uscita ∈ {fine seduta; dopo 60 minuti; riempimento (obiettivo = chiusura di ieri; altrimenti fine seduta)} = 27. Forma «singolo», **con** (stessa soglia e entrata, uscita ∈ {fine seduta; 60 minuti}) = 18.
   Forma «classifica» (si ordina per g/U alle barre e; contro = si vendono i 5 salti in su più grandi e si comprano i 5 in giù; con = al contrario): entrata ∈ {1, 5, 30}, uscita ∈ {60 minuti; fine seduta},
   verso ∈ {contro, con} = 12. Totale 27+18+12 = 57.
4. **Volume dei primi minuti** [24]. Dopo le barre 0...M−1: se ρ ≥ soglia e |x| ≥ 0,2·U, con x = chiusura della barra M−1 / apertura della barra 0 − 1: entrata all'apertura della barra M, verso «con» = segno di x. M ∈ {5, 15, 30},
   ρ ∈ {2, 4}, verso ∈ {con, contro}, uscita ∈ {fine seduta; 60 minuti}. 3×2×2×2 = 24.
5. **Prezzo medio del giorno (VWAP)** [21]. x(k) = (chiusura k−1 − VWAP k−1) / (U × chiusura k−1); scatto = prima barra k ∈ [30, 330] con |x| ≥ soglia ∈ {0,25; 0,5; 0,75}; entrata all'apertura di k.
   «Contro» (prezzo sopra il VWAP: si vende): uscita ∈ {rientro (alla prima chiusura dall'altra parte del VWAP; altrimenti fine); 30 minuti; fine seduta} = 9. «Con»: uscita ∈ {incrocio contrario; 30 minuti; fine seduta} = 9.
   **Fondi sempre dentro**: solo SPY, QQQ, IWM, peso 1/3 ciascuno; alle barre k = 30, 30+d, 30+2d, ... ≤ 360 lungo se la chiusura k−1 è sopra il VWAP, corto se sotto; si cambia solo quando il segno cambia (a mercato);
   fuori alla fine seduta; d ∈ {5, 15, 30} = 3. Totale 21.
6. **Inizio e fine della seduta** [24]. Segnale: prima mezz'ora = chiusura barra 29 / apertura barra 0 − 1; penultima = chiusura barra 359 / apertura barra 330 − 1; somma delle due. Entrata all'apertura della barra e ∈ {360 (15:30), 375 (15:45)};
   uscita chiusura barra 388; filtro ∈ {tutti (segno qualunque, mai zero); |segnale| ≥ 0,25·U}; verso ∈ {con, contro}. 3×2×2×2 = 24. (Qui le entrate dopo la barra 330 sono ammesse.)
7. **Impulso con volume** [48]. Scatto = prima barra k ∈ [30, 330] con |x| ≥ soglia·U, x = chiusura k−1 / apertura k−L − 1 (movimento delle ultime L barre); filtro volume: ρ(barre k−L...k−1) ≥ 3 (si) oppure nessuno (no);
   entrata all'apertura di k, verso «con» = segno di x; uscita dopo la tenuta. L ∈ {5, 15, 30}, soglia ∈ {0,25; 0,5}, tenuta ∈ {15, 60} minuti, verso ∈ {con, contro}, volume ∈ {si, no}. 3×2×2×2×2 = 48.
8. **Scarto dall'indice** [24]. z = rendimento dello strumento − rendimento dello SPY sulla stessa finestra (SPY escluso). «Classifica» [12]: al tempo t ∈ {60, 120, 210}, z = chiusura(t−1)/apertura(0) − 1 meno lo stesso per SPY, solo azioni;
   contro = si comprano le 5 col z più basso e si vendono le 5 col più alto; con = al contrario; entrata apertura barra t; uscita ∈ {60 minuti; fine seduta}; 3×2×2 = 12. «Singolo» [12, tutte contro]: scatto = prima barra k ∈ [30, 330]
   con |z| ≥ soglia·U sulle ultime L barre; L ∈ {15, 30, 60}, soglia ∈ {0,25; 0,5}, tenuta ∈ {30, 60} = 12.
9. **Salto di un minuto (notizie implicite)** [24]. Scatto = prima barra j ∈ [10, 330] con |chiusura/apertura − 1| ≥ soglia·U, soglia ∈ {0,1; 0,2; 0,3}. «Notizia» se il volume della barra è ≥ 5 volte il normale, «senza notizia» se < 2 volte (fra 2 e 5: niente operazione).
   Quattro casi: notizia con, notizia contro, senza notizia con, senza notizia contro; entrata all'apertura j+1; tenuta ∈ {15, 60}. 3×4×2 = 24. (La coppia ipotizzata dallo studio è notizia-con e senza-notizia-contro; si registrano tutti e quattro.)
10. **Livelli di ieri** [16]. Livello = massimo e minimo di ieri («massimo_minimo») oppure chiusura di ieri («chiusura»). Scatto = prima barra j ≥ inizio con attraversamento (chiusura j−1 dalla parte vecchia, chiusura j dalla parte nuova; per «chiusura» la parte vecchia è
    quella dell'apertura di oggi rispetto a ieri; apertura uguale a ieri: niente). Attraversamento verso l'alto = lungo se «con», corto se «contro». Entrata all'apertura j+1. verso ∈ {con, contro}, uscita ∈ {60 minuti; fine seduta}, inizio ∈ {5, 30}. 2×2×2×2 = 16.
11. **Ricerca automatica con dati nascosti** [12]. Ogni 30 minuti (barre k = 30, 60, ..., 330) e per ogni strumento si calcolano caratteristiche con le sole barre fino a k−1 (tutte divise per U dove sono movimenti): rendimenti delle ultime 5, 15, 30, 60 barre; rendimento dall'apertura;
    salto d'apertura g; distanza dal VWAP; ρ delle ultime 15 barre; posizione dentro il minimo-massimo del giorno; ora (k); rendimento dello SPY sulle ultime 30 barre e dall'apertura; rendimento di ieri; U in percentuale. Obiettivo: rendimento dall'apertura di k all'apertura di k+h, diviso U.
    Si va **in avanti a un anno alla volta**: per ogni anno y = 2019...2024 il modello è addestrato su tutti gli anni da 2016 a y−1 e usato solo su y (nessun dato di y entra nell'addestramento; fra addestramento e prova si lasciano fuori gli ultimi 5 giorni). Nessuna regolazione dei parametri: ridge (alfa 10, caratteristiche standardizzate) e alberi potenziati
    (`HistGradientBoostingRegressor`, profondità 3, tasso 0,05, 200 iterazioni, almeno 2.000 esempi per foglia, penalità 1,0, seme 19) sono fissati qui. Si opera quando |previsione| supera il quantile q (95 o 99) delle |previsioni| sull'addestramento; verso = segno della previsione; entrata all'apertura di k;
    uscita dopo h minuti; una sola operazione per strumento e giorno (il primo scatto). h ∈ {15, 30, 60}, modello ∈ {ridge, alberi}, q ∈ {95, 99}: 3×2×2 = 12. Periodo di prova 2019-2024 (anni da giudicare: 6). `scikit-learn` è già in `requirements-ricerca.txt`.

## Il conto esatto delle varianti
**462 varianti**: 316 a mercato + 146 copie con ordine limite (le varianti «contro»). Elenco per famiglia (mercato + limite = totale):
rottura dell'apertura 48+0 = 48; falsa rottura 18+18 = 36; salto d'apertura 57+33 = 90; volume dei primi minuti 24+12 = 36; prezzo medio del giorno 21+9 = 30;
inizio e fine della seduta 24+12 = 36; impulso con volume 48+24 = 72; scarto dall'indice 24+18 = 42; salto di un minuto 24+12 = 36; livelli di ieri 16+8 = 24; ricerca automatica 12+0 = 12.
Somma: 48+36+90+36+30+36+72+42+36+24+12 = **462**. Famiglie: **11**. Generate da `griglia.py` (ogni nome è unico; lanciandolo dà lo stesso conto; un conto diverso = errore, si ferma tutto).
Le varianti «limite» hanno lo stesso segnale di quelle a mercato, ma restano varianti diverse: scegliere la migliore delle due colonne è una scelta, e si conta.

## L'esame (per ogni variante)
`ricerca/prova_001/esame.py` non modificato (rendimenti giornalieri netti contro lo SPY tenuto sugli stessi giorni; probabilità di battere lo SPY almeno 0,80), più:
* **conto delle prove**: probabilità che non sia fortuna con lo sconto di Bailey e López de Prado (come `prova_018/conto.py`), **N = 462**, V = dispersione degli Sharpe di **tutte** le varianti eseguite (nessuna esclusa), giorni efficaci dell'esame. Accanto, non ufficiale: N = 11 famiglie
  e il conto a famiglie per correlazione (`conto.py` riusato).
* **Candidata** = passa `esame.py`, **con** lo sconto probabilità ≥ 0,80, ogni anno solare positivo (anche l'anno parziale), t robusto (20 ritardi) ≥ 3, beta verso lo SPY fra −0,3 e +0,3, Sharpe sopra lo SPY, **almeno 1.000 operazioni** (sotto: «non misurabile», conta in N lo stesso), e tre controlli di tenuta (non cambiano N):
  (a) **costi doppi** (0,04% per lato, 0,08% per stop e primi 5 minuti, limite 0,01%): rendimento netto ancora positivo; (b) **un minuto di ritardo** (entrata un'apertura dopo): rendimento netto ancora positivo;
  (c) **togliendo i 10 giorni migliori** il rendimento resta positivo (lezione della revisione della prova 17: pochi eventi facevano il 55% del guadagno).
* Accanto, per capire: Sharpe senza costi; per operazione, il guadagno lordo medio in punti base contro il costo in punti base; operazioni al giorno; percentuale di ordini limite non eseguiti; anni negativi; il sottogruppo SPY/QQQ/IWM e quello delle azioni; la sensibilità che azzera i salti sopra +100% (dati sporchi della prova 18).

## Cosa si consegna
`RISULTATI.md` (tabella delle 462 varianti ordinate per Sharpe netto: Sharpe, rendimento annuo, discesa, t robusto, probabilità con e senza sconto, anni negativi, beta, operazioni, guadagno lordo e costo per operazione in punti base, esito dei tre controlli), distribuzione degli Sharpe (per vedere quanto ci si aspetta dal caso: mediana, 90° percentile), le prime 10, `varianti.csv` (una riga per variante, anche fallita), `VERIFICA.md` (le ambiguità chiuse, scritto prima del calcolo), codice e serie in `risultati/`, e **`griglia.py` non modificato**. Alla sessione principale al massimo 20 righe.
Le candidate vanno a backtest-auditor; poi il periodo chiuso, una volta sola ciascuna.

## Cosa serve nel periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre per la variante che passa esame e revisione, **con lo stesso codice e gli stessi 33 strumenti scelti con la stessa regola** (le prime 30 per dollari del mese prima, dati di dicembre 2024 in poi), 1° gennaio 2025 - oggi: rendimento netto positivo; Sharpe almeno la metà
di quello di sviluppo; discesa più grande non oltre 1,5 volte; Sharpe sopra lo SPY; beta fra −0,3 e +0,3; guadagno lordo medio per operazione sopra il **doppio** del costo di sviluppo; almeno 300 operazioni. Per la famiglia 11: il modello è addestrato **una volta** su tutto il 2016-2024, congelato e salvato prima dell'apertura; nel 2025 non si riaddestra. Dati da scaricare allora: circa 1,5 anni di minuti per gli stessi strumenti (circa 15-20% in più di quelli di oggi).
Se la variante passa, prima del demo: misurare sul conto demo il costo vero degli ordini a mercato e a limite nelle prime e nelle ultime ore (oggi sono ipotesi), e la domanda al proprietario sul limite dei 25.000 $.

## Limiti dichiarati
Costo per lato fisso (non dipende dalla volatilità del minuto né dalla dimensione); stop e obiettivo ipotizzati su barre da un minuto (un'ordine reale può essere eseguito prima o dopo); barre senza scambi riempite; periodo 2016-2024 di sviluppo soltanto; 30 azioni scelte con una regola che usa solo il mese prima (ma il «campione» delle più scambiate ha sempre guadagnato il suo posto: nessuna distorsione di sopravvivenza dichiarata, da controllare); nessuna correzione dei dati sporchi.

# Prova 85 — Ventuno segnali deboli, ognuno con chi paga diverso, in un conto solo

Scritta il 2 gennaio 2027 (giro delle 15:52 di Greenwich) da strategy-scout-forex, **prima di ogni calcolo**. Nessun rendimento è stato guardato: dai dati si sono presi solo presenza, date e numero dei casi, fino al 31 dicembre 2024.

**La domanda**: segnali troppo piccoli per passare da soli, mossi da motivi diversi e tenuti insieme con quote decise prima, compensando le posizioni opposte, guadagnano ogni anno del 2016-2024 dopo tutte le spese?

## 1. Perché dovrebbe funzionare
* Ogni segnale ha qualcuno che paga: chi legge tardi una notizia, chi sposta i capitali a rate, chi compra sicurezza, chi deve convertire in una data fissa. Sono persone diverse, quindi gli anni brutti non dovrebbero coincidere.
* Il conto dei segnali deboli: se uno solo rende 0,45 volte la sua oscillazione annua e i legami fra loro sono bassi, una ventina insieme rende oltre una volta. È la legge della gestione attiva di Grinold e Kahn («Active Portfolio Management», 1999).
* Le spese si pagano **una volta sola sulla posizione netta**: se un segnale compra euro e un altro li vende, non si scambia niente.
* **Come può chiudere in guadagno ogni anno**: quattro gruppi di motivi, nessun segnale oltre un decimo circa del rischio dell'anno, e un anno senza differenze fra i tassi (2020-2021) lascia attivi i flussi a data fissa, le notizie e i capitali lenti.

## 2. Parenti già provate (solo nomi) e domanda diversa
Forex 4 e 43 (differenza dei tassi), 27 (tre stili insieme), 53 (tendenza su più durate), 8 (tendenza di inflazione e disoccupazione), 7 (titoli a due anni), 45 (borsa a dodici mesi), 79 e 38 (materie prime), 78 e 28 (prima e durante le decisioni sui tassi), 21 (dopo le decisioni), 61 e 62 (sorprese dei dati), 52 (cambio cinese), 75 (settimane a strappi), 30 e 55 (fine mese e stagioni), 37 (dollaro e tassi come movimenti comuni), 81 e 83 (ricerche nei dati).
Lì si giudica un motivo da solo, o una regola trovata guardando i dati. Qui la domanda è se **la somma a quote fisse, con versi decisi dal motivo**, regge quando nessun pezzo basta. I loro numeri non sono stati letti e non si leggono.

## 3. Mercato, orologio, prezzi
* **Valute**: V9 = EUR GBP JPY CHF AUD NZD CAD SEK NOK; E5 = MXN ZAR PLN HUF CZK. Tutte contro dollaro: EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK USDMXN USDZAR USDPLN USDHUF USDCZK. Qualunque incrocio è la somma di due di queste.
* **Fuori**: lira turca (l'interesse vero fuori dalla Turchia non è noto), corona danese e dollaro di Hong Kong (cambio fisso), Singapore (mancano le serie dei segnali).
* **Un solo momento di scambio al giorno: le 10:30 di New York** (con l'ora legale di New York), ogni giorno di `dati.calendario()`. È fuori dalle finestre con la spesa per 3 e cade quando Londra e New York sono aperte insieme. Tutto ciò che un segnale usa è noto alle 10:00.
* **Prezzi dei segnali e delle oscillazioni**: cambi della Banca centrale europea (un prezzo al giorno, dal 1999; peso messicano dal 2008), **solo fino al giorno di scambio prima** (t−1). `s_c` = dollari per una unità della valuta c, ricavato dai cambi contro euro. I giorni in cui la banca non pubblica (feste europee) si saltano.
* **Prezzi degli ordini e del conto**: HistData a un minuto con `dati.minuti`. Ordine al prezzo d'apertura del primo minuto dalle 10:30.
* **Prezzo mancante**: se l'ordine **aumenta** la posizione e non c'è prezzo entro le 10:35, quel giorno non si fa e il giorno dopo si ricalcola. Se la **riduce o la chiude**, si fa al primo prezzo dopo le 10:30, anche nei giorni dopo, contando le notti. Si scrive quante volte succede, per anno.
* **Conto valutato** ogni giorno alle 17:00 di New York, guadagni convertiti in dollari al cambio di quel momento.

## 4. Da segnale a posizione (uguale per tutti)
* Ogni segnale k dà una **forma** `b_k` (quanto di ogni valuta) e una **intensità** `I_k` fra −1 e +1.
* **Oscillazioni**: `Σ` = matrice 14×14 dai rendimenti giornalieri logaritmici degli ultimi 250 cambi fino a t−1: oscillazioni con pesi che si dimezzano ogni 40 giorni, legami sugli stessi 250 giorni a pesi uguali, moltiplicati per 0,75 fuori dalla diagonale; il tutto per 260. `σ_c` è la radice della diagonale.
* **Posizione del segnale**, in quote del conto: `p_k = I_k · u_k · m_k · b_k / √(b_k' Σ b_k)`. `u_k` è l'oscillazione annua assegnata, `m_k` il moltiplicatore di chi è attivo pochi giorni: 1 diviso la radice della quota di giorni attivi, arrotondato e **mai oltre 3**. I valori sono nella tabella e non si cambiano.
* **Le tre forme**:
  * *dollaro*: `b_c = −1/σ_c` sulle V9 (intensità positiva = dollaro comprato);
  * *classifica*: le valute con il dato, **dollaro compreso**, ordinate dalla peggiore (1) alla migliore (n); `b_c = posto − (n+1)/2` (a pari merito il posto medio). Il dollaro riceve da solo il suo posto. Servono almeno 8 valute, se no il segnale è spento. Intensità 1;
  * *valuta singola*: `b = +1` sulla valuta indicata.

## 5. I ventuno segnali
«Entra» e «esce» sono sempre alle 10:30 di New York. G = giorno dell'evento; G−2 = due giorni di scambio prima. «Ogni mese» = terzo giorno di scambio del mese; «ogni settimana» = primo giorno di scambio della settimana. Fra un aggiornamento e l'altro intensità e forma restano ferme, le oscillazioni si aggiornano ogni giorno.

### Gruppo A — Chi legge tardi (u = 2,5% ciascuno)
| N. | Segnale e verso | Chi paga, fonte | Formula | Tenuta | m |
|---|---|---|---|---|---|
| A1 | **Prima della banca centrale americana**: rialzo atteso → dollaro su; taglio → giù | chi aspetta la decisione; Karnaukh 2018 («The dollar ahead of FOMC target rate changes») e 2022 | vedi sotto | da G−2 a G (prima delle 14:00) | 3 |
| A2 | **Inflazione americana, stima di Cleveland contro previsione**: stima più alta → dollaro su | chi si fida della previsione media; idea nostra su dato pubblico mai usato | vedi sotto | da G−1 a G (due ore dopo il dato) | 3 |
| A3 | **Voti a sorpresa nella banca d'Inghilterra**: più voti del previsto per alzare → sterlina su | chi guarda solo il tasso | voti netti = (chi alza − chi taglia), primo e secondo numero di «MPC Official Bank Rate Votes»; `I` = (netti usciti − netti previsti)/2, fra −1 e +1. Forma: GBP | da G, per 5 giorni di scambio | 3 |
| A4 | **Sorprese dei dati cinesi**: meglio del previsto → dollari australiano e neozelandese su | chi reagisce tardi, di notte per l'Europa e l'America | vedi sotto. Forma: AUD 1, NZD 1 | rifatto ogni giorno | 1 |
| A5 | **Rame e ferro avanti al dollaro australiano**: metalli saliti più della valuta → AUD su | chi converte senza guardare i metalli | vedi sotto. Forma: AUD | rifatto ogni giorno | 1 |
| A6 | **Borsa di casa avanti alla valuta emergente**: borsa più forte di quella americana → valuta su | chi converte tardi i soldi entrati in borsa; Phylaktis e Yamani 2025, Journal of Empirical Finance 83 | vedi sotto. Tre pezzi, MXN, ZAR, PLN, ciascuno con u/√3 | ogni settimana | 1 |

* **A1**. G = riunioni programmate della banca americana in `ricerca/banche_centrali.csv` (71). Il giorno G−3: `f` = 100 − chiusura di `ZQ=F` (Yahoo); `r0` = ultimo tasso effettivo (`DFF`) con data **prima** di G−3; N = giorni del mese, g = numero del giorno di G. Mossa attesa `Δ = (N·f − g·r0)/(N − g) − r0`. Vale solo se G−3 è nello stesso mese di G e N − g ≥ 8. Negli altri casi `Δ` = previsione meno valore precedente di «Federal Funds Rate» nel calendario economico (ultimo numero della casella). `I = Δ/0,25` fra −1 e +1, zero se |Δ| < 0,05. Forma: dollaro.
* **A2**. G = giorno di «CPI m/m» e «Core CPI m/m» nel calendario (108). Stima = ultimo valore di Cleveland con etichetta **non dopo G−2** per il mese pubblicato («CPI Inflation», «Core CPI Inflation»). `I` = media dei due (stima − previsione)/0,1, fra −1 e +1; zero se sotto 0,25 in valore assoluto. Forma: dollaro. Nel file le etichette che non sono una data («CPI Apr») si tolgono; la data buona è quella scritta dentro ogni valore.
* **A4**. Eventi: Manufacturing PMI, Non-Manufacturing PMI, Caixin Manufacturing PMI, Caixin Services PMI, Industrial Production y/y, Retail Sales y/y, Fixed Asset Investment ytd/y, GDP q/y, USD-Denominated Trade Balance, New Loans, M2 Money Supply y/y. Sorpresa `z` = (uscito − previsto)/scarto tipico delle sorprese **passate** dello stesso evento (almeno 12), fra −2 e +2. Un dato con data t si usa dalle 10:30 di t (è uscito nella notte di New York); sabato e domenica passano al lunedì. `D_t` = media delle z del giorno, 0 se non c'è niente. `I` = (somma di D negli ultimi 5 giorni di scambio)/2, fra −1 e +1.
* **A5**. Per `HG=F` e `TIO=F` (Yahoo, chiusura di t−1) e per AUD: rendimento degli ultimi 5 giorni diviso per lo scarto tipico degli ultimi 250 giorni dei rendimenti a 5 giorni. `x` = (media dei due metalli − AUD)/2. `I` = media di x negli ultimi 3 giorni, fra −1 e +1.
* **A6**. Fondi EWW (MXN), EZA (ZAR), EPOL (PLN) e SPY, Yahoo, chiusura **con le cedole** (`adjclose`). Rendimento in valuta di casa a 20 giorni = quello del fondo meno quello della valuta; meno quello di SPY; diviso per lo scarto tipico giornaliero di questa differenza (250 giorni) per √20. `I` = la metà, fra −1 e +1.

### Gruppo B — Capitali lenti (u = 2,8% ciascuno, m = 1)
| N. | Segnale e verso | Chi paga, fonte | Formula | Rifatto |
|---|---|---|---|---|
| B1 | **Titoli a dieci anni**: rendimento salito più degli altri in 12 mesi → valuta su | fondi che si adeguano piano; Pitkäjärvi, Suominen e Vaittinen 2020 (studiano titoli e borse: il passaggio al cambio è nostro); Ang e Chen 2010 | classifica di `y(mese prima) − y(12 mesi prima ancora)`, FRED `IRLTLT01{US,DE,JP,GB,CH,AU,NZ,CA,SE,NO,MX,ZA,PL,HU,CZ}M156N`; DE vale per EUR. Chi non ha i due mesi esce dalla classifica | ogni mese |
| B2 | **Tendenza su più durate**: valuta salita → ancora su | chi si copre e chi si adegua piano; Moskowitz, Ooi e Pedersen 2012 | `b_c` = media dei segni dei rendimenti a 21, 63, 126, 250 cambi, divisa per σ_c; intensità 1 | ogni settimana |
| B3 | **Ciclo dell'economia**: disoccupazione sotto la sua media → valuta su | chi non vuole il rischio dei paesi deboli; Colacito, Riddiough e Sarno 2020, Journal of Financial Economics 137 (loro usano la produzione: la disoccupazione è una scelta nostra, sezione 14) | classifica di −(disoccupazione − media dei 60 mesi prima), FRED `LRHUTTTT{US,DE,JP,GB,AU,CA,SE,NO,MX,PL,HU,CZ}M156S`. Il mese x si usa dal terzo giorno di scambio del mese x+3 | ogni mese |
| B4 | **Acquisti giapponesi di titoli esteri**: acquisti alti → yen giù | fondi che comprano a rate; Froot e Ramadorai 2005; dati del ministero delle Finanze giapponese | somma di 4 settimane degli acquisti netti dei residenti (colonna «Subtotal, Net», azioni più titoli lunghi), meno la media, diviso lo scarto tipico delle 104 somme prima = z. `I = −z/2` fra −1 e +1. Forma: JPY | ogni settimana |

* **B4, quando si sa**: la settimana che finisce il sabato S esce il giovedì S+5; si usa dal **lunedì S+9**. Se il giovedì S+5 cade fra il 29 dicembre e il 5 gennaio o fra il 29 aprile e il 6 maggio, dal lunedì S+16.

### Gruppo C — Premi di rischio (u = 1,8% ciascuno, m = 1)
| N. | Segnale e verso | Chi paga, fonte | Formula | Rifatto |
|---|---|---|---|---|
| C1 | **Interessi**: tasso a tre mesi alto → comprata | chi teme i crolli; Lustig e Verdelhan 2007; Koijen e altri 2018 | classifica di `i` = FRED `IR3TIB01{paese}M156N`, mese prima, stessi paesi di B1 | ogni mese |
| C2 | **Dollaro contro tutte**: tassi esteri in media più alti → dollaro giù | chi teme il ciclo del dollaro; Lustig, Roussanov e Verdelhan 2014 | `a` = media sulle V9 di (i_c − i_USA), in punti; `I = −a` fra −1 e +1. Forma: dollaro | ogni mese |
| C3 | **Premio per la paura della borsa**: alto → valute europee su e yen giù contro dollaro | chi compra assicurazione; Londono e Zhou 2017, Journal of Financial Economics 124: dopo un premio alto il dollaro scende contro le europee e sale contro lo yen | `P` = `^VIX`²/12 − somma dei quadrati degli ultimi 22 rendimenti di `^GSPC` in percento; media di 5 giorni; `I` = 2·(posto fra le ultime 500, da 0 a 1) − 1. Forma: EUR GBP SEK NOK +1/σ, JPY −1/σ | ogni settimana |
| C4 | **Curva dei tassi piatta**, a parità di tasso breve → comprata | chi paga il rischio di durata; Lustig, Stathopoulos e Verdelhan 2019; Ang e Chen 2010 | s = decennale (B1) − tre mesi (C1). Ogni mese retta fra il posto di s e il posto di i; `b` = meno il residuo | ogni mese |
| C5 | **Valute che cadono a strappi** → comprate | premio per il crollo; Lempérière e altri 2017, Quantitative Finance 17 | rendimento contro la media delle 15 (dollaro compreso), diviso per l'oscillazione fino al giorno prima (pesi dimezzati ogni 20 giorni), fra −5 e +5; asimmetria = media dei cubi / (media dei quadrati)^1,5 su 250 giorni. Classifica: la più negativa è la migliore | ogni mese |
| C6 | **Paesi indebitati con l'estero** → comprati | chi li finanzia vuole un premio; Della Corte, Riddiough e Sarno 2016, Review of Financial Studies 29 | classifica della colonna «net IIP excl gold / GDP domestic currency» dell'anno **Y−2** (EUR = «Euro Area»): la più bassa è la migliore | primo giorno di scambio dell'anno Y |
| C7 | **Valore**: cambio reale sceso in 5 anni → comprata | chi vende ciò che ha perso a lungo; Asness, Moskowitz e Pedersen 2013 | cambio reale = log s_c + log prezzi_c − log prezzi_USA; classifica di −(oggi − media fra 1.170 e 1.430 cambi prima) | ogni mese |

* **C7, quando si sa**: prezzi al consumo della Banca dei regolamenti internazionali (`WS_LONG_CPI`) del terzo mese prima, sesto per Australia e Nuova Zelanda (dato trimestrale). Il mese di confronto dei prezzi è quello di 60 mesi prima.
* **C1, C2, C4**: il dato del mese prima è una media di quotazioni già viste; si usa dal terzo giorno di scambio.

### Gruppo D — Chi deve convertire in una data (u = 3,0% ciascuno)
| N. | Segnale e verso | Chi paga, fonte | Formula | Tenuta | m |
|---|---|---|---|---|---|
| D1 | **Banca centrale norvegese**: annuncia più acquisti di valuta estera → corona giù; meno acquisti o più vendite → su | chi non li prevede; comunicati mensili della banca | `Q` = milioni di corone al giorno del mese, tabella «Foreign exchange transactions on behalf of the government». `I` = −(Q(mese) − Q(mese prima))/500, fra −1 e +1. Forma: NOK | dal primo giorno di scambio del mese (l'annuncio è dell'ultimo giorno lavorativo prima), 10 giorni | 2 |
| D2 | **Fine trimestre**: dollaro su | banche che stringono il bilancio per la fotografia di fine trimestre; Du, Tepper e Verdelhan 2018 (sullo scambio a termine: il passaggio al cambio è nostro) | `I = +1`. Forma: dollaro | dal quinto ultimo all'ultimo giorno di scambio di marzo, giugno, settembre, dicembre | 3 |
| D3 | **Cedole e rimborsi del Tesoro americano**: yen su | investitori giapponesi che riportano i soldi; note di Monex (media.monex.co.jp, articoli 9877 e 23740) | G = primo giorno di scambio dal 15 compreso di febbraio, maggio, agosto, novembre. `I = +1`. Forma: JPY | da G−2 a G+3 | 3 |
| D4 | **Pensione svedese**: corona svedese giù contro euro | fondi che investono all'estero il versamento annuale (47,6 miliardi di corone nel 2022); note di Nordea e SEB | `I = +1`. Forma: EUR +1, SEK −1 | dal primo giorno di scambio di dicembre al primo dal 12 compreso | 3 |

* **D1**: i mesi con l'asterisco nella tabella (marzo e novembre 2020, novembre 2021: cifra cambiata a metà mese) e il mese subito dopo hanno intensità 0. Segno di Q: nel 2023 è positivo e la banca comprava valuta estera (relazione annuale 2023). Controllarlo prima del calcolo.
* **D3 e D4, detto chiaro**: sono i più fragili. Monex scrive che l'effetto delle cedole è probabilmente più piccolo di una volta. Nordea scrive che nell'intero mese di dicembre la corona in media sale e che la debolezza dei versamenti dura poco: per questo la finestra si chiude al 12.

### Casi contati (2016-2024, nessun rendimento)
| Segnale | Casi attivi | Per anno |
|---|---|---|
| A1 | 26 riunioni su 71 (20 dollaro su, 6 giù); 37 col contratto, 34 con la previsione | 2016: 1, 2017: 3, 2018: 4, 2019: 3, 2020-21: 0, 2022: 7, 2023: 5, 2024: 3 |
| A2 | 68 pubblicazioni su 108 (27 su, 41 giù) | 5, 9, 7, 3, 8, 11, 9, 9, 7 |
| A3 | 25 riunioni con sorpresa su 75 con la previsione | 2, 3, 3, 1, 1, 2, 4, 4, 5 |
| A4 | 569 giorni con un dato; 71 giorni su 100 ne hanno uno negli ultimi cinque | circa 63 |
| D1 | circa 50 mesi su 108 con la cifra cambiata, prima di togliere gli asterischi | da 2 a 10 |
| D2, D3, D4 | 36, 36, 9 | 4, 4, 1 |

Chi calcola rifà questi conteggi **prima** di ogni rendimento. Se A1, A2, A3 si scostano di oltre 3 casi, si ferma e lo dice.

## 6. Mettere insieme
1. Somma: `P = Σ_k w_k · p_k`, valuta per valuta. Le posizioni opposte si cancellano qui.
2. **Tetti, in quest'ordine**: nessuna valuta oltre 1,5 volte il conto; oscillazione attesa `√(P'ΣP)` non oltre il 20% annuo; somma dei valori assoluti delle 14 posizioni non oltre **5 volte il conto**. Oltre il secondo e il terzo si riducono tutte in proporzione.
3. **Si scambia solo se serve**: una valuta si porta all'obiettivo solo se la differenza fra obiettivo e posizione tenuta supera 0,10 volte il conto, o se l'obiettivo è zero o di segno opposto. Se no resta com'è.
4. Conto di 10.000 dollari, guadagni reinvestiti. Nessuna protezione sul singolo ordine: i segnali hanno la loro uscita.
5. **Dato mancante**: se a un aggiornamento previsto il dato nuovo non c'è, il segnale tiene l'ultimo valore per non più di 45 giorni di calendario da quell'aggiornamento (7 per A4, A5, A6, B4 e C3), poi si spegne finché non torna. La sua quota **non** passa agli altri.

### Le tre versioni
| Versione | Quote `w_k` |
|---|---|
| **A, fissata: quella che si giudica** | 1 per tutti |
| B, impara dal passato | ogni primo giorno di scambio del mese, dalle serie dei 21 segnali dal 1° gennaio 2013 alla fine del mese prima |
| C, solo se i segnali sono d'accordo | 1 per tutti, ma una valuta si tiene solo con accordo alto |

* **B**. Serie del segnale k: posizione `p_k` decisa il giorno d, per il movimento dalle 10:30 di d alle 10:30 di d+1 (HistData, 2013-2024), meno una spesa fissa di 0,03% per ogni giro sulle V9 e 0,07% sulle E5. `R` = media/scarto tipico·√260 su tutti i giorni, T = anni di storia. `R̃ = (T·R + 10·0,3)/(T + 10)`. `w_k = R̃/0,3`, fra 0 e 2; poi tutte per la stessa costante, così che `Σ(w_k·u_k)²` resti uguale ad A. Il verso non si gira mai: un segnale che ha perso va verso zero.
* **C**. Accordo della valuta c: `|Σ_k p_k,c| / Σ_k |p_k,c|`. Si apre se è almeno 0,50, si chiude sotto 0,35. Le posizioni tenute si moltiplicano per una costante fra 1 e 2, scelta **una volta** perché l'oscillazione attesa media del 2013-2015 sia uguale a quella di A (si usano solo posizioni e Σ, nessun rendimento).
* **Il 2013-2015 serve solo a B e C**, mai a giudicare. Le riunioni americane di quegli anni (A1) si prendono dal calendario economico, evento «Federal Funds Rate»; prima dell'inizio di un dato il segnale vale zero.
* Se A non passa e B o C sì, **non** si cambia versione: lo si scrive e basta.

## 7. Spese (sempre accese)
* Differenza fra i prezzi con `spese.differenza(coppia, istante)`: chi compra la coppia paga `prezzo × (1 + differenza)`, chi vende riceve il prezzo. Scarto `spese.scarto(coppia)` su **ogni** ordine. Alle 10:30 non c'è una finestra con la spesa per 3; se un ordine rimandato cade in una delle finestre di `forex/README.md`, vale la spesa per 3.
* Interessi con `spese.notte(coppia, giorni, lato)` su ogni posizione aperta alle 17:00 di New York, triple comprese.
* Media di un giro alle 10:30 nel 2016-2024, in centesimi di punto percentuale, differenza più due scarti: EURUSD 1,4; USDJPY 1,5; GBPUSD 1,8; USDCAD 2,0; USDCHF 2,1; AUDUSD 2,5; NZDUSD 2,8; USDSEK 3,3; USDNOK 3,7; USDMXN 5,1; USDPLN 5,4; USDZAR 6,9; USDCZK 7,1; USDHUF 7,3.
* Accanto al conto intero, lo stesso con posizioni arrotondate a 1.000 unità della prima valuta (il minimo di molti intermediari). Informa, non decide.

## 8. Il conto a mente (stime nostre, niente di misurato sulle valute)
«Resa» = guadagno diviso oscillazione in un anno, prima delle spese. È una stima presa dall'ordine di grandezza degli studi, non una loro cifra esatta. Gli unici numeri riletti oggi: 0,72 prima e 0,50 dopo le spese per il ciclo dell'economia misurato con la produzione (1999-2016); 3,0% contro 0,05% l'anno per curva piatta contro ripida (1950-2012); il 22% dei movimenti spiegato per A1. «Rischio» = oscillazione usata nell'anno, contando i giorni fermi.
| Gruppo | Resa stimata per segnale, in ordine | Rischio per segnale | Punti l'anno | Giri l'anno (volte il conto) |
|---|---|---|---|---|
| A (6) | 0,7; 0,6; 0,4; 0,4; 0,4; 0,5 | circa 1,1% | 3,3 | 19 |
| B (4) | 0,4; 0,5; 0,5; 0,4 | 2,8% (B4 1,5%) | 4,5 | 10 |
| C (7) | 0,6; 0,5; 0,4; 0,3; 0,5; 0,5; 0,4 | 1,8% (C2 1,4%, C3 1,0%) | 5,2 | 6 |
| D (4) | 0,4; 0,4; 0,2; 0,3 | 1,4%; 2,2%; 2,5%; 1,6% | 2,4 | 14 |
* Somma prima delle spese: **circa 15 punti l'anno**, oscillazione attesa circa 12% (legami supposti: 0,25 dentro C, 0,2 dentro B, quasi zero fra i gruppi).
* Giri: 49 più 3 per seguire le oscillazioni, meno un quinto che si compensa = circa 41 volte il conto l'anno. Quattro quinti sulle V9 a 0,024%, il resto sulle E5 a 0,064%: **circa 1,3 punti**.
* Interessi: posizione media stimata 1,9 volte il conto; il margine dell'intermediario (0,75% V9, 2% E5) costa **circa 2 punti**. La differenza dei tassi è già nella resa.
* **Se gli studi reggono interi: circa 12 punti l'anno netti**, guadagno pari a una volta l'oscillazione. **Se reggono a metà**, come succede spesso alle regole pubblicate: **circa 4 punti**.
* **Probabilità di passare l'esame intero: circa 6 su 100**. Simulazione con numeri a caso (4.000 storie di nove anni, nessun dato di mercato), t da 3 e nove anni su nove insieme: se gli studi reggono interi passa 20 volte su 100, se reggono a metà 1 su 100; stimiamo il primo caso una volta su quattro. Con un guadagno pari a 1,5 volte l'oscillazione passerebbe 55 volte su 100.

## 9. L'esame e il resto del rapporto
* **Esame (2016-2024, versione A, `esame.esame`)**: guadagno netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando le tre versioni di questa prova.
* **Accanto, senza decidere**: mesi in guadagno su 100; tabella per anno delle tre versioni; ogni segnale da solo (guadagno prima e dopo le spese, per anno); legami fra i 21; lo stesso conto togliendo un segnale e un gruppo alla volta; solo V9; senza B3 e C6 (valori rivisti dopo); differenza doppia; **tutti gli ordini un giorno dopo**; 500 conti con i versi dei segnali a caso (quanti fanno meglio di A); esposizione media e massima per valuta; leva media e massima; perdita peggiore dentro il giorno.
* **Le coppie da sole**: 41 coppie su 48 (fuori le 7 con TRY, DKK, HKD, SGD). Per ogni valuta, dollaro compreso con `p_k,USD = −Σ_c p_k,c`, accordo con il segno `S_c = Σ_k p_k,c / Σ_k |p_k,c|`. La coppia ab tiene `(S_a − S_b)/2` volte il conto, stessa ora e stessa soglia di 0,10. Una coppia da sola passa solo contando nella probabilità tutte le 41.
* **Giorni difficili**: 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024. Il 15 gennaio 2015 si fa a parte, con le posizioni di quel giorno e i prezzi del 2015.

## 10. Controlli prima di guardare un rendimento
1. **Niente futuro**: per 20 date a caso si rifanno tutti i segnali con i dati tagliati a quella data. Devono venire identici, tutti e 21.
2. **Verso a mano** su cinque casi: A1 il 14 dicembre 2016 (dollaro comprato), A3 con una sorpresa al rialzo (sterlina comprata), B4 con acquisti alti (USDJPY comprato), D1 a settembre 2022 (Q da 1.500 a 3.500: corona venduta, USDNOK comprato), C7 con una valuta scesa molto.
3. **Posizioni**: la somma delle 14 più il dollaro fa zero; l'oscillazione attesa di un segnale attivo con intensità 1 è `u·m`; i tetti valgono ogni giorno.
4. **Tre ordini a mano**: un acquisto, una vendita, una notte tripla di interessi, su una coppia col dollaro davanti e una col dollaro dietro.

## 11. I dati (tutti gratuiti e senza registrazione, provati il 2 gennaio 2027)
| Dato | Indirizzo | Provato |
|---|---|---|
| Cambi giornalieri | `www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip` | 2.305 giorni nel 2016-2024 |
| Titoli a dieci anni, tre mesi, disoccupazione, tasso effettivo | `fred.stlouisfed.org/graph/fredgraph.csv?id=…&coed=2024-12-31` | arrivano a dicembre 2024. Disoccupazione: mancano Svizzera, Nuova Zelanda, Sudafrica. Decennale del Messico con mesi vuoti prima del 2024 (219 valori dal 2001). **Risponde con l'intestazione `curl/8`**, non con quella di un navigatore |
| Contratto sui tassi, rame, ferro, paura, borsa, fondi per paese | `query1.finance.yahoo.com/v8/finance/chart/…` (`period2` = 1° gennaio 2025) | almeno 250 giorni ogni anno; ferro dal 2010. SPY e `adjclose` non scaricati, stessa fonte |
| Calendario con previsto e uscito | `huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar`, file `forex_factory_cache.csv`; giorno = ora scritta (Teheran) più un'ora | 83.427 righe; i giorni dei due indici dei prezzi coincidono 108 volte su 108 |
| Stima dell'inflazione | `www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json` | dal luglio 2013, un valore al giorno lavorativo |
| Acquisti giapponesi | `www.mof.go.jp/policy/international_policy/reference/itn_transactions_in_securities/week.csv` (codifica giapponese `cp932`) | dal gennaio 2005 |
| Banca norvegese | `www.norges-bank.no/en/topics/statistics/foreign-exchange-transactions-daily/` | tabella per mese dal 2000 |
| Conti con l'estero | `www.brookings.edu/articles/the-external-wealth-of-nations-database/` (file di ottobre 2026) | 1970-2025, tutti i 15 nomi |
| Prezzi al consumo | `data.bis.org/static/bulk/WS_LONG_CPI_csv_flat.zip` | risponde, contenuto non aperto |
| Prezzi a un minuto 2013-2024 | `ricerca/dati.py` | i 14 file ci sono per ogni anno 2013-2015 |

* **I file interi contengono anche il 2025-2026: si tagliano al 31 dicembre 2024 appena letti**, prima di ogni altra riga di programma, e l'originale si cancella.
* Passaggi in `forex/ricerca/dati/p085/`, mai nel repository.

**Punti deboli dei dati, noti prima**: disoccupazione (B3) e conti con l'estero (C6) sono i valori di oggi, non quelli pubblicati allora; la previsione nel calendario è l'ultima vista, non si sa a che ora; l'archivio della stima di Cleveland è preso per buono. Per questo si riporta il conto senza B3 e C6.

## 12. Che cosa deve succedere nel 2025-2026 per passare
Stesso codice, stesse quote, versione A, dal 1° gennaio 2025 al 30 ottobre 2026. Tutte insieme: guadagno netto positivo nel 2025; positivo nel 2026 fino al 30 ottobre; guadagno diviso oscillazione almeno la metà di quello del 2016-2024; discesa massima non oltre 1,5 volte.
Il calendario pubblico finisce il **7 aprile 2025**. Prima di aprire, la sessione principale cerca una fonte per i mesi dopo; su huggingface.co ci sono copie aggiornate più di recente, viste solo per nome e data e non aperte (`THULab/forex_factory_calendar`, `forexuro/economic-calendar`). Se non c'è, da quel giorno A2, A3, A4 e le riunioni di A1 che usano la previsione restano spenti, senza passare la quota agli altri, e lo si scrive.

## 13. Che cosa la farebbe fallire
* Un anno solo in perdita, anche con una somma alta.
* I premi di rischio (gruppo C) che cadono insieme: marzo 2020 e agosto 2024 sono i giorni in cui è più facile.
* Le regole pubblicate ormai note a tutti: con metà della resa le spese prendono quasi metà del guadagno.
* Quasi tutto il guadagno da un gruppo o da una valuta: allora non è un insieme ma un segnale solo, e va detto in cima.
* Il conto con gli ordini un giorno dopo che crolla per i segnali lenti (B e C): vorrebbe dire che un dato è usato troppo presto.
* Più di 25 conti su 500 con i versi a caso che fanno meglio di A.

## 14. Che cosa resta fuori e perché (resta in coda, non è scartato)
| Idea | Perché non è qui |
|---|---|
| Petrolio e borsa a un minuto; prima parte del giorno dello yen (Seeck); dopo un crollo della borsa vendere gli incroci dello yen a Tokyo | altro orologio: durano da un'ora a una mattina, non si compensano con gli altri e pagano la spesa intera. Vanno in una prova loro, in giornata |
| Interventi sullo yen | pochi giorni in nove anni, e la conferma ufficiale arriva settimane o mesi dopo: nel momento non si sa se è un intervento |
| Rientro dei capitali giapponesi a marzo, dividendi di giugno | le fonti si contraddicono sul verso di marzo (Nomura 2018: yen debole; altre banche: yen forte); per giugno nessuna fonte trovata |
| Tasse degli esportatori di Ungheria, Polonia, Cechia | nessuna fonte trovata con le date e con il flusso |
| Aste del Tesoro | Krohn, Uthemann, Vala e Yang 2025 misurano un dollaro più debole di circa 0,02% dopo una domanda forte: meno di un giro di spese |
| Valute ad alto interesse nei giorni degli annunci (Savor e Wilson 2013) | circa 32 giri interi l'anno su sei valute: 0,6-0,9 punti di spese contro circa 0,6 attesi (stima nostra) |
| Ciclo misurato con produzione o prodotto interno | la richiesta dei valori pubblicati allora restituisce quelli di oggi; le serie della produzione finiscono fra ottobre 2023 e aprile 2024. Al suo posto la disoccupazione (B3) |
| Borse nel segnale di Pitkäjärvi e altri | già una prova a sé (forex 45); qui solo i titoli |

Unite in una riga sola: le due idee di Karnaukh (A1) e le due sulla banca norvegese (D1). Aggiunte da noi: A2 prima del dato e non dopo, tendenza, interessi e valore come pezzi dell'insieme.

# Prova 033: il pezzo di movimento che le altre valute non spiegano torna indietro

Regole scritte il 1° gennaio 2027 (giro delle 14:55 UTC), prima di ogni calcolo. Nessun prezzo e nessun rendimento guardato.

## Perché dovrebbe funzionare
Le valute si muovono in gran parte insieme (il dollaro, la voglia di rischio). Quando una sola si stacca da quello che le altre spiegano, una parte è notizia sua, una parte è un ordine grosso e obbligato (acquisto di una società estera, copertura di un fondo, rimesse, dividendi) che qualcuno assorbe solo a sconto. Chi assorbe, e copre il resto con le altre valute, incassa il ritorno. Paga chi aveva fretta di convertire.

Fonti: Marco Avellaneda, Jeong-Hyun Lee, «Statistical arbitrage in the US equities market», Quantitative Finance 10 (2010): il metodo, nato sulle azioni; Stefan Nagel, «Evaporating Liquidity», Review of Financial Studies (2012, https://www.nber.org/system/files/working_papers/w17653/w17653.pdf): il ritorno breve è il compenso di chi fornisce liquidità. **Nessuno studio letto lo misura sulle valute**: il trasporto è nostro, e sulle valute la parte di notizia vera può essere più grande che sulle azioni.

Parenti (solo i nomi): forex 2, forex 18; azioni 93; crypto 247. Domanda diversa: non coppie scelte di economie gemelle né la forza che continua, ma il residuo di ogni valuta dai fattori comuni di tutte, sulle valute.

## Dati
Prezzi a un minuto HistData già usati dall'area (`ricerca/dati.py`), `ricerca/spese.py`. Nessun dato nuovo. La prima finestra usa la fine del 2015 (prezzi già scaricati). Sviluppo: 2016-2024.

## Gruppo deciso prima
**Nove valute contro dollaro**: EUR GBP JPY CHF AUD NZD CAD SEK NOK (coppie EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK; valore = prezzo, rovesciato quando il dollaro sta davanti).

## Segnale (ore di New York, con la sua ora legale)
Ogni giorno di scambio dal lunedì al venerdì:
1. Prezzo di ogni valuta alla fine del minuto delle **11:59** (non più vecchio di 30 minuti). `r` = logaritmo del rapporto con il giorno valido precedente. Un giorno a cui manca una delle nove si toglie (il rendimento dopo copre i due).
2. Sugli ultimi **60 rendimenti** (oggi compreso): ogni colonna divisa per la sua deviazione; matrice delle correlazioni; primi **2 componenti** `v1, v2`. Fattore `k`: `F_k = somma su j di (v_kj / dev_j) × r_j`.
3. Per ogni valuta `i`: regressione con costante di `r_i` su `F1, F2`; `X` = somma progressiva dei residui.
4. Su `X` si stima `X(t) = a + b × X(t-1) + z`. Solo se `0 < b < 0,967`: `m = a/(1-b)`, `q = radice(varianza(z)/(1-b²))`, **`s = (X ultimo - m)/q`**.

## Entrata e uscita (prezzo alle 12:05 di New York)
* `s < -1,25`: si compra la valuta; `s > +1,25`: si vende.
* Insieme si apre la **copertura**: sulla valuta `j`, quantità = meno il verso × quota × `somma su k di (beta_ik × v_kj / dev_j)`. La copertura resta ferma fino alla chiusura di quella posizione.
* Si chiude (posizione e copertura): chi ha comprato quando `s > -0,5`; chi ha venduto quando `s < +0,75`; comunque dopo **20 giorni** di scambio. Una sola posizione per valuta; una valuta chiusa può riaprire dal giorno dopo.
* Le gambe di tutte le posizioni si **sommano per coppia** e si manda solo l'ordine della differenza. Nessuna protezione sul prezzo.

## Se manca il prezzo
Segnale impossibile: nessuna decisione quel giorno, le posizioni restano. Manca il prezzo di una coppia entro 5 minuti dalle 12:05: le aperture di quel giorno si saltano, le chiusure si fanno al primo prezzo dopo (con la notte se passano le 17:00). I giorni saltati si contano.

## Quote, leva, spese
* Quota di ogni posizione (la gamba principale) = **0,5 volte il conto** al momento dell'apertura, in dollari, ferma poi.
* Tetto: valore assoluto delle coppie sommate **4 volte il conto** quando si apre; le nuove si aprono in ordine di `|s|`, quella che sforerebbe non si apre. Si scrivono il massimo raggiunto e l'esposizione netta massima su ogni valuta (dollaro compreso).
* `spese.differenza` pagata su ogni acquisto della coppia all'ora in cui si compra, `spese.scarto` su ogni ordine, `spese.notte` sulla posizione netta di ogni coppia alle 17:00.

## Tre versioni (fissata la A)
| | Fattori | Soglia di entrata |
|---|---|---|
| **A (fissata)** | 2 componenti | 1,25 |
| B | 1 solo: la media dei nove rendimenti (il dollaro) | 1,25 |
| C | 2 componenti | 2,0 |
Uscite uguali per le tre.

## Letture in più (non decidono)
* **16 valute**: le nove più MXN ZAR TRY PLN HUF CZK SGD (coppia col dollaro davanti), stessa regola A. Per la lira anche il conto con l'interesse pagato di chi è venduto in lire più alto di 20 punti.
* **Ogni coppia da sola, tutte le 48**: rendimento della coppia alle 12:00, regressione sui due fattori delle nove valute, stesso `s` e stesse soglie, la coppia sola a 1x senza copertura. Si riportano `per_coppia.csv` e il paniere di tutte le 48 a quote uguali; una coppia passa da sola solo contando tutte le 48. È una domanda più larga (senza copertura) e va detto.
* Per ogni versione: guadagno medio per posizione prima e dopo le spese, durata, quota per valuta, differenza doppia, 15 gennaio 2015, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Il conto a mente
* Posizioni: nove valute, circa 10-12 l'una l'anno, **circa 100 l'anno** (stima dal metodo, non contate sui dati).
* Spese per posizione: differenza e scarti della gamba e della copertura circa 0,04% della quota, più il margine sugli interessi circa 0,025%: **0,065%**.
* Se il ritorno medio è 0,2% della quota (ipotesi: meno di metà di quanto direbbe il modello se fosse vero): 100 × (0,2 - 0,065)% × 0,5 = **circa +7% l'anno**; se è 0,1%: circa +2%; se è zero: circa -3%.
* Come può chiudere ogni anno in guadagno: molte scommesse piccole su nove valute, coperte dal movimento del dollaro e del rischio, quindi senza bisogno che il mercato vada in un verso. Probabilità di passare l'esame stimata: **0,08**.

## Esame
Quello del forex sulla serie giornaliera della A (posizioni aperte valutate alle 17:00): netto positivo; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando solo le tre versioni. `ricerca/esame.py`.

## Nel 2025-2026 (solo se passa e dopo il PASS del revisore)
Stessa versione e stesso codice: netto positivo; Sharpe almeno la metà di quello del 2016-2024; discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
I residui che non tornano (guadagno lordo vicino a zero); un anno in perdita (attesi i rischi 2016 con la sterlina e 2022 con yen e banche centrali in direzioni diverse); guadagno da una sola valuta o da un solo anno; segno che cambia con la differenza doppia.

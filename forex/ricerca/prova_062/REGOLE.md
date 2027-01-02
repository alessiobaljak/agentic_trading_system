# Forex, prova 62. Inflazione diversa dalle attese: la valuta si tiene per una settimana dalla parte della sorpresa

Regole scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di questa idea è stato guardato: sono stati contati solo i dati del calendario fino al 31/12/2024.

## Perché dovrebbe funzionare
* Un'inflazione più alta del previsto fa pensare a tassi più alti e la valuta sale (R. Clarida, D. Waldman, «Is bad news about inflation good news for the exchange rate?», lavoro NBER 13010, 2007). Lo studio misura la reazione nei minuti dell'uscita: **che il movimento continui nei giorni dopo è un'ipotesi**, fondata sul fatto che la banca centrale decide settimane dopo e che chi si copre e i fondi lenti si spostano a rate.
* Chi paga: chi ha contratti di copertura da rinnovare a date fisse e chi aggiorna la sua idea sui tassi solo alla riunione.
* Contro: gli studi sulle reazioni alle notizie (Andersen, Bollerslev, Diebold, Vega, 2003) dicono che il grosso entra nel prezzo in pochi minuti.
* Dato mai usato nella ricerca: il **previsto** dell'inflazione.
* Parenti: «la candela forte di 15 minuti all'ora dei dati» segue il **prezzo** fino a sera; «la deriva dopo le decisioni delle banche centrali» parte dalla riunione. Qui il verso lo dà il **dato contro le attese**, si entra il giorno dopo e si tiene una settimana. La prova 61 usa le sorprese sulla crescita e sul lavoro, non l'inflazione.

## Dati
* Calendario di Forex Factory, copia pubblica gratuita: `https://huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar/resolve/main/forex_factory_cache.csv` (68 MB, 2007-01-01 / 2025-04-07; campi `DateTime, Currency, Impact, Event, Actual, Forecast, Previous`). Copia già tagliata al 31/12/2024: `forex/ricerca/dati/p061/tmp/scarico/cal_fino2024.csv.gz` (colonna `utc` al posto di `DateTime`).
* Si taglia al 31/12/2024 appena letto.
* **Difetto dell'ora, misurato**: circa un terzo delle righe ha perso l'ora (mezzanotte di Teheran, o le 23:00 del giorno prima in alcune estati 2023-2024). **Si usa solo il giorno**: `giorno = data di (ora in Teheran + 1 ora)`. L'ora non si usa mai.
* Controllo prima di ogni rendimento: su 20 uscite di inflazione a caso, almeno 18 hanno il giorno giusto (il movimento assoluto del cambio nei 15 minuti dopo l'ora ufficiale è grande rispetto alla stessa ora dei giorni vicini; si guarda solo l'ampiezza, mai il verso) e il dato è quello pubblicato allora, non rivisto. Altrimenti ci si ferma.
* Valori: si toglie `% K M B T , < >`, si confronta `Actual` con `Forecast`; senza uno dei due la riga si salta.

## Universo, deciso prima
Le 8 valute del calendario, ciascuna nella sua coppia col dollaro (EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCAD, USDCHF); una sorpresa americana si gioca su tutte e sette, un settimo ciascuna. In più ognuna delle **28 coppie** fra le 8 valute da sola (ogni sorpresa di una delle due valute, dal lato che le spetta, 1 volta il conto), contando tutte le coppie provate. Per le altre valute il calendario non ha dati.

## Segnale
Voci (nome esatto di `Event`):
* USD: CPI m/m, Core CPI m/m
* EUR: CPI Flash Estimate y/y, Core CPI Flash Estimate y/y
* GBP: CPI y/y, Core CPI y/y
* JPY: Tokyo Core CPI y/y, National Core CPI y/y
* AUD: CPI q/q, Trimmed Mean CPI q/q
* NZD: CPI q/q
* CAD: CPI m/m, Median CPI y/y, Trimmed CPI y/y
* CHF: CPI m/m

Per valuta e giorno: si sommano i segni (+1 sopra il previsto, −1 sotto, 0 uguale). Somma positiva: **sorpresa in alto**; negativa: in basso; zero: niente. Contati nel 2016-2024: **622 sorprese**, da 62 a 76 l'anno (USD 89, EUR 88, GBP 97, JPY 119, AUD 33, NZD 31, CAD 89, CHF 76).

## Regola (A, fissata)
* **Entrata**: il primo giorno di scambi **dopo** il `giorno` dell'uscita, alle **8:05 di Londra**. Sorpresa in alto: si compra la valuta contro il dollaro; in basso: si vende. Sorpresa americana in alto: si compra il dollaro contro le sette.
* **Uscita**: alle **15:55 di New York** del quinto giorno di scambi contando quello dell'entrata. Nessuna protezione, nessun obiettivo.
* **Quota**: ogni sorpresa vale 1 volta il conto (un settimo per coppia se americana). Se la somma dei valori aperti supererebbe 5 volte il conto, la nuova si riduce fino a 5. Posizioni opposte sulla stessa coppia restano separate nel conto ma la differenza fra i prezzi si paga solo sulla parte davvero mossa nello stesso minuto.
* Una nuova uscita della stessa valuta mentre la posizione è aperta apre una posizione nuova.
* Prezzo mancante: si entra solo se c'è entro 5 minuti, altrimenti si salta e si scrive; si esce al primo prezzo dopo.

## Altre versioni (non fissate)
* **B**: si tiene 20 giorni di scambi invece di 5.
* **C**: solo le sorprese in cui **tutte** le voci con un segno diverso da zero sono concordi **e** il dato del giorno ha almeno due voci concordi (NZD e CHF, che ne hanno una, entrano se il loro segno non è zero).

## Spese
`spese.differenza` all'ora in cui si compra, `spese.scarto`, `spese.notte` per ogni notte (tripla il mercoledì, giovedì per USDCAD), margine 0,75% l'anno; il resto come da `forex/README.md`, «Le scelte fisse».

## Il conto a mente
* Circa 69 operazioni l'anno da 1 volta il conto. Spesa circa 0,02% l'una: **1,4% l'anno**. In media aperto 1,3 volte il conto, margine 0,75%: **circa 1% l'anno**.
* Per andare in pari serve un movimento medio a favore di circa 0,035% in una settimana. **Ipotesi nostra** (lo studio non misura i giorni dopo): 0,10% per operazione = 6,9% lordo, **circa 4,5% netto l'anno**. Se il prezzo ha già tutto: circa −2,4%.
* Come può chiudere in guadagno ogni anno: molte scommesse piccole su valute e versi diversi; ma con circa 70 operazioni l'anno e oscillazioni di circa 1% l'una, anche con l'ipotesi giusta un anno su quattro può finire in rosso. Probabilità di passare l'esame: **circa 5 su 100**.

## Esame
Quello dell'area (`ricerca/esame.py`): netto positivo, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni (coppie da sole: tutte le coppie provate). Accanto, senza decidere: mesi in guadagno, giorni peggiori (7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024), quota per valuta, differenza fra i prezzi doppia, quante volte si è arrivati a 5 volte il conto.

## 2025-2026
Solo se passa l'esame e il revisore: netto positivo, rapporto guadagno/oscillazione almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte. **Dato che manca**: la copia finisce il 7 aprile 2025; serve il calendario fino al 30 ottobre 2026 con gli stessi campi. Se si coprono meno di 12 mesi, non passa.

## Cosa la fa fallire
Un anno in perdita; guadagno tutto in un anno (per esempio il 2022) o in una valuta; controllo del calendario fallito.

## Correzione del controllo sul giorno (sessione principale, 2 gennaio 2027, 09:55 UTC, prima di ogni rendimento)
Il controllo scritto sopra usava l'ampiezza del cambio nei 15 minuti dopo l'ora ufficiale come indizio che il giorno fosse giusto, e diceva solo «grande». Un dato può uscire in linea con le attese e muovere poco anche nel giorno giusto: l'ampiezza non misura il giorno (visto sul calendario dei dati del lavoro, senza rendimenti). **Nessun rendimento è stato calcolato né guardato.** Il controllo diventa questo, più severo e senza prezzi:
1. per 20 uscite di inflazione a caso, di almeno quattro valute, il giorno coincide con quello pubblicato dall'ente ufficiale (almeno 18 su 20; se un ente non si legge si prende un'altra uscita), e il dato è quello pubblicato allora;
2. lo stesso calendario, sulle uscite con un giorno fisso della settimana, torna: occupazione australiana di giovedì **108 su 108**, indice ZEW tedesco di martedì **108 su 108**, occupazione canadese di venerdì **106 su 108**, sussidi americani di giovedì o mercoledì **469 su 469** (2016-2024, contati il 2 gennaio 2027);
3. nessuna delle voci usate cade di sabato o domenica per più di 1 su 100.
L'ampiezza dei 15 minuti resta scritta nei risultati come informazione. Per questa prova la correzione è scritta prima che il suo controllo sia stato eseguito.

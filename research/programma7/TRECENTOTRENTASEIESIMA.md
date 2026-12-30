# Prova 336 — il giorno nero: comprare chi è caduto più del mercato, coperto col Bitcoin (idea 385)

Regole scritte da strategy-scout il 30 dicembre 2026 (giro delle 20:17), **prima di ogni calcolo di rendimento**. Scritte senza vedere risultati di altre prove.

## La fonte e il perché
Nagel, «Evaporating Liquidity», Review of Financial Studies 2012 (SSRN 1988706): chi compra quello che gli altri sono costretti a vendere viene pagato di più quando il mercato è agitato,
perché chi di solito offre liquidità si ritira. Sulle crypto: «Returns from liquidity provision in cryptocurrency markets» (Università di Dundee, Journal of Banking and Finance 2025,
discovery.dundee.ac.uk/ws/portalfiles/portal/150922089/1-s2.0-S0378426625000317-main.pdf). Chi paga: chi vende in perdita o viene liquidato nel giorno del crollo, e vende di più le monete
con il libro più sottile. Parenti (solo nomi): prove 4, 67, 85, 112, 313, schede I-015, J-004. La domanda diversa: si agisce **solo nei giorni in cui crolla tutto il mercato**, si ordinano le
monete per quanto sono scese **oltre il mercato**, e il mercato si toglie con il Bitcoin.

## I dati
* `research.programma7.pannello_pieno.sviluppo()` (candele giornaliere dei perpetui con i cinque giorni del 2022 riempiti, volumi, funding), solo fino al 31 dicembre 2024.
* Candele orarie di sviluppo (`research.src.vault.ore_sviluppo`) solo per la variante B.
* Secondo controllo 2018-2020: coppie a pronti in Bitcoin (`trecentotrentaduesima_scarico.py`, pannello in `trecentotrentaduesima.py`) e la serie giornaliera BTCUSDT a pronti per portare i rendimenti in dollari.

## Universo
Ogni giorno le 100 monete con il volume mediano in dollari più alto dei 30 giorni **prima** del giorno del segnale, con almeno 90 giorni di prezzi, senza stablecoin e contratti che non sono monete
(`non_monete`). Bitcoin ed Ether contano nella mediana ma non si comprano.

## Il segnale
1. **Giorno nero** d: la mediana dei rendimenti semplici (chiusura su chiusura) delle monete dell'universo è **−7% o meno**. Il perché di 7%: una discesa di quel tipo, della moneta di mezzo e non di una
   sola, capita da una a tre volte al mese negli anni agitati: è il momento in cui scattano le chiusure forzate.
2. Per ogni moneta: scarto = rendimento del giorno d meno la mediana. Si prendono le **10** con lo scarto più basso (un decimo dell'universo).
3. Un giorno nero conta solo se sono passati **almeno 4 giorni** dall'ultimo giorno nero usato (un paniere alla volta).

## Le varianti (tre, fisse, tutte riportate)
* **A** (la principale): acquisto a mercato all'apertura di d+1 (00:00 UTC), 50% del capitale in parti uguali sulle 10, vendita del perpetuo sul Bitcoin per lo stesso valore. Uscita all'apertura di d+4
  (3 giorni: il tempo perché chi offre liquidità torni).
* **B** (ordine in attesa): stesse 10 monete; ordine limite d'acquisto al **3% sotto** la chiusura di d, valido dalle 00:00 alle 24:00 di d+1, riempito solo se un minimo orario passa **oltre** il livello.
  Il Bitcoin si vende all'apertura dell'ora dopo il riempimento, portando la vendita totale al valore comprato fino a lì. Uscita all'apertura di d+4. Ordine non riempito: niente.
* **C**: come A, uscita all'apertura di d+2 (un giorno, la misura dello studio).

## Conto, esecuzione, costi
* Conto da 1.000 USDT, lordo 1 (500 comprati, 500 venduti), 50 USDT per moneta. Minimi veri di Binance, quantità arrotondata in giù; una moneta sotto il minimo si salta e si conta; la vendita di Bitcoin
  non si arrotonda in su (lo scoperto residuo si riporta).
* Commissione 0,05% a mercato e 0,02% con ordine limite; scarto 0,01% su Bitcoin, Ether e SOL, 0,02% sulle altre; funding vero. Nella B l'acquisto paga la commissione limite senza scarto.
* Moneta tolta dal listino: chiusa all'ultimo prezzo disponibile. Nessuno stop (il tetto per moneta è il 5% del capitale).

## Periodo
Ingressi dal 4 gennaio 2021, ultima uscita entro il 31 dicembre 2024. Il 2025-2026 resta chiuso. La serie per l'esame è settimanale; le settimane senza operazioni valgono zero.

## Casi contati dallo scout (solo conteggi, sul pannello dei perpetui)
| soglia | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| giorni con mediana ≤ −7% | 43 | 33 | 10 | 19 |
| panieri (distanti almeno 4 giorni) | 32 | 25 | 10 | 14 |

Il 2023 ha pochi casi: un anno vicino a zero è possibile per i soli costi. La soglia non si cambia dopo aver visto i rendimenti.

## Controlli scritti prima (non sono varianti)
1. **Giorni normali**: la A rifatta nei giorni con la mediana fra −2% e +2%, con la stessa distanza di 4 giorni. Se rende per operazione quanto nei giorni neri, il guadagno non viene dal motivo dichiarato.
2. **Il mercato intero**: nei giorni neri comprare tutto l'universo in parti uguali contro il Bitcoin. Se rende quanto la A, è il rimbalzo delle altre monete sul Bitcoin e non la liquidità.
3. **Un giorno di ritardo**: la A con ingresso all'apertura di d+2 e uscita a d+5.
4. I panieri peggiori (mercato che continua a crollare): perdita del singolo evento, discesa massima, conto ai prezzi peggiori (minimi delle monete e massimo del Bitcoin nei giorni tenuti).
5. **2018-2020** a pronti, varianti A e C, stesse soglie: mediana calcolata sui rendimenti in dollari; universo le 100 coppie in Bitcoin più scambiate (o tutte, se meno); funding zero; costi come sopra.
   «Positivo» vuol dire conto composto; si riportano somma e composto.

## L'esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`: netto positivo, ogni anno 2021-2024 positivo, t robusto da 3, probabilità da 0,80 sulla sola serie.
**Come compagna**, anche: 80% base e 20% variante ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `trecentocinquesima.py`, basi lette come in `trecentodiciottesima.py`.
Una variante si porta verso il periodo chiuso solo se il controllo 2018-2020 (composto) è positivo.

## Cosa si consegna
Codice `trecentotrentaseiesima.py`, `RISULTATI_TRECENTOTRENTASEIESIMA.md` (le tre varianti anno per anno: netto somma e composto, lordo, spese, funding, entrate, durata, quota vinte, vincita e perdita
medie, perdite peggiori, riempimenti della B, controlli 1-5), righe in `research/trials/`.

## Il periodo chiuso (criterio scritto prima)
Solo dopo esame e revisione: stesso codice sul 2025-2026 una volta sola; passa con netto composto positivo, Sharpe almeno la metà di quello dello sviluppo e discesa non oltre 1,5 volte. Solo allora il paper.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **Capitale** composto, 1.000 USDT all'inizio di ognuno dei due periodi (sviluppo e anni vecchi). «Positivo» negli anni vecchi e nel periodo chiuso vuol dire conto composto.
* **I tre gruppi di settimane** della compagna: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no; da sola resta l'esame in vigore.
* Verso il periodo chiuso va **una variante sola**: quella che passa con il guadagno di Sharpe più alto (o lo Sharpe più alto, se passa solo da sola), dopo il PASS del revisore. Come compagna, nel 2025-2026 la miscela deve anche battere in Sharpe la base da sola e la base con il 20% di Bitcoin.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: i conteggi 43/33/10/19 giorni neri e 32/25/10/14 panieri tornano; nel 2018-2020 52/18/23 e 33/14/20.

1. **Universo**: monete con la candela in d e in d−1 e 90 giorni con scambi prima di d; volume mediano di d−30..d−1; parità per nome; sotto 100 si usano quelle che ci sono (minimo 62 nei giorni neri).
2. **Moneta senza candela** in d+1: saltata, senza sostituta. All'uscita: ultima chiusura con scambi, con le spese. Le distanze di 4 giorni e i giorni usati sono gli stessi per A, B e C.
3. **Capitale** del momento all'apertura di d+1; 5% per moneta, quantità in giù al passo, la quota saltata non si ridistribuisce. Per le monete tolte che nel file dei filtri non ci sono, 5 USDT e nessun passo.
4. **Bitcoin** al passo di 0,001; lo scoperto residuo si riporta. Nella B si vende la differenza fra obiettivo e già venduto quando arriva a 50 USDT, altrimenti si aspetta.
5. **B**: riempita se un minimo orario sta sotto il limite, sempre al prezzo limite; Bitcoin all'apertura dell'ora dopo. Senza ore, nessun riempimento.
6. **Funding** dei giorni tenuti sul valore all'apertura; nella B, il primo giorno, solo i regolamenti dopo il riempimento.
7. **Serie**: conto da apertura ad apertura, settimana = guadagno diviso il conto di inizio settimana; 208 settimane e 156.
8. **Controlli 1 e 2** per paniere, informativi; il 4 con i minimi delle monete e il massimo del Bitcoin.
9. **La B nel 2018-2020** non si può calcolare (mancano le ore): va verso il periodo chiuso solo se in quegli anni la A **e** la C sono positive.
10. **Scelta della variante**: chi passa come compagna di F5 viene prima di chi passa solo da sola; fra più compagne, il guadagno di Sharpe più alto su F5.
11. **Gruppi**: media di tutte le settimane, zeri compresi. Operazione = un paniere con la copertura.

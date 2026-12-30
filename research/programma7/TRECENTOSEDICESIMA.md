# Prova 316 — la tendenza di un giorno pesata per il volume (idea 351)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Perché
* Fonte: Huang, Sangiorgi e Urquhart, «Cryptocurrency Volume-Weighted Time Series Momentum», SSRN 4825389 (4 dicembre 2024): comprare le monete salite e vendere quelle scese,
  ognuna **in proporzione al volume in dollari scambiato**. La regola esatta (un giorno di formazione, un giorno di tenuta, pesi per volume dentro ogni lato, lati uguali, almeno
  5 monete per lato) è letta dalla replica di paperswithbacktest.com/strategies/cryptocurrency-volume-weighted-time-series-momentum: il testo intero dello studio non è stato aperto.
* Meccanismo: un movimento con molto denaro dietro porta informazione e ordini grandi spezzati su più giorni; chi paga è chi prende la direzione opposta aspettando un rimbalzo.
* Chi può avere ragione contro di noi: il guadagno dichiarato viene da un universo di migliaia di monete piccole; sulle 100 più scambiate dei perpetui può non esserci, e il
  ricambio è altissimo.

## Parenti (solo nomi) e domanda diversa
Prove 24, 36, 184; idea 5. Domanda nuova: **il segno del rendimento di ieri di ogni moneta, con il peso dato dal volume, continua il giorno dopo?**

## Dati, periodo, universo
* Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun dato dal 2025.
* `research/src/vault.py`, `pannello_sviluppo()` (apertura, massimo, minimo, chiusura, `quote_volume` giornalieri). Ore per il controllo del ritardo: `ore_sviluppo(simbolo)`.
  Regolamenti del funding: `research.programma6.seconda._regolamenti(base, api=False)`.
* Universo del giorno `t`: le **100 monete** con il volume mediano in USDT più alto nei 30 giorni fino a `t-1` (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`,
  le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già come non monete. Rilanci con `seconda.simbolo_base`. Le monete tolte dal listino restano.

## Segnale e pesi
* Alla decisione delle 00:00 UTC del giorno `t`, con soli giorni chiusi: `r = chiusura(t-1) / chiusura(t-1-J) - 1`, `V` = somma del `quote_volume` dei giorni da `t-J` a `t-1`.
* Lato comprato: monete con `r > 0`; lato venduto: `r < 0` (`r = 0` o dato mancante: fuori). Peso dentro il lato proporzionale a `V`.
* Ogni lato vale il **50% del capitale** (esposizione totale 1 volta). Se un lato ha meno di 5 monete, **tutto in contanti** quel giorno.

## Tre varianti
| | J (giorni di formazione) | Tetto per moneta | Perché |
|---|---|---|---|
| A | 1 | nessuno | la regola pubblicata |
| B | 7 | nessuno | la finestra di una settimana fra quelle dello studio: meno ricambio, quindi meno spese |
| C | 1 | 10% del capitale | con i pesi per volume poche monete grandi fanno quasi tutto il lato; la parte in eccesso va alle altre del lato in proporzione, ripetendo finché nessuna supera il tetto (con meno di 5 monete è contanti) |

Si ribilancia ogni giorno in tutte e tre.

## Esecuzione, minimi, costi (conto da 1.000 USDT)
* Si scambia all'apertura di `t`, a mercato: commissione 0,05% e scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. Niente ordini limite (il segnale vale un giorno).
* Si scambia solo la differenza fra posizione attuale e obiettivo. Peso obiettivo sotto il minimo (BTC 100, ETH 20, le altre 5 USDT): obiettivo zero, **non** ridistribuito, contato.
  Differenza sotto il minimo: non si scambia, tranne la chiusura intera o il cambio di lato, sempre ammessi.
* **Funding vero**: i regolamenti con `apertura(t) < T ≤ apertura(t+1)` vanno alla posizione del giorno `t`, sul valore della posizione.
* Moneta senza apertura il giorno `t`: nessuno scambio; se la sua serie finisce, si chiude all'ultima chiusura con spese. Il 31 dicembre 2024 si chiude tutto alla chiusura.

## Il giorno in cui crolla tutto il mercato (scritto prima)
I due lati valgono lo stesso in dollari: un crollo uguale per tutte si annulla. Il rischio vero è un altro: dopo un crollo quasi tutte sono «scese», il lato comprato resta di poche
monete (o si va in contanti sotto 5), quello venduto di 90; il rimbalzo del giorno dopo colpisce il venduto. Posizioni al massimo 100 (l'universo); in pratica circa 20 superano
il minimo. Nessuno stop: la posizione dura un giorno. Si riportano i 10 giorni peggiori e il conto ai prezzi peggiori (comprate al minimo, vendute al massimo dello stesso giorno).

## Controlli scritti prima
1. **Un'ora di ritardo**: stessi pesi, scambio all'apertura dell'ora 01:00 (`ore_sviluppo`); se l'ora manca, apertura giornaliera e conteggio. Per le tre.
2. **Riferimento a pesi uguali**: variante A con lo stesso peso per ogni moneta del lato (con gli stessi minimi). Dice se il guadagno viene dal volume. Non è una variante e non
   entra nell'esame.
3. Divisione per lato comprato e venduto (descrittiva); ricambio medio al giorno, spese e funding per anno.
4. Cancello: conteggi uguali a quelli sotto (scarto ammesso 1%, spiegato).

## Casi contati (nessun rendimento della strategia)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A e C: giorni con almeno 5 monete per lato | 305 | 268 | 311 | 313 |
| B: giorni con almeno 5 monete per lato | 290 | 278 | 316 | 318 |

Monete per lato (mediana): circa 39 comprate e 47 vendute (A). Ricambio medio: circa 1,15 volte il capitale al giorno (A), 0,70 (B): con 0,065% per scambio sono circa il **27% l'anno
di spese** in A e il 17% in B. Peso massimo di una moneta sul capitale, mediana dei giorni: 22%. Monete con peso di almeno 0,5%: mediana 21 (coprono circa l'89% del peso).

## Esame
Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non
sia fortuna da 0,80 sulla sola serie della strategia. Si riportano tutte e tre. I numeri che leggono serie di altre prove non si guardano.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo, scritta prima di aprire).
Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentosedicesima.py`, `RISULTATI_TRECENTOSEDICESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie,
perdite peggiori, discesa più grande, i controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. J, tetto e soglie non si ritoccano dopo aver visto i numeri.

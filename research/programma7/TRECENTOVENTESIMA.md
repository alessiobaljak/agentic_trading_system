# Prova 320 — la febbre dei compratori turchi (idea 353)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio lo dà backtest-auditor. Strategia
indipendente: chi la calcola non guarda i risultati di altre. La scheda del mattino dell'idea 353 non è stata letta (il blocco delle prove indipendenti l'ha fermata): le regole
vengono dall'incarico e dalle fonti qui sotto.

## Perché e verso
* Le coppie in lire turche a pronti le usa quasi solo il piccolo compratore turco. Quando il volume in lire di una moneta esplode **più** del volume in dollari della stessa moneta,
  quella folla si è buttata su di lei: di solito dopo che il prezzo si è già mosso e se ne parla.
* **Verso: si vende la moneta con la febbre, si compra quella senza.** Chi compra per attenzione compra quello che ha davanti agli occhi e spinge il prezzo oltre il giusto; finita
  l'ondata non resta chi compri dopo (Barber e Odean 2008, «All That Glitters»; Da, Engelberg e Gao 2011, «In Search of Attention»). Chi paga: l'ultimo arrivato.
* **Chi può avere ragione contro di noi**: l'attenzione nelle monete può continuare a spingere per giorni (Liu e Tsyvinski 2021 trovano che l'attenzione anticipa rendimenti
  positivi), e il turco può comprare presto, non tardi. Il verso è fissato ora e non si inverte dopo aver visto i numeri.
* **Il mercato intero**: tanto comprato quanto venduto allo scoperto, nella stessa decisione.

## Parenti (solo nomi) e domanda diversa
Prove 114, 301, 41; idee 81, 304, 71. Domanda nuova: **lo scatto del volume nella valuta di un solo paese di piccoli compratori, rispetto al volume in dollari, dice quale moneta
renderà meno delle altre?** Dato: il volume in lire, mai usato.

## Dati e periodo
* Sviluppo fino al **31 dicembre 2024**; settimane di esame dal 4 gennaio 2021 al 29 dicembre 2024. Nessun file dal 2025 si scarica né si legge.
* **Da scaricare** (li scarica la sessione principale, in `research/data/p320`): candele giornaliere mensili a pronti
  `https://data.binance.vision/data/spot/monthly/klines/<SIMBOLO>/1d/<SIMBOLO>-1d-<AAAA-MM>.zip`, per `<B>TRY` e `<B>USDT`, per le monete `B` che hanno coppia in lire, coppia in
  USDT a pronti e perpetuo, mesi da 2020-10 a 2024-12 in cui esiste il file in lire. Contati dall'indice pubblico: **231 monete, circa 4.490 file in lire e altrettanti in USDT
  (circa 8.980 file piccoli, qualche decina di MB)**. L'indice comprende le coppie tolte dal listino.
* Il volume usato è quello **in valuta quotata** (colonna `quote_volume`). Attenzione: nei file a pronti l'ora è in millisecondi (in microsecondi dal 2025, che non si usa).
* Prezzi e funding dei perpetui: `research.src.vault.pannello_sviluppo()`.

## Universo (rifatto a ogni decisione, con i soli giorni chiusi)
Moneta `B` ammessa se: non è una moneta stabile né una valuta; ha il perpetuo `BUSDT` (o `1000BUSDT`, `1000000BUSDT`) nel pannello; volume mediano del perpetuo nei 30 giorni
prima almeno **10 milioni di USDT** (così un ordine del nostro conto non pesa nulla), con volume sopra zero in almeno 28 dei 30 giorni; candela del perpetuo nell'ultimo giorno
chiuso; candele in lire e in dollari con volume sopra zero in tutta la finestra del segnale e nei 30 giorni prima (almeno 28 su 30). Una coppia in lire appena quotata resta fuori
finché non ha questa storia: il volume del debutto non è la febbre che cerchiamo. Con meno di **20 monete** ammesse si resta fermi.

## Segnale
* Per ogni giorno `g`: `q(g)` = volume in lire della coppia `BTRY` / volume in USDT della coppia `BUSDT` a pronti.
* `x = ln( media di q sugli ultimi W giorni chiusi / mediana di q sui 30 giorni che precedono la finestra )`.
* Il cambio lira-dollaro è uguale per tutte le monete dello stesso giorno: ordinando le monete si annulla, quindi non si converte.
* Le monete ammesse si ordinano per `x`; `n` = monete ammesse diviso 5, arrotondato per difetto. Le `n` più alte = con la febbre; le `n` più basse = senza.
  Si usano quinti perché con 20-190 monete è il taglio che lascia almeno 4 monete per lato.

## Le tre varianti (fisse)
| | A | B | C |
|---|---|---|---|
| Finestra `W` | 7 giorni | 1 giorno | 7 giorni |
| Decisione | lunedì alle 00:00 UTC | ogni giorno alle 00:00 UTC | lunedì alle 00:00 UTC |
| Tenuta | una settimana | 3 giorni, a tre fette di un terzo | una settimana |
| Venduto | le `n` con la febbre | come A | come A |
| Comprato | le `n` senza febbre | come A | **tutte le altre** ammesse |
| Perché | la febbre di una settimana, pochi scambi | se la spinta rientra in pochi giorni | dice se il guadagno sta nel vendere la febbre |

## Esecuzione, dimensione (conto da 1.000 USDT)
* Si opera sui perpetui all'**apertura** del giorno della decisione (la candela precedente è chiusa). Ordini a mercato.
* Ogni lato vale il **50% del capitale** (lordo totale 100%, senza leva oltre uno). Peso per moneta: 50% diviso `max(numero di monete del lato, 5)`, quindi mai più del 10% su una
  moneta. In B ogni fetta vale un terzo. Si scambia solo la differenza dal peso tenuto quando la moneta esce o entra; chi resta si riporta al peso alla decisione, e lo scambio si
  paga. Minimi di Binance: BTC 100, ETH 20, le altre 5 USDT; un ordine sotto il minimo non si manda (la posizione resta com'è) e si conta.
* Moneta tolta dal listino in posizione: chiusa all'ultima chiusura disponibile.

## Costi
A mercato 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre, a ogni scambio. Funding vero del pannello, pagato o incassato secondo il lato; si riportano i giorni con
funding stimato.

## I buchi del pannello (backlog P72)
Il 26-28 febbraio e l'1-2 aprile 2022 mancano le candele giornaliere di molte monete (contate qui: 35-36 di quelle con la coppia in lire). Regole: **un buco non è una moneta tolta
dal listino** se la candela ricompare dopo. Senza candela al giorno della decisione o dell'ultimo giorno chiuso, la moneta non entra; una posizione già aperta resta, valutata
all'ultima chiusura, e l'ordine che non si può eseguire si fa alla prima apertura disponibile. Il movimento attraverso il buco si conta tutto quando la candela ricompare. Si
riporta quante posizioni ha toccato.

## Controlli scritti prima
1. **Un giorno di ritardo**: stessa decisione, esecuzione all'apertura del giorno dopo, per tutte e tre.
2. **Riferimento «febbre in dollari»**: stesse regole di ciascuna variante, `q(g)` = volume in USDT a pronti della moneta (senza lire). Dice se i turchi contano o se è la solita
   esplosione di volume.
3. **Riferimento «solo prezzo»**: stesse regole, ordinando per il rendimento del perpetuo negli stessi `W` giorni. Dice se è il solito ritorno dopo un rialzo. Si riporta anche la
   correlazione di rango media fra `x` e quel rendimento.
4. Guadagno diviso fra lato comprato e venduto, prezzo e funding; le 5 monete che pesano di più; il risultato senza la moneta migliore.
5. **Cancello sul motivo**: se il riferimento 2 o il 3, con la stessa struttura, guadagna almeno quanto la variante, il motivo dichiarato non regge: la prova non va avanti da sola
   e si chiede al proprietario. I riferimenti non sono varianti e non entrano nell'esame.

## Il giorno in cui crolla tutto il mercato
Comprato e venduto pesano uguale: se tutto scende allo stesso modo il conto si muove poco. Con il venduto più agitato del comprato si guadagna; al contrario (le monete senza
febbre scendono di più) un -30% con uno scarto del 20% fra i due lati costa circa 3 punti. Il rischio vero è un altro: una moneta venduta che raddoppia da sola costa fino al
10% del capitale (con 20 monete ammesse; meno con più monete). Non c'è stop (l'uscita è alla decisione dopo): la garanzia incrociata al 100% di lordo non porta alla
liquidazione. Si riportano le 5 settimane peggiori e i giorni 19 maggio 2021, 9-13 maggio e 8-9 novembre 2022, 5 agosto 2024.

## Casi contati (solo conteggi; coppie in lire dall'indice mensile, volume del perpetuo dal pannello)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| lunedì con almeno 20 monete (su 52) | 34 | 52 | 52 | 52 |
| monete ammesse per lunedì (min / mediana / max) | 7 / 20 / 29 | 25 / 51 / 58 | 40 / 67 / 110 | 94 / 132 / 187 |
| coppie moneta-settimana nei lunedì attivi | 799 | 2.358 | 3.550 | 6.914 |

Conteggio di partenza: presenza del file mensile al posto dei giorni con volume, 30 giorni su 30 del perpetuo. Il calcolo può differire un poco (le regole chiedono 28 su 30 e i
giorni in lire veri): lo scarto si riporta e si spiega. Il 2021 ha poche monete e molte settimane ferme.

## Esame
Serie netta del conto, `controlla_serie` prima di salvare, settimane ferme a zero. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`
(`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie della strategia. Si riportano
tutte e tre. I numeri che leggono serie di altre prove non si guardano.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame superato, cancello sul motivo superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo,
scritta prima di aprire). Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentoventesima.py`, `RISULTATI_TRECENTOVENTESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie,
uscite, perdite peggiori, discesa più grande, conto ai prezzi peggiori, i controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Finestre, soglie, quinti e verso non si ritoccano dopo aver visto i numeri.

## Dati scaricati
Dalla sessione principale con `trecentoventesima_scarico.py` (elenco e impronte in `trecentoventesima_scarico.json`, voce `320`): un file per coppia, `research/data/p320/<COPPIA>.csv`, colonne `open_time` (millisecondi), `open`, `high`, `low`, `close`, `volume`, `quote_volume`. Il ricercatore non scarica niente.

## Chiuso prima del calcolo
(da compilare dopo la verifica di strategy-researcher)

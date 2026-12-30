# Prova 317 — i giorni che saltano all'occhio: la «salienza» fra le monete (idea 352)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Perché
* Fonti: Cai e Zhao, «Salience theory and cryptocurrency returns», Journal of Banking & Finance 159, 2024 (SSRN 3983602); la teoria è di Bordalo, Gennaioli e Shleifer, la misura
  di Cosemans e Frehen (2021). Le costanti (0,1 e 0,7) e la finestra di un mese sono lette dalla replica di paperswithbacktest.com/strategies/salience-theory-and-cryptocurrency-returns:
  il testo intero dello studio non è stato aperto.
* Meccanismo: chi compra guarda i giorni in cui una moneta si è staccata dal resto del mercato. Se sono giorni di salita la strapaga (e poi rende meno); se sono di discesa la
  svende. Paga chi compra la moneta che ha appena fatto parlare di sé.
* Chi può avere ragione contro di noi: l'effetto dichiarato è su migliaia di monete, anche minuscole; nelle 100 più scambiate può non esserci.

## Parenti (solo nomi) e domanda diversa
Prove 9, 24, 250; idea 217. Domanda nuova: **pesando i giorni per quanto si staccano dal mercato, le monete con i giorni salienti in basso rendono più di quelle con i giorni
salienti in alto?**

## Dati, periodo, universo
* Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun dato dal 2025.
* `research/src/vault.py`, `pannello_sviluppo()`. Ore per il controllo del ritardo: `ore_sviluppo(simbolo)`. Regolamenti: `research.programma6.seconda._regolamenti(base, api=False)`.
* Universo del lunedì `t`: le **100 monete** con il volume mediano in USDT più alto nei 30 giorni fino a `t-1` (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`,
  le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già. Rilanci con `seconda.simbolo_base`. Le monete tolte dal listino restano.

## Segnale
Nella finestra di `S` giorni chiusi (da `t-S` a `t-1`), con `r_s` = chiusura(s)/chiusura(s-1) - 1 e `m_s` = media semplice degli `r_s` delle monete dell'universo di `t` quel giorno:
1. salienza del giorno: `σ_s = |r_s - m_s| / (|r_s| + |m_s| + 0,1)`;
2. posto `k_s`: 1 al giorno più saliente di quella moneta nella finestra (a parità, il più recente);
3. peso `w_s = 0,7^k_s / media(0,7^k)`;
4. `ST = media(w_s × r_s) - media(r_s)`.
Serve la finestra intera più la chiusura precedente: altrimenti la moneta è esclusa e contata.

Quinti: `n` monete valide, quinto = parte intera di `n/5`. **Comprato** il quinto con `ST` più basso, **venduto** quello più alto, pesi uguali, **50% del capitale per lato**.

## Tre varianti
| | S (giorni) | Ribilancio | Perché |
|---|---|---|---|
| A | 7 | ogni lunedì | nelle monete l'attenzione dura giorni, non mesi |
| B | 30 | ogni lunedì | la finestra di un mese della letteratura, aggiornata ogni settimana |
| C | 30 | ogni 4 lunedì dal 4 gennaio 2021 | la regola mensile della replica |

## Esecuzione, minimi, costi (conto da 1.000 USDT)
* Apertura del lunedì, a mercato: 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. Fra un ribilancio e l'altro le quantità non cambiano.
* Si scambia solo la differenza; minimi BTC 100, ETH 20, le altre 5 USDT: sotto il minimo non si scambia (la chiusura intera è sempre ammessa), contato.
* Funding vero sul valore della posizione, per ogni regolamento attraversato.
* Serie di una moneta finita: chiusura all'ultima chiusura, con spese; il posto resta vuoto. Primo ribilancio 4 gennaio 2021; il 31 dicembre 2024 si chiude tutto alla chiusura.

## Il giorno in cui crolla tutto il mercato (scritto prima)
Al massimo 40 posizioni (20 per lato, 2,5% l'una), lati uguali in dollari: un crollo uguale per tutte si annulla. Il rischio è che il venduto (monete appena salite in modo
vistoso) continui a salire o che il comprato (monete appena cadute) continui a cadere: una moneta venduta che triplica costa circa il 5% del conto. Nessuno stop. Si riportano le
10 giornate peggiori e il conto ai prezzi peggiori (comprate al minimo, vendute al massimo dello stesso giorno).

## Controlli scritti prima
1. **Un'ora di ritardo**: scambio all'apertura dell'ora 01:00 del lunedì; per le tre.
2. **Riferimento senza salienza**: stesse regole di A, B e C con il rendimento semplice della finestra al posto di `ST`. Dice se il guadagno viene dalla salienza o dalla solita
   inversione. Non è una variante e non entra nell'esame.
3. Divisione per lato comprato e venduto (descrittiva).
4. Cancello: universo mediano 100 in ogni anno (minimo 76 nel 2021 e 87 nel 2022), 209 lunedì fra il 2021 e il 2024.

## Casi contati
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| settimane | 52 | 52 | 52 | 53 |
| monete nell'universo (mediana / minimo) | 100 / 76 | 100 / 87 | 100 / 100 | 100 / 100 |

## Esame
Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non
sia fortuna da 0,80 sulla sola serie della strategia. Si riportano tutte e tre. I numeri che leggono serie di altre prove non si guardano.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo, scritta prima di aprire).
Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentodiciassettesima.py`, `RISULTATI_TRECENTODICIASSETTESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita
medie, perdite peggiori, discesa più grande, i controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Finestre e costanti non si ritoccano dopo aver visto i numeri.

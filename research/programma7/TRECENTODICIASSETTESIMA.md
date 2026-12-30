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

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Media del mercato** `m_s`: ogni giorno `s` della finestra, tutte le monete dell'universo di `t` con il rendimento definito quel giorno, anche quelle poi escluse per finestra incompleta.
2. **Salienza**: posti sui valori esatti, a parità il giorno più recente; la media dei pesi è sugli `S` giorni; parità di `ST` al confine del quinto: prima la moneta con il volume più alto.
3. **Quinti**: `q` = parte intera di `n/5` (da 15 a 20); ogni posto pesa `50% / q`, quindi il 50% per lato anche con meno di 100 monete. Un posto non aperto resta vuoto.
4. **Riferimento**: rendimento semplice della finestra = `chiusura(t-1)/chiusura(t-S-1) - 1`.
5. **Capitale**: valore del conto all'apertura, dopo il funding di mezzanotte e prima delle spese del giorno, uno solo per tutti gli ordini. Un ordine per moneta: prima riduzioni e chiusure, poi aperture.
6. **Minimi** sul valore della differenza; cambio di lato = chiusura intera (sempre ammessa) più apertura soggetta al minimo. Un posto vale circa 25 USDT: Bitcoin (minimo 100) non si apre finché il conto non è a circa 4.000 USDT, Ethereum (20) finché non è a circa
   800. È il vincolo vero di un conto da 1.000 USDT: la regola resta com'è e i casi si contano.
7. **Moneta finita**: ultimo giorno con volume sopra zero; chiusura a quella chiusura, con spese. Sospensione temporanea: si tiene, valutata all'ultima chiusura, senza funding. Senza apertura o volume il lunedì: non si scambia, la posizione resta com'è.
8. **Rilanci**: la colonna vecchia finisce come al punto 7; quella nuova è un'altra moneta e rifà 30 giorni di volume e la finestra intera.
9. **Funding**: regolamento per regolamento da `_regolamenti(base, api=False)`, quantità per apertura dell'ora del regolamento (se manca, ultima chiusura); quello di mezzanotte lo paga la posizione vecchia. Giorni senza il dato vero: stima del pannello, contata.
10. **Ora di ritardo**: stessi posti, scambio all'apertura dell'ora 01:00, quantità sul conto a quel momento; il funding delle 01:00 resta alla posizione vecchia. Se l'ora manca: apertura del giorno, contata.
11. **Prezzi peggiori**: solo valutazione (comprate al minimo, vendute al massimo del giorno), si riporta la discesa più grande. Le 10 giornate peggiori: conto alla chiusura, giorno su giorno.
12. **Ultima settimana**: la serie dell'esame ha 208 settimane composte, fino al 29 dicembre 2024; il 30 e 31 dicembre stanno nella serie giornaliera e nel saldo finale, riportati a parte.
13. **Periodo chiuso, scritto ora**: stesso codice con le date come parametro, conto nuovo di 1.000 USDT dal primo lunedì del 2025, calendario di C contato sempre dal 4 gennaio 2021.
14. **Operazione**: dall'apertura di una moneta su un lato alla chiusura o al cambio di lato, netta di spese e funding.
15. **Buco nei dati** (aggiunto alle 07:29 UTC, a calcolo appena partito e senza aver visto nessun risultato): nel pannello mancano le candele del 26-28 febbraio 2022 (48 monete) e dell'1-2 aprile 2022 (49 monete); con la regola dei 30 giorni pieni restano fuori
    dall'universo dal 1° marzo al 1° maggio 2022. Si calcola con il pannello com'è e si dichiara; se una variante passa l'esame, o lo manca con il t robusto fra 2,5 e 3 o con il solo 2022 negativo, si rifà con i giorni riempiti prima di qualunque verdetto o revisione.

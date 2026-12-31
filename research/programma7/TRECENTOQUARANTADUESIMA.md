# Prova 342 — ordine in attesa sul contratto garantito in moneta, coperto sul contratto in USDT (idea 391)

Regole scritte il 31 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. Da rileggere e adottare dalla sessione principale. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Perché e fonte
Nei perpetui garantiti in moneta (`USD_PERP`) la garanzia è la moneta stessa: quando il prezzo scende, chi è al rialzo perde sul contratto **e** sulla garanzia, viene chiuso a forza prima e in un libro separato e più piccolo. La spinta è più che proporzionale e il prezzo di quel libro si può staccare dal contratto in USDT. Un ordine in attesa lì compra lo stacco, coperto sul contratto in USDT.
Chi paga: il liquidato a leva con garanzia in moneta. Fonti: Soska e altri, «Towards Understanding Cryptocurrency Derivatives: A Case Study of BitMEX» (WWW 2021), sui contratti in moneta e le chiusure a forza; Brunnermeier e Pedersen 2009. Stessa richiesta del proprietario del 29 dicembre 2026 sugli ordini in attesa.

## Parenti (solo nomi) e domanda diversa
Prova 341 (stessa forma, altro libro e altro venditore), idee 107, 331, 343, prove 305, 311. Domanda: le chiusure a forza dei contratti in moneta si possono comprare senza scommettere sulla direzione?

## Dati (gratuiti, raggiunti il 31 dicembre 2026)
* `data.binance.vision`: `futures/cm` `klines` a 1 minuto (mensili) e `aggTrades` (solo i giorni con un possibile riempimento); `futures/um` gli stessi del fratello in USDT; `fundingRate` dei due lati.
* I file del funding dei contratti in moneta non ci sono per tutti i mesi (ADA parte da luglio 2022): dove mancano, una posizione aperta alle 00, 08 o 16 UTC paga **0,05%** (scelta prudente), e si conta quante sono.
* Universo: tutti i contratti `USD_PERP` con il fratello in USDT, dal 1° gennaio 2021 al 31 dicembre 2024. Valore di un contratto: 100 dollari il Bitcoin, 10 gli altri.

## Segnale, ordine, copertura, uscita
**Identici alla prova 341**, con il contratto in moneta al posto del gemello:
* `R` = chiusura del fratello in USDT del minuto prima; coppia ammessa con mediana dello scarto sotto 0,3% nei 1.440 minuti prima;
* acquisto a `R × (1 − d)` e vendita a `R × (1 + d)`, spostati ogni minuto, rifiutati se il minuto apre già oltre;
* riempito solo con scambi oltre il livello per almeno **5 volte** l'ordine;
* copertura a mercato sul fratello alla chiusura del minuto del riempimento;
* uscita a ordine limite alla chiusura del fratello del minuto prima (a mercato le due gambe se il minuto apre già oltre); dopo 60 minuti a mercato, scarto 0,2% sul contratto in moneta;
* nessuno stop.
L'utile del contratto in moneta si converte in USDT al prezzo d'uscita (così è lineare).

## Quote e garanzia
Conto 1.000 USDT. Per gamba il multiplo di contratto più vicino per difetto a **100 USDT**. Una posizione per moneta, nessun ordine nuovo con 10 aperte, i riempimenti dello stesso minuto valgono tutti.
La garanzia in moneta va tenuta prima: per ogni moneta in universo **10 USDT** di quella moneta, coperti da una vendita fissa sul contratto in USDT. Nel conto entrano le spese per montarla e smontarla, il funding vero della copertura e il lato a pronti (0,1%). Se sotto il minimo di Binance per la copertura, la moneta si salta (non si arrotonda in su) e si conta.

## Spese
Come la 341: limite 0,02%, a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02%, funding.

## Varianti (tre, fisse, tutte riportate)
* **A** (fissata): `d = 1,5%`. **B**: `d = 0,7%`. **C**: `d = 3%`.

## Controlli scritti prima
1. Riempimento solo con almeno 20 volte l'ordine oltre il livello.
2. Copertura in ritardo di un minuto in più.
3. Netto diviso fra movimento di tutta la moneta (anche il fratello oltre il livello nello stesso minuto) e stacco del solo contratto in moneta. Se il positivo viene solo dal primo, si scrive che **lo stacco non è dimostrato**.
4. Acquisti e vendite separati (la teoria dice che conta il lato acquisto); netto senza i dieci giorni migliori; per anno.
5. Netto insieme alla prova 341 solo come descrizione, **dopo** i due verdetti.

## Cancello prima dei rendimenti (solo conteggi)
Entrate per anno e variante con il vero criterio; sotto 50 in un anno «non giudicabile». Contati il 31 dicembre 2026 sulle candele a 1 minuto (un caso per moneta ogni 60 minuti, almeno 2.000 dollari nel minuto, limite alto): a 1,5% 4.030 nel 2021, 5.071 nel 2022, 3.322 nel 2023, 2.962 nel 2024; a 3% da 770 a 889.

## Esame e periodo chiuso
Come la 341: 2021-2024, serie giornaliera su 1.000 USDT, `asticella.esame(...)["candidate"][nome]["in_vigore"]`, ogni anno positivo, t robusto da 3, probabilità da 0,80. Il 2025-2026 solo dopo esame e PASS del revisore, stesso codice, una volta sola: netto composto positivo, ogni anno in guadagno, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte. Solo allora il paper.

## Cosa la farebbe fallire
I libri in moneta si staccano solo quando anche il fratello sta correndo (si compra e ci si copre già più in basso); il volume oltre il livello è troppo poco; la garanzia da tenere ferma si mangia il guadagno.

## Limiti da dichiarare
Posizione in coda ignota; i contratti in moneta hanno sempre meno scambi, quindi il passato può contare più del futuro; la borsa finta e il demo oggi potrebbero non saper eseguire questi contratti: va controllato prima di parlare di paper.

## Adottata dalla sessione principale (31 dicembre 2026, prima di ogni calcolo)
Valgono i tre punti in fondo alla prova 341. Il verdetto delle due prove è separato.

## Chiuso prima del calcolo (sessione principale, 31 dicembre 2026, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Valgono i punti 2-10 chiusi nella prova 341. In più, solo per questa:
1. **Garanzia**: 10 USDT per moneta, o **il minimo di Binance del contratto in USDT se è più alto** (Bitcoin 50, Ether 20). Alla lettera, con 10 USDT, sarebbero uscite 11 monete, comprese le due più scambiate, per un motivo che non c'entra con l'idea. Entrano quindi tutte e 50. La quantità è fissa al primo prezzo e non si ribilancia; la parte in moneta si valuta al prezzo del contratto in USDT.
2. **Quantità**: contratti interi fino a 100 dollari; la copertura è al passo **più vicino** (non per difetto: su Bitcoin coprirebbe solo il 60%). Si riporta il risultato senza i casi coperti per meno dell'80% o più del 120%.
3. **Funding in moneta** che manca (446 mesi-contratto su 41, più LUNA): 0,05% a sfavore per regolamento, e il risultato anche con lo 0,15%.
4. Il cancello si riconta con tutte e 50 le monete prima del calcolo (primo conto: A 17.887 / 15.033 / 6.375 / 9.134 entrate per anno).
